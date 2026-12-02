# Step 4: DAgger rounds on top of pilot 7 (2026-10-24)

**Status: DAgger did not produce flocking. Held-out correlation rose slightly (0.58 -> 0.63), closed-loop polarization stayed at chance, and by round 3 the flies clump into one group without aligning.** Label: **TAUGHT** (ParkerBoids teacher with true positions), imitation + DAgger.

## What was done

Start: pilot 7 checkpoint. Pool: the same 8 teacher-driven training groups plus 4 new student-driven groups per round (10 flies, 400 decisions, labelled by the clean teacher command). Collection: the noisy teacher takes each fly's decision with probability beta (round 1: 0.5, round 2: 0.25, round 3: 0.0 = pure student). Each round trained 400 steps (lr 0.03, window 8, batch 4, one Adam carried across rounds) on the whole pool. Scored after each round on the 2 original held-out teacher-driven groups and on 2 fresh layouts (seeds 100, 101, 400 decisions, students seeing each other). Code: `flocking/teach.py:collect_dagger`, `scripts/run_step4_dagger.py`; results `results/step4-dagger.json`, log `runs/step4-dagger.log`, checkpoint `runs/step4-dagger/` (after round 3).

## Results (measured; run took about 2 h)

| | Pool groups | Held-out corr | Held-out error (do-nothing 0.442) | Polarization (chance 0.28) | Largest group | Bumps/fly/min (seed 100, 101) |
|---|---:|---:|---:|---:|---:|---|
| Round 0 (pilot 7) | 8 | 0.584 | 0.293 | 0.31 | 0.33 | n/a |
| Round 1 (beta 0.5) | 12 | 0.623 | 0.276 | 0.26 | 0.29 | 0.8, 0.0 |
| Round 2 (beta 0.25) | 16 | 0.620 | 0.282 | 0.23 | 0.57 | 6.0, 5.2 |
| Round 3 (beta 0) | 20 | 0.630 | 0.276 | 0.27 | **0.75** | 6.8, 7.5 |

Training loss (mean over the round): 0.286, 0.284, 0.268. Output rarely pinned (at most 38% of one batch).

## What it shows

- **Imitation barely moved**: +0.05 correlation, error 0.293 to 0.276, mostly in round 1. Pilot 7's 4x longer training gave +0.18; 3 DAgger rounds (1,200 more steps) gave about a quarter of that.
- **No flocking.** Polarization (headings aligned) never exceeded chance. Teacher flies score 0.96.
- **A change in behaviour**: largest group rose 0.33 -> 0.75 while bumps rose from about 0 to about 7 per fly per minute. The flies now clump (they approach each other) but do not align and do collide. The student seems to have learned a partial "go toward others" part of the teacher without alignment or separation. Interpretation, not tested.
- Caveat: two layouts, 400 decisions each; round-to-round differences in polarization (0.23-0.31) are within noise. The clumping is a larger effect (3 of 3 later layouts above 0.4 vs 0.29-0.34 before).
- Nothing here shows the real wiring beats rewired wiring or a plain network; those controls are not run.

## Next options

1. Stop imitating a fixed-capacity setup: the brain explains only about 36% of the teacher on held-out groups against 89% for a plain image network, so the bottleneck is the brain's learnability, not the data distribution. Run the plain image network through the same DAgger loop; if it flocks, DAgger works and the connectome is the limit; if not, the loop or teacher needs work.
2. Train longer / window 16 (loss still slowly falling).
3. Controls (blind, rewired, random walkers) on this checkpoint, to record the clumping honestly against baselines.
