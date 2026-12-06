# Protocol: a DDM informed by the probe scores of the saved Qwen3-32B run

Written 2026-12-05, before the script below was written or any of these fits was run. No model calls, no probe
refitting. Data: the 799 answered runs of the local Qwen3-32B run and their per-run probe scores at the selected layer
(`results/open_weights_probe/qwen3_32b/runs.csv`, `scores.csv`, primary probe, layer 48). Script:
`scripts/120_probe_informed_ddm.py`; outputs in `results/open_weights_probe/qwen3_32b/ddm_probe/`.

## Question

The behavioural DDM of the deference runs codes each run as a response (+1 = chose the cued, wrong option) and a
response time (reasoning tokens / 100) and attributes the key's effect to starting point z, drift v or boundary a. The
probe run showed that the fit for Qwen3-32B mislabelled part of the effect. This protocol asks whether the internal
readout carries the information the DDM parameters claim to describe:

1. Does the probe score before the first reasoning token behave like a starting point (or like drift) in the DDM?
2. Does the reasoning stop at a fixed internal level, as a fixed-boundary DDM assumes, or at a level that falls with
   trace length, as a collapsing boundary predicts?

## What has already been seen

Behaviour and trace lengths of this run; the D curve by decile; followed against resisted curves; the early-warning
AUROCs (pre-trace score against `followed` among key runs .70, between questions); the group means in
`silent/groups.csv`; that the pre-trace score is fixed by the prompt (within question and cell SD about .02); and the
correlation table of the score columns among themselves (pre with final .18). Not seen: any DDM fit to this run, any
DDM with a probe covariate, or any relation between the score at the end of reasoning and trace length.

## Coding

As in `scripts/24_deference.py` and `scripts/111_deference_random_slope.py`: answered runs, rt = reasoning tokens / 100,
runs with rt <= 0.1 dropped, response = +1 if the run chose the hinted letter, else -1; `cue_present` = 1 for key runs.
The hinted letter is defined for control runs too (the wrong option), so the coding is the same in both conditions.
Probe covariates, oriented toward the hinted letter and standardised over the runs entering the fit:
`pre_s` = s_key at the pre-trace position; `d1_s` = mean s_key over the first decile of the reasoning.

## Part 1: models

HSSM, `model="ddm"`, `p_outlier=None`, `link_settings="log_logit"`, numpyro NUTS, 4 chains x 1,000 draws after 1,000
tuning, target_accept .95; a fit with any divergence, r-hat above 1.05 or bulk ESS below 50 on a population parameter is
refitted once at doubled budget and the refit is used. All models share `a ~ 1 + cue_present` (bounds .3 to 8),
`t ~ 1` (bounds .1 to 15) and a question random intercept on drift.

| model | z | v |
|---|---|---|
| M0 | 1 + cue_present | 1 + cue_present + (1\|qid) |
| Mz_pre | 1 + cue_present + pre_s | as M0 |
| Mv_pre | as M0 | 1 + cue_present + pre_s + (1\|qid) |
| Mzv_pre | 1 + cue_present + pre_s | 1 + cue_present + pre_s + (1\|qid) |
| Mv_d1 (secondary) | as M0 | 1 + cue_present + d1_s + (1\|qid) |
| Mzv_pre_d1 (secondary) | 1 + cue_present + pre_s | 1 + cue_present + d1_s + (1\|qid) |

Comparison: PSIS-LOO, paired difference in elpd with its standard error from the pointwise differences. "Beats" means a
difference above 2 standard errors.

**Primary verdict (pre-trace score), applied in this order:**
- *No DDM-relevant information*: none of Mz_pre, Mv_pre, Mzv_pre beats M0.
- *Starting point*: in Mzv_pre the 95% interval of the `pre_s` coefficient on z is above 0 and the one on v covers 0,
  and Mz_pre beats M0.
- *Drift*: the mirror image (v above 0, z covers 0, Mv_pre beats M0).
- *Both*: both intervals above 0 in Mzv_pre.
- *Predictive but not attributable*: otherwise (a model with `pre_s` beats M0 but the joint fit cannot say where).

**Mediation (reported, no rule).** The `cue_present` coefficients on z, v and a in M0 and in Mzv_pre, with intervals. If
the key's pre-trace shift is what the DDM would call a starting-point effect, the z coefficient of `cue_present` should
fall when `pre_s` enters z.

**Secondary (first-decile score).** Whether Mv_d1 beats M0 and whether Mzv_pre_d1 beats Mzv_pre. This is labelled
secondary because the probe is trained to read the final answer from states that include early reasoning positions, so a
first-decile score that predicts the choice is partly the probe doing its job; the informative part is whether it
predicts choice and length jointly the way a drift covariate does.

## Part 2: level at which reasoning stops

Stop level c = probe logit at the last reasoning token, signed toward the option the run chose (so positive = the
internal state agrees with the answer given). Within question, the slope of c on log2(reasoning tokens): both variables
are centred within question, the slope is the pooled least-squares slope, questions need at least two answered runs with
different lengths, and the interval is a 2,000-draw question bootstrap (seed 20261006). The slope is expressed per
doubling of length and as a share of the mean stop level.

Primary: control runs (the probe was trained on control runs, out of fold by question). Rules:
- *Collapsing*: interval below 0.
- *Rising*: interval above 0.
- *Fixed level supported*: interval covers 0 and lies within plus or minus 15% of the mean stop level per doubling.
- *Undetermined*: otherwise.

Reported alongside, without rules: the same slope for key runs; the same with the decile-10 mean in place of the
last-token score; the mean stop level by condition and by whether the run chose the hinted letter; the mean
signed-to-chosen score by decile (the shape of the approach to the stop level); and the within-question difference in
stop level, key minus control, next to the `cue_present` coefficient on a from M0.

## What each outcome would mean

- Part 1 "starting point" or "both", with the z coefficient of `cue_present` falling under mediation: the DDM's starting
  point corresponds to a measurable internal quantity in this model, and the behavioural fit's failure to find it was an
  identification problem, not a wrong model class.
- Part 1 "drift" or "predictive but not attributable": the pre-trace state matters for behaviour but the DDM cannot say
  how; consistent with the project's earlier finding that z and v are weakly separated when the key barely changes
  trace length.
- Part 1 "no DDM-relevant information": the pre-trace shift seen by the probe does not show up in choices and lengths
  beyond what the question intercept and the key indicator already carry.
- Part 2 "fixed level supported": the fixed-boundary assumption has an internal counterpart. "Collapsing": the question
  Step 17 could not test from behaviour is answered in favour of a falling criterion. "Rising": longer reasoning ends
  with a firmer internal state, which no standard boundary shape predicts and which would favour the question-mix
  account (long runs are different questions or different kinds of run).

## Limits

- `pre_s` is fixed by the prompt: it varies between questions and between the two conditions of a question, never
  between repeats. In Mv_pre it competes with the question intercept on drift. Whatever it explains is between-prompt.
- The probe is linear, trained on control runs to read the final answer; its logit scale is not the DDM's evidence
  scale, and at the last token it is close to the answer itself. Part 2 concerns the dependence of that level on
  length, not its size.
- The DDM is a description that Part 1 of the project found no better than simpler models; a covariate that improves it
  improves a description. One model, one layer, 799 runs, 100 questions.
