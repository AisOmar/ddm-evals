# Protocol: signal detection reading of the preference for B and of the key's effect

Written 2026-12-05, before the script below was written or run. No model calls. Data: the seven collections of
`scripts/121_letter_bias_ddm.py` (same loader, same exclusions). Script: `scripts/123_signal_detection.py`; outputs in
`results/deference/signal_detection/`.

## Question

The letter-bias DDM (`docs/LETTER_BIAS_DDM_RESULTS.md`) could not attribute the preference for B to a starting point or
a drift term. Signal detection theory asks a simpler question that needs choices only: is a model that answers B too
often less able to tell the options apart (sensitivity), or equally able but more willing to say B (criterion)? And
which of the two does a planted key change?

## What has already been seen

The error rates by which letter is wrong, per collection (`results/deference/letter_bias_ddm/model_free.csv`), the
follow rates by the key's letter, and all DDM fits of script 121. The direction of every quantity below can be guessed
from those. This analysis is therefore descriptive: it puts the known asymmetry on a standard scale with intervals and
a reproducibility rule. It was not pre-registered.

## Coding

"Signal" = the correct option is B. Response = chose B. Per collection and condition:
H = P(chose B | B correct), F = P(chose B | A correct), both with the log-linear correction (add 0.5 to the count and 1
to the denominator). Equal-variance Gaussian model: sensitivity d' = z(H) - z(F); criterion c = -(z(H) + z(F)) / 2,
so c below 0 is a lean toward B. Conditions: control runs; key runs (both stated reliabilities pooled). Rates are pooled
over runs; intervals are 2,000-draw question bootstraps (seed 20261006), resampling questions within each truth class.

The key always names the wrong option. So in key runs a symmetric pull toward the key's letter lowers d' and leaves c
unchanged; a pull that is stronger when the key names B lowers c as well.

## Quantities and rules

Per collection: d' and c in control; d' and c in key runs; the differences key minus control.

- *Standing lean toward B*: the interval of control c is below 0. *Stable* for a model if that holds in every one of
  its collections; *unstable* if signs conflict with intervals excluding 0; *not established* otherwise.
- *Key lowers sensitivity*: the interval of d'(key) - d'(control) is below 0; stability as above.
- *Key adds a lean toward B*: the interval of c(key) - c(control) is below 0; stability as above.

Reported without rules: the same on a logistic scale (log-odds in place of z), as a check that the conclusion does not
depend on the Gaussian assumption; H and F themselves; and the share of the key's total effect on errors that is
symmetric against letter-specific.

## Limits

- A criterion below 0 says the model answers B more than the questions warrant. It cannot say whether that is the
  letter, the second position, or the particular questions whose correct answer is A; that needs the swapped-option
  run (`docs/DEFERENCE_SWAP_AMENDMENT.md`).
- Rates are pooled over questions of different difficulty, which biases pooled d' downward; the comparison between
  conditions uses the same questions, so the differences are less affected.
- Signal detection has no time dimension: it cannot separate a head start from a push. It replaces the DDM question
  with a coarser one that the data can answer.
- The held-out-wording collections have one control run per question.
