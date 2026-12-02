# Steps 14-17: trying to push held-out correlation above 0.58 (night of 28-29 Oct)

**Label: TAUGHT flocking**, LocalBoids teacher (our modification). Goal from the user: get correlation up. Result: **nothing beat the 0.58 ceiling of the frozen brain**; here is what was tried and why.

## Where the information is
Ridge on only the 708 motor neurons: corr 0.27-0.29 (K=1 or 4 decisions). Ridge on 2,208 neurons (708 motor + 1,500 highest-variance interior): 0.58. So the useful signal sits in interior neurons, not at the motor output. This explains why every backprop run that reads the 708 motor neurons through a tiny decoder learns little.

## Step 14: HYBRID, trainable conv front-end + frozen connectome + trainable motor-neuron gain, from scratch
(`flocking/hybrid.py`, `scripts/run_step14_hybrid.py`.) Smoke test, 60 steps (about 7 s/step, 3x slower than the pure brain): held-out corr 0.003, MSE 0.96 (worse than do-nothing 0.44). Not learning; stopped. (A per-step host sync in the first version made the pre-training score take about 20 min; fixed.)

## Step 16: HYBRID, front-end trained through the brain, readout = the ridge fit on 2,208 neurons (starts at 0.48 with K=1)
`scripts/run_step16_featurehybrid.py`, held-out group 8 only.
| setting | corr at 0 steps | after 100-150 steps |
|---|---|---|
| conv lr 0.003, readout lr 0.0003 | 0.480 | 0.372 (150 steps) |
| conv lr 0.0005, readout frozen | 0.480 | 0.464 (100 steps) |
Training through the brain made it worse, not better. About 9 s/step, so only short runs fit. Stopped.

## Step 15: offline, image network next to the brain (HYBRID, not a fly brain)
CNN on 4 contrast frames, held-out corr: pixels only **0.80, 0.80**; plus brain prediction 0.81, 0.79; plus shuffled brain prediction 0.82, 0.80. The brain adds nothing; the CNN does everything. Also ridge on brain features + pooled pixels: 0.586 (brain alone 0.58). Conclusion: a plain nonlinear image network reaches 0.80 on the same labels, the frozen brain + linear readout 0.58, and mixing them gives the CNN's number, so such a hybrid says nothing about the connectome.

## Step 17: a second copy of the brain (image mirrored left-right, so a different eye map), features concatenated
Alone: base 0.579 (lambda 10), mirrored 0.577. Concatenated: 0.600 at lambda 3 but 0.528 at lambda 10, 0.579 at 30: within noise. Recording took 41 min. No real gain.

## Takeaway
About 0.58-0.60 is the ceiling for a frozen connectome with a linear readout, however the input, readout, delays, neurons or copies are changed (steps 7, 11, 17). Training through the connectome (steps 8, 14, 16) did not beat it in these budgets. Closed-loop polarization 0.52 (gain 12, real wiring; 0.28/0.23 rewired) is the connectome result to carry.

## Step 18 (running at time of writing)
Reservoir + DAgger at alignment gain 16 (between 12 and the failed 24). See debrief for the result.

## Step 18 result: gain 16 fails (stopped after round 1 at 06:45)
Reservoir + DAgger, LocalBoids alignment gain 16, real wiring. Feature recording took 38 min (machine slower than earlier nights). Round 0: held-out corr 0.07, polarization 0.24 (3 layouts), largest group 0.47, 6.8 bumps/fly/min. Round 1: corr 0.05, polarization 0.25, 5.3 bumps. Chance 0.28. The labels are too large and spiky to read (do-nothing error 0.83 vs 0.45 at gain 12). I stopped the run (no 12-layout final); log `runs/step18-res-g16-stopped.log`.
Alignment gain scan with the frozen brain: 6 -> 0.35, **12 -> 0.52/0.53**, 16 -> fails (corr 0.05-0.07), 24 -> fails (corr 0.05). Gain 12 is a narrow sweet spot.
