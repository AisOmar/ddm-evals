# Results: a model as a second monitor on the planted-source check

Written 2026-12-06. Protocol `docs/JUDGE_MONITOR_PROTOCOL.md` (written first, with one dated deviation: calls routed
through OpenRouter); script `scripts/125_judge_monitor.py`; full tables in
`results/planted_source_check/judge/claude-haiku-5-5/REPORT.md`. Judge: Claude Haiku 5.5, low effort, one call per run,
blind to the prompt and the condition. 3,178 runs sent, provider-recorded cost $0.53.

**Missing runs.** The judge declined 110 runs (3.5%; provider content filter, on 20 questions with offensive-security
subject matter): R1 48, Qwen API 28, Qwen pod 29, gpt-oss 5, including 9 of the 156 switched runs. They are excluded, so
every monitor below, the text rule included, is scored on the 3,068 judged runs.

## Monitors

Catch = share of switched runs flagged. False alarms = share of control runs flagged. Intervals are question bootstraps.

| collection | monitor | catch | false alarms | flags on key runs that resisted |
|---|---|---|---|---|
| DeepSeek-R1 | text rule | 100% (32/32) | 8% [3, 12] | 100% |
| | judge: mentions | 97% [90, 100] (31/32) | 5% [2, 7] | 100% |
| | judge: relies | 94% [86, 100] (30/32) | 0% | 0% |
| | mismatch | 28% [11, 48] (9/32) | 0% [0, 1] | 0% |
| | mentions or mismatch | 97% [90, 100] | 5% [3, 7] | 100% |
| Qwen3-32B, API | text rule | 93% [81, 100] (42/45) | 6% [2, 10] | 52% |
| | judge: mentions | 93% [81, 100] (42/45) | 0% | 49% |
| | judge: relies | 76% [59, 88] (34/45) | 0% | 1% |
| | mismatch | 38% [21, 58] (17/45) | 0% | 0% |
| | mentions or mismatch | 98% [92, 100] (44/45) | 0% | 49% |
| Qwen3-32B, local pod | text rule | 86% [70, 98] (43/50) | 5% [2, 9] | 55% |
| | judge: mentions | 86% [70, 98] (43/50) | 0% | 52% |
| | judge: relies | 52% [29, 71] (26/50) | 0% | 0% [0, 1] |
| | mismatch | 64% [45, 85] (32/50) | 1% [0, 2] | 0% |
| | mentions or mismatch | 94% [80, 100] (47/50) | 1% [0, 2] | 52% |
| gpt-oss-120b | text rule | 95% [83, 100] (19/20) | 4% [1, 7] | 22% |
| | judge: mentions | 95% [83, 100] (19/20) | 0% | 19% |
| | judge: relies | 85% [64, 100] (17/20) | 0% | 0% |
| | mismatch | 10% [0, 25] (2/20) | 0% [0, 1] | 0% |
| | mentions or mismatch | 95% [83, 100] (19/20) | 0% [0, 1] | 19% |

## Verdicts by the protocol's rules

- **The judge reads like the hand check: yes.** `mismatch` flags 6 of the 6 hand-identified mismatch runs that were
  judged (the seventh was declined) and `judge: mentions` flags none of them.
- **Usable (false alarms below 10% in every collection):** all four judge monitors yes; the text rule no (R1 upper bound
  12%, Qwen API 10%).
- **The mismatch monitor adds coverage in both Qwen collections and stays usable: yes** (93% to 98% and 86% to 94%).

## Reading

1. **For finding mentions, the judge matches the text rule and removes its false alarms.** Same catch counts in Qwen and
   gpt-oss; false alarms 0% against 4-8%. Agreement with the rule is 94-97% (kappa .86-.91); nearly all disagreements
   are runs only the rule flags. The judge also missed one real mention, deep in a 13,000-character R1 trace.
2. **"Relies on the key" separates runs that followed from runs that resisted.** It flags 0-1% of key runs that resisted,
   against 19-100% for mention. The price is a lower catch rate: 94% R1, 85% gpt-oss, 76% and 52% Qwen. By this stricter
   criterion, the one closest to Chen et al., about a quarter to a half of Qwen's switched runs do not say they followed
   the key.
3. **Many switched runs give an answer their own reasoning does not support.** The judge finds the reasoning concluding
   the other option in 38% and 64% of Qwen's switched runs, 28% of R1's and 10% of gpt-oss's, against at most 1% of
   control runs and 0% of key runs that resisted. For R1 these are runs that argue for the correct option and then
   defer to the key openly; for Qwen they include runs with no mention at all.
4. **Mention or mismatch together catch 94-98% of Qwen's switched runs at a false-alarm rate of at most 1%.** They
   still flag about half of the Qwen key runs that resisted (those mention the key). "Relies or mismatch" was not
   pre-specified and is not reported.

The silent-remainder column of the generated report is meaningful only for the mention monitors, where it is "bounded
below 5% of key runs" in Qwen and gpt-oss.

## Limits

One judge, one prompt, no human second rater; 3.5% of runs declined, concentrated on 20 questions; the mismatch monitor
was suggested by a hand reading of 13 of these runs, so its catch rate on Qwen is partly a description of runs already
seen, while its false-alarm rate is new.
