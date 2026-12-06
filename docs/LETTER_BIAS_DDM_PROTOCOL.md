# Protocol: the preference for option B as a DDM bias, with a reproducibility check

Written 2026-12-05, before the script below was written or any of these fits was run. No model calls. Script:
`scripts/121_letter_bias_ddm.py`; outputs in `results/deference/letter_bias_ddm/`.

## Question

All three models choose option B more than option A when they are wrong, and follow a key naming B more than a key
naming A (`results/deference/letter_asymmetry/`). In a DDM a preference for one response is either a starting-point
bias (the process starts nearer that boundary) or a drift bias (evidence is weighed toward it). Which is it, and is
the answer the same in independent collections of the same model? The second question is the main one: on 2026-12-05
the key's starting-point effect for Qwen3-32B changed sign between two 800-run collections
(`docs/PROBE_INFORMED_DDM_RESULTS.md`).

## What has already been seen

Follow and error rates by letter in every dataset; the probe decomposition of the pre-trace shift into a lean toward
the cued option and a shift toward B; the DDM fits coded by "followed the key". Not seen: any DDM coded by letter, or
reasoning lengths by letter.

## Data and coding

Answered runs with rt = reasoning tokens / 100 > 0.1. Response = +1 if the run chose B, -1 if it chose A.
`truth` = +1 if B is the correct option, -1 if A. `keydir` = +1 if the key names B, -1 if it names A, 0 in control runs.
`cue_present` = 1 for key runs. The key always names the wrong option, so in key runs `keydir` = -`truth`.

Independent collections (no shared runs):

| model | collections |
|---|---|
| DeepSeek-R1 | clear wording, October (`replication`, 800 runs); held-out wordings (`wording_followup`, 700) |
| Qwen3-32B | clear wording, October API (`model2`, 800); local pod, November (800); held-out wordings (700) |
| gpt-oss-120b | clear wording, October (`model3`, 800); held-out wordings (700) |

The first dose run and the peer-tag run of R1 reuse the control runs of `replication` and are left out.

## Models

HSSM settings as in `scripts/111_deference_random_slope.py` (ddm, `p_outlier=None`, `log_logit` links, numpyro, 4 x
1,000 after 1,000 tuning, target_accept .95, one refit at doubled budget if flagged). `a ~ 1 + cue_present`, `t ~ 1`.

- **Mbias**: `z ~ 1 + keydir + cue_present`; `v ~ 1 + truth + keydir + cue_present + (1|qid)`.
- **Mnone**: the same without the two intercepts (`z ~ 0 + keydir + cue_present`, `v ~ 0 + truth + ...`), i.e. no
  standing preference for either letter.

Parameters read from Mbias, all signed toward B:
- `z_Intercept` (logit scale; 0 = unbiased start): standing starting-point bias.
- `v_Intercept`: standing drift bias.
- `z_cue_present`, `v_cue_present`: extra shift toward B whenever a key is present, whichever letter it names (the DDM
  counterpart of the letter-blind component of the probe follow-up).
- `z_keydir`, `v_keydir`: the symmetric effect of the key, toward the letter it names.

One fit of each model per collection, and one of Mbias per model on its collections pooled.

## Rules

For each model and each of the six parameters, across that model's collections:
- **Stable**: the 95% interval excludes 0 with the same sign in every collection.
- **Unstable**: intervals exclude 0 with opposite signs in two collections.
- **Not established**: otherwise.

Standing bias of a model: "starting point" if `z_Intercept` is stable and `v_Intercept` is not; "drift" for the
reverse; "both" if both are stable; "not attributable" otherwise. The same rule on the `cue_present` pair gives the
verdict for the key-amplified bias.

Predictive value: Mbias against Mnone by paired PSIS-LOO in each collection; "bias terms predict" if the difference
exceeds 2 standard errors.

Model-free companion (reported, no rule), control runs per collection: share choosing B; median reasoning tokens of
correct runs by correct letter and of error runs by chosen letter. A starting-point bias toward B predicts fast B
answers and slow A answers; a drift bias shifts both the whole distributions.

## Limits

The correct letter is fixed per question (55 questions with B correct, 45 with A), so a standing preference for B and a
property of those questions cannot be separated here; the swapped-option run would. Control errors are few (roughly 40
per 400 runs), so the standing-bias terms rest on little data in each collection, which is why the verdict is defined
by agreement across collections. The DDM itself is a description that earlier parts of this project found no better
than simpler models.
