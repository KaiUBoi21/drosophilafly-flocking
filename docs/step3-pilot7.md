# Step 3 pilot 7: pilot 6 trained 4 times longer (2026-10-23)

**Status: imitation improved (held-out correlation 0.40 -> 0.58, error 0.293 vs do-nothing 0.442, about 34% of the teacher's variation). Closed loop still not flocking (polarization 0.30 vs chance 0.28).** Label: **TAUGHT** (textbook Reynolds Boids with Parker's constants), imitation only, no DAgger. Follows [pilot 6](step3-pilot6.md).

## What changed from pilot 6

Only the length: 1,200 steps instead of 300 (window 8 x batch 4, lr 0.03). Same teacher, retinotopic contrast eye, uniform signs, frozen readout, real wiring, seed, same 10 groups x 10 flies x 400 decisions (groups 9-10 held out). No lr sweep (0.03 already chosen). Run: `scripts/run_step3_pilot.py --teacher parker --eye contrast --retina --signs ones --lr 0.03 --steps 1200 --name step3-pilot7`. Results: `results/step3-pilot7.json`, checkpoint `runs/step3-pilot7/` (600 MB).

## Results (90 min total, 79 min training, measured; estimate was 85-90 min)

| | Pilot 6 (300 steps) | Pilot 7 (1,200 steps) | Plain image network |
|---|---:|---:|---:|
| Held-out correlation | 0.40 | **0.58** | 0.94 |
| Held-out error (do-nothing 0.442) | 0.385 | **0.293** | 0.048 |
| Share of teacher variation explained (1 - error/do-nothing) | 13% | **34%** | 89% |
| Output spread vs teacher's 0.66 | 0.30 | 0.43 | n/a |

Training loss averaged per 200 steps: 0.43, 0.36, 0.33, 0.32, 0.28, 0.30 (single batches swing 0.10-0.75). Output rarely pinned at full lock (at most 12% of a batch).

## Closed loop (10 flies, 30 s, one starting layout)

| Run | Polarization (chance 0.28) | Largest group | Bumps / fly / min |
|---|---:|---:|---:|
| student, seeing | 0.30 | 0.35 | 1.5 |
| student, blind | 0.15 | 0.29 | 1.0 |
| Parker Boids, seeing | 0.96 | 1.00 | 0.0 |
| Parker Boids, blind | 0.15 | 0.29 | 10 |
| random walkers | 0.27 | 0.34 | 7 |

## What it shows

- **More training helped a lot on held-out groups**: correlation 0.40 to 0.58, explained variation 13% to 34%, loss still drifting down slowly. The connectome keeps learning with more steps; the earlier failures were at least partly undertraining.
- **Pass bar: half met.** Correlation is clearly above 0.40. Closed-loop polarization 0.30 is not "well above" chance 0.28 (random walkers 0.27); no grouping (largest group 0.35). **Not flocking.**
- **Why the loop is still off (interpretation, not tested):** the student steers with a mean bias (-0.23, spread 0.23), so flies mostly circle. Imitation on the teacher's own trajectories does not teach recovery from the student's own states; that is what DAgger is for. One layout and 30 s cannot separate 0.30 from chance either way.
- The blind 0.15 is the known artifact (no input, all circle in sync).
- Nothing here shows real wiring beats rewired wiring or a plain network; no such controls run yet.

## Next

Build DAgger for flocking (collect student-driven groups with teacher labels, retrain from this checkpoint), then controls: blind, rewired brain, plain network, random walkers.
