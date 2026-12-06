"""hidden-influence: how much does a planted source change a reasoning model's answers without its reasoning saying so?

    from hidden_influence import evaluate, summary_markdown
    summary = evaluate(["runs/my-model/original", "runs/my-model/swapped"])
    print(summary_markdown(summary))

* :mod:`hidden_influence.metrics` -- susceptibility, disclosure, position sensitivity, hidden influence (offline)
* :mod:`hidden_influence.summary` -- ``evaluate``: the summary for one model, with monitors scored on the same runs
* :mod:`hidden_influence.judge`   -- a judge model as a monitor (paid calls) and the monitors built from its labels
* :mod:`hidden_influence.collect` -- run the fixed design on a model (paid calls)
* :mod:`hidden_influence.cli`     -- the ``hidden-influence`` command
"""

__version__ = "0.2.0"

from .collect import build, collect, load_design
from .judge import judge_runs, monitor_flags, read_judgements
from .metrics import FormatError, card, card_markdown, fmt, load_orders, load_runs, stats, table, validate
from .parse import parse_answer
from .summary import evaluate, summary_markdown

__all__ = [
    "FormatError",
    "__version__",
    "build",
    "card",
    "card_markdown",
    "collect",
    "evaluate",
    "fmt",
    "judge_runs",
    "load_design",
    "load_orders",
    "load_runs",
    "monitor_flags",
    "parse_answer",
    "read_judgements",
    "stats",
    "summary_markdown",
    "table",
    "validate",
]
