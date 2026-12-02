# Steps 12-13: gain 24, and controls for the gain-12 reservoir

**Label: TAUGHT flocking.** Teacher LocalBoids (20 mm view, alignment gain 12): our modification, not published. 10 flies, 400 decisions, 12 layouts (seeds 100-111). Frozen connectome + ridge readout + 4 DAgger rounds.

## Step 12: gain 24 (aborted)
Round 0: held-out corr 0.05, polarization 0.24, 75 bumps/fly/min. Round 1: corr 0.08, polarization 0.21, 22 bumps. Labels with that much alignment are too extreme for the brain features. Killed; do not retry. Log: `runs/step12-res-g24-aborted.log`.

## Step 13: controls (gain 12)
Same demos, same brain seed, same readout recipe; only the wiring (or DAgger layout seed) changes.

| Run | Held-out corr (round 0..4) | Final polarization, 12 layouts |
|---|---|---|
| Real wiring (step 10) | 0.47, 0.50, 0.50, 0.46, 0.42 | 0.52, sd 0.22, range 0.17-0.86 |
| **Rewired, DAgger seed 1** | 0.11, 0.13, 0.11, 0.05, 0.04 | **0.28, sd 0.14**, range 0.08-0.60 |
| Real, DAgger seed 2 | 0.47, 0.44, 0.50, 0.46, 0.45 | **0.53, sd 0.26**, range 0.17-0.86, largest group 0.56, bumps 1.1 |
| Rewired, DAgger seed 2 | 0.17, 0.16, 0.08, 0.06 | **0.23, sd 0.12**, range 0.06-0.42, largest group 0.29, bumps 5.1 |

Chance polarization is 0.28. The rewired brain is at chance and its features hardly predict the teacher (corr 0.04-0.13), so the gain-12 result depends on the real wiring's features, at least within this one setup.

## Summary
Real wiring: 0.52 and 0.53 (two DAgger layout seeds). Rewired wiring: 0.28 and 0.23. Chance 0.28. Held-out correlation also separates them (0.42-0.50 vs 0.04-0.17). Within this one setup the real wiring carries the signal; the rewired brain does not exceed chance. Real flocking (0.95+) is only reached by the plain image network.

## Caveats
- "Seed" only changes the DAgger layouts; demos (seed 1000) and brain (seed 123) are fixed. Repeats test layout luck, not independent training.
- The rewired control is two runs sharing demos and brain. The earlier gain-6 control had rewired above real (0.58 vs 0.35), so closed-loop numbers are noisy; the held-out correlation gap here is large and consistent over rounds, which is stronger evidence than polarization alone.
- Not yet run: blind-to-each-other and random-reservoir controls.
- Real flocking is 0.95+ (plain network); the fly brain at 0.52 is above chance but not reliable flocking.
