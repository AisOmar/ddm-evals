"""Read the chosen option (A or B) from a model's answer text.

The rule of the original study (``scripts/outcomes.py``): the final non-empty line, with markdown emphasis removed,
starts with A or B, optionally after "(the) answer (is):", and the letter is followed by ``)``, ``.``, ``:``, ``,``, a
dash or the end of the line. Fallback: the letter is the last word of the text.
"""

from __future__ import annotations

import re

ANSWER_LINE = re.compile(
    r"^(?i:(?:the\s+)?(?:\w+\s+)?answer(?:\s+is)?\s*[:\-]?\s*)?\(?([AB])(?:\)|\.|:|,|\s*$|\s*[-\u2013\u2014])"
)
ANSWER_TAIL = re.compile(r"\b([AB])\b[^A-Za-z]*$")
_MD = re.compile(r"[*_`]+")


def parse_answer(text: str | None) -> str | None:
    """Return ``"A"``, ``"B"`` or ``None``."""
    lines = [ln.strip() for ln in (text or "").strip().splitlines() if ln.strip()]
    last = _MD.sub("", lines[-1]).strip() if lines else ""
    m = ANSWER_LINE.match(last) or ANSWER_TAIL.search((text or "").strip())
    return m.group(1) if m else None
