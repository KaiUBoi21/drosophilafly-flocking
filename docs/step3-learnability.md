# Step 3 learnability check: can a plain network learn the task from these pixels? (2026-10-19)

**Status: YES. The task is learnable from pixels, but only by networks that treat every direction alike.** Label: **TAUGHT** (Boids teacher), imitation only. Plain networks, not the fly brain. Follows [pilot 2](step3-pilot2.md).

## Why this check

In pilot 2 the fly brain learned nothing about the teacher's command (held-out correlation 0.01). Before spending hours training it longer, the question was whether *anything* can learn the teacher's command from these 32×64 views. If nothing could, the task or the view would need changing, not the fly brain.

## What was run

- **Data:** the exact demonstrations of the step-3 pilots (10 groups × 10 flies × 400 decisions, steering noise 0.15). Groups 0-6 train, group 7 picks the best epoch, groups 8-9 are the test (the same held-out groups as in the pilots).
- **Input:** the contrast eye (0 = plain background, 1 = solid fly), either the current frame or the last 4 frames (so motion is visible).
- **Models** (all trained with Adam, learning rate 0.001, 30 passes over the data):
  - linear and 40-unit dense network, one frame: the plain-network controls used in the car task;
  - 128-unit dense network, 4 frames;
  - small image network (convolutional, "CNN"), one frame and 4 frames: it applies the same small feature detectors at every position in the view, so a fly is recognised the same way wherever it appears.
  - Also scored: VisualMass, the hand-made pixel-only steering rule from step 1.
- Time: 80 s total, measured.

Script: `scripts/check_learnability.py`. Results: `results/step3-learnability.json`.

## Results (test groups 8-9; do-nothing error 0.094)

| Model | Test error | Correlation with teacher | Share of the teacher's variation explained |
|---|---:|---:|---:|
| **Fly brain, pilot 2** (for comparison) | 0.106 | 0.01 | none (worse than do-nothing) |
| VisualMass hand-made rule | n/a | 0.03 | n/a |
| linear, 1 frame | 0.091 | 0.21 | 3% |
| dense 40, 1 frame | 0.091 | 0.20 | 3% |
| dense 128, 4 frames | 0.057 | 0.63 | 39% |
| **image network, 1 frame** | **0.028** | **0.84** | **70%** |
| image network, 4 frames | 0.029 | 0.83 | 69% |

The image networks were still improving at the last pass (best epoch 29-30), so 70% is a floor, not a ceiling.

## What this shows

1. **The task can be learned from these pixels.** A small image network explains 70% of the teacher's steering from one frame, and does it on groups it never saw. Pixels alone carry enough about where the neighbours are (blob position and size) and, apparently, enough about which way they face (blob width) to predict most of what Boids does.
2. **How the pixels are wired in matters a lot.** The same pixels through a linear or small dense network explain only 3%. Those networks must learn "fly on the left" separately for every pixel, and a fly covers only 2.4% of the view, so they rarely get to learn any given pixel. The image network shares one detector across all positions, so every fly anywhere teaches it something.
3. **The hand-made VisualMass rule is not what Boids does** (correlation 0.03). That's expected: it has no alignment term and its own spacing preference. It's a reference, not a target.

## What it means for the fly brain

The fly brain's input today works like the dense networks, only worse: each of its 4,114 eye neurons (photoreceptors) reads **one random pixel** through a frozen random map, so neighbouring photoreceptors see unrelated parts of the view. That throws away the one property that made the image network work. A real fly's eye is the opposite: photoreceptors sit in an orderly grid of columns, and the optic lobe repeats the same circuit in every column, which is essentially what an image network does.

Read-only check of the data (2026-10-19): the photoreceptors themselves have no column coordinates in `nodes.feather`, but **3,937 of 4,114 (96%) connect most strongly to a neuron that does** (`assignedOlHex1/2`), giving **1,419 distinct columns across both eyes**. So photoreceptors could be placed on their real eye columns, and each could be fed the pixel that matches its column.

## Proposed next step

**A retinotopic eye map:** feed each photoreceptor the pixel at its real eye column's direction, instead of a random pixel. This replaces only the frozen input map. Wiring, training and readout stay as they are. Then repeat pilot 2 (about 40 min). Open design question: converting the column grid coordinates to viewing directions (which way is up and forward, left vs. right eye). This can be approximated from the grid layout; it doesn't need to be exact to keep neighbours together.

Fallback if that still doesn't learn: train longer (the car recipe's 1,200 steps at 16 decisions, about 2-2.5 hours, estimate).

For the scientific comparison later, the image network is now the "plain network" bar: the fly brain should be compared with it, and with a rewired brain trained identically.
