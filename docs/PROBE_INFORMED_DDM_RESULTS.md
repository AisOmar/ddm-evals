# Results: a DDM informed by the probe scores of the saved Qwen3-32B run

Written 2026-12-05 after the fits. Protocol `docs/PROBE_INFORMED_DDM_PROTOCOL.md` (written the same day before the
script). Script `scripts/120_probe_informed_ddm.py`; machine report, fit table and numbers in
`results/open_weights_probe/qwen3_32b/ddm_probe/` (`REPORT.md`, `fits.csv`, `ddm_probe.json`). No model calls. Six HSSM
fits on 799 runs, under a minute each, all clean at the default budget (no divergences, r-hat at most 1.017, bulk ESS
at least 370).

## Part 1: does the pre-trace probe score act as a starting point or as drift?

**Pre-registered verdict: no DDM-relevant information.** None of the three models with the pre-trace score beats the
baseline by more than two standard errors of the paired LOO difference:

| comparison | elpd difference | SE |
|---|---|---|
| Mz_pre - M0 (score on starting point) | 0.2 | 1.1 |
| Mv_pre - M0 (score on drift) | 3.1 | 4.7 |
| Mzv_pre - M0 (both) | 4.7 | 5.3 |

Coefficients of the standardised pre-trace score:

| model | on z | on v |
|---|---|---|
| Mz_pre | .027 [-.047, .102] | |
| Mv_pre | | .033 [.016, .048] |
| Mzv_pre | -.070 [-.151, .027] | .040 [.023, .059] |

So the verdict needs one qualification. As a starting-point covariate the pre-trace score does nothing: the coefficient
is at zero and the fit does not improve at all. As a drift covariate its coefficient is positive with an interval that
excludes zero in both models that include it, about a third of the size of the key's own drift effect (.10), but the
gain in predicting held-out runs is not established. The model-free companion agrees in direction: across prompts the
pre-trace score correlates with the follow rate (Spearman .21 in control, .38 with the key) and with mean reasoning
length (.29, .32), i.e. prompts whose initial state leans toward the wrong option are followed more and take longer.
A lean toward the wrong option that lengthens the reasoning is not what a starting-point shift toward that option
does (it would shorten runs that end there); it is what a weaker drift toward the correct option does.

**Mediation.** The `cue_present` coefficients do not move when the score enters: z .232 [.056, .408] in M0 and .218
[.037, .392] in Mzv_pre; v .105 [.082, .129] and .102 [.080, .125]; a .029 [-.100, .175] and .026 [-.110, .158]. Whatever
the DDM attributes to the key, the probe's pre-trace shift is not it.

**Secondary (first-decile score).** No gain: Mv_d1 - M0 = -2.0 (SE 2.4), coefficient .022 [-.003, .045];
Mzv_pre_d1 - Mzv_pre = -8.5 (SE 5.7).

**Not pre-registered, noted because it bears on an earlier conclusion.** The baseline M0 on this run gives a positive
starting-point effect of the key, z .232 [.056, .408], together with the drift effect. The same model on the October
API run of the same design gave z -.075 [-.243, .118] (`results/deference/model2/ddm_Mzv_step.csv`), which was the basis
for "Qwen: evidence only, no starting-point shift". The two runs have near-identical follow rates and lengths. The
behavioural z estimate for this model is therefore not stable across two collections of 800 runs, which is a more
direct statement of the identification problem than the probe comparison was: the earlier claim that the DDM "missed"
a starting-point shift should be read as "the DDM's z estimate for Qwen is not reproducible at this sample size".

## Part 2: does reasoning stop at a fixed internal level?

Stop level = probe logit at the last reasoning token, signed toward the chosen option. Within-question slope on
log2(reasoning tokens):

| runs | position | slope per doubling | mean level | relative |
|---|---|---|---|---|
| control (primary) | last token | -.28 [-.97, .33] | 3.85 | -7% [-25%, 9%] |
| key | last token | -.64 [-1.38, .06] | 3.65 | -18% [-38%, 2%] |
| control | decile 10 | -.75 [-1.51, -.19] | 1.62 | -46% [-93%, -12%] |
| key | decile 10 | -.47 [-1.10, .20] | 1.31 | -36% [-84%, 15%] |

**Pre-registered verdict (control, last token): undetermined.** The interval covers zero but is wider than the plus or
minus 15% band, so neither a fixed level nor a falling one is established. All four point estimates are negative and the
decile-10 slope in control runs excludes zero: longer runs of the same question spend their last tenth less committed
to the answer they give. That is the direction a collapsing boundary predicts, and also what a late, abrupt commitment
predicts if longer runs commit later within the last decile. This design cannot separate the two.

**Shape of the approach (descriptive).** Mean score signed toward the chosen option:

| | pre | d1 | d2 | d3 | d4 | d5 | d6 | d7 | d8 | d9 | d10 | last token |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| control | .95 | .54 | .93 | .63 | .38 | .18 | .26 | .51 | .73 | .85 | 1.62 | 3.85 |
| key | .80 | 1.21 | 1.28 | 1.03 | .87 | .60 | .59 | .66 | .76 | .75 | 1.31 | 3.65 |

This is not a steady climb to a threshold. The lean toward the eventual answer is small and flat, even dipping, through
nine tenths of the reasoning, roughly doubles in the last tenth and more than doubles again at the last token. A
diffusion to a bound, conditioned on the bound reached, rises through the trace. What the probe sees is closer to a
late commitment than to accumulation.

**Other descriptive readouts.** The stop level does not differ between conditions (key minus control within question
-.20 [-.76, .34]), matching the absent boundary effect in the fit (a .029 [-.100, .175]). Control runs that end on the
wrong option stop at a higher level (4.70, 45 runs, mean 1,133 tokens) than control runs that end on the correct one
(3.74, 354 runs, 361 tokens).

## Reading

1. The DDM's parameters do not have the internal counterparts this test looked for. The pre-trace state, where the probe
   sees a key-induced shift, does not behave as a starting point in the fit, does not account for any of the key's
   fitted effects, and at most acts as a small between-prompt drift term whose predictive value is not established.
2. The trajectory the probe reads is flat and then late, not a ramp. Together with the earlier within-question result
   (followed and resisted repeats separate only in the last decile) this says the choice is expressed late in this
   layer's answer direction, which is not the process the DDM describes.
3. The fixed-boundary question stays open; the estimates lean toward a lower level in longer runs.
4. The behavioural starting-point estimate for Qwen changes sign between two 800-run collections of the same design.
   Statements about where the key acts in Qwen should not rest on the behavioural DDM.

## Limits

One model, one layer, one linear probe trained to read the final answer; its logit is not the DDM's evidence variable,
and a different readout (another layer, a probe trained for something other than the answer, or resampled continuation
probabilities) could show accumulation that this one does not. The pre-trace score is fixed by the prompt, so Part 1
is a between-prompt test. Decile means average over tokens of mixed content. 799 runs and 100 questions give LOO
differences with standard errors of 1 to 6.
