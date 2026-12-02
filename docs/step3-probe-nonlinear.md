# Step 3 non-linear probe of the frozen brain (2026-10-22): inconclusive

**Label: TAUGHT (Couzin teacher), diagnostic only, no brain weights trained.** Follows [the linear diagnostic](step3-diagnose-readout.md). Script `scripts/probe_nonlinear.py`; results `results/step3-probe-nonlinear.json`. Time 6.5 min, measured. Same data and split (5 fit groups, 1 early-stop, 1 test; 10 flies x 180 decisions each), pilot-4 brain setup (retina map, uniform signs).

## Results (held-out group; do-nothing error 0.0436)

| Features | Ridge corr | MLP corr (128 hidden) | MLP share explained |
|---|---:|---:|---:|
| Pixels, 8x16 pooled, 1 frame | 0.20 | 0.16 | 0.4% |
| Pixels, 8x16 pooled, 4 frames | 0.11 (overfit) | 0.26 | 5% |
| Brain motor states (708) | 0.22 | **0.07** | 0.9% |
| Brain, 4,000 random neurons | broken (error 290) | 0.15 | negative |

For scale, from the [learnability check](../results/step3-learnability-couzin.json): trained image network, full-resolution 4 frames, 8 training groups: correlation 0.62.

## What it shows

**Nothing decisive.** The probe's own bar is too low: an MLP on pooled pixels reaches only 0.26 with this little data, far from the image network's 0.62, so the data and readout here cannot show whether the brain carries the teacher's command in a non-linear form. The brain's motor states did no better than pixels with an MLP, and slightly worse (0.07 vs 0.16-0.26), which is weak evidence that the frozen random wiring does not make the needed features easier to read. Not enough to conclude.

Known problems: the 4,000-neuron ridge row still blows up (a few neurons almost never vary in training and then do in test; the scaling floor did not catch them); a single held-out group; one seed.

## Where this leaves the question "what's wrong?"

What the evidence supports:
1. The pixels reach the motor neurons (linear readout equals that of pixels; retina map gives a 6x stronger signal).
2. The needed feature is non-linear and motion-based (plain image networks: 4% from one frame, 37% from four frames with the Couzin teacher).
3. 300 steps of edge-gain training with a frozen readout produced output unrelated to the teacher in pilots 2-4, however the input map, signs or teacher were set.

What is not known: whether the brain's wiring can represent the needed feature at all, or whether training is just too weak or too short. More probing on small data will not settle it; training the real thing will.

## Proposed next step

Pilot 5: let the readout learn too (it is frozen random now), keeping the retina map, uniform signs and Couzin teacher, with more steps. About 40 min for the same 300 steps (estimate), or about 2-2.5 h for the street recipe's 1,200 steps at window 16 (estimate).
