# Results: the preference for option B as a DDM bias

Written 2026-12-05 after the fits. Protocol `docs/LETTER_BIAS_DDM_PROTOCOL.md` (written the same day before the
script). Script `scripts/121_letter_bias_ddm.py`; full tables in `results/deference/letter_bias_ddm/` (`REPORT.md`,
`fits.csv`, `verdicts.csv`, `loo.csv`, `model_free.csv`). No model calls. Seventeen HSSM fits (response = chose B),
about a minute each, none flagged (no divergences, r-hat at most 1.025, bulk ESS at least 147).

## Verdicts by the pre-registered rules

| model | collections | standing bias toward B | extra shift toward B when a key is present | symmetric key effect (toward the letter it names) |
|---|---|---|---|---|
| DeepSeek-R1 | 2 | not attributable | not attributable | both (starting point and drift) |
| Qwen3-32B | 3 | not attributable | drift | drift |
| gpt-oss-120b | 2 | not attributable | not attributable | both (starting point and drift) |

Adding the two standing-bias intercepts does not improve prediction in any of the seven collections (paired LOO
against the model without them: -4.1 to +7.8, never above two standard errors).

## 1. The standing preference for B cannot be placed on either parameter

| collection | z intercept (toward B) | v intercept (toward B) |
|---|---|---|
| R1, clear wording | .04 [-.09, .17] | .014 [-.011, .038] |
| R1, held-out wordings | .03 [-.19, .25] | .010 [-.020, .038] |
| Qwen, API | -.12 [-.25, -.00] | .055 [.016, .096] |
| Qwen, pod | -.19 [-.32, -.08] | .066 [.024, .111] |
| Qwen, held-out wordings | .08 [-.14, .30] | .018 [-.026, .067] |
| gpt-oss, clear wording | -.11 [-.24, .01] | .101 [.002, .197] |
| gpt-oss, held-out wordings | .06 [-.17, .29] | .039 [-.042, .132] |

For R1 both are at zero in both collections: the DDM sees no standing preference at all, although R1 errs toward B three
times as often as toward A in control (16% against 5%). For Qwen the two large collections agree with each other, a
drift toward B together with a start toward A, and the small one (100 control runs) shows neither. Opposite-signed
z and v is the usual signature of the two parameters trading off, and the fit does not predict better with them than
without. The behavioural asymmetry is real (control runs choose B in 56-59% of cases with B correct in 55%; errors
toward B outnumber errors toward A in every collection of R1 and Qwen), but with 40 control errors per collection the
DDM cannot say what kind of bias it is. The limit named in the protocol also stands: the correct letter is fixed per
question, so this could be a property of the 45 questions whose wrong option is B.

Model-free companion: error runs toward B are slower than error runs toward A for R1 (median 1,123 against 889 tokens;
29 and 10 runs) and faster for Qwen (443 against 528, and 503 against 696; about 28 and 15 runs). Too few runs to read.

## 2. With a key present, Qwen drifts further toward B, reproducibly

`cue_present` on v for Qwen: .030 [.007, .052], .045 [.021, .067], .049 [.012, .085] in the three collections. This is
the DDM counterpart of the letter-blind component of the probe follow-up (a shift toward B whenever a key is present,
whichever letter it names), and it is on drift, not on the starting point (z: .19, .20, -.03). For R1 and gpt-oss the
same term is positive but not established in both collections.

## 3. The symmetric key effect replicates the three-model picture across independent collections

| collection | z, toward the key's letter | v, toward the key's letter | a, key present |
|---|---|---|---|
| R1, clear wording | .49 [.33, .65] | .058 [.044, .073] | .75 [.55, .96] |
| R1, held-out wordings | .59 [.45, .73] | .047 [.024, .067] | .84 [.57, 1.10] |
| Qwen, API | -.31 [-.44, -.17] | .146 [.125, .168] | .29 [.16, .41] |
| Qwen, pod | -.08 [-.22, .07] | .127 [.107, .151] | .26 [.14, .38] |
| Qwen, held-out wordings | -.21 [-.33, -.09] | .159 [.124, .190] | .30 [.11, .46] |
| gpt-oss, clear wording | .71 [.58, .85] | .064 [.019, .109] | -.05 [-.15, .04] |
| gpt-oss, held-out wordings | .52 [.39, .64] | .065 [.002, .122] | .06 [-.09, .21] |

This was not the question of the protocol, but the rules cover it and it is the clearest result. R1: the key moves the
starting point and the drift toward its letter and raises the boundary, in both collections. gpt-oss: starting point and
drift, no boundary change, in both. Qwen: drift, and a smaller boundary increase, in all three; the starting point never
moves toward the key's letter (it is at or below zero in all three). That is the October description of the three
models (R1 starts leaning and deliberates longer; gpt-oss leans; Qwen is pushed), now reproduced on runs that did not
enter the original fits and under a different response coding.

**Bearing on the 2026-12-05 "z is unstable for Qwen" note** (`docs/PROBE_INFORMED_DDM_RESULTS.md`). That instability
was in the coding "response = followed the key", with `z ~ 1 + cue_present`: there the control intercept of z carries
the model's lean toward the correct option, and the key's coefficient is measured against it. In the letter coding the
starting point has no way to carry the correct answer (only drift has a `truth` term), and the key's starting-point
effect for Qwen is consistently not positive. So the two parametrisations disagree for Qwen about the sign of the key's
effect on z in the pod run (+.23 against -.08). The stable statement across codings and collections is: for Qwen the
key acts on drift; its starting-point reading depends on how the model is written down and should not be reported.

## Reading for "can the DDM measure bias in these models?"

- For a manipulated bias (the planted key), yes at the level of which parameters move: the per-model pattern holds in
  independent collections.
- For a standing bias (the preference for B), no at this sample size: the parameters trade off, the terms do not
  predict, and R1's clear behavioural asymmetry is invisible to the fit. A standing bias is identified only by the
  shape of error-time distributions, and there are too few errors without the key.
- What would make it measurable: the swapped-option run (each question in both orders, so the letter is no longer tied
  to the question) and more control runs on questions answered near chance.

## Limits

As in the protocol: letter and question are confounded; few control errors; the DDM is a description. The probe result
of the same day (`docs/PROBE_INFORMED_DDM_RESULTS.md`) found no internal counterpart of the starting point in Qwen, so
"which parameter moves" is a statement about behaviour, not mechanism.
