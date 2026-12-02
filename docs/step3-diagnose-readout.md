# Step 3 diagnostic: does the untrained fly brain carry the teacher's command? (2026-10-22)

**Label: TAUGHT (Couzin teacher), diagnostic only. No brain weights were trained.** Script: `scripts/diagnose_readout.py`; results: `results/step3-diagnose-readout.json` (brain rows) and the pixel row below.

## Method

Run the frozen, untrained brain over Couzin-teacher demonstrations (7 groups x 10 flies x 200 decisions; first 20 discarded; groups 0-4 fit, 5 picks the ridge strength, 6 tests). Fit a linear readout (ridge regression) from the brain's 708 motor-neuron states to the teacher's command and score it on the held-out group. Same fit on pooled raw pixels as a reference. Held-out do-nothing error is 0.0436.

## Results (held-out group)

| Features | Correlation | Share explained (R^2) |
|---|---:|---:|
| Pixels, 8x16 pooled, 1 frame | 0.20 | 3.6% |
| Brain motor states, retina map + uniform signs (pilot 4 setup) | 0.22 | 3.1% |
| Brain motor states, random map (pilots 1-2 setup) | 0.17 | 2.7% |
| (for scale) image network, 4 frames, trained | 0.62 | 37% |

Size of the brain's motor-state variation over time: 1.4e-7 with the retina map vs. 2.3e-8 with the random map, so the retinotopic map makes the visual signal about 6 times larger at the motor neurons.

## Caveats

- One held-out group (10 flies, 180 decisions), one seed. Correlations of 0.17 vs 0.22 are not distinguishable.
- My first version of the script divided by near-zero spread for rarely-active features and gave nonsense for the pixel and 4,000-random-neuron rows. I fixed the pixel row (above); the 4-frame pixel row is still unreliable (error far above do-nothing, an overfit), and the 4,000-neuron row was **not rerun** (needs about 6 min of brain forward passes per setup). The motor-neuron rows were computed with the earlier scaling; all their features varied, so I expect them to hold, but have not rerun them.

## What it shows

1. **The information is not lost in the brain.** A linear readout of the motor neurons recovers about as much as a linear readout of the raw pixels (both about 0.2). The pixels do get through the wiring.
2. **But a linear look at either is weak (about 3%).** The plain image network gets 37% only by combining pixels non-linearly across space and over several frames (who is where, and which way they are moving). A frozen random readout of the brain can't do that, and nothing in the 300-step pilots made the brain do it.
3. **So the problem is not the input map, signs or teacher** (already varied in pilots 2-4). It is that the brain has to learn a non-linear, motion-sensitive feature from only its edge gains, through a signal of about 1e-7 on a background near 1e-7, within 300 steps, and the loss path rewards shrinking the output instead.

This is an interpretation of one diagnostic, not a proven cause.

## Proposed next steps (pick one, or both in order)

- **A. Non-linear probe, about 12 min (estimate; brain forward passes dominate):** cache the frozen brain's states and fit a small non-linear readout (MLP) to the teacher's command, plus rerun the 4,000-neuron and motor rows with the fixed scaling. If an MLP on the brain's states reaches about the image network's 0.6, the information is there and a trainable (non-linear) readout is the fix. If not, the wiring is discarding motion or position detail.
- **B. Trainable readout and longer training, about 40 min per pilot (estimate):** let the motor-to-steering readout learn (it is frozen now) alongside the edge gains, with the same Couzin teacher and retinotopic map.
