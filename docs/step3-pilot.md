# Step 3 pilot: teaching flocking from pixels, attempt 1 (2026-10-18)

**Status: FAILED. The fly brain did not learn.** The cause is identified (below). The fix was tried in [pilot 2](step3-pilot2.md): training became stable, but the brain still didn't learn to imitate. Label: **TAUGHT** (Boids teacher), imitation only, no DAgger.

## What was run

| Part | Setting |
|---|---|
| Teacher | Boids with true positions and headings (step-1 settings, no noise in its own commands) |
| Demonstrations | 10 groups × 10 oval flies × 20 simulated seconds (400 decisions); steering noise 0.15 added to what the flies actually did, label = teacher's clean command. 40,000 (view, command) pairs, 156 MB. Groups 9-10 held out. |
| Student | Fresh fly connectome (real Male CNS wiring; only connection strengths and leaks learn, 25.7M numbers; frozen random eye map and steering readout) |
| Readout fix (made during the pilot) | Centred readout: frozen offset and scale measured on teacher recordings (see "Problem 1") |
| Training | 300 steps, window 8 × batch 4, 16-decision warm-up, learning rate 0.04 (the street-driving settings) |
| Checks | Loss vs. do-nothing baseline; match on held-out groups; 30-second closed loop with 10 flies, seeing vs. blind, next to Boids and random walkers |
| Time | 36 min total (24 min training at 4.85 s per step; 5 min closed loop; 3 min held-out check) |

Files: `flocking/teach.py`, `flocking/brain.py` (`FlockPolicy`), `scripts/run_step3_pilot.py`, `results/step3-pilot.json`, `runs/step3-pilot/` (checkpoint, closed-loop trajectories).

## Results against the agreed pass criteria

| Criterion | Needed | Got | |
|---|---|---|---|
| Training loss vs. "always predict the average" | clearly below 0.094 | **about 1.09, flat from step 2 to step 300** | fail |
| Match on held-out groups (correlation) | about 0.3 or more | **0.00** | fail |
| Closed loop (bonus) | anything above blind | seeing and blind runs **identical** | fail |

Closed loop, 10 flies, 30 s, same start:

| Run | Polarization (chance 0.28) | Largest group | Bumps / fly / min |
|---|---:|---:|---:|
| student, seeing | 0.15 | 0.40 | 0 |
| student, blind | 0.15 | 0.40 | 0 |
| Boids, seeing | 0.99 | 0.88 | 0 |
| Boids, blind | 0.18 | 0.30 | 8 |
| random walkers | 0.27 | 0.34 | 7 |

The student steered hard left all the time (average command +0.998 out of 1), seeing or blind. All 10 flies circled tightly in place, which is why they never bumped.

## What went wrong

**Problem 1 (found and fixed before the real run): the brain's steering signal was buried.** In a 1-minute smoke test the untrained brain's steering barely moved (spread 0.001 vs. the teacher's 0.34). What the eye sees does reach the steering (motor) neurons, but only as changes of about 1e-8, on top of a constant level of about 3e-8. The street-driving calibration (scale to a normal range, with a floor at 1e-5) could not boost a signal this small. Fix: measure the settled readout over running teacher recordings, subtract its average as a frozen offset and scale its spread to a normal range (frozen too, never learned), and lengthen the training warm-up from 2 to 16 decisions so training sees the brain in its settled state. After this the untrained steering varied normally (spread 0.15).

**Problem 2 (killed the run): the first training step knocked the output into a permanent hard turn.**
- Loss went 0.32 at step 1, then **0.97 at step 2**, and stayed around 1.0-1.2 for the remaining 298 steps.
- Why: the constant part of the motor activity (3e-8) is as big as the useful varying part (2e-8). The frozen centring cancels it only for the *starting* brain. One training step at the street's learning rate (0.04) changes connection strengths enough to shift that constant part. Because the readout is scaled up about 20 million times to make the tiny signal usable, even a small shift moves the output to full lock.
- Once the output is pinned at full lock, the readout (a tanh) is flat there, so training gets almost no signal about which way to change. It stays stuck.

**Root cause: the eye mostly reports the background.** The panorama is light sky and darker floor everywhere, with other flies covering only a few pixels. Every eye neuron is driven all the time by the background, which creates the big constant level in the brain. The useful information (where the other flies are) is a small ripple on top of it.

## Proposed fix (not yet run)

1. **A contrast eye.** Feed the brain *how much darker than the background* each pixel is: 0 for plain floor or sky, 1 for a solid fly. Real fly photoreceptors do something similar: they adapt to the average light level and mainly signal changes (contrast). Quick test on the untrained brain: with this eye a blank view gives **exactly zero** steering activity, and the constant level drops from 1.6× the useful signal to 0.6× (and that remaining part is itself driven by the flies, e.g. there are usually more flies ahead than behind).
2. **A smaller learning rate**, picked by a short sweep (e.g. 0.004 and 0.001, 40 steps each), watching that the loss goes **below** the do-nothing baseline instead of above it.
3. **A saturation guard**: log how often the output is at full lock; stop early if it pins.

Then re-run the same pilot.

## What this does and doesn't show

- It doesn't show the fly wiring can't learn flocking. Training never really started: it broke on the first step because of how the input and output were scaled.
- It does show that the setup that worked for driving (bright, high-contrast road scenes filling the view) doesn't carry over to small dark flies on a plain background without changing the eye.
