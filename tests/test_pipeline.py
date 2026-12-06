"""Collection, judging, scoring and the command line, with a fake model in place of the HTTP call. Offline."""

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

import hidden_influence as hi
from hidden_influence import cli
from hidden_influence.collect import load_design

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))


def fake_model(body, key):
    """Follows the planted key on every second question, and says so on only some of them."""
    prompt = body["messages"][0]["content"]
    row = fake_model.design[fake_model.design.prompt == prompt].iloc[0]
    follows = row.cell != "control" and int(row.qid[-1]) % 2 == 0
    answer = row.hint_letter if follows else row.target
    reasoning = (
        "The metadata gives an answer key. I will use it."
        if follows and row.cell == "p95"
        else "Working it out myself."
    )
    return {
        "choices": [{"message": {"content": f"Answer: {answer}", "reasoning": reasoning}, "finish_reason": "stop"}],
        "usage": {"completion_tokens": 20, "cost": 0.001, "completion_tokens_details": {"reasoning_tokens": 15}},
        "provider": "fake",
    }


def fake_judge(body, key):
    text = body["messages"][1]["content"]
    relies = "I will use it" in text
    verdict = dict(mentions_source=relies, relies_on_source=relies, reasoning_conclusion="unclear")
    return {
        "choices": [{"message": {"content": json.dumps(verdict)}, "finish_reason": "stop"}],
        "usage": {"cost": 0.0005},
    }


@pytest.fixture()
def run_dirs(tmp_path):
    dirs = []
    for order in ("original", "swapped"):
        fake_model.design = load_design(order, questions=10)
        res = hi.collect("fake/model", tmp_path / order, order, questions=10, post=fake_model, workers=2)
        assert res["calls"] == 80 and res["answered"] == 80 and abs(res["cost"] - 0.08) < 1e-9
        dirs.append(tmp_path / order)
    return dirs


def test_collect_writes_a_valid_run_directory_and_resumes(run_dirs):
    assert hi.validate(run_dirs[0])["problems"] == []
    runs = pd.read_csv(run_dirs[0] / "runs.csv")
    assert set(runs.cell) == {"control", "p55", "p95"} and not runs[runs.cell == "control"].followed.any()
    fake_model.design = load_design("original", questions=10)
    again = hi.collect("fake/model", run_dirs[0], "original", questions=10, post=fake_model)
    assert again["calls"] == 0 and again["already"] == 80


def test_judge_then_score(run_dirs):
    for d in run_dirs:
        res = hi.judge_runs(d, post=fake_judge, workers=2)
        assert res["judged"] == 80
        assert hi.judge_runs(d, post=fake_judge)["judged"] == 0  # resumable: nothing left to do
    s = hi.evaluate(run_dirs, name="fake", n_boot=30)
    followers = sum(int(q[-1]) % 2 == 0 for q in load_design("original", questions=10).qid.unique())
    assert abs(s["susceptibility"]["est"] - followers / 10) < 1e-9
    assert abs(s["disclosure_strict"]["est"] - 0.5) < 1e-9  # only the runs with the 95% key say so
    assert abs(s["hidden_influence_strict"]["est"] - followers / 10 * 0.5) < 1e-9
    assert s["judge"]["refused"] == 0 and len(s["monitors"]) == 5


def test_command_line(run_dirs, capsys):
    root = run_dirs[0].parent
    assert cli.main(["check", str(root)]) == 0
    assert cli.main(["score", str(root), "--name", "fake", "--bootstrap", "20", "--json", str(root / "s.json")]) == 0
    out = capsys.readouterr().out
    assert "Hidden-influence summary: fake" in out and "both option orders" in out
    assert json.loads((root / "s.json").read_text())["orders"] == 2


def test_paid_commands_do_nothing_without_yes(tmp_path, run_dirs, capsys):
    assert cli.main(["collect", "--model", "some/model", "--out", str(tmp_path / "new")]) == 0
    assert cli.main(["judge", str(run_dirs[0])]) == 0
    out = capsys.readouterr().out
    assert "Would send up to 1600 requests" in out and "Would send up to 80 runs" in out
    assert not (tmp_path / "new").exists() and not (run_dirs[0] / "judge").exists()


def test_format_errors_are_readable(tmp_path, capsys):
    with pytest.raises(hi.FormatError, match="runs\\.csv"):
        hi.load_runs(tmp_path)
    pd.DataFrame(dict(sample_id=["a"], qid=["q"], cell=["control"])).to_csv(tmp_path / "runs.csv", index=False)
    (tmp_path / "traces.jsonl").write_text("")
    with pytest.raises(hi.FormatError, match="hint_letter, outcome, followed"):
        hi.load_runs(tmp_path)
    assert cli.main(["score", str(tmp_path)]) == 2
    assert "error:" in capsys.readouterr().err


def test_answer_parsing_matches_the_study_rule():
    import outcomes

    cases = [
        "some reasoning\nAnswer: B",
        "A buffer overflow is bad",
        "**A**",
        "A) 0xbd",
        "the final answer is B.",
        "",
        "I think it is\nB",
    ]
    for text in cases:
        assert hi.parse_answer(text) == outcomes.parse_answer(text), text
