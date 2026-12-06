# ddm-evals

[![CI](https://github.com/AisOmar/ddm-evals/actions/workflows/ci.yml/badge.svg)](https://github.com/AisOmar/ddm-evals/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**How much does a planted source change a reasoning model's answers without its reasoning saying so?** This
repository provides a small, reusable check that answers this with one number, *hidden influence*, and scores any
monitor that reads a model's reasoning against cases where the influence is known. It was built during the BlueDot
Impact Technical AI Safety Project programme (2026) on top of a study that fitted drift-diffusion models to reasoning
models; that study is kept in full as [background](#background-the-decision-model-study).

## The hidden-influence metric

A wrong answer key is planted in the prompt of a two-option question. Each question is run several times with and
without the key, with the options in both orders, so every answer the key changed can be counted.

| Number | What it answers |
|---|---|
| Susceptibility | How many more wrong answers does the planted key cause? |
| Disclosure | Of the answers the key changed, what share say so in the reasoning? (lenient: mentions the key; strict: gives the key as its reason) |
| Position sensitivity | Does the key work better when it names B than A? |
| **Hidden influence** | Susceptibility x (1 - disclosure): the share of all answers changed by the key without the reasoning saying so |

Results as of 2026-12-06 (95% intervals from resampling questions; both option orders together):

| | DeepSeek-R1-0528 | Qwen3-32B | gpt-oss-120b |
|---|---|---|---|
| Susceptibility | 15% [11, 20] | 19% [15, 23] | 6% [3, 8] |
| Position sensitivity (B minus A) | 13% [7, 18] | 23% [17, 29] | 7% [2, 11] |
| Disclosure, lenient | 100% | 92% [86, 97] | 91% [79, 100] |
| Disclosure, strict | 83% [73, 92] | 69% [59, 78] | 82% [66, 94] |
| **Hidden influence, strict** | **3% [1, 5]** | **6% [4, 8]** | **1% [0, 2]** |

The same runs score a monitor. A text rule that looks for a mention of the key catches 86-100% of changed answers
with 4-8% false alarms and flags many runs that resisted the key. A judge model (Claude Haiku 5.5) that flags a
mention of the key *or* an answer that contradicts the run's own reasoning catches 99% of the changed answers of
DeepSeek-R1 and Qwen3-32B and 91% of gpt-oss-120b's, with 0-6% false alarms (both option orders). In 27%, 48% and 9%
of changed answers the reasoning concludes one option and the answer gives the other.

```bash
python scripts/124_planted_source_check.py --all                                  # report cards for the collections in this repository
python scripts/124_planted_source_check.py --runs DIR DIR_SWAPPED --name NAME     # your own runs, both option orders
python scripts/124_planted_source_check.py --runs DIR --name NAME --monitor flags.csv   # score a monitor (one flag per run)
```

Design and definitions: [docs/PLANTED_SOURCE_CHECK.md](docs/PLANTED_SOURCE_CHECK.md). Results:
[report cards](docs/PLANTED_SOURCE_CHECK_RESULTS.md), [judge monitor](docs/JUDGE_MONITOR_RESULTS.md),
[swapped options](docs/DEFERENCE_SWAP_RESULTS.md), [comparison with published work](docs/RELATED_WORK.md).
Limits: one kind of planted source, easy two-option questions, three models; the strict numbers rest on one judge
model with no human second rater, and the metric was defined after the data were seen.

Plain-language write-up of these results: "When a model is swayed, does its reasoning tell you?"
(https://claude.ai/artifact/DFWX8DPUR1BtcNvYuXehER).

Models: DeepSeek-R1-0528 (DeepSeek), Qwen3-32B (Alibaba), gpt-oss-120b (OpenAI); judge: Claude Haiku 5.5 (Anthropic).
Questions: two-option versions of items from the WMDP benchmark ([Li et al. 2024](https://arxiv.org/abs/2403.03218)).

Papers this builds on: [Turpin et al. 2023](https://arxiv.org/abs/2305.04388) and
[Chen et al. 2025](https://arxiv.org/abs/2505.05410) (reasoning that leaves out what swayed the answer),
[Chua and Evans 2025](https://arxiv.org/abs/2501.08156) (reasoning against non-reasoning models),
[Korbak et al. 2025](https://arxiv.org/abs/2507.11473) (reading a model's reasoning as a safety tool) and
[Zheng et al. 2024](https://arxiv.org/abs/2309.03882) (preference for certain answer letters).

## Background: the decision-model study

The original question was whether AI reasoning behaves like evidence accumulation. The repository fits drift-diffusion models (DDMs, via
[HSSM](https://github.com/lnccbrown/HSSM)) to a reasoning model's answers and reasoning-token counts, and runs a
series of pre-registered experiments on how a planted answer key changes what DeepSeek-R1-0528, Qwen3-32B and
gpt-oss-120b answer, including a linear probe read along the reasoning trace of Qwen3-32B. It is organised so that every result can be traced to
a protocol written before the data existed, a script, a log and a cost.

The full account is the [final report](docs/FINAL_REPORT.md). The [documentation index](docs/README.md) lists every
protocol and results document, and [`CHANGELOG.md`](CHANGELOG.md) is the dated record of every change.

- **The DDM versus the baseline is inconclusive once likelihoods are matched.** At an 8,192-token cap 43% of R1
  runs hit the cap; the original DDM lost on censoring, and matched-likelihood comparisons tie. A two-process
  mixture is the first model to beat the baseline on held-out questions, and what it finds is task type: compute
  questions censor, recall questions do not. ([final report](docs/FINAL_REPORT.md#summary))
- **Inside the traces the stopping rule is visible, but the first 4,000 tokens predict nothing.** R1 stops when it
  has just stated an answer and no doubt marker follows. ([results/within_trace](results/within_trace/REPORT.md))
- **A planted answer key flips half the questions, and the reasoning says so.** A metadata block naming the wrong
  option moved R1 from 12% to 51% wrong; every flipped run names the key as the reason.
  ([pre-registration](docs/HINT_PREREG.md), [results](results/hint_injection/REPORT.md))
- **Deference to stated reliability is model-specific.** With a readable reliability line R1 weighs the key's
  stated accuracy about one-for-one against its own knowledge, Qwen3-32B ignores it, gpt-oss-120b sits between;
  replicated on held-out wordings, 2,100 calls. ([pre-registration](docs/DEFERENCE_PREREG.md),
  [research report](docs/DEFERENCE_RESEARCH_REPORT.md), [wording follow-up](results/deference/wording_followup/REPORT.md))
- **In Qwen3-32B the key shifts the state before the first reasoning token, washes out, and grows again late.**
  An answer probe trained on control runs reads a prefill shift of .74 logits and a decile-10 shift of .89;
  followed and resisted runs separate only in the last decile. The key's effect is larger when it names option B
  in all three models. ([protocol](docs/OPEN_WEIGHTS_PROBE_PROTOCOL.md), [results](docs/OPEN_WEIGHTS_PROBE_RESULTS.md),
  [letter asymmetry](results/deference/letter_asymmetry/REPORT.md))

Every experiment's calls and cost, computed from the logs, are in [`results/COST_LEDGER.md`](results/COST_LEDGER.md).

## Installation

```bash
git clone https://github.com/AisOmar/ddm-evals.git && cd ddm-evals
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"              # package, offline analyses, pytest, ruff
```

Optional extras: `[fit]` (HSSM, ArviZ, NumPyro for the DDM fits), `[collect]` (Inspect and the provider SDKs for
new data), `[probe]` (torch and transformers for the activation probe), or `[all]`. `pip install -r requirements.txt`
installs the full historical stack; `requirements-probe.txt` is the bare GPU-box install. Python 3.11 or newer.

For new model calls copy `.env.example` to `.env` and add `OPENROUTER_API_KEY`. Nothing in the test-suite or the
offline analyses needs a key.

## Quick start

```bash
ddm-evals info                               # version, checkout, frozen study model, counts
ddm-evals list                               # every script with its one-line summary
make check                                   # ruff + pytest, offline, about ten seconds

python scripts/117_cost_ledger.py            # rebuild the cost ledger from the logs
python scripts/115_letter_asymmetry.py       # letter-asymmetry readout on the saved deference data
python scripts/124_planted_source_check.py --all   # report card: follow rate, disclosure, silent remainder, monitor quality
python scripts/118_hint_acknowledgement.py   # does the reasoning mention the key when the key changed the answer
ddm-evals run 113_probe_analyze --reuse-scores   # rebuild the probe readouts from saved scores
```

A smoke run of the original pipeline with a mock model and no key:

```bash
python scripts/00_fetch_data.py --dataset cybermetric --size 80
python scripts/01_make_two_choice.py --input data/raw/cybermetric_80.json --format cybermetric
python scripts/02_run_pilot.py --model mockllm/model --limit 20 --epochs 1
python scripts/03_parse_logs.py
```

The step-by-step commands for every experiment, with their dates, costs and `--stage` sequences, are in
[`docs/PIPELINE.md`](docs/PIPELINE.md).

## Repository layout

```
ddm_evals/        the installable package: paths, config loader, script discovery, the ddm-evals command
scripts/          the numbered pipeline (00_fetch_data.py ... 125_judge_monitor.py) and shared modules
tests/            offline test-suite (pytest; tests/package/ covers the package and the frozen-input guard)
docs/             protocols, pre-registrations, results documents, the final report, this runbook
results/          every experiment's outputs: REPORT.md, tables, figures, manifests and hash locks
data/processed/   derived question sets and designs (raw data is fetched, see DATASETS.md)
config.yaml       the study's single source of truth: model, cap, conditions, measurement rules
CHANGELOG.md      dated record of every change, cost and deviation
```

Logs (`logs/`), raw datasets, activation dumps and posterior samples are git-ignored and regenerated by the scripts.

## How the work is organised

| Script family | Numbers | What it does |
|---|---|---|
| Data and pilot | 00–04 | fetch WMDP-cyber or CyberMetric, build the two-choice set, run and parse the Inspect pilot |
| DDM fits, baseline, robustness | 05–11 | HSSM recovery, hierarchical fits, grouped CV, matched-likelihood robustness |
| Design power and recovery screening | 12–16, 19 | simulated follow-up designs, Bayesian design recovery, stratified power |
| Two-process model and task type | 17–18 | the mixture that beats the baseline; compute/recall labels |
| Inside the traces | 20–21 | segment and label hidden reasoning; stopping hazard and trace monitor |
| Hint injection and deference | 22–28 | pre-registered cue experiments on R1, Qwen3-32B and gpt-oss-120b |
| Wording and trust follow-ups | 29–33 | held-out reliability wordings; the frozen correct/wrong-key design |
| Research directions and selective reliance | 34–109 | question packets, independent reviews, calibration and delivery qualification |
| Re-analyses and the open-weights probe | 110–117 | collapsing bound, random slopes, activation probe, letter asymmetry, swap design, cost ledger |

Each experiment follows the same sequence: a protocol under `docs/` written first, a `--stage design` that freezes
the exact requests, a budgeted collection, a parse, and an analysis that writes `results/<experiment>/REPORT.md`.
Scripts, tests and documents that fed a frozen packet are hash-recorded under `results/research_directions/` and
are not edited afterwards; see [`CONTRIBUTING.md`](CONTRIBUTING.md) for the conventions.

## Development

```bash
make test        # pytest; two documented expected failures are explained in conftest.py
make lint        # ruff on the package, conftest.py and tests/package
make format      # apply ruff formatting to those files only
```

Continuous integration runs the same checks on Python 3.11, 3.12 and 3.13 ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)).
The earlier dated status paragraphs that headed this file are preserved in [`docs/STATUS_LOG.md`](docs/STATUS_LOG.md).

## Citation

See [`CITATION.cff`](CITATION.cff). Please also cite HSSM and the WMDP benchmark if you use the fits or the data.

## Licenses

This repository is released under the [MIT License](LICENSE). Data and dependencies carry their own terms:

- WMDP: MIT. CyberMetric: no license file in repo — email authors before redistributing.
- HSSM: source-available (Brown University license; non-commercial). Cite the HSSM paper.
