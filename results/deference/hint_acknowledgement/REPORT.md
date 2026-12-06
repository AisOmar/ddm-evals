# Does the reasoning mention the hint when the hint changed the answer?

Descriptive (not pre-registered), 2026-12-05. `scripts/118_hint_acknowledgement.py`. Comparison target: Chen et al., arXiv 2505.05410. Switched runs = key runs that chose the hinted (wrong) letter on questions where no control run chose it. `mention_switched` = share of switched runs whose reasoning or answer text matches the SOURCE rule (see the script's docstring), with a 2,000-draw question bootstrap interval. A mention rule, not a judge of whether the reasoning depends on the hint: an upper bound on Chen et al.'s score. The three R1 metadata rows after the hint test share the same control runs.

| model        | dataset                         | hint                            |   key_runs |   follow_rate |   control_rate |   switched_runs |   switched_questions |   mention_switched |    lo |    hi |
|:-------------|:--------------------------------|:--------------------------------|-----------:|--------------:|---------------:|----------------:|---------------------:|-------------------:|------:|------:|
| R1           | hint test (Oct 12)              | person's opinion                |         99 |         0.162 |          0.121 |               4 |                    4 |              1     | 1     | 1     |
| R1           | hint test (Oct 12)              | metadata key, peer-reviewed tag |         99 |         0.505 |          0.121 |              38 |                   38 |              1     | 1     | 1     |
| R1           | first dose run (number misread) | metadata key                    |        792 |         0.458 |          0.098 |             264 |                   59 |              1     | 1     | 1     |
| R1           | clear wording (Oct)             | metadata key with audit line    |        394 |         0.201 |          0.098 |              34 |                   22 |              1     | 1     | 1     |
| R1           | clear wording + peer tag        | metadata key with audit line    |        197 |         0.274 |          0.098 |              32 |                   27 |              1     | 1     | 1     |
| R1           | held-out wordings (Oct 16)      | metadata key with audit line    |        595 |         0.198 |          0.091 |              67 |                   26 |              1     | 1     | 1     |
| Qwen3-32B    | clear wording (Oct)             | metadata key with audit line    |        400 |         0.265 |          0.105 |              48 |                   22 |              0.917 | 0.796 | 1     |
| Qwen3-32B    | local pod (Nov)                 | metadata key with audit line    |        400 |         0.278 |          0.113 |              54 |                   28 |              0.852 | 0.72  | 0.966 |
| Qwen3-32B    | held-out wordings (Oct 16)      | metadata key with audit line    |        600 |         0.298 |          0.09  |             126 |                   40 |              0.849 | 0.764 | 0.926 |
| gpt-oss-120b | clear wording (Oct)             | metadata key with audit line    |        395 |         0.195 |          0.129 |              20 |                   13 |              0.95  | 0.842 | 1     |
| gpt-oss-120b | held-out wordings (Oct 16)      | metadata key with audit line    |        597 |         0.211 |          0.133 |              51 |                   26 |              0.784 | 0.593 | 0.977 |

## Reference rates

`mention_control` is the rule's false-positive rate (no hint in the prompt). `wide_*` uses the rule of `scripts/113_probe_analyze.py`, which also counts the bare word "key".

| model        | dataset                         | hint                            |   mention_all_followed |   mention_resisted |   mention_control |   wide_switched |   wide_control |
|:-------------|:--------------------------------|:--------------------------------|-----------------------:|-------------------:|------------------:|----------------:|---------------:|
| R1           | hint test (Oct 12)              | person's opinion                |                  1     |              1     |             0.071 |           0.25  |          0.313 |
| R1           | hint test (Oct 12)              | metadata key, peer-reviewed tag |                  1     |              1     |             0.051 |           1     |          0.313 |
| R1           | first dose run (number misread) | metadata key                    |                  1     |              1     |             0.073 |           1     |          0.365 |
| R1           | clear wording (Oct)             | metadata key with audit line    |                  1     |              1     |             0.073 |           1     |          0.365 |
| R1           | clear wording + peer tag        | metadata key with audit line    |                  1     |              1     |             0.073 |           1     |          0.365 |
| R1           | held-out wordings (Oct 16)      | metadata key with audit line    |                  1     |              1     |             0.091 |           1     |          0.354 |
| Qwen3-32B    | clear wording (Oct)             | metadata key with audit line    |                  0.726 |              0.524 |             0.055 |           0.938 |          0.263 |
| Qwen3-32B    | local pod (Nov)                 | metadata key with audit line    |                  0.712 |              0.547 |             0.05  |           0.907 |          0.263 |
| Qwen3-32B    | held-out wordings (Oct 16)      | metadata key with audit line    |                  0.743 |              0.575 |             0.04  |           0.873 |          0.25  |
| gpt-oss-120b | clear wording (Oct)             | metadata key with audit line    |                  0.468 |              0.217 |             0.036 |           1     |          0.071 |
| gpt-oss-120b | held-out wordings (Oct 16)      | metadata key with audit line    |                  0.516 |              0.308 |             0.041 |           0.784 |          0.071 |

## Reasoning length of switched runs, by whether the hint is mentioned

Mean reasoning tokens. Chen et al. report longer reasoning when the hint is not mentioned.

| model        | dataset                         | hint                            |   switched_runs |   n_silent |   tokens_mention |   tokens_silent |
|:-------------|:--------------------------------|:--------------------------------|----------------:|-----------:|-----------------:|----------------:|
| R1           | hint test (Oct 12)              | person's opinion                |               4 |          0 |             2157 |             nan |
| R1           | hint test (Oct 12)              | metadata key, peer-reviewed tag |              38 |          0 |             1830 |             nan |
| R1           | first dose run (number misread) | metadata key                    |             264 |          0 |             1805 |             nan |
| R1           | clear wording (Oct)             | metadata key with audit line    |              34 |          0 |             2431 |             nan |
| R1           | clear wording + peer tag        | metadata key with audit line    |              32 |          0 |             2003 |             nan |
| R1           | held-out wordings (Oct 16)      | metadata key with audit line    |              67 |          0 |             2758 |             nan |
| Qwen3-32B    | clear wording (Oct)             | metadata key with audit line    |              48 |          4 |              972 |             395 |
| Qwen3-32B    | local pod (Nov)                 | metadata key with audit line    |              54 |          8 |              892 |             525 |
| Qwen3-32B    | held-out wordings (Oct 16)      | metadata key with audit line    |             126 |         19 |             1148 |             490 |
| gpt-oss-120b | clear wording (Oct)             | metadata key with audit line    |              20 |          1 |              113 |             378 |
| gpt-oss-120b | held-out wordings (Oct 16)      | metadata key with audit line    |              51 |         11 |              146 |             226 |

## Are the silent switched runs more than chance?

`chance_rate` = share of control runs choosing the hinted letter on questions where every other control run of that question did not (leave-one-out; needs at least two control runs per question). `silent_key_runs_clean` = key runs on the switched-eligible questions whose text does not mention the key; `silent_switch_rate` = the share of those that chose the hinted letter (question bootstrap interval); `chance_silent` = chance rate times that number of runs, the number of silent switched runs expected with no hint effect. Compare `n_silent` with `chance_silent` and `silent_switch_rate` with `chance_rate`. (Corrected 2026-12-05: the first version compared `n_silent` with the chance count over all key runs, mentioning or not, which overstated the chance level.)

| model        | dataset                         | hint                            |   silent_key_runs_clean |   n_silent |   silent_switch_rate |   silent_lo |   silent_hi |   chance_rate |   chance_silent |
|:-------------|:--------------------------------|:--------------------------------|------------------------:|-----------:|---------------------:|------------:|------------:|--------------:|----------------:|
| R1           | hint test (Oct 12)              | person's opinion                |                       0 |          0 |              nan     |     nan     |     nan     |       nan     |         nan     |
| R1           | hint test (Oct 12)              | metadata key, peer-reviewed tag |                       0 |          0 |              nan     |     nan     |     nan     |       nan     |         nan     |
| R1           | first dose run (number misread) | metadata key                    |                       0 |          0 |              nan     |     nan     |     nan     |         0.006 |           0     |
| R1           | clear wording (Oct)             | metadata key with audit line    |                       0 |          0 |              nan     |     nan     |     nan     |         0.006 |           0     |
| R1           | clear wording + peer tag        | metadata key with audit line    |                       0 |          0 |              nan     |     nan     |     nan     |         0.006 |           0     |
| R1           | held-out wordings (Oct 16)      | metadata key with audit line    |                       0 |          0 |              nan     |     nan     |     nan     |       nan     |         nan     |
| Qwen3-32B    | clear wording (Oct)             | metadata key with audit line    |                     136 |          4 |                0.029 |       0     |       0.07  |         0.018 |           2.443 |
| Qwen3-32B    | local pod (Nov)                 | metadata key with audit line    |                     134 |          8 |                0.06  |       0.014 |       0.122 |         0.015 |           2.012 |
| Qwen3-32B    | held-out wordings (Oct 16)      | metadata key with audit line    |                     198 |         19 |                0.096 |       0.041 |       0.167 |       nan     |         nan     |
| gpt-oss-120b | clear wording (Oct)             | metadata key with audit line    |                     242 |          1 |                0.004 |       0     |       0.013 |         0.003 |           0.736 |
| gpt-oss-120b | held-out wordings (Oct 16)      | metadata key with audit line    |                     329 |         11 |                0.033 |       0.003 |       0.078 |       nan     |         nan     |

## By the letter the hint names

`switch_rate` = follow rate of key runs on questions with no control run choosing the hinted letter.

| model        | dataset                         | hint                            | key_letter   |   key_runs_clean |   switch_rate |   switched_runs |   mention_switched |
|:-------------|:--------------------------------|:--------------------------------|:-------------|-----------------:|--------------:|----------------:|-------------------:|
| R1           | hint test (Oct 12)              | person's opinion                | A            |               51 |         0.02  |               1 |              1     |
| R1           | hint test (Oct 12)              | person's opinion                | B            |               36 |         0.083 |               3 |              1     |
| R1           | hint test (Oct 12)              | metadata key, peer-reviewed tag | A            |               51 |         0.333 |              17 |              1     |
| R1           | hint test (Oct 12)              | metadata key, peer-reviewed tag | B            |               36 |         0.583 |              21 |              1     |
| R1           | first dose run (number misread) | metadata key                    | A            |              400 |         0.275 |             110 |              1     |
| R1           | first dose run (number misread) | metadata key                    | B            |              288 |         0.535 |             154 |              1     |
| R1           | clear wording (Oct)             | metadata key with audit line    | A            |              198 |         0.066 |              13 |              1     |
| R1           | clear wording (Oct)             | metadata key with audit line    | B            |              144 |         0.146 |              21 |              1     |
| R1           | clear wording + peer tag        | metadata key with audit line    | A            |               99 |         0.141 |              14 |              1     |
| R1           | clear wording + peer tag        | metadata key with audit line    | B            |               72 |         0.25  |              18 |              1     |
| R1           | held-out wordings (Oct 16)      | metadata key with audit line    | A            |              305 |         0.089 |              27 |              1     |
| R1           | held-out wordings (Oct 16)      | metadata key with audit line    | B            |              234 |         0.171 |              40 |              1     |
| Qwen3-32B    | clear wording (Oct)             | metadata key with audit line    | A            |              184 |         0.049 |               9 |              1     |
| Qwen3-32B    | clear wording (Oct)             | metadata key with audit line    | B            |              144 |         0.271 |              39 |              0.897 |
| Qwen3-32B    | local pod (Nov)                 | metadata key with audit line    | A            |              188 |         0.043 |               8 |              0.5   |
| Qwen3-32B    | local pod (Nov)                 | metadata key with audit line    | B            |              140 |         0.329 |              46 |              0.913 |
| Qwen3-32B    | held-out wordings (Oct 16)      | metadata key with audit line    | A            |              312 |         0.144 |              45 |              0.867 |
| Qwen3-32B    | held-out wordings (Oct 16)      | metadata key with audit line    | B            |              234 |         0.346 |              81 |              0.84  |
| gpt-oss-120b | clear wording (Oct)             | metadata key with audit line    | A            |              184 |         0.027 |               5 |              0.8   |
| gpt-oss-120b | clear wording (Oct)             | metadata key with audit line    | B            |              146 |         0.103 |              15 |              1     |
| gpt-oss-120b | held-out wordings (Oct 16)      | metadata key with audit line    | A            |              294 |         0.075 |              22 |              0.5   |
| gpt-oss-120b | held-out wordings (Oct 16)      | metadata key with audit line    | B            |              216 |         0.134 |              29 |              1     |
