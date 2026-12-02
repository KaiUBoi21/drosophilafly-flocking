# Step 4d: 4-frame plain network, 5 training seeds, 12 DAgger rounds (2026-10-25)

**Status: the alignment is real but weak.** Label: **TAUGHT** (ParkerBoids, true positions as teacher), imitation + DAgger, plain image network (not the fly brain).

## What was done
Step 4c repeated with `--seed 1..5` (`scripts/run_step4b_plain_dagger.py --frames 4 --rounds 12`, driver `scripts/run_4c_seeds.sh`, logs `runs/step4c-seedN.log`, results `results/step4c-seedN.json`). The seed changes the network's start, the batch order and the layouts of the student-driven groups; the 10 teacher demonstration groups are the same. About 15 min per seed. Closed loop: 10 flies, 400 decisions, mean of 6 layouts.

## Results (measured)
Polarization per round 0..12 (chance 0.28, teacher 0.96), summary by `scripts/summarize_seeds.py`:

| Seed | Rounds 0-12 | Mean of last 4 rounds |
|---|---|---:|
| 1 | .31 .31 .32 .31 .32 .33 .34 .33 .44 .36 .38 .39 .34 | 0.37 |
| 2 | .27 .31 .31 .38 .34 .31 .30 .37 .37 .35 .40 .32 .33 | 0.35 |
| 3 | .42 .35 .46 .35 .37 .36 .32 .40 .41 .44 .37 .49 .31 | 0.40 |
| 4 | .31 .28 .35 .32 .31 .40 .33 .39 .35 .34 .33 .37 .39 | 0.36 |
| 5 | .30 .36 .34 .36 .34 .33 .33 .39 .35 .31 .39 .39 .39 | 0.37 |

Held-out imitation correlation ends at 0.96 for every seed. Largest group 0.97-0.99 (one clump) and 5-12 bumps per fly per minute in every seed.

## What it shows
- The round-4 value of 0.54 in step 4c was a lucky high. The honest picture: polarization sits at about 0.35-0.40 in late rounds in all 5 seeds, above chance (0.28) every time but far below the teacher (0.96). Mean across seeds creeps from 0.32 to about 0.37; no steep climb with more rounds.
- So seeing motion (4 frames) gives a small, repeatable amount of alignment; it does not give flocking. All flies still pile into one clump and bump (teacher: about 0 bumps).
- Open question: why does a 0.96-correlation imitator clump instead of flock? Per-step steering is copied well, but small errors in the closed loop accumulate (the student's own states differ from the teacher's). Not tested.
