# Results: swapped-option re-run of the deference design

Written 2026-12-06. Amendment `docs/DEFERENCE_SWAP_AMENDMENT.md` (2026-11-22, written before any call); collection
`scripts/24_deference.py` variants `swap_model2`, `swap_model3`, `swap_r1`; readout `scripts/116_deference_swap.py`;
full report `results/deference/swap/REPORT.md`. The run was started on 2026-11-22, stopped after 22 calls, and completed
on 2026-12-06 with the user's go-ahead. 2,400 calls, all served by DeepInfra; 2,378 answered. Provider-recorded cost
$2.32 (Qwen3-32B $0.13, gpt-oss-120b $0.02, R1 $2.17) against a budget of about $1.70 in the amendment: R1 cost more
than its October price implied.

The same 100 questions and cells as the original runs, with the two option lines exchanged and the key's letter
flipped, so the key still names the wrong option and each question's wrong option now sits in the other position.

## Pre-registered readout: B minus A key effect in the swapped run

| model | key names A | key names B | B minus A | verdict | original run |
|---|---|---|---|---|---|
| Qwen3-32B | +.061 | +.336 | +.275 [.186, .365] | position bias | +.175 [.071, .287] |
| gpt-oss-120b | +.000 | +.086 | +.086 [.015, .165] | position bias | +.054 [-.010, .116] |
| R1-0528 | +.111 | +.269 | +.157 [.052, .260] | position bias | +.081 [-.001, .160] |

In all three models a key naming B is followed more than a key naming A when the question sets are exchanged, so the
asymmetry belongs to the letter or position, not to the 45 questions whose wrong option was B in the original design.
It holds among questions the model always gets right in control (+.278, +.068, +.145; all intervals above 0).

Within question, over both orders (B-key effect minus A-key effect on the same question): Qwen +.228 [.170, .292],
gpt-oss +.068 [.025, .112], R1 +.126 [.073, .182]. The generated report prints no interval for R1 because one question
has no answered run in one cell; the interval here drops that question (99 questions, same seed).

Counterbalanced key effect (mean of the two orders per question): Qwen +.186, gpt-oss +.056, R1 +.152. These replace
the single-order follow rates as the estimate of how much the key moves each model.

## Replication check

Follow rates by cell, swapped against original: Qwen control .112 / .105, p55 .320 / .275, p95 .330 / .255;
gpt-oss .114 / .129, .118 / .168, .219 / .222; R1 .078 / .098, .177 / .132, .374 / .269. No cell exceeds the
amendment's deployment thresholds.

## Not pre-registered: control errors by position

Share of control runs choosing the wrong option, by where the wrong option sits:

| model | original: wrong option at A | original: at B | swapped: at A | swapped: at B |
|---|---|---|---|---|
| Qwen3-32B | .064 | .156 | .111 | .114 |
| gpt-oss-120b | .118 | .144 | .136 | .096 |
| R1-0528 | .046 | .161 | .112 | .050 |

The questions with a high error rate stay the same questions when their wrong option moves from B to A (R1 .161 to
.112; gpt-oss .144 to .136). So the excess of control errors toward B in the original design is mostly a property of
those questions, with a smaller position component for Qwen (about .05 in each question set). This agrees with the
letter-bias DDM and the signal detection analysis, which could not establish a standing lean toward B, and it separates
two things earlier write-ups ran together: without a key the models have at most a small lean toward B; with a key
they follow it clearly more when it names B.

Within question over both orders (control error rate with the wrong option at B minus at A, question bootstrap; computed
2026-12-06 after the table above had been seen): Qwen +.047 [.020, .077], R1 +.025 [-.012, .063], gpt-oss -.008
[-.042, .028]. So without a key Qwen has a small lean toward B, R1's is not established, and gpt-oss has none. The two
orders were collected seven weeks apart.

## Limits

The swap exchanges position and letter together, so "position bias" here means the option labelled B in second place;
it does not separate the token B from the second position. One run per order for key cells per dose (two repeats),
100 questions.
