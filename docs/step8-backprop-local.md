# Step 8: backprop + DAgger on the LocalBoids teacher (2026-10-27, overnight)

**Status: failed to learn. Fly brain does not flock.** Label: **TAUGHT** (`LocalBoids`: local view, alignment gain 6; ours, not published).

## Why this run
The training recipe of the fly-self-driving project (fly-self-driving.kylon.app/training-recipe) says behaviour cloning alone gave 12/20 streets and DAgger took it to 20/20; we have the same two stages. Their differences from ours: raw pixels with random signs (we need the contrast eye), window 16 (we used 8, time), lr 0.04 (we used 0.03). We reran pilot 7's recipe unchanged except the teacher (`scripts/run_step8.sh`; 1,200 steps, then 3 DAgger rounds of 400 steps, teacher share 0.5/0.25/0).

## Results (measured; pilot 90 min, DAgger about 2 h)
- Pilot: held-out correlation **0.10** (error 0.586), vs 0.58 with ParkerBoids in pilot 7 and 0.58 for the frozen reservoir on this same teacher. Closed loop polarization 0.24 (chance 0.28), clumped, 7.5 bumps/fly/min.
- DAgger rounds 0-3 held-out correlation: 0.10, 0.12, 0.11, 0.11; polarization (3 layouts): 0.35, 0.27, 0.27, 0.31; largest group 0.35-0.43.
- Training loss stayed about 0.27-0.33 (labels have sd 0.46-0.72, so these labels are harder than Parker's).

## What it shows
- The strong-alignment teacher is much harder for gradient training of the brain than ParkerBoids, although a plain CNN (0.85) and a frozen-brain linear readout (0.58) both handle it. So the brain is not information-limited (a readout gets 0.58), but backprop through the 25M edge gains did not find it in 1,200 steps; one seed, window 8.
- Adding DAgger did not help because the base policy was too weak to give useful states.

## Candidates
Warm-start from the ridge readout idea (train only a readout on the brain, then fine-tune); window 16 and lr 0.04 as in the recipe; ParkerBoids with a moderate alignment gain (e.g. 2-3) as an intermediate teacher that the brain can learn and that may flock; supervised neuron selection for the reservoir.
