# Step 3 pilot 6: textbook Boids teacher, learning rate 0.03 (2026-10-23)

**Status: first imitation learned. Held-out correlation with the teacher 0.40 (pilots 2-5: 0.00-0.01); held-out error 0.385 vs do-nothing 0.442, so about 13% of the teacher's variation. Closed loop: not flocking yet.** Label: **TAUGHT** (textbook Reynolds Boids with Parker's constants, [teacher doc](step3-teacher-parker.md)), imitation only, no DAgger. Follows [pilot 5](step3-pilot5.md).

## What changed from pilot 4/5

1. Teacher: `ParkerBoids` instead of Couzin (labels spread 0.64, a third at full lock).
2. Learning rate sweep 0.03, 0.1 (before: 0.01, 0.004). 0.03 chosen.
3. Everything else as pilot 4: retinotopic eye map, uniform signs (+1), frozen random readout, real wiring, seed 123, 300 steps, window 8 x batch 4, same 10 groups x 10 flies x 400 decisions (groups 9-10 held out).

## Results (39 min, measured)

| | Pilot 4 (Couzin) | Pilot 6 (Parker Boids) | Plain image network, same teacher |
|---|---:|---:|---:|
| Held-out correlation (needed about 0.3) | 0.00 | **0.40** | 0.94 |
| Held-out error vs. do-nothing | 0.085 vs 0.029 | **0.385 vs 0.442** | 0.048 |
| Output spread vs. teacher | 0.21 vs 0.17 | 0.30 vs 0.66 | n/a |

Sweep (last 20 of 40 steps, same batches): no learning 0.533; lr 0.03: 0.392; lr 0.1: 0.398 (jumpy early: loss up to 1.8 at step 3). None pinned at full lock. Main run training loss (per 50 steps): 0.44, 0.42, 0.29, 0.31, 0.36, 0.28; do-nothing is 0.44.

## Closed loop (10 flies, 30 s, one starting layout)

| Run | Polarization (chance 0.28) | Largest group | Bumps / fly / min |
|---|---:|---:|---:|
| student, seeing | **0.35** | 0.29 | 0.0 |
| student, blind | 0.15 | 0.29 | 1.0 |
| Parker Boids, seeing | 0.96 | 1.00 | 0.0 |
| Parker Boids, blind | 0.15 | 0.29 | 10 |
| random walkers | 0.27 | 0.34 | 7 |

## What it shows

- **The fly connectome can learn part of a flocking teacher from pixels.** Held-out correlation 0.40 on groups it never saw, error below do-nothing, from the pilot-4 setup plus an easier teacher and a higher learning rate. This is the first time any pilot beat the do-nothing baseline on held-out groups.
- **It is a small part.** About 13% of the variation (r^2), against 89% for a plain image network. The output is weak (spread 0.30 vs the teacher's 0.66) and training loss is still falling slowly, so this is probably undertrained, but that is a guess.
- **No flocking yet.** Seeing flies are only slightly more polarized than chance (0.35 vs 0.28; random walkers 0.27), do not group (largest group 0.29), and mostly circle (steering mean -0.38, spread 0.10). The blind 0.15 is the known artifact: a blind fly receives no input, so all circle in sync. One layout and 30 s cannot separate 0.35 from chance.
- **What changed it:** not known which of the two changes (teacher or learning rate) mattered. Pilot 5's overfit test favoured the higher learning rate; the plain networks favour the easier teacher. Not separated.

## Next

Same recipe, longer: 1,200 steps at lr 0.03 (4 times pilot 6; about 80 min, estimate from the measured 4 s/step), then DAgger so the brain is trained on the situations it actually reaches (needed for the closed loop), then controls.
