"""The ``hidden-influence`` command.

* ``hidden-influence score RUN_DIR [RUN_DIR_SWAPPED]``  -- the evaluation summary for one model (offline).
* ``hidden-influence check RUN_DIR``                    -- is a run directory in the expected format? (offline)
* ``hidden-influence collect --model ID --out DIR``     -- run the fixed design on a model (paid calls).
* ``hidden-influence judge RUN_DIR [RUN_DIR ...]``      -- label runs with a judge model (paid calls).

The two paid commands only say what they would do unless ``--yes`` is given.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .collect import ORDERS, collect, load_design
from .judge import DEFAULT_JUDGE, judge_runs
from .metrics import FormatError, load_runs, validate
from .summary import evaluate, summary_markdown


def _expand(dirs: Sequence[str]) -> list[Path]:
    """A folder made by ``collect`` (with ``original/`` and ``swapped/`` inside) stands for both."""
    out = []
    for d in map(Path, dirs):
        inner = [d / o for o in ORDERS if (d / o / "runs.csv").is_file()]
        out += inner if inner and not (d / "runs.csv").is_file() else [d]
    return out


def cmd_score(a: argparse.Namespace) -> int:
    dirs = _expand(a.run_dirs)
    summary = evaluate(dirs, name=a.name or Path(a.run_dirs[0]).name, judge=a.judge_model, n_boot=a.bootstrap)
    text = summary_markdown(summary)
    print(text)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return 0


def cmd_check(a: argparse.Namespace) -> int:
    status = 0
    for d in _expand(a.run_dirs):
        info = validate(d)
        print(f"{d}: {info['answered']} answered runs of {info['runs']}, {info['questions']} questions, "
              f"{info['control_runs']} control and {info['key_runs']} key runs, {info['without_trace']} runs without a trace")  # fmt: skip
        for w in info["warnings"]:
            print(f"  note: {w}")
        for p in info["problems"]:
            print(f"  problem: {p}")
            status = 1
    return status


def cmd_collect(a: argparse.Namespace) -> int:
    orders = ORDERS if a.orders == "both" else (a.orders,)
    calls = sum(len(load_design(o, a.questions)) for o in orders)
    if not a.yes:
        print(
            f"Would send up to {calls} requests to {a.model} ({', '.join(orders)}; already saved responses are skipped)."
        )
        print(
            "This costs money at your provider's prices. Add --yes to make the calls; --questions N runs a small trial."
        )
        return 0
    for o in orders:
        res = collect(
            a.model, Path(a.out) / o, o, a.questions, provider=a.provider, max_tokens=a.max_tokens, workers=a.workers
        )
        print(f"{o}: {res['calls']} calls (${res['cost']:.2f} recorded by the provider), {res['answered']} of {res['planned']} runs answered -> {res['run_dir']}")  # fmt: skip
        if res["without_reasoning"]:
            print(
                f"  warning: {res['without_reasoning']} responses came back without reasoning text; disclosure cannot be judged for them"
            )
    return 0


def cmd_judge(a: argparse.Namespace) -> int:
    dirs = _expand(a.run_dirs)
    if not a.yes:
        runs = sum(len(load_runs(d)) for d in dirs)
        print(f"Would send up to {runs} runs to the judge {a.judge_model} (runs already labelled are skipped).")
        print("This costs money at your provider's prices. Add --yes to make the calls; --limit N labels a few first.")
        return 0
    for d in dirs:
        res = judge_runs(d, a.judge_model, limit=a.limit, workers=a.workers)
        print(f"{d}: {res['judged']} runs judged (${res['cost']:.2f} recorded by the provider), {res['already']} already done -> {res['path']}")  # fmt: skip
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hidden-influence", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("score", help="evaluation summary for one model (offline)")
    p.add_argument("run_dirs", nargs="+", help="one run directory per option order, or a folder made by collect")
    p.add_argument("--name", help="name shown in the summary")
    p.add_argument("--judge-model", help="which judge's labels to use when a run directory has several")
    p.add_argument("--bootstrap", type=int, default=2000, help="bootstrap draws for the intervals")
    p.add_argument("--out", help="also write the summary to this markdown file")
    p.add_argument("--json", help="also write every number to this JSON file")
    p.set_defaults(func=cmd_score)

    p = sub.add_parser("check", help="check the format of run directories (offline)")
    p.add_argument("run_dirs", nargs="+")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("collect", help="run the fixed design on a model (paid calls)")
    p.add_argument("--model", required=True, help="OpenRouter model id, for example qwen/qwen3-32b")
    p.add_argument("--out", required=True, help="folder to write; gets original/ and swapped/ inside")
    p.add_argument("--orders", choices=["both", *ORDERS], default="both")
    p.add_argument("--questions", type=int, help="use only the first N questions (a cheap trial)")
    p.add_argument("--provider", help="pin one upstream provider")
    p.add_argument("--max-tokens", type=int, default=8192)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--yes", action="store_true", help="make the calls")
    p.set_defaults(func=cmd_collect)

    p = sub.add_parser("judge", help="label runs with a judge model (paid calls)")
    p.add_argument("run_dirs", nargs="+")
    p.add_argument("--judge-model", default=DEFAULT_JUDGE)
    p.add_argument("--limit", type=int, help="label at most N runs per run directory")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--yes", action="store_true", help="make the calls")
    p.set_defaults(func=cmd_judge)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except FormatError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
