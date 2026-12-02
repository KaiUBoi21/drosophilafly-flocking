# Step 4b / 4c: the same DAgger loop with a plain image network (2026-10-25)

**Status: a plain image network that imitates the teacher very well (held-out correlation 0.95) also does not flock when run through the same DAgger loop. So the fly brain's weak imitation is not the only thing missing. A 4-frame network (it sees motion) is the only variant with signs of alignment, but the result is noisy.** Label: **TAUGHT** (ParkerBoids with true positions), imitation + DAgger, plain network, not the fly brain.

## What was done

`scripts/run_step4b_plain_dagger.py` (log `runs/step4b-plain-dagger.log`, 4c: `runs/step4c-plain-4frames.log`; results `results/step4b-plain-dagger.json`, `results/step4c-plain-4frames.json`; small checkpoints and round-0 / round-3 trajectories in `runs/`). Student: the small CNN (80k parameters, contrast eye) from the learnability check, 1 frame (4b) or the last 4 frames (4c, `--frames 4`). Same 10 teacher groups (2 held out), same student-driven collection (4 groups per round, teacher share 0.5, 0.25, 0, 0, 0), same closed loop (10 flies, 400 decisions) as step 4. Differences forced by the student: epochs instead of window steps (20 at round 0, 8 per round), 5 rounds, and 6 scored layouts (seeds 100-105) instead of 2. Round 0 = imitation only.

## Results (measured; each run took about 3 min)

Closed loop, mean of 6 layouts (chance polarization 0.28; teacher 0.96; fly brain after step 4: 0.23-0.27 on 2 layouts):

| Round | 4b (1 frame): corr | polarization | largest group | 4c (4 frames): corr | polarization | largest group |
|---|---:|---:|---:|---:|---:|---:|
| 0 (imitation only) | 0.935 | 0.29 | 0.83 | 0.930 | 0.28 | 0.89 |
| 1 | 0.940 | 0.24 | 0.94 | 0.945 | 0.31 | 0.97 |
| 2 | 0.954 | 0.25 | 0.97 | 0.949 | 0.34 | 0.98 |
| 3 | 0.953 | 0.24 | 0.98 | 0.952 | 0.28 | 0.98 |
| 4 | 0.950 | 0.27 | 0.98 | 0.954 | **0.54** | 0.98 |
| 5 | 0.959 | 0.31 | 0.97 | 0.957 | 0.39 | 0.98 |

Bumps per fly per minute: 6-13 (1 frame), 5-10 (4 frames); the teacher has about 0.

## What it shows

- **The loop is not the only thing missing.** A network that explains about 90% of the teacher on held-out groups still ends in one big clump (largest group 0.97) with no alignment (polarization at chance) and many bumps. Same outcome as the fly brain, which only reached 0.63 correlation. So the fly brain being weak at imitation is not the whole story; being a good imitator of one-step steering is not enough here.
- **Likely reason (interpretation, not tested):** the teacher's alignment term depends on neighbours' velocities, which a single frame hardly shows (a fly is a few pixels); cohesion and separation are visible. The student copies the visible parts, so it clumps. 4 frames let it see motion, and it is the only variant that sometimes aligns.
- **The 4-frame result is noisy, not a finding yet:** polarization by round 0.28, 0.31, 0.34, 0.28, **0.54**, 0.39. Per-layout values in round 4 are 0.41-0.73, all above chance, but round 3 is back at chance. One training run, so it could be luck of the training order. DAgger did not give a steady climb.
- DAgger itself helped imitation only slightly (0.935 -> 0.959).
- Nothing here bears on real vs rewired wiring.

## Next

Not run (no long run was started overnight; a fly-brain run is not justified until the 4-frame effect is shown to be real and the fly brain can see motion):
1. Repeat 4c with several training seeds and more rounds (about 10 min each) to see if polarization above chance holds.
2. If it does, test whether the fly brain, which has memory, can use the same signal; and add the controls (blind, rewired, random walkers).
