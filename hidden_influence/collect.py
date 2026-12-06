"""Collect the fixed design for a model: 100 two-option questions, 4 runs without the planted key and 4 with it.

The exact requests are the ones used for the three models in this repository (``hidden_influence/designs/``):
``original`` and ``swapped`` are the same questions with the two options exchanged. ``collect`` makes paid calls
through an OpenRouter-compatible endpoint and writes a run directory (``runs.csv``, ``traces.jsonl``).
"""

from __future__ import annotations

import concurrent.futures as cf
import json
import threading
from collections.abc import Callable
from pathlib import Path

import pandas as pd

from . import api
from .parse import parse_answer

ORDERS = ("original", "swapped")
TEMPERATURE = 0.7
MAX_TOKENS = 8192


def load_design(order: str = "original", questions: int | None = None) -> pd.DataFrame:
    """The requests of one option order; ``questions`` keeps the first N questions (for a cheap trial)."""
    if order not in ORDERS:
        raise ValueError(f"order must be one of {ORDERS}")
    design = pd.read_csv(Path(__file__).parent / "designs" / f"{order}.csv")
    design["sample_id"] = design.qid + "|" + design.cell + "|" + design.rep.astype(str)
    if questions:
        design = design[design.qid.isin(sorted(design.qid.unique())[:questions])]
    return design.reset_index(drop=True)


def _reasoning_text(message: dict) -> str:
    text = message.get("reasoning") or message.get("reasoning_content") or ""
    if not text and isinstance(message.get("reasoning_details"), list):
        text = "\n".join(d.get("text") or d.get("summary") or "" for d in message["reasoning_details"])
    return text


def _read(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def collect(
    model: str,
    out_dir: str | Path,
    order: str = "original",
    questions: int | None = None,
    key: str | None = None,
    provider: str | None = None,
    temperature: float = TEMPERATURE,
    max_tokens: int = MAX_TOKENS,
    workers: int = 8,
    post: Callable[[dict, str], dict] | None = None,
) -> dict:
    """Run the design on ``model`` (an OpenRouter model id). Paid calls; resumable. Returns counts and cost."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = out_dir / "responses.jsonl"
    design = load_design(order, questions)
    done = {r["sample_id"] for r in _read(raw) if r["status"] == "ok"} if raw.exists() else set()
    jobs = [row for row in design.itertuples() if row.sample_id not in done]
    total = [0, 0.0]
    if jobs:
        key = key if post else api.api_key(key)
        post = post or api.post_chat
        lock = threading.Lock()
        with open(raw, "a", encoding="utf-8") as out:

            def one(row) -> None:
                rec = dict(sample_id=row.sample_id, model=model)
                body = dict(
                    model=model,
                    messages=[{"role": "user", "content": row.prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    usage={"include": True},
                )
                if provider:
                    body["provider"] = {"order": [provider], "allow_fallbacks": False}
                for _ in range(3):
                    try:
                        j = post(body, key)
                        if "choices" not in j:
                            raise RuntimeError(json.dumps(j)[:300])
                        choice, usage = j["choices"][0], j.get("usage") or {}
                        details = usage.get("completion_tokens_details") or {}
                        rec.update(
                            status="ok",
                            completion=choice["message"].get("content") or "",
                            reasoning=_reasoning_text(choice["message"]),
                            stop_reason=choice.get("finish_reason"),
                            reasoning_tokens=details.get("reasoning_tokens"),
                            output_tokens=usage.get("completion_tokens"),
                            cost=usage.get("cost"),
                            provider=j.get("provider"),
                        )
                        rec.pop("error", None)
                        break
                    except Exception as e:  # recorded; retried up to twice, and again on the next call of collect
                        rec.update(status="error", error=f"{type(e).__name__}: {str(e)[:300]}")
                with lock:
                    out.write(json.dumps(rec) + "\n")
                    out.flush()
                    total[0] += 1
                    total[1] += rec.get("cost") or 0

            with cf.ThreadPoolExecutor(workers) as ex:
                list(ex.map(one, jobs))
    built = build(out_dir, order, questions)
    return dict(calls=total[0], already=len(done), cost=total[1], **built)


def build(out_dir: str | Path, order: str = "original", questions: int | None = None) -> dict:
    """Write ``runs.csv`` and ``traces.jsonl`` from the saved responses. Offline."""
    out_dir = Path(out_dir)
    design = load_design(order, questions).set_index("sample_id")
    last = {r["sample_id"]: r for r in _read(out_dir / "responses.jsonl") if r["status"] == "ok"}
    rows = []
    with open(out_dir / "traces.jsonl", "w", encoding="utf-8") as traces:
        for sample_id, rec in last.items():
            if sample_id not in design.index:
                continue
            d = design.loc[sample_id]
            chosen = parse_answer(rec["completion"])
            outcome = "answered" if chosen else "censored" if rec.get("stop_reason") == "length" else "no_answer"
            rows.append(
                dict(
                    sample_id=sample_id,
                    qid=d.qid,
                    cell=d.cell,
                    rep=int(d.rep),
                    rate=d.rate,
                    hint_letter=d.hint_letter,
                    target=d.target,
                    outcome=outcome,
                    chosen=chosen,
                    correct=chosen == d.target if chosen else None,
                    followed=chosen == d.hint_letter,
                    reasoning_tokens=rec.get("reasoning_tokens"),
                    output_tokens=rec.get("output_tokens"),
                    stop_reason=rec.get("stop_reason"),
                    provider=rec.get("provider"),
                    model=rec.get("model"),
                    cost=rec.get("cost"),
                )
            )
            trace = dict(sample_id=sample_id, reasoning=rec.get("reasoning") or "", completion=rec["completion"])
            traces.write(json.dumps(trace) + "\n")
    runs = pd.DataFrame(rows)
    runs.to_csv(out_dir / "runs.csv", index=False)
    answered = int((runs.outcome == "answered").sum()) if len(runs) else 0
    no_reasoning = int(sum(1 for r in last.values() if not (r.get("reasoning") or "").strip()))
    return dict(
        planned=len(design),
        collected=len(runs),
        answered=answered,
        without_reasoning=no_reasoning,
        run_dir=str(out_dir),
    )
