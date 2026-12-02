# Step 3 pilot 3: retinotopic eye map (2026-10-22)

**Status: no imitation learned. Held-out correlation with the teacher is -0.002, and the held-out error (0.194) is worse than doing nothing (0.094) and worse than pilot 2 (0.106).** Label: **TAUGHT** (Boids teacher), imitation only, no DAgger. Follows [pilot 2](step3-pilot2.md) and the [learnability check](step3-learnability.md).

## What changed from pilot 2

Only the frozen input map. Each photoreceptor now reads the pixel at its real eye column instead of a random pixel (`flocking/retina.py`, `--retina`). Everything else is identical: demonstrations, held-out groups, seed 123, real wiring, contrast eye, sweep, 300 steps at window 8 x batch 4, closed loop.

How the map was made: a photoreceptor takes the column of the neuron it connects to most strongly, since photoreceptors have no coordinates of their own. 3,971 of 4,114 were placed; the rest keep their random pixel. Each eye's columns were put on a hexagonal grid and stretched over that eye's half of the view. Measured checks: all left-eye neurons land in the left half of the view and all right-eye neurons in the right half; lattice-adjacent columns land about 1 pixel apart (random map: about 25); 1,270 of 2,048 pixels are covered.

Assumed, not in the data: the eye's long axis is front-to-back, the short axis bottom-to-top, and the signs of both are a guess. The photoreceptors' random excite/inhibit signs were kept.

## Results (time 40 min, measured)

| | Pilot 2 | Pilot 3 (retina) |
|---|---:|---:|
| Sweep, lr 0.01 late loss vs. no learning | 0.200 vs. 0.384 | 0.264 vs. 0.490 |
| Training loss, last steps (do-nothing 0.125) | about 0.13 | about 0.2, still swinging |
| Held-out error (do-nothing 0.094) | 0.106 | **0.194** |
| Held-out correlation with teacher (needed about 0.3) | 0.01 | **-0.002** |
| Output spread (teacher 0.31) | 0.11 | 0.32 |
| Closed loop, seeing: polarization (chance 0.28) | 0.28 | 0.25 |
| Bumps / fly / min, seeing | 2.0 | 18.5 |

Boids in the same run: polarization 0.99, no bumps. Random walkers: 0.27, 7 bumps. Blind student: 0.15, no bumps.

## What it shows

- Training is stable (no pinning) and the loss falls against the no-learning run in the sweep, as before, but the final brain steers about as widely as the teacher without any relation to it. That is why the error is high: noise of that size adds its own error. Pilot 2 lowered its error by going quiet; this one did not.
- In the closed loop, seeing flies bump 18.5 times per fly per minute, more than random walkers. Blind flies circle in sync and never bump (same artifact as pilot 2). The seeing student is at chance for alignment.
- **The retinotopic map did not rescue learning.** This is one run, one seed, one orientation guess, 300 steps. It does not show the retina idea is wrong; it shows this version of it was not enough.

## Possible reasons (untested)

1. The orientation guess is wrong (flipped front/back or up/down). The code has flip options.
2. The random excite/inhibit signs cancel the local structure the map preserves.
3. The real problem is further in: the readout is a frozen random weighting of motor neurons, and only edge gains learn. The image network learns its detectors and readout; here neither can.
4. Too little training (300 steps is under one pass over the data).

## Proposed next step

Cheapest informative test first: set all photoreceptor signs to +1 (reason 2), then flipped orientations (reason 1), each a 40-minute pilot. If none learns, the bottleneck is likely the frozen readout and the 2-3% of pixels carrying a fly, and the fallback is the long run (1,200 steps at window 16, about 2-2.5 hours, estimate).

Files: `results/step3-pilot3.json`, `runs/step3-pilot3/`.
