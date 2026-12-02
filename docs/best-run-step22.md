# Best run so far: frozen fly connectome + weighted alignment (step 22)

**Label: TAUGHT flocking.** Teacher uses true positions; the fly sees only pixels. The teacher is our own modification (not published). One DAgger seed; treat as a strong lead, not a settled result.

Video: `videos/step22-weighted-real-layout100.mp4` (layout 100, polarization 0.93: one of the best layouts, not typical).
Files: `results/step22-res-g12-w30.json`, `runs/step22-res-g12-w30/` (readout.npz, loop-round4.npz), `runs/step22-res-g12-w30.log`.
Command: `scripts/run_step5_reservoir.py --teacher local --align-gain 12 --graph measured --rounds 4 --seed 2 --label-weight 30 --final-seeds 100,...,111 --name step22-res-g12-w30 --device mps`

## Result (10 flies, 400 decisions, 12 layouts = seeds 100-111; chance 0.28)
| Run | Polarization | Held-out corr | Largest group |
|---|---|---|---|
| **Real wiring, weighted** | **0.77** (sd 0.12, range 0.50-0.93) | 0.40 | 0.69 |
| Rewired, weighted | 0.58 (sd 0.14, range 0.36-0.85) | 0.25 | 0.46 |
| Blind (same readout, cannot see others) | 0.23 (sd 0.15) | n/a | n/a |
| Real wiring, unweighted (step 13, same seed) | 0.53 (sd 0.26) | 0.44-0.50 | 0.56 |
| Rewired, unweighted (step 13) | 0.23-0.28 | 0.06-0.17 | n/a |
Real minus rewired, paired by layout: +0.19 (sd of differences 0.175, standard error 0.05); real higher on 10 of 12 layouts.

## The teacher: `LocalBoids` (ours)
- Reynolds-style rules with Parker's constants, using TRUE positions (the fly never sees them).
- Our two changes: cohesion and alignment use only neighbours within 20 mm (8 body lengths); alignment gain 12 on Parker's 1/8 (at the textbook strength the alignment part of the command is so small that squared-error imitation ignores it).
- Separation radius 1.6 body lengths; cohesion = mean neighbour offset / 100. Constant speed: only the direction of the new velocity is used, turn limited to the maximum turn rate.

## How the fly brain learned it
- Frozen connectome (165k neurons, weights untrained); brain seed 123, contrast eye, retina map, 64x32 panorama, pixels only.
- Features: 708 motor neurons + the 1,500 highest-variance interior neurons (2,208), last 4 decisions; first 20 decisions after a reset dropped while the brain settles.
- Readout: one closed-form ridge fit, lambda 100 (chosen on validation error).
- Demonstrations: 10 groups of 10 flies, 400 decisions (seeds 1000-1009); actions have 0.15 noise for variety, teacher labels are clean.
- DAgger: 4 rounds, teacher in control 50% / 25% / 0% / 0%; the fly's own states are relabelled by the teacher each round. DAgger layout seed 2 (start seed 25000).
- Test: 12 layouts, seeds 100-111.

## The new ingredient: weighting
Each decision is weighted 1 + 30 x (|command| / sd), so large steering commands (where alignment matters) count more. This is a proxy for the true alignment part, which gave a bigger offline gain (below).

Offline (cached features, gain-6 demos, 8 train / 2 test groups): plain ridge 0.579; separate alignment and cohesion+separation readouts, recombined: no gain (0.58); weights from the true alignment part: 0.61-0.62; weights from label size (used here): 0.60. Strong weights need lambda >= 10 or the fit collapses.

## What probably made it good (not each tested separately)
1. Teacher fix (gain 12, 20 mm view): alignment becomes visible in the command.
2. DAgger: learns from the fly's own mistakes.
3. Weighting: the largest single measured change (real 0.53 to 0.77, rewired 0.25 to 0.58).
4. Real wiring: +0.19 over rewired; blind falls to chance, so flies do use what they see.

## Caveats
- ONE DAgger seed; earlier repeats moved results by 0.1 or more. Repeat with `--seed 3` before relying on it.
- Weighting helps both wirings, so it explains much of the gain; the wiring's own share is the 0.19.
- Lambda was chosen by validation and differed: 100 (real) vs 100,000 (rewired, heavy shrinkage); not a matched comparison.
- Layout varies a lot (0.50-0.93); the video layout is one of the best.
- Held-out correlation fell to 0.40 while flocking improved: correlation alone does not predict flocking.
- Weight is a proxy, not the true alignment part. Taught flocking, modified teacher, 10 flies, one layout set. Not a strict-goal result. A plain CNN still flocks more (0.93-0.97).

Details and the control runs: `docs/step22-weighted-alignment.md`.

**Update 2026-11-01:** repeated with DAgger seeds 3 and 4 (0.71, 0.78; mean 0.75) and a lambda-matched rewired control (0.605). See `docs/step23-repeats.md`. The wiring's share is about +0.15, smaller than the +0.19 quoted above, which used an unmatched lambda.
