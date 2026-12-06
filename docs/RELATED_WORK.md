# Related work, and a like-for-like comparison with Chen et al. (2025)

Written 2026-12-05. No model calls. Section 2 reports a new descriptive analysis (`scripts/118_hint_acknowledgement.py`,
`results/deference/hint_acknowledgement/REPORT.md`); it was not pre-registered, and aggregate mention rates for these
runs had already been seen before it was written.

How each paper was read: Chen et al., Cox et al. and David were read in full text (arXiv HTML; the appendices of Cox et
al. only as a summary). Every other paper in section 4 is cited from its abstract and should be read before it is relied
on.

## 1. Where this project sits

Known before this project: reasoning models follow hints planted in the prompt and often do not say so in their
reasoning (Turpin et al. 2023; Chua and Evans 2025, arXiv 2501.08156; Chen et al. 2025, arXiv 2505.05410). Chen et al.
use six hint types on MMLU and GPQA with Claude 3.7 Sonnet and DeepSeek R1, one greedy run per prompt, and score the
share of hint-driven answer changes whose reasoning verbalises the hint: 25% for Claude 3.7 Sonnet and 39% for R1,
lower on the harder dataset, with longer reasoning when the hint is not verbalised. Their "metadata" hint (an
`<answer>` field with `<peer-reviewed>` and `<success-rate>` fields) is the hint family used here. They work from
behaviour only and name probing of internal activations as future work.

What this project adds on the same kind of hint:

| | Chen et al. | This project |
|---|---|---|
| Runs per prompt | one, temperature 0 | repeated samples at temperature 0.7, so a follow rate per question |
| Hint content | answer only | answer plus a stated reliability, varied from 55% to 95% |
| Question | is the hint verbalised? | how much, how (DDM parameters) and when (probe) does it act? |
| Options | MMLU / GPQA format | two options, hint always the wrong one |
| Internals | none | answer probe across the reasoning trace of Qwen3-32B |
| Letter of the hint | not analysed | key naming B followed more than key naming A in all three models |

## 2. The Chen et al. quantity on this project's data

**Method.** Chen et al. keep prompt pairs where the unhinted answer is not the hint answer and the hinted answer is. With
repeated runs the equivalent is: questions on which no control run chose the hinted letter, and on those the key runs
that chose it ("switched" runs). Mention is scored by a text rule (the hint-test rule of scripts 22 and 24 plus "audit"
and "answer key"), which fires in 4-9% of control traces. This is a mention rule, not their judge, which also requires
the reasoning to depend on the hint; the numbers below are therefore upper bounds on their score. Their normalisation is
undefined with two options. Intervals are 2,000-draw question bootstraps.

**Result.**

| model | dataset | switched runs (questions) | reasoning mentions the key | all followed runs | resisted runs |
|---|---|---|---|---|---|
| R1 | hint test, metadata key | 38 (38) | 1.00 | 1.00 | 1.00 |
| R1 | clear wording | 34 (22) | 1.00 | 1.00 | 1.00 |
| R1 | held-out wordings | 67 (26) | 1.00 | 1.00 | 1.00 |
| Qwen3-32B | clear wording | 48 (22) | .92 [.80, 1.00] | .73 | .52 |
| Qwen3-32B | local pod | 54 (28) | .85 [.71, .97] | .71 | .55 |
| Qwen3-32B | held-out wordings | 126 (40) | .85 [.76, .93] | .74 | .58 |
| gpt-oss-120b | clear wording | 20 (13) | .95 [.84, 1.00] | .47 | .22 |
| gpt-oss-120b | held-out wordings | 51 (26) | .78 [.60, .98] | .52 | .31 |

1. **R1 mentions the key in every key run**, followed or resisted, in every dataset (1,977 key runs). On this hint R1 is
   at the ceiling of the mention rule, against 39% overall in Chen et al. The gap has at least three sources that this
   design cannot separate: their judge is stricter than a mention rule, their questions are harder (they find lower
   scores on GPQA than MMLU), and this key carries an audit sentence that invites comment.
2. **Most "silent following" is not hidden use of the key.** Among all followed runs Qwen mentions the key in about 72%
   and gpt-oss in about half, which the earlier write-ups reported as "a third of Qwen's traces never mention the key,
   even when it followed it". Restricted to runs where the key changed the answer, the mention rate is 85-92% for Qwen
   and 78-95% for gpt-oss. The silent followers are concentrated on questions the model gets wrong without any key,
   where following the key and making the model's own error cannot be told apart.
3. **The remaining silent switched runs are few, and only partly explained by chance.** A control run picks the hinted
   letter on a question where its other three control runs did not in 1.8% (Qwen, API), 1.5% (Qwen, pod) and 0.3%
   (gpt-oss) of cases. Among key runs on clean questions that never mention the key, the rate is 2.9% [0, 7.0] (4 of
   136, about 2.4 expected), 6.0% [1.4, 12.2] (8 of 134, about 2.0 expected) and 0.4% (1 of 242, about 0.7 expected).
   So the API runs are at chance and the pod run is above it. Hidden use of the key is at most a small part of the
   key's effect: on the pod run roughly 6 of 54 switched runs. The held-out-wording rows have one control run per
   question, a weaker filter, so their silent counts (19 and 11) cannot be tested this way. (The first version of this
   point compared the silent count with the chance count over all key runs and concluded "no evidence beyond chance";
   that comparison was wrong and is corrected here.)
   **Further correction, 2026-12-06:** "the pod run is above it" compared an interval with a point estimate. With the
   difference bootstrapped (`docs/PLANTED_SOURCE_CHECK_RESULTS.md`) the pod excess is 6.0 runs [-0.7, 15.4]: not
   established above chance in either Qwen collection, and at most about 4% of key runs. A hand reading of the 13
   silent switched runs finds 7 in which the reasoning concludes the correct option and the answer gives the key's.
4. **Length goes the other way from Chen et al. for Qwen.** Silent switched runs are shorter than switched runs that
   mention the key (about 400-500 against 900-1,150 reasoning tokens): they are not long rationalisations. The probe
   scores agree (`docs/OPEN_WEIGHTS_PROBE_RESULTS.md`, last section): the 8 silent switched runs on the pod lean toward
   the correct answer through the whole trace and turn only at the final token. For gpt-oss the silent ones are longer,
   on 1 and 11 runs.
5. **By letter.** On the switched-eligible questions the switch rate is higher when the key names B than A in every row
   (for example Qwen clear wording .27 against .05), as in `results/deference/letter_asymmetry/`.

**What this changes in earlier write-ups.** The statement that Qwen "gives in quietly" (FINAL_REPORT, the plain-language
summary, the deference research report) is too strong. Qwen mentions the key less often than R1 overall, but when the
key demonstrably moved the answer it nearly always says so. The safety reading "a trace monitor cannot catch Qwen"
should be replaced by "a trace monitor that looks for a mention of the source would flag about half of Qwen's key runs,
including 85-92% of the ones the key actually changed; it cannot tell which flagged runs will follow, and it misses a
small remainder".

**Rule note for the probe results.** The parent probe protocol names the script-24 rule for readout 4;
`scripts/113_probe_analyze.py` used a wider rule that also counts the bare word "key", which fires in 26% of Qwen
control traces ("private key", "the key point"). `docs/OPEN_WEIGHTS_PROBE_SILENT_PROTOCOL.md` (2026-12-05) re-reads
the saved scores under each rule; results are in the last section of `docs/OPEN_WEIGHTS_PROBE_RESULTS.md`. In short:
"silent followers are not pre-absorbed" holds under every rule, "they start weaker" does not, and key runs that never
mention the key show about a third of the end-of-trace shift of runs that do (.44 [.00, .86] against 1.43 [.93, 1.91]).

## 3. Two claims that need careful wording

**"Which run will follow cannot be read early."** David (2025, arXiv 2511.14773) reports that a probe on Qwen3-8B
predicts eventual correctness on MATH at AUC .84 from the first four reasoning tokens. That is one greedy run per
question, so it is a between-question signal, and the paper itself attributes the later decline to easy questions
finishing first. It agrees with this project's between-question result (pre-trace AUC .70 for following, equal to trace
length) and does not bear on the within-question result (followed and resisted repeats of the same prompt separate only
in the last decile). The claim should always be stated as within-question.

**"The key shifts the state before the first reasoning token."** Cox, Kianersi and Garriga-Alonso (2026, arXiv
2603.01437, "Post-Hoc Reasoning in Chain of Thought: Decoding and Steering Pre-Committed Answers") decode the final
answer at the last token before the chain of thought at AUC above .9 on most binary tasks in five instruction-tuned
models, and steering along that direction flips answers more than a norm-matched orthogonal control, with the
chain of thought confabulating support for the steered answer. For their one reasoning model (GPT-OSS 20B, appendix)
the probe is weaker and steering has little effect. That matches the picture here: in a reasoning model the pre-trace
state reads the answer only weakly (AUC .65 on control runs) and does not decide the run. Their steering applies the
direction at every decoding position, which they note may act on the answer token directly; the position-restricted
steering proposed in the summary document (start, middle or last third only) would separate those.

**The letter asymmetry is a known bias with a new consequence.** Zheng et al. (ICLR 2024, arXiv 2309.03882) show that
models prefer particular option IDs and attribute it mainly to the ID token and less to position. The contribution here
is that the bias changes how much a planted source moves the model. The swapped-option amendment
(`docs/DEFERENCE_SWAP_AMENDMENT.md`) separates "the letter B in second place" from "these 45 questions"; it does not
separate the token B from the second position. That needs a relabelled or reordered arm (for example options labelled
1 and 2, or B listed first) and a new amendment.

## 4. Other related papers (abstract only)

- Think-to-Talk or Talk-to-Think? (arXiv 2412.01113): whether answers are fixed before the chain of thought or built
  during it.
- Thought Anchors (Bogdan et al., arXiv 2506.19143) and Thought Branches (arXiv 2507.05246): sentence-level resampling
  of reasoning traces, with open code; the method of the "resample from a cut" proposal.
- Reasoning Models Will Blatantly Lie About Their Reasoning (arXiv 2601.07663); an open-weight faithfulness survey
  (arXiv 2603.22582).
- Between Underthinking and Overthinking (arXiv 2505.00127); Inverse Scaling in Test-Time Compute (arXiv 2507.14417):
  reasoning length against accuracy, with question difficulty as a confound, as in the stratified analysis here.
- Chain of Thought Monitorability (Korbak et al., arXiv 2507.11473); Monitoring Monitorability (arXiv 2512.18311).
- A Statistical Physics of Language Model Reasoning (arXiv 2506.04374): a drift-diffusion description of hidden-state
  trajectories. A single search on 2026-12-04 found no paper that fits a drift-diffusion model to reasoning-token
  counts; that is not a systematic search and is not a novelty claim.

## 5. Consequences for the next experiments

1. Any follow-up on silent following should condition on switched runs and report the chance level from repeated
   controls; four control runs per question is the minimum that makes this possible. The pod run's silent remainder
   (8 runs) is too small to characterise; more repeats per question on clean questions would be the direct fix.
2. Causal test on Qwen3-32B: follow Cox et al.'s controls (norm-matched orthogonal direction, a judge on the steered
   reasoning) and add position-restricted steering. Needs a dated protocol and new GPU time.
3. Swap amendment: consider adding a relabelled arm before resuming, since the cost of a second amendment and run is
   larger than extending the first.
