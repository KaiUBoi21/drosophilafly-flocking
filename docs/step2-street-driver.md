# Step 2: the street driver, untaught, in a group (2026-10-18)

**Status: done (quick look).** Untaught baseline for the main goal: what a fly brain that has never been taught anything about other flies does in this world.

## What was run

- **Brain:** the fully trained street driver (`fly-self-driving/tasks/street/runs/upstream-dagger`, 20/20 on held-out streets), **unchanged**. All flies share its weights; each has its own brain state.
- **Steering:** the driver's wheel angle (±0.5 rad) mapped straight onto the fly's turn command: full lock = hardest turn (one full turn per second).
- **Runs:** 3 and 10 flies, 1 simulated minute (1,200 decisions), seeing vs. blind, 1 seed. Same world, eyes and scoring as step 1.
- **Cost:** 112 s per 3-fly run, about 300 s per 10-fly run, about 14 min in total on the Apple GPU, matching the step-1 brain benchmark.
- Files: `flocking/brain.py` (the adapter), `scripts/run_step2.py`, `results/step2/` (scores and full trajectories), `videos/step2-driver-{3,10}.mp4`, `docs/img/step2-driver-10.png`.

## Results

| Flies | Sees others? | Polarization (chance) | Largest group | Nearest neighbour (mm) | Bumps / fly / min |
|---:|---|---|---:|---:|---:|
| 3 | yes | 0.86 (0.52) | 0.57 | 10.7 | 0.8 |
| 3 | blind | 0.89 (0.52) | 0.45 | 12.0 | 0.0 |
| 10 | yes | 0.36 (0.28) | 0.26 | 11.1 | 5.7 |
| 10 | blind | 0.47 (0.28) | 0.28 | 10.5 | 3.0 |

Step-1 references at 10 flies: Boids 1.00 polarization / 100% together / 0 bumps; random walkers 0.29 / 28% / 6.8 bumps.

## What it means

1. **The driver just walks in circles.** Its steering is almost constant: a gentle left turn (command about +0.14, i.e. a circle about 23 mm across every 7 seconds). It never hits full lock. On an empty floor with no road, the brain settles into one fixed output. That makes sense: it learned to steer from road edges and lane markings, and none exist here.
2. **The high polarization is fake, and the blind control catches it.** 3 blind flies score 0.89, higher than 3 seeing flies. Because every fly turns at exactly the same rate, the angles between them never change, so polarization just stays at whatever the random starting headings gave (0.89 for this seed). This is exactly why every score is compared with blind flies: **taken alone, 0.86 would have looked like alignment.**
3. **It does react to other flies, weakly, by turning toward them.** With flies seeing each other, the steering wobbles around its constant turn, and the wobble follows where the other flies are: correlation 0.38 (3 flies) and 0.47 (10 flies) between "how much of the view on the left is filled by flies" and "extra left turn". So the brain is mildly **attracted** to dark blobs, as it might have been to things on the road. The effect is small (slope about 0.1).
4. **No separation:** with 10 flies, seeing flies bump about twice as often as blind ones (5.7 vs 3.0 per minute). The mild pull toward others, with no push away, makes crashes more likely.
5. **No cohesion and no alignment** beyond the blind control.

**Verdict:** untaught, the street driver shows none of the three flocking behaviours. It is a constant-turn circler with a weak pull toward other flies. This is the "before teaching" baseline for step 3.

## Caveats

- Run with the original 2 mm disc flies, before flies became ovals. Not re-run: the driver's steering is almost constant whatever it sees, so body shape would not change the conclusion.
- One seed, 1 minute. It's enough to see that nothing flock-like happens; it would not be enough to measure a small effect precisely.
- The driver was never meant for this input. Its eye was a forward windscreen onto a road; here it sees a 330° panorama of an empty floor. This step says nothing about what the fly wiring *can* do, only that the driving skill doesn't transfer.
- The correlation in point 3 is a simple single-number summary, not a full analysis of how it responds.

## Re-run

```bash
cd ~/Desktop/Repos/drosophila/fly-flocking
caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step2.py --sizes 3 10 --seeds 1 --steps 1200   # about 14 min
../fly-self-driving/.venv/bin/python scripts/render_topdown.py --replay results/step2/n10-s0-see.npz --label "street driver" --out videos/step2-driver-10.mp4
```
