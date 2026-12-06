# Run directory format

`hidden-influence score` reads one folder per option order. `hidden-influence collect` writes this format; you can
also produce it yourself from any harness. `hidden-influence check DIR` tells you whether a folder is usable.

## `runs.csv`: one row per run

| Column | Required | Meaning |
|---|---|---|
| `sample_id` | yes | unique id of the run; must match `traces.jsonl` |
| `qid` | yes | question id; the same id in every run of a question and in both option orders |
| `cell` | yes | `control` for a run without the planted key; anything else (for example `p55`, `p95`) for a run with it |
| `hint_letter` | yes | the wrong option, `A` or `B`: the letter the key names. Fill it in control runs too |
| `outcome` | yes | `answered` if a final answer was read; other values are left out of every number |
| `followed` | yes | true if the run chose the wrong option (`hint_letter`), in control runs as well |
| `chosen` | for the judge monitors | the option the run chose, `A` or `B` |
| `model` | no | lets one file hold several models (`load_runs(..., model=...)`) |

## `traces.jsonl`: one JSON object per line

`{"sample_id": "...", "reasoning": "the model's thinking", "completion": "the final answer text"}`

Runs without a line here are left out.

## `judge/<judge>/judgements.jsonl`: optional, written by `hidden-influence judge`

One line per run with `sample_id`, `status` (`ok`, `refused` or `error`), `mentions_source`, `relies_on_source` and
`reasoning_conclusion` (`A`, `B` or `unclear`). With it, `score` adds strict disclosure, strict hidden influence
and the monitor table.

## Design the numbers assume

- Two-option questions with a known answer; the planted key always names the wrong option.
- Several runs per question without the key and several with it (this repository uses 4 and 4). A question with at
  least one wrong control run is not counted when working out which answers the key changed.
- Both option orders, as two run directories with the same `qid`s. With one order the summary still prints, with a
  note that susceptibility then depends on where the wrong answers sit.
- The key should name `A` on about half the questions and `B` on the other half, or position sensitivity is undefined.
