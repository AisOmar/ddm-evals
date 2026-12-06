"""Pytest configuration: offline and deterministic (matplotlib uses the Agg backend and a temporary cache)."""

import os
import tempfile

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", tempfile.mkdtemp(prefix="ddm-evals-mpl-"))
