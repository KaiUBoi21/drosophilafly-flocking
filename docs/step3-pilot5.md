# Step 3 pilot 5: trainable readout (2026-10-22/23)

**Status: gate failed. No imitation learned (held-out correlation 0.001), result essentially identical to pilot 4.** Label: **TAUGHT** (Couzin teacher), imitation only, no DAgger. Follows [pilot 4](step3-pilot4.md).

## What changed from pilot 4

Only the readout: a learnable gain on each of the 708 motor neurons (`--trainable-readout`, `FlockPolicy(trainable_readout=True)`, starts at 1, same learning rate as the edge gains). Retina map, uniform signs, Couzin teacher, seed, 300 steps, sweep (0.01 chosen) as before.

## Results (39 min, measured)

| | Pilot 4 | Pilot 5 |
|---|---:|---:|
| Held-out correlation (needed about 0.3) | 0.00004 | **0.001** |
| Held-out error (do-nothing 0.029) | 0.0850 | **0.0850** |
| Output spread (teacher 0.17) | 0.21 | 0.21 |
| Closed loop, seeing: polarization (chance 0.28) | 0.21 | **0.27** |
| Bumps / fly / min, seeing | 9.0 | 9.5 |

Couzin in the same run: polarization 0.997, 0 bumps. Blind student 0.15.

Readout gains moved little: from 0.85 to 1.12, mean change 0.02. Training loss per 50 steps (mean): 0.148, 0.095, 0.094, 0.089, 0.084, 0.090. It falls over the first 100 steps and is then **flat at about 0.085-0.09, three times the do-nothing loss (0.029)**.

## What it shows

- A learnable readout did not help. Together with pilots 2-4 (input map, input signs, teacher, readout all varied), the result does not depend on any of these.
- The flat loss matters most. It is not still falling slowly, so simply training 8 times longer on this setup is a poor bet. The plateau sits at what an output that is noisy (spread 0.21) and unrelated to the teacher (spread 0.17) would score: 0.21^2 + 0.17^2 is about 0.07 plus batch variation.
- The closed-loop change (0.21 to 0.27 polarization) is within what one layout and 30 seconds can show; it is chance-level.

## Hypothesis (untested)

The brain has 25 million trainable edge gains and Adam gives each one a step of about the learning rate however weak its gradient. If the per-parameter signal is very small against the noise (the brain's useful output is about 1e-7), the gains random-walk instead of learning. The street task worked with the same optimiser on much stronger signals. This would explain a loss that drops once (noise shrinking) and then plateaus.

## Proposed next step: overfit test (about 8 min, estimate)

Train on a single small fixed set (4 sequences) for about 100 steps with several learning rates, no held-out data. A working training path must drive the loss on a few examples well below the do-nothing level. If it cannot, the problem is optimisation (and the long run would not help); if it can, the problem is generalisation and the long run, DAgger and more data become reasonable. This replaces the 2-2.5 h long run as the next gate.

Files: `results/step3-pilot5.json`, `runs/step3-pilot5/`.
