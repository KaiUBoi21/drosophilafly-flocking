# Steps 19-21: street-recipe training, curriculum, and reference controls (night of 29-30 Oct)

**Labels:** steps 19-20 are PURE FLY BRAIN (all connectome gains trained), TAUGHT. Step 21 is a REFERENCE (linear readout of raw pixels, not a fly brain). Blind control: fly brain, real wiring. Teacher: LocalBoids (ours, not published), 10 flies.

## Step 19: the street recipe, as the user asked
All 25.5M edge gains + leaks trained by backprop through time: window 16, batch 4, Adam lr 0.04, contrast eye + retinotopic map, LocalBoids gain 12 demos (10 groups, 8 train). Held-out group 8:
| step | held-out corr | MSE (do-nothing about 0.45) |
|---|---|---|
| 0 | 0.002 | 1.03 |
| 300 | 0.053 | 0.66 |
| 600 | 0.030 | 0.67 |
About 6.2 s/step. Output never pinned. Training loss swung 0.3-0.7. Stopped at step 600 by the pre-set rule (corr below 0.2). It did not learn. Log: `runs/step19-street-stopped.log`.

## Step 20: curriculum (start from a brain that already steers)
Start: `runs/step4-dagger` (trained on the weak-alignment textbook teacher, corr 0.63 on that teacher). Fine-tune on LocalBoids gain 6, lr 0.01, window 8, 600 steps. Held-out corr: 0.133, 0.112, 0.134, 0.143, 0.159 at steps 0/150/300/450/600; MSE 0.396 -> 0.338. Slow upward drift, nowhere near 0.58; stopped by rule (below 0.25).

## Step 21: how much does the brain add over the raw pixels? (reference)
Same ridge + DAgger pipeline as step 10, features = pooled contrast pixels (512 per frame, 4 frames) instead of neurons; gain-12 teacher.
| lambda | held-out corr (rounds 1-4) | final polarization, 12 layouts |
|---|---|---|
| 1e4 (MSE-picked) | 0.04-0.09 | 0.24 |
| 10 | 0.32-0.37 | 0.47 (sd 0.18) |
| 100 | 0.27-0.32 | 0.45 (sd 0.15) |
Fly brain (real wiring, step 10 / 13): corr 0.42-0.50, polarization 0.52 / 0.53. The connectome is ahead on correlation (0.45-0.5 vs 0.3) and slightly ahead on polarization, but 0.52 vs 0.47 is inside the layout-to-layout spread (sd about 0.2). Do not claim the wiring beats a linear pixel readout on polarization.

## Blind control (required by the project rules)
The saved gain-12 readout (step 13 seed 2, real wiring), same 12 layouts, flies cannot see each other: polarization **0.23, sd 0.15** (chance 0.28). Seeing: 0.53 (sd 0.26). So the polarization comes from seeing the others, not from the controller alone.

## Why it is not flocking reliably (summary of the whole project)
1. Imitation with squared error ignores the small alignment part of the steering command, so students clump and do not align. Fixed in the teacher (20 mm view, alignment x6-x12); a plain image network then flocks (polarization 0.93-0.97).
2. The frozen connectome keeps only about 0.58 correlation with that teacher, because its information sits in interior neurons and is limited; changing readout, delays, gain, neurons, input motion, or adding a second brain copy does not raise it.
3. Training the connectome weights does not reach it either: street recipe 0.03-0.05, curriculum 0.16, earlier backprop 0.10-0.12. Alignment is a small, hard-to-learn part of the loss.
4. A student with correlation about 0.3-0.5 shows weak, layout-dependent alignment (0.45-0.53), while a CNN at 0.8 flocks. The closed-loop outcome tracks how well the alignment component is reproduced.
Caveats: taught flocking, modified teacher, 10 flies, one layout set (12), repeats vary only DAgger layouts.
