# Step 5: the connectome as a frozen reservoir with a ridge readout (2026-10-25)

**Status: the fly brain's best imitation so far, and the first closed-loop alignment above chance, but no flocking, and measured vs rewired wiring is not separable.** Label: **TAUGHT** (ParkerBoids with true positions), imitation + DAgger. Method taken from ENSOphilia (RESULTS.md): wiring fixed, only a linear readout fitted.

## What was done
`scripts/run_step5_reservoir.py` (drivers `run_step5_pair.sh`, `run_step5_pair2.sh`; logs `runs/step5*.log`; results `results/step5*.json`). The connectome (retinotopic eye, uniform signs, contrast eye) is never trained. It runs over the demonstration images; the 1,500 neurons whose state varies most (plus all 708 motor neurons; 2,208 features) are recorded. A ridge readout maps the states at the last 4 decisions (so it sees motion) to the teacher's steering, solved in closed form (about 45 s). Four DAgger rounds, same data layout as steps 4b-4d. Control: the same run with rewired wiring (`graph_mode='shuffled'`, the existing shuffle). Feature recording is the slow part (16-28 min for 10 groups).

## Results (measured)
Held-out correlation with the teacher (2 groups), rounds 0-4:
- measured wiring: 0.72, 0.73, 0.73, 0.72, 0.70 (run A: 0.72, 0.73, 0.74, 0.73, 0.71)
- rewired wiring: 0.70, 0.71, 0.71, 0.70, 0.70 (run A similar)
- for comparison: fly brain trained by backprop for hours 0.63; plain CNN 0.96.

Closed-loop polarization (chance 0.28, teacher 0.96):
- Run A, 3 layouts, rounds 0-4: measured 0.44 0.39 0.38 0.45 0.47; rewired 0.44 0.30 0.34 0.31 0.23.
- Run B (repeat, new DAgger layouts), 3 layouts: measured 0.32 0.37 0.42 0.30 0.35; rewired 0.34 0.41 0.37 0.46 0.30.
- Run B, final round, **12 layouts**: measured **0.35** (sd across layouts 0.13, range 0.19-0.68), rewired **0.30** (sd 0.06); largest group 0.78 vs 0.65; bumps 6.6 vs 5.0 per fly per minute.
- 4-frame plain CNN, 5 seeds, late rounds: 0.35-0.40.

## What it shows
- A frozen fly brain plus a linear readout imitates the teacher better (0.72) than hours of backprop (0.63), in minutes. So the earlier failure was the training method, not the wiring.
- **Closed-loop numbers are very noisy.** The same round-0 policy scored 0.44 in run A and 0.32 in run B on identical layouts (tiny numerical differences grow in the closed loop). Differences of about 0.1 on 3 layouts mean nothing; even 12 layouts have sd 0.13 per layout.
- Measured 0.35 vs rewired 0.30 (12 layouts) is within noise; held-out correlation differs by only 0.01-0.02. **No claim that real wiring beats rewired.**
- Same picture as the plain network: weak alignment (0.30-0.35, above chance 0.28 only marginally), clumping, bumps. Taught flocking is not reproduced yet.
- Caveat: measured and rewired runs used different ridge penalties (10 vs 100), chosen on validation.

## Next (not run; paused at user request)
Why a 0.7-0.96 imitator clumps instead of flocking (accumulating closed-loop errors?); more DAgger rounds or student-only data; more layouts per score; a random-ESN control.
