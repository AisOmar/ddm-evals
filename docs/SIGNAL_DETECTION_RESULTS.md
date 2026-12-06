# Results: signal detection reading of the preference for B and of the key's effect

Written 2026-12-05. Protocol `docs/SIGNAL_DETECTION_PROTOCOL.md` (written first); script
`scripts/123_signal_detection.py`; full tables in `results/deference/signal_detection/REPORT.md`. No model calls.
Descriptive: the underlying error rates had been seen before the protocol was written.

Signal = the correct option is B; response = chose B. d' = how well the model tells the options apart; c = criterion,
below 0 is a lean toward B. Intervals are 2,000-draw question bootstraps.

## Verdicts by the protocol's rules

| model | standing lean toward B (control c) | key lowers sensitivity | key adds a lean toward B |
|---|---|---|---|
| DeepSeek-R1 | not established (1 of 2 collections) | stable (2 of 2) | not established (0 of 2) |
| Qwen3-32B | not established (0 of 3) | stable (3 of 3) | not established (1 of 3) |
| gpt-oss-120b | not established (0 of 2) | stable (2 of 2) | not established (0 of 2) |

The logistic-scale check gives the same verdict in every cell.

## Numbers

| model | collection | d' control | d' key minus control | c control | c key minus control |
|---|---|---|---|---|---|
| DeepSeek-R1 | clear wording | 2.65 | -0.93 [-1.60, -0.58] | -0.34 [-0.78, -0.03] | -0.03 [-0.23, 0.28] |
| DeepSeek-R1 | held-out wordings | 2.60 | -0.90 [-1.57, -0.52] | -0.23 [-0.64, 0.11] | -0.05 [-0.30, 0.26] |
| Qwen3-32B | clear wording, API | 2.51 | -1.24 [-1.69, -0.87] | -0.25 [-0.52, 0.05] | -0.16 [-0.37, 0.03] |
| Qwen3-32B | local pod | 2.42 | -1.20 [-1.69, -0.84] | -0.23 [-0.54, 0.04] | -0.27 [-0.48, -0.07] |
| Qwen3-32B | held-out wordings | 2.61 | -1.56 [-2.34, -1.10] | -0.23 [-0.65, 0.12] | -0.13 [-0.42, 0.23] |
| gpt-oss-120b | clear wording | 2.23 | -0.54 [-0.89, -0.29] | -0.06 [-0.34, 0.25] | -0.08 [-0.25, 0.05] |
| gpt-oss-120b | held-out wordings | 2.15 | -0.56 [-1.02, -0.27] | -0.12 [-0.44, 0.20] | -0.07 [-0.26, 0.11] |

## Reading

1. **The key acts as a loss of sensitivity, in every collection of every model.** The size is ordered and repeats within
   model: about -0.55 for gpt-oss-120b, -0.9 for DeepSeek-R1, -1.2 to -1.6 for Qwen3-32B. On this scale Qwen loses about
   half or more of its ability to tell the options apart when a wrong key is present, R1 about a third, gpt-oss about a quarter.
2. **The standing lean toward B is not established, here either.** The control criterion is below 0 in all seven
   collections (-0.06 to -0.34), but its interval excludes 0 in one. Signal detection needs only choices, so this shows
   that the DDM's failure to attribute the bias (`docs/LETTER_BIAS_DDM_RESULTS.md`) was not only a problem of
   separating starting point from drift: with 9 to 51 control errors per collection the bias itself is not
   pinned down. "All seven estimates on the same side" is an observation, not a test; the collections of one model
   share questions.
3. **The key's pull is mostly symmetric.** The criterion moves further toward B with a key in all seven collections
   (-0.03 to -0.27) but the interval excludes 0 only for the Qwen pod run. This matches the one stable bias term of the
   letter-coded DDM (an extra drift toward B with a key present, Qwen only) in direction, and shows it is small next to
   the symmetric effect.
4. **The larger follow rate for keys naming B does not need a key-specific letter effect.** With a criterion already
   slightly toward B and a steep part of the curve, an equal loss of sensitivity produces more extra B answers than extra
   A answers (false alarms rise by .09 to .30, hits fall by .04 to .13). So "B-keys are followed more" is compatible with
   a symmetric key acting on a model that already leans to B; it is not evidence that the key is trusted more when it
   says B.

## Limits

As in the protocol: pooled rates over questions of mixed difficulty; one control run per question in the held-out
collections; no time dimension; and a criterion cannot separate the letter, the position and the question set, which
needs the swapped-option run.
