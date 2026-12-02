# Step 6: why the students clump, and a teacher that makes them flock (2026-10-25)

**Status: plain image network now flocks from pixels (4 frames: polarization 0.82-0.97, chance 0.28). Fly-brain result pending (see bottom).** Label: **TAUGHT**. The teacher is a modified Boids (`LocalBoids`), changes are ours, not published.

## Diagnosis (measured, all teacher-only or plain network)
1. **Ablation** (`scripts/check_teacher_ablation.py`, CPU, 10 flies, 6 layouts): Parker Boids with the alignment rule removed does exactly what every student did: polarization 0.31 (chance 0.28), largest group 0.98, 12 bumps per fly per minute. Full teacher: 0.92 / 1.00 / 0.6. Without cohesion: polarization 1.0 but no group (0.30). So **the students learned cohesion and separation but not alignment**.
2. **Parker's teacher uses global information** (centre and mean velocity of all other flies). A local version (neighbours within 20-80 mm only) flocks as well (0.90-0.92). 20 mm = 8 body lengths was chosen, matching "a bird reacts only to nearby birds".
3. **Why imitation ignores alignment** (`scripts/check_alignment_decode.py`, plain CNN, per-rule labels): alignment is readable from pixels (held-out correlation 0.66 with 1 frame, 0.80 with 4) but it is a small part of the command: spread 0.14 vs 0.64 for cohesion+separation. The total error the student reaches (about 0.04 mse) is as large as the whole alignment signal (do-nothing mse 0.02), so plain mean-squared imitation barely rewards it.
4. **Fix: raise the alignment weight** (`scripts/check_align_gain.py`): local Boids with alignment multiplied by 6 (Parker 1/8 -> 0.75) flocks at 10 flies (polarization 0.99, one group 0.94, 0 bumps) and at 30 flies (0.97, 0.88, 0.1 bumps), better than gain 1 (30 flies: 0.54, 13 bumps). Implemented as `LocalBoids` in `flocking/agents.py`. **Deviation from published Boids: local view and alignment gain 6. Say so with any result.**

## Result: plain network (`run_step4b_plain_dagger.py --teacher local`, seed 1, 8 DAgger rounds, 6 layouts)
- 4 frames: polarization per round 0-8 = 0.54 0.82 0.90 0.91 0.96 0.93 0.97 0.93 0.97 (`runs/step6-local-f4.log`). Largest group 0.5-0.86, bumps 0-1 per fly per minute. Held-out correlation 0.83-0.86.
- 1 frame: 0.27 0.27 0.27 0.39 0.60 0.48 0.51 0.49 0.41 -- motion matters.
Caveat: one seed each. Group size is 10; chance 0.28.
