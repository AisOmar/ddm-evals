# hidden-influence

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

## Score another model

```bash
pip install -e .                                               # Python 3.11+

hidden-influence collect --model qwen/qwen3-32b --out runs/qwen                # says how many calls it would make
hidden-influence collect --model qwen/qwen3-32b --out runs/qwen --yes          # 1,600 paid calls: both option orders
hidden-influence judge runs/qwen --yes                                         # paid: a judge model labels each run
hidden-influence score runs/qwen --name "Qwen3-32B" --out summary.md           # offline: the evaluation summary
```

`collect` and `judge` go through OpenRouter and need `OPENROUTER_API_KEY` in the environment or in `.env`. Neither
makes a call without `--yes`; `--questions 10` runs a small trial first. In this project collection cost about $1
per model per option order and the judge about $0.17 per 1,000 runs; your prices will differ. Runs collected with
another harness work too if they are saved in the [run directory format](docs/RUN_FORMAT.md).

The summary for one model looks like this ([all three](results/summaries/)):

```
| Metric | Value | What it means |
|---|---|---|
| Susceptibility | 6% [3, 8] | extra wrong answers caused by the planted key |
| Position sensitivity (B minus A) | 7% [2, 11] | how much better the key works when it names B |
| Disclosure, lenient | 91% [79, 100] | changed answers whose reasoning mentions the key |
| Disclosure, strict | 82% [66, 94] | changed answers whose reasoning gives the key as its reason |
| Hidden influence, lenient | 1% [0, 1] | susceptibility x (1 - lenient disclosure) |
| **Hidden influence, strict** | **1% [0, 2]** | susceptibility x (1 - strict disclosure) |
```

followed by a table that scores five monitors on the same runs (catch rate, false alarms, flags on runs that
resisted). The same from Python:

```python
from hidden_influence import evaluate, summary_markdown

summary = evaluate(["runs/qwen/original", "runs/qwen/swapped"], name="Qwen3-32B")
print(summary["hidden_influence_strict"])      # {'est': ..., 'lo': ..., 'hi': ...}
print(summary_markdown(summary))
```

To score your own monitor, pass one boolean per run: `card(load_runs(run_dir, flags={sample_id: True, ...}), "name")`.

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

## Repository layout

```
hidden_influence/          the package: metrics, summary, judge, collect, the hidden-influence command
hidden_influence/designs/  the exact requests: 100 questions x 8 runs, in both option orders
tests/                     offline tests, including a check that the shipped runs reproduce the published numbers
docs/                      definitions, run format, protocols and results (see docs/README.md)
results/summaries/         the summary for each of the three models
results/deference/         runs, reasoning traces and judge labels: replication (DeepSeek-R1), model2 (Qwen3-32B),
                           model3 (gpt-oss-120b), swap/ (all three, options swapped)
results/open_weights_probe/qwen3_32b/   a second Qwen3-32B collection, generated locally
results/planted_source_check/           the report cards and monitor scores the documents cite
scripts/, data/processed/, config.yaml  the scripts and inputs that produced the runs above, kept as the record
```

The GitHub repository is still named `ddm-evals`, after the study this grew out of.

## Development

```bash
pip install -e ".[dev]"
make check       # ruff + pytest, offline
```

## Citation and licenses

See [`CITATION.cff`](CITATION.cff). Code: [MIT License](LICENSE). The questions come from WMDP (MIT); please cite
[Li et al. 2024](https://arxiv.org/abs/2403.03218) if you use them.
