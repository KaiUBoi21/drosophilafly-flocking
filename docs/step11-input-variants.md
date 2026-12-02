# Step 11: can a different input front-end raise the offline ceiling?

**Label: TAUGHT flocking** (teacher: LocalBoids, 20 mm view, alignment gain 6; our modification, not published).

## What was tested
Offline only (no closed-loop runs): record features from the frozen connectome on teacher demonstrations, fit a ridge readout, score Pearson correlation with the teacher's steering on held-out groups. Setup: 4 training groups, 2 test groups, last 2 decisions as features. Baseline (contrast eye, input gain 1, ridge lambda 1) = **0.577**.

| Variant | Held-out corr |
|---|---|
| Baseline, gain 1 | 0.577 |
| Input gain 0.3 | 0.571 (lambda 3) |
| Input gain 20 | 0.447 |
| Input gain 300 | 0.430 |
| Motion drive, 3 frames (temporal difference) | 0.46 |
| Motion drive, 10 frames | 0.48 |
| Random signs | 0.583 |

None helps. About 0.58 looks like a robust ceiling for frozen brain + linear readout.

## Learning curve (how much data)
Test correlation for 1 / 2 / 4 / 6 / 8 training groups: 0.204 / 0.492 / 0.553 / 0.567 / 0.579. Train correlation is about 0.65, close to test. The model is **underfit by information, not by data**: more demonstrations will not help much.

## Earlier offline results (see step 7)
MLP readout 0.585-0.588 vs ridge 0.579; more delays and more neurons (8,708 vs 2,208) give no gain; raw contrast pixels (4 frames) with ridge give 0.48.

## Takeaway
The limit is the information the frozen wiring passes on, not the readout, the input gain or the amount of data. Further gains would need changing the brain itself (training the weights) or the teacher.

Scripts: `scripts/input_variants.py`, `scripts/run_input_variants.sh`, `scripts/learning_curve.py`, `scripts/gain_test.py`.
