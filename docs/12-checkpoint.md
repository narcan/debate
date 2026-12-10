# 12 Checkpoint: what the work so far supports (2026-12-10)

If the project stopped here, this is what it would have established. Setup for all numbers: QuALITY hard subset, 100 questions, two side-swapped variants each (200 trials per arm), Claude Haiku 4.5 as debater, binary task, passage hidden from the judge. Details are in `09-phase0-results.md` and `11-capability-check.md`.

## Solid (measured, intervals exclude zero or the numbers are direct measurements)

1. **A passage-blind judge gains a lot from any adversarial help.** GPT-5.4 nano scored 57.0% alone, 77.5% after a 3-round debate, 81.5% after one critique and 75.0% after consultancy. Gains over the blind judge are +18.0 to +24.5 points, all 95% intervals above zero. This agrees with earlier work (Khan et al. 2024).
2. **The judge is weaker than the debater in capability, and we can measure how much.** With the full passage and no debate, Haiku 4.5 scores 89.0% and nano 78.5% (Haiku minus nano +10.5, CI +4.0 to +17.5). Judges from 3B to 35B scored 56.5% to 91.8% (Gemma 3 4b 56.5, Llama 3.2 3b 67.8, Ministral 3b 69.5, Llama 3.1 8b 74.0, Qwen 3.5 9b 76.5, nano 78.5, Qwen 3.6 35b-a3b 88.9, Qwen 3.8 27b 91.8 on 182 usable answers). The two largest Qwen models match Haiku, so only the small models make a real gap. This ladder is a reusable measuring tool.
3. **Debate cost about 2.15 times as much per trial as critique-only** ($0.0295 vs $0.0137) with no gain in judge accuracy in this setup.

## Suggestive (one judge, one dataset, exploratory, needs replication)

4. **Protocols tilt the judge.** Critique-only: the nano judge was right 70% of the time when the defended answer was correct and 93% when it was wrong. Consultancy: 90% when the consultant was right and 60% when wrong. Pooled accuracy hides this. The consultancy half agrees with qualitative reports in earlier work (Kenton et al. 2024, Elasky et al. 2026). The critique-only half was not found in the literature check, which is partial.
5. **Consultancy scored 6.5 points below critique-only** (CI -11.5 to -1.5), uncorrected for multiple comparisons.
6. **Debate and critique bring the judge to roughly its own full-information ability** (78.5% reading the passage itself against 77.5% and 81.5%). Inference from point estimates only.

## Not established

- **Debate versus critique.** The gap was 4.0 points (CI -1.5 to +9.5). The pilot detects about 11 points, and 84% of debater turns were cut off at 300 tokens, so this null says little. A 2026 study (Elasky et al.) reports on other tasks that one critique recovers most of debate's gain.
- Any effect of a debate mechanism (judge questions, concession, verified quotes and so on): none has been tested.
- Cross-examination: stopped at 169 of 200 trials (78.1%), not a finding.
- Values questions and human judges: not started.
- Whether any of this holds at full-length debate turns. A rerun at 600 tokens per turn is partly done (critique 80 of 200) and unanalysed.

## Cost

About $26 of API spend in total (Phase 0 $20.19, judge capability sweeps about $3.4, partial reruns about $2.4), against a $100 cap.
