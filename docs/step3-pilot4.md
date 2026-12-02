# Step 3 pilot 4: Couzin teacher, retinotopic eye, uniform input signs (2026-10-22)

**Status: no imitation learned. Held-out correlation 0.00, held-out error 0.085 against a do-nothing 0.029.** Label: **TAUGHT** (Couzin 2002 teacher, see [step3-teacher.md](step3-teacher.md)), imitation only, no DAgger. Follows [pilot 3](step3-pilot3.md).

## What changed from pilot 3

1. Teacher: Couzin et al. 2002 zonal model instead of our own Boids (labels now at most 0.28 of full lock, spread 0.17).
2. All photoreceptors excite (`--signs ones`) instead of random +-1, so the retinotopic map is not cancelled by random signs.
3. Same retinotopic eye map, contrast eye, seed, wiring, windows, 300 steps, sweep (0.01 chosen).

Plain-network bar on the same labels ([learnability, Couzin](../results/step3-learnability-couzin.json)): image network on 4 frames, correlation 0.62 (37% of variation); on 1 frame 0.28.

## Results (40 min, measured)

| | Pilot 3 | Pilot 4 |
|---|---:|---:|
| Held-out correlation (needed about 0.3) | -0.002 | **0.00** |
| Held-out error vs. do-nothing | 0.194 vs 0.094 | **0.085 vs 0.029** |
| Output spread vs. teacher | 0.32 vs 0.31 | 0.21 vs 0.17 |
| Sweep late loss, lr 0.01 vs. no learning | 0.264 vs 0.490 | 0.095 vs 0.272 |
| Closed loop, seeing: polarization (chance 0.28) | 0.25 | **0.21** |
| Bumps / fly / min, seeing | 18.5 | 9.0 |

Couzin teacher in the same run: polarization 0.997, largest group 0.99, 0 bumps. Blind student 0.15; random walkers 0.27.

## What it shows

- The same pattern as pilots 2 and 3: training is stable and the loss falls, but only because the output gets smaller; the steering is unrelated to the teacher's (correlation 0.00). Every training loss (about 0.08-0.14) stayed well above the do-nothing level (0.029).
- Three changes now have not helped: the input map (pilot 3), the input signs, and the teacher. The brain's steering does change with what it sees (blind flies have spread 0.0, seeing 0.26), so the pixels do reach the output, but as an unrelated function of the view.
- The closed loop is below chance for alignment and circles (mean steering -0.31).
- One run each, one seed. This does not show the connectome cannot learn it.

## Likely cause (untested)

Input map, signs and teacher have each been varied without effect, so the bottleneck is probably downstream: the readout is a frozen random weighting of motor neurons, only edge gains train, and the signal is about 1e-8 on a constant background. 300 steps may also be too few.

## Proposed next step: a diagnostic, not another pilot

Freeze the untrained brain and fit a linear readout (ridge regression) from its motor-neuron states to the teacher's command on training groups; score on the held-out groups. A few minutes, no training of the brain. If the held-out correlation is clearly above 0, the brain carries teacher information and the problem is the frozen readout/optimisation (fix: trainable readout or longer training). If it is about 0, the information is lost inside the wiring/input and we should look at the input path again.

Files: `results/step3-pilot4.json`, `runs/step3-pilot4/`.
