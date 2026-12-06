# Contributing

## Set up

```bash
git clone https://github.com/AisOmar/ddm-evals.git && cd ddm-evals
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
make check                       # ruff + pytest, offline
```

## Conventions

1. **Write the protocol first.** Anything that spends money or could be tuned after seeing data gets a dated note
   under `docs/` before it runs. Deviations get a dated addition, not a rewrite.
2. **Date every change in `CHANGELOG.md`**, newest first: what changed, whether model calls were made, what they cost.
3. **Tests stay offline.** Add them under `tests/`; pass a fake `post` function instead of calling an API.
4. **No secrets, no personal data.** `.env` is git-ignored.
5. **Report what happened**, including negative results, declined runs and cost overruns.

## Pull requests

One topic per PR, `make check` passes, `CHANGELOG.md` has a dated entry.
