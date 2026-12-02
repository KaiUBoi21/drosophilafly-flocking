# Step 9-10: why the brain reads some of the teacher, and a reservoir run with alignment gain 12 (2026-10-27)

**Status: frozen fly brain + linear readout + DAgger reaches closed-loop polarization 0.52 over 12 layouts (chance 0.28): above chance, not reliable flocking.** Label: **TAUGHT**. Teacher: `LocalBoids` with alignment gain 12 (ours; Parker's constants with a local 20 mm view and 12x alignment). One seed, **no rewired-wiring control** (did not fit the time), so nothing is said about whether the real wiring matters.

## Step 9 diagnostics (offline, cached brain features)
- Many more neurons do not help: 8,708 recorded neurons 0.56 vs 2,208 neurons 0.55 held-out correlation (K=1, 4 train / 2 test groups; `scripts/more_neurons*.py`).
- **Which part of the command the brain readout can read** (gain-6 teacher, `scripts/reservoir_components.py`): alignment-only part 0.63, cohesion+separation part 0.45, whole command 0.58. The brain features carry alignment better than cohesion/separation, which motivated a teacher with more alignment.

## Step 10: reservoir + DAgger, gain 12 (`runs/step10-res-g12.log`, `results/step10-res-g12.json`; about 2 h)
Held-out correlation by round 0-4: 0.47, 0.50, 0.50, 0.46, 0.42 (gain 6 gave 0.58; the gain-12 labels are harder to read overall).
Closed-loop polarization (3 layouts per round, noisy) rounds 0-3: 0.42, 0.45, 0.66, 0.51.
Round 4, **12 layouts: polarization mean 0.52, sd 0.22 across layouts (range 0.17-0.86), largest group 0.50, bumps 1.25 per fly per minute.** Standard error about 0.06, so clearly above chance (0.28), far below the teacher (0.99) and the plain network (0.93-0.97).
Comparison, same protocol: gain 6, measured wiring 0.35 (sd 0.07); gain 6, rewired 0.58 (sd 0.21); a single-seed difference of this size is within noise.

## What it shows
- The best fly-brain closed-loop alignment so far, but the policy aligns in some layouts and not others and the held-out correlation drifted down with more DAgger rounds. Not a flocking claim.
- Not yet shown: that it is the wiring (needs the rewired and random-reservoir controls on the same teacher, several seeds).

## Next
Rewired and random-ESN controls at gain 12 with 2-3 seeds (about 100 min each); more layouts per score; train the readout on both state and the teacher's alignment/cohesion parts separately; fine-tune from the ridge solution.
