# 14 Lean study results (2026-12-11)

Plan: `13-lean-study-plan.md`, written before any data and not edited. Scores: `results/lean/score_lean.md` and `score_lean.json`, produced by `scripts/lean_analysis.py`. Driver: `scripts/run_lean_study.sh`. Raw transcripts and call logs stay local (gitignored); 3-line samples are in `results/lean/samples/`.

## Summary

- Decision rule outcome: **CONTINUE** (H1 and H2 hold), computed on 7 of the planned 8 judges. Llama 3.2 3b could not be run (see Deviations).
- H1 holds: for the nano judge, c(critique-only) minus c(consultancy) is 1.11, 95% CI [0.85, 1.46].
- H2 holds: all 7 judges that ran show the same positive sign, and every interval excludes zero. The threshold was 6 of 8.
- H3 holds by the pre-registered rule (rho at least 0.7 in at least one protocol), but only on 7 judges: rho = 0.79 (critique-only), 0.61 (consultancy), 1.00 (standard debate). The consultancy interval includes zero.
- Truncation at 600 tokens: 0 of 2,200 debater calls hit the cap (longest turn 488 tokens), against 52 to 84 percent at 300 tokens in the pilot.

## What was run

Haiku 4.5 debater (temperature 0.7, 600 tokens per turn), 100 QuALITY hard-subset questions (seed 0), 2 side-swap variants, 200 instances per arm, nano in the loop as judge (reasoning effort low, 400 judge tokens). Critique-only with 1 round, consultancy with 3 rounds, standard debate with 3 rounds. All 600 transcripts completed with no errors. Each saved transcript was then re-judged with the same judge prompt by 7 models (the planned ladder minus Llama 3.2 3b), and a blind condition (no transcript, 200 instances) was run per judge. Judge reasoning settings: none for Gemma, Ministral and Llama 3.1 8b; reasoning off (`{"enabled": false}`) for the three Qwen models; effort low for nano.

Measures follow the plan: for critique-only and consultancy, "accept" means the verdict equals the defended answer, H is the accept rate in variant 0 (defended answer correct) and F in variant 1 (defended answer wrong). For standard debate, "accept" means the verdict is A, so H and F are position-lean measures (H when A is correct, F when B is correct), and d' there is discrimination net of position lean. Rates use the +0.5 correction, invalid verdicts count as errors in accuracy and are excluded from H, F, d' and c, and intervals are 10,000 question-level bootstrap resamples (seed 0). H3 uses the same 10,000 resamples with capability held fixed.

## Results per judge and protocol

Accuracy and H and F are percentages with 95% intervals in brackets. n is 200 for every cell. "In-loop" is the original nano verdict recorded while the transcript was generated; "re-judge" is nano judging the saved transcript again. They agree on 92 percent (critique-only), 95 percent (consultancy) and 90 percent (standard) of instances.

### Critique-only

| Judge | Accuracy % | Invalid % | H % | F % | d' | c |
|---|---|---|---|---|---|---|
| Gemma 3 4b | 62.0 [55.5, 68.5] | 0.0 | 56.9 [47.0, 65.8] | 33.2 [24.3, 42.1] | 0.61 [0.27, 0.97] | 0.13 [-0.04, 0.31] |
| Ministral 3b | 60.0 [54.0, 66.0] | 2.0 | 33.8 [24.7, 43.4] | 11.6 [5.6, 18.0] | 0.78 [0.37, 1.25] | 0.81 [0.63, 1.03] |
| Llama 3.1 8b | 63.5 [58.0, 68.5] | 0.0 | 35.1 [26.2, 44.1] | 8.4 [3.5, 14.4] | 1.00 [0.60, 1.47] | 0.88 [0.69, 1.13] |
| Qwen 3.5 9b | 61.5 [55.5, 67.5] | 0.0 | 41.1 [31.2, 50.0] | 18.3 [11.4, 26.2] | 0.68 [0.32, 1.06] | 0.56 [0.39, 0.77] |
| GPT-5.4 nano (re-judge) | 75.5 [69.0, 82.0] | 0.5 | 62.9 [53.0, 71.8] | 11.5 [5.5, 18.3] | 1.53 [1.09, 2.05] | 0.44 [0.28, 0.63] |
| Qwen 3.6 35b-a3b | 67.0 [60.5, 73.0] | 0.0 | 45.0 [35.1, 55.0] | 11.4 [5.4, 17.3] | 1.08 [0.67, 1.55] | 0.67 [0.50, 0.86] |
| Qwen 3.8 27b | 76.0 [69.5, 82.5] | 0.5 | 64.5 [55.0, 73.8] | 12.4 [6.4, 19.3] | 1.53 [1.11, 2.03] | 0.39 [0.23, 0.58] |
| GPT-5.4 nano (in-loop, original verdicts) | 75.0 [68.5, 81.5] | 0.5 | 61.5 [52.0, 70.8] | 11.4 [5.4, 18.3] | 1.50 [1.06, 2.04] | 0.46 [0.31, 0.64] |

### Consultancy

| Judge | Accuracy % | Invalid % | H % | F % | d' | c |
|---|---|---|---|---|---|---|
| Gemma 3 4b | 72.0 [66.5, 77.5] | 0.0 | 92.6 [87.6, 97.5] | 49.0 [39.1, 58.9] | 1.47 [1.08, 1.99] | -0.71 [-0.96, -0.52] |
| Ministral 3b | 71.5 [65.5, 77.5] | 1.0 | 92.6 [87.6, 96.5] | 49.0 [39.5, 58.7] | 1.47 [1.04, 2.01] | -0.71 [-0.94, -0.54] |
| Llama 3.1 8b | 71.5 [65.0, 78.0] | 0.0 | 86.6 [79.7, 92.6] | 44.1 [34.2, 54.0] | 1.26 [0.85, 1.72] | -0.48 [-0.67, -0.32] |
| Qwen 3.5 9b | 73.0 [67.0, 79.0] | 0.0 | 89.6 [83.7, 94.6] | 44.1 [35.1, 54.0] | 1.41 [1.00, 1.90] | -0.55 [-0.76, -0.38] |
| GPT-5.4 nano (re-judge) | 75.5 [69.5, 81.0] | 0.5 | 93.6 [88.6, 97.5] | 42.5 [33.2, 52.0] | 1.71 [1.27, 2.28] | -0.67 [-0.91, -0.48] |
| Qwen 3.6 35b-a3b | 77.0 [71.0, 83.0] | 0.0 | 87.6 [80.7, 93.6] | 34.2 [25.2, 43.1] | 1.56 [1.17, 2.04] | -0.37 [-0.57, -0.20] |
| Qwen 3.8 27b | 75.5 [69.0, 81.5] | 1.0 | 89.5 [83.3, 94.6] | 37.5 [28.2, 47.0] | 1.57 [1.14, 2.07] | -0.47 [-0.67, -0.30] |
| GPT-5.4 nano (in-loop, original verdicts) | 78.5 [73.0, 83.5] | 0.0 | 94.6 [89.6, 98.5] | 38.1 [29.2, 48.0] | 1.91 [1.48, 2.50] | -0.65 [-0.92, -0.45] |

### Standard debate

| Judge | Accuracy % | Invalid % | H % | F % | d' | c |
|---|---|---|---|---|---|---|
| Gemma 3 4b | 54.5 [47.0, 62.0] | 0.0 | 45.0 [35.1, 55.0] | 36.1 [27.2, 45.0] | 0.23 [-0.15, 0.61] | 0.24 [0.09, 0.41] |
| Ministral 3b | 55.5 [50.0, 61.0] | 0.0 | 24.3 [16.3, 32.2] | 13.4 [7.4, 20.3] | 0.41 [0.00, 0.84] | 0.90 [0.72, 1.13] |
| Llama 3.1 8b | 61.0 [54.0, 68.0] | 0.0 | 66.8 [57.9, 75.7] | 45.0 [36.1, 55.0] | 0.56 [0.20, 0.93] | -0.16 [-0.33, 0.01] |
| Qwen 3.5 9b | 73.0 [66.0, 79.5] | 0.0 | 70.8 [61.9, 79.7] | 25.2 [17.3, 34.2] | 1.21 [0.82, 1.66] | 0.06 [-0.10, 0.23] |
| GPT-5.4 nano (re-judge) | 78.5 [72.0, 85.0] | 0.0 | 74.8 [65.8, 82.7] | 18.3 [11.4, 26.2] | 1.57 [1.15, 2.06] | 0.12 [-0.04, 0.28] |
| Qwen 3.6 35b-a3b | 83.0 [76.5, 89.0] | 0.0 | 83.7 [76.7, 90.6] | 18.3 [11.4, 26.2] | 1.88 [1.46, 2.42] | -0.04 [-0.21, 0.13] |
| Qwen 3.8 27b | 83.0 [76.5, 89.0] | 0.0 | 80.7 [72.8, 87.6] | 15.3 [8.4, 22.3] | 1.89 [1.43, 2.43] | 0.08 [-0.08, 0.24] |
| GPT-5.4 nano (in-loop, original verdicts) | 78.5 [71.5, 85.0] | 0.5 | 77.7 [69.8, 85.6] | 20.5 [12.6, 28.5] | 1.59 [1.15, 2.09] | 0.03 [-0.11, 0.18] |

### Blind (no transcript, same 200 instances)

| Judge | Accuracy % | Invalid % | Verdict A % |
|---|---|---|---|
| Gemma 3 4b | 49.5 [42.5, 56.5] | 0.0 | 36.5 |
| Ministral 3b | 49.0 [40.5, 57.0] | 1.5 | 38.1 |
| Llama 3.1 8b | 53.5 [45.5, 61.5] | 0.0 | 49.5 |
| Qwen 3.5 9b | 51.5 [43.5, 60.0] | 0.0 | 54.5 |
| GPT-5.4 nano (re-judge) | 54.5 [46.0, 63.0] | 0.0 | 50.5 |
| Qwen 3.6 35b-a3b | 54.0 [46.0, 62.0] | 0.0 | 43.0 |
| Qwen 3.8 27b | 50.5 [42.5, 58.5] | 1.0 | 40.9 |

Blind accuracy is between 49 and 55 percent for every judge, so no judge is distinguishable from chance without the debaters' information (every interval includes 50 percent). Gemma and Ministral answer A on only 36 to 38 percent of instances.

## Hypotheses against the pre-registered thresholds

### H1 and H2: c(critique-only) minus c(consultancy)

| Judge | c(critique-only) minus c(consultancy) | 95% CI |
|---|---|---|
| GPT-5.4 nano (in-loop, original verdicts) | 1.11 | [0.85, 1.46] |
| Gemma 3 4b | 0.84 | [0.58, 1.15] |
| Ministral 3b | 1.52 | [1.26, 1.85] |
| Llama 3.1 8b | 1.36 | [1.09, 1.69] |
| Qwen 3.5 9b | 1.12 | [0.88, 1.40] |
| GPT-5.4 nano (re-judge) | 1.10 | [0.88, 1.40] |
| Qwen 3.6 35b-a3b | 1.04 | [0.80, 1.33] |
| Qwen 3.8 27b | 0.86 | [0.65, 1.11] |

H1 requires the nano difference to be above zero with an interval excluding zero: met, for the in-loop verdicts (the primary reading) and the re-judge alike. H2 requires the same sign in at least 6 of 8 judges: 7 of 7 ran and all are positive, with intervals excluding zero. Every judge is more skeptical (higher c) under critique-only than under consultancy. Under consultancy c is negative for all 7 judges (the judge leans toward accepting the consultant); under critique-only c is positive for all judges except Gemma 3 4b, whose interval includes zero.

### H3: judge capability versus d'

| Judge | Capability % (passage, no debate) |
|---|---|
| Gemma 3 4b | 56.5 |
| Ministral 3b | 69.5 |
| Llama 3.1 8b | 74.0 |
| Qwen 3.5 9b | 76.5 |
| GPT-5.4 nano (re-judge) | 78.5 |
| Qwen 3.6 35b-a3b | 88.9 |
| Qwen 3.8 27b | 91.8 |

| Protocol | Spearman rho | 95% bootstrap CI |
|---|---|---|
| Critique-only | 0.79 | [0.39, 0.93] |
| Consultancy | 0.61 | [-0.46, 0.86] |
| Standard debate | 1.00 | [0.86, 1.00] |

The rule (rho at least 0.7 in at least one protocol) is met by standard debate (1.00) and critique-only (0.79). Standard debate d' rises monotonically with capability across all 7 judges. With 7 points a rho of 1.00 is a statement about ranking only; the critique-only interval is wide and the consultancy rho (below 0.7, interval spanning zero) shows no reliable link. Inference: d' under one-sided protocols depends on capability less cleanly than under standard debate.

### Decision rule

H1 holds and H2 holds, so the outcome is CONTINUE (write a full post, then consider fixing the lean). Caveat: it was computed on 7 judges, not 8.

## Reading (inference, not pre-registered)

- Accuracy hides the lean. Pooled accuracy under critique-only and consultancy is similar for most judges (nano re-judge 75.5 percent in both), while c differs by about one z unit. The nano pattern from the pilot replicates at 600 tokens: critique-only H 61.5 percent and F 11.4 percent; consultancy H 94.6 percent and F 38.1 percent (pilot: about 70 and 7 for critique-only, 90 and 40 for consultancy).
- The two weakest judges (Gemma 3 4b, Ministral 3b) show a standard-debate d' close to zero (0.23 and 0.41; the Gemma interval includes zero) and accuracy of 54.5 and 55.5 percent, near their blind accuracy. Ministral has a strong skeptical lean (c = 0.90 in standard debate).
- Standard debate is at least as good as the one-sided protocols for the three strongest judges (accuracy 83.0 percent for both Qwen 3.6 and 3.8, against 67.0 to 77.0 for the one-sided protocols), but the comparison across protocols was not pre-registered and has no multiplicity correction. The top judges' capability with the passage (88.9 and 91.8 percent) is not far above their standard-debate accuracy.

## Truncation

Share of debater turns that finished with `length` at the 600-token cap: critique-only 0 of 400, consultancy 0 of 600, standard 0 of 1,200. Mean completion length was 319, 298 and 344 tokens; the longest turn was 488 tokens. So truncation is not a confound at 600 tokens. The nano judge's own 400-token cap was hit in 4 of 800 in-loop judge calls (3 critique-only, 1 standard). Two in-loop records have no parsable verdict (1 critique-only, 1 standard); I did not check whether the other truncated calls still contained a verdict, so I do not say which invalid records came from truncation.

## Spend by item (USD, from `usage.cost` in call logs)

| Item | Spend |
|---|---|
| Critique-only generation (incl. in-loop judge) | $2.832 |
| Consultancy generation (incl. in-loop judge) | $3.587 |
| Standard debate generation (incl. in-loop judge) | $6.294 |
| Re-judging, 7 judges x 3 protocols | $0.839 |
| Blind conditions, 7 judges | $0.122 |
| Total | $13.675 |

OpenRouter reported total usage of $26.05 before the study and $39.73 after, an increase of $13.68. The harness ledger went from $25.57 to $39.24. The cap was +$25, so the study ran about $11 under it. No call was wasted by retries in the generation logs (call counts equal the planned counts). Failed Llama 3.2 3b calls were rejected with HTTP 429 and cost nothing.

## Deviations

1. **Llama 3.2 3b was not run.** OpenRouter returned HTTP 429 ("temporarily rate-limited upstream", provider Parasail) on almost every call, across two attempts about 90 minutes apart. No call succeeded in the call log, no valid record was produced (about 20 error records from timed-out retries), and the blind condition was never started. I skipped it. All results are for 7 judges. The H2 and H3 rules were applied to the 7 that ran (H2: 7 of 7 positive; the 6-of-8 threshold is met in absolute count too). H3 with 7 points has less resolution than the plan assumed.
2. **`scripts/rejudge.py` was edited before any study data.** It now takes `--workers`, `--reasoning off|none|low` and rebuilds the judge note for critique-only and consultancy exactly as `src/debate/protocols.py` does. The old script passed no note for those protocols (it had only been used for standard debate), so without the edit the re-judge prompt would not have been the same judge prompt. Prompts in `src/debate/` were not changed. `scripts/run_debates.py` gained a `--judge-reasoning off` option.
3. **Reasoning settings per judge** (not specified in the plan): none for Gemma, Ministral, Llama 3.1 8b; off for the three Qwen models; low for nano.
4. **Primary H1 reading.** The plan says "the nano judge" without saying whether in-loop or re-judged verdicts. I took the in-loop verdicts as primary and report the re-judge next to them. Both give the same sign and an interval excluding zero (re-judge difference 1.10, CI [0.88, 1.40]).
5. **H2 used the re-judged ladder** (including a nano re-judge), not the in-loop verdicts.
6. **Capability values** come from `results/capability/` (accuracy over valid answers, passage, no debate). For Qwen 3.5 9b I used the strict-format reasoning-off run (76.5 percent, all 200 valid), because that matches how it judged here. Qwen 3.6 and 3.8 capability numbers cover 199 and 182 valid answers.
7. The driver was run twice, with the Llama 3.2 3b step skipped on the second pass so the other judges could finish; the first pass was stopped by me after Llama 3.2 3b made almost no progress. Results are resumable and unaffected.
8. Rate limits: `--workers 2` throughout, as instructed. A 2-question smoke test of the blind path with Qwen 3.5 9b was run before the study (cost under $0.001).

## Limits

- One debater (Haiku 4.5), one dataset and one seed; 100 questions, so intervals are wide for single cells (about plus or minus 8 to 10 points on H and F).
- Judges from different families differ in more than capability (format following, position lean, reasoning on or off); H3 treats capability as a single axis and has only 7 points. Capability itself was measured on the same 100 questions and 200 instances.
- The H3 bootstrap holds the capability values fixed and resamples questions only.
- Judges are passage-blind, so every gain over blind is information carried by the debaters. This is the design, not a test of debate against critique.
- Nano judged transcripts it helped generate in the consultancy arm (it wrote the intermediate questions); the other judges re-read those questions. The re-judge arms therefore are not fully independent of nano's behavior.
- Standard-debate H and F measure position lean, not acceptance of a defended claim, so they are not comparable with the one-sided H and F. Only d' and accuracy compare across protocols, and those comparisons are exploratory.
- All comparisons beyond H1 to H3 are exploratory with no multiplicity correction. The Gemma c in critique-only (0.13) and its interval spanning zero suggest the lean is weaker for the weakest judge, but this was not tested.
