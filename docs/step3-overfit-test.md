# Step 3 overfit test: can the training path fit a few fixed examples? (2026-10-23)

**Label: TAUGHT (Couzin teacher), diagnostic only.** Script `scripts/overfit_test.py`; results `results/step3-overfit-test.json`. Follows [pilot 5](step3-pilot5.md). Time 8.5 min, measured.

## Method

Pilot-4 brain setup (retina map, uniform signs, frozen readout). Four fixed windows (4 flies x 24 decisions, last 8 scored), the same every step, no held-out data. 40 steps at each of three learning rates, each from the same untrained brain. A working training path must get below the do-nothing loss on these 32 targets, which is 0.0177.

## Results (mean loss; do-nothing 0.0177)

| Learning rate | First 5 steps | Steps 16-25 | Last 5 steps | Lowest single step |
|---|---:|---:|---:|---:|
| 0.003 | 0.241 | 0.189 | 0.119 | 0.086 |
| 0.01 (used in pilots 2-5) | 0.217 | 0.095 | 0.053 | 0.015 |
| 0.03 | 0.235 | 0.066 | **0.035** | **0.013** |

No run pinned at full lock.

## What it shows

- **The training path works.** On a few fixed examples the loss falls by about 7 times in 40 steps and a single step dips below do-nothing (0.013 vs 0.0177). The brain can be fitted; the hypothesis that the 25 million gains just random-walk is **not** supported.
- **It is not yet a clean overfit.** The last-5 mean (0.035) is still twice the do-nothing level, and the curves are still falling at step 40. Four windows and 40 steps is a short test.
- **The learning rate was too low in the pilots.** Larger is clearly better here: 0.03 beats 0.01 beats 0.003 at every stage. Pilots 2-5 used 0.01 because their sweep only tried 0.01 and 0.004 (pilot 1's 0.04 pinned, but that was with the old raw eye). The street driver used 0.04.
- **Limit of this test:** memorising 32 numbers does not show that the brain generalises to new groups.

## Proposed next step: pilot 6

Pilot-4 setup (retina map, uniform signs, Couzin teacher, frozen readout) with a sweep of `0.03,0.1` instead of `0.01,0.004`, then 300 steps at the chosen rate. About 45 min (estimate: pilot 4 took 40 min and the sweep has one more rate). Same pass bar: held-out correlation about 0.3 or more, error below do-nothing 0.029.
