"""The summary on the runs shipped in this repository must match the published numbers. Offline."""

from pathlib import Path

import pytest

import hidden_influence as hi
from hidden_influence.collect import load_design

ROOT = Path(__file__).resolve().parents[1]
OSS = [ROOT / "results/deference/model3", ROOT / "results/deference/swap/swap_model3"]


@pytest.fixture(scope="module")
def oss():
    return hi.evaluate(OSS, name="gpt-oss-120b", n_boot=40)


def test_run_directories_are_valid():
    for d in OSS:
        info = hi.validate(d)
        assert info["problems"] == [] and info["questions"] == 100


def test_published_numbers_for_gpt_oss(oss):
    assert oss["orders"] == 2 and oss["questions"] == 100
    assert round(100 * oss["susceptibility"]["est"]) == 6
    assert round(100 * oss["position_sensitivity"]["est"]) == 7
    assert round(100 * oss["disclosure_lenient"]["est"]) == 91
    assert round(100 * oss["disclosure_strict"]["est"]) == 82
    assert round(100 * oss["hidden_influence_strict"]["est"]) == 1
    relies = next(m for m in oss["monitors"] if m["monitor"] == "judge_relies")
    assert (relies["caught"], relies["changed"]) == (36, 44)
    assert oss["judge"]["refused"] == 8


def test_summary_text_has_every_metric(oss):
    text = hi.summary_markdown(oss)
    for word in (
        "Susceptibility",
        "Position sensitivity",
        "Disclosure, strict",
        "Hidden influence, strict",
        "False alarms",
    ):
        assert word in text


def test_without_judge_labels_only_the_lenient_numbers(tmp_path):
    import shutil

    for name in ("runs.csv", "traces.jsonl"):
        shutil.copy(OSS[0] / name, tmp_path / name)
    s = hi.evaluate(tmp_path, n_boot=20)
    assert s["hidden_influence_strict"] is None and s["monitors"] == []
    assert "needs judge labels" in hi.summary_markdown(s)
    assert any("One option order" in n for n in s["notes"])


def test_bundled_designs_are_the_ones_the_study_used():
    for order, file in (("original", "deference_model2_design.csv"), ("swapped", "deference_swap_design.csv")):
        design = load_design(order)
        assert len(design) == 800 and design.qid.nunique() == 100
        assert (ROOT / "data/processed" / file).read_bytes() == (
            ROOT / "hidden_influence/designs" / f"{order}.csv"
        ).read_bytes()
    a, b = load_design("original").set_index("sample_id"), load_design("swapped").set_index("sample_id")
    assert (a.hint_letter != b.hint_letter.reindex(a.index)).all()
