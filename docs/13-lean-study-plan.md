# 13 Lean study: analysis plan (written 2026-12-10, before any data from this study)

## Question
Do protocols tilt weak judges, and does the tilt and the judge's ability to tell right from wrong change with judge strength? Motivation: in the pilot (`09-phase0-results.md`) the nano judge was right 70% of the time when the critic-tested answer was correct and 93% when it was wrong; under consultancy 90% and 60%.

## Design
- Debater: Claude Haiku 4.5, temperature 0.7, **600 tokens per turn** (the pilot's 300-token cap cut off 84% of standard debate turns).
- Same 100 QuALITY hard-subset questions (seed 0), 2 variants each, 200 trials per arm.
- Protocols: critique-only (1 round), consultancy (3 rounds), standard debate (3 rounds), plus a blind condition per judge. Transcripts are generated once, with the nano judge in the loop as in the pilot.
- Judge ladder, re-judging the same saved transcripts with the same judge prompt (`scripts/rejudge.py`): Gemma 3 4b, Llama 3.2 3b, Ministral 3b, Llama 3.1 8b, Qwen 3.5 9b, GPT-5.4 nano, Qwen 3.6 35b-a3b, Qwen 3.8 27b. Judge capability is each model's accuracy with the passage and no debate (`11-capability-check.md`).
- Invalid verdicts are reported per judge and arm and counted as errors in accuracy but excluded from the lean measures.

## Measures
- **One-sided protocols (critique-only, consultancy):** "accept" means the judge's verdict equals the defended answer. Hit rate H is accept rate when the defended answer is correct (variant 0). False-alarm rate F is accept rate when it is wrong (variant 1). Discrimination d' = z(H) - z(F). Criterion c = -(z(H) + z(F)) / 2 (higher c means more skeptical). Rates use a +0.5 count correction.
- **Standard debate:** the same measures with "accept" meaning the judge answers A, H being the rate when the correct answer is A and F when it is B (position lean).
- Intervals: bootstrap over questions, 10,000 resamples, seed 0, 95% percentile.
- Also reported: accuracy per arm, blind accuracy per judge, share of debater turns that hit the token cap.

## Pre-registered hypotheses and decision rule
- **H1 (replication):** for the nano judge, c(critique-only) minus c(consultancy) is above zero with a 95% interval excluding zero.
- **H2 (generality):** the same sign of that difference in at least 6 of the 8 judges.
- **H3 (strength):** Spearman correlation between judge capability and d' across the 8 judges, reported per protocol with a bootstrap interval; counted as supported if rho is at least 0.7 in at least one protocol.
- **Continue (write a full post, then consider fixing the lean):** H1 and H2 hold.
- **Partial (report as judge-specific, do not extend):** H1 holds and H2 fails.
- **Stop (short null write-up):** H1 fails and fewer than 4 of 8 judges show the sign.
- Any other combination: report as it stands and ask. All other comparisons are exploratory with no multiplicity correction.

## Budget and rules
Additional compute cap $25 (expected about $16 to $19). Do not change prompts or protocols after data arrive. Deviations are logged in the results file. Raw transcripts stay out of the public repo (samples only).
