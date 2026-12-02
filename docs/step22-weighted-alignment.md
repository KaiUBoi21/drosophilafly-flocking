# Step 22: weighting the alignment part of the loss

**Label: TAUGHT flocking.** Teacher: LocalBoids, 20 mm view, alignment gain 12 (our modification, not published). 10 flies, 400 decisions, 12 layouts (seeds 100-111).

## Why
Squared-error imitation barely rewards the small alignment part of the steering command. Earlier fixes changed the teacher (gain 6, 12). This step changes the *loss* instead: weight each training decision more when its steering command is large.

## Offline (cached frozen-brain features, gain-6 demos, 8 train / 2 test groups)
| Method | Held-out corr |
|---|---|
| Plain ridge (reference) | 0.579 |
| Separate ridge for alignment part and cohesion+separation part, recombined (alpha 1 to 3) | 0.58 at best, falls with alpha |
| Per-sample weights from the true alignment part, 1 + c*abs(align)/sd | 0.61 (c=10), 0.62 (c=30-100, lambda 10-30) |
| Per-sample weights from label size only (what the closed loop can compute), c=30 | 0.60 |
Weights this strong with too little regularization collapse (corr near 0 at lambda 3-10, c>=30): needs lambda >= 10.

## Closed loop (`scripts/run_step5_reservoir.py --label-weight 30`, gain 12, DAgger seed 2, 4 rounds, 12 final layouts)
The weight used is the label-size proxy (`--label-weight`; weighted ridge in `Readout.fit_prepare`).

| Run | Held-out corr (last round) | Polarization, 12 layouts | Largest group |
|---|---|---|---|
| Real wiring, weighted | 0.40 | **0.77** (sd 0.12, range 0.50-0.93) | 0.69 |
| Rewired, weighted | 0.25 | 0.58 (sd 0.14, range 0.36-0.85) | 0.46 |
| Blind (real readout, cannot see others) | n/a | 0.23 (sd 0.15) | n/a |
| Real wiring, unweighted (step 13, same seed) | 0.44-0.50 | 0.53 (sd 0.26) | 0.56 |
| Rewired, unweighted (step 13) | 0.06-0.17 | 0.23-0.28 | n/a |
Chance 0.28. Real minus rewired, paired by layout: +0.19, sd of differences 0.175, standard error 0.05, real higher on 10 of 12 layouts.

Round-by-round real wiring: corr 0.46 / 0.47 / 0.47 / 0.43 / 0.40; polarization on only 3 layouts swung 0.22-0.46 before the 12-layout final, so 3-layout numbers are not reliable.

## What it shows
- The seeing-others dependence is real: blind falls to chance.
- Weighting raised polarization for both wirings (real 0.53 to 0.77, rewired 0.23-0.28 to 0.58). The weighting is doing a lot of the work.
- Real wiring beats rewired by about 0.19 (about 4 standard errors, one seed), the first time the real wiring clearly beats rewired at this teacher.

## Caveats (important)
- One run each, one DAgger seed. Earlier repeats moved results by 0.1 or more; the weighted result needs a repeat (`--seed 3`) before it is trusted.
- Held-out correlation is lower (0.40) than unweighted while polarization is higher: the weighted model fits the large (alignment-bearing) commands better and the rest worse.
- Lambda was chosen by validation error and differed: 100 (real) vs 100000 (rewired, heavy shrinkage). The comparison is not matched on regularization; a rewired run at lambda 100 would be fairer.
- Weight is a proxy (label size), not the true alignment part (which gave a bigger offline gain).
- Taught, modified teacher, 10 flies, one layout set. Not a strict-goal result.
- The plain CNN still flocks more (0.93-0.97).

Scripts: `scripts/align_weighted_offline.py`, `align_sampleweight_offline.py`, `align_sampleweight_proxy.py`, `run_step22_controls.sh`. Results: `results/step22-res-g12-w30.json`, `-shuf.json`, `blind-step22-res-g12-w30.json`.
