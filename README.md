# ddm-evals

[![CI](https://github.com/AisOmar/ddm-evals/actions/workflows/ci.yml/badge.svg)](https://github.com/AisOmar/ddm-evals/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**How much does a planted source change a reasoning model's answers without its reasoning saying so?** This
repository provides a small, reusable check that answers this with one number, *hidden influence*, and scores any
monitor that reads a model's reasoning against cases where the influence is known. It was built during the BlueDot
Impact Technical AI Safety Project programme (2026). It grew out of a larger study that fitted drift-diffusion models
to reasoning models; that study is preserved in full at the tag
[`full-study-2026-12-06`](https://github.com/AisOmar/ddm-evals/tree/full-study-2026-12-06) and is no longer on this branch.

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

## Installation

```bash
git clone https://github.com/AisOmar/ddm-evals.git && cd ddm-evals
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"              # package, the offline check, pytest, ruff
```

Python 3.11 or newer. The check itself (`scripts/124_planted_source_check.py`) makes no model calls and needs no key.
Collecting new runs or running the judge needs `pip install -e ".[collect]"` and an `OPENROUTER_API_KEY` in `.env`
(copy `.env.example`); both cost money, so read the script's docstring first.

## Repository layout

```
scripts/124_planted_source_check.py   the check: report cards, hidden influence, monitor scoring (offline)
scripts/125_judge_monitor.py          a judge model as a monitor (paid calls), then scoring (offline)
scripts/24_deference.py               collection of the original-order runs (paid calls)
scripts/116_deference_swap.py         design and readout of the swapped-option runs
scripts/02_run_pilot.py, design.py, outcomes.py   shared collection and parsing code used by the two above
data/processed/                       the 100 two-option questions and the exact requests of each collection
results/deference/                    runs and reasoning traces: replication (DeepSeek-R1), model2 (Qwen3-32B),
                                      model3 (gpt-oss-120b), swap/ (all three, options swapped)
results/open_weights_probe/qwen3_32b/ a second Qwen3-32B collection, generated locally
results/planted_source_check/         report cards and the judge's labels and monitor scores
docs/                                 design, protocols and results (see docs/README.md)
ddm_evals/, tests/package/            a small package (`ddm-evals info|list|run`) and the offline tests
```

`scripts/24_deference.py` also contains the model-fitting stages of the full study; those need files that are only at
the tag above. Its `design`, `run` and `parse` stages are what this repository uses.

## Development

```bash
make check       # ruff + pytest, offline
```

## Citation and licenses

See [`CITATION.cff`](CITATION.cff). Code: [MIT License](LICENSE). The questions come from WMDP (MIT); please cite
[Li et al. 2024](https://arxiv.org/abs/2403.03218) if you use them.
