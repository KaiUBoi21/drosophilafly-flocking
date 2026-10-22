# Step 3 pilot 2: contrast eye and a gentler learning rate (2026-10-19)

**Status: training now runs stably, but the brain still did not learn to copy the teacher.** It learned only to steer more quietly. Label: **TAUGHT** (Boids teacher), imitation only, no DAgger. Follows [pilot 1](step3-pilot.md).

## What changed from pilot 1

| Change | Why |
|---|---|
| **Contrast eye** (`FlockPolicy(eye='contrast')`, `flocking/brain.py`) | Each eye neuron now gets how much darker its pixel is than the plain background: 0 for sky or floor, 1 for a solid fly, in between for partly covered pixels. The rendered images are unchanged (sky 0.85, floor 0.6, fly 0.1). Before this, every eye neuron reported the background all the time, which created a constant level in the steering neurons as large as the useful signal. With an empty view the brain now gets no input at all. Real fly photoreceptors also adapt to the average light level and mainly report contrast. |
| **Saturation guard** (`flocking/teach.py`) | Every step logs the share of outputs at full turn (\|u\| > 0.98), and training stops once that share averages above 90% over 10 steps. It never triggered. |
| **Learning-rate sweep** (`scripts/run_step3_pilot.py --sweep`) | Before the main run, 40 steps at each candidate rate, all from the same untrained brain and on the same batches, alongside a no-learning reference (rate 0). It keeps the rate with the lowest loss over the last 20 steps, provided that is at least 10% below the reference and the output never pinned. |

Everything else is identical to pilot 1: the same demonstrations (10 groups × 10 flies × 400 decisions; groups 9-10 held out), the same untrained brain (seed 123, real wiring), window 8 × batch 4, a 16-decision warm-up, 300 steps, and the same closed-loop test.

### A mistake in the first sweep (fixed)

The first sweep tried 0.004, 0.001 and 0.0003. It picked a rate by comparing each run's late loss with its own first 5 steps. All three runs looked flat or worse, so the script stopped before the main run (11 minutes; kept as `results/step3-pilot2-sweep1.json`). That comparison was wrong. Batch difficulty varies far more than learning changes things: the same untrained brain scores anywhere from 0.08 to 0.78 depending on the batch. The fix was to compare every rate against a no-learning run on the *same* batches.

## Results

Time: 40 min total, measured (sweep about 8 min, training 20 min at 4.0 s per step, held-out check about 3 min, closed loop about 5 min).

### Sweep (last 20 of 40 steps, same batches)

| Learning rate | Loss | vs. no learning | Steps at full turn |
|---|---:|---:|---:|
| 0 (reference) | 0.384 | n/a | 0% |
| 0.004 | 0.281 | 27% lower | 0% |
| **0.01 (chosen)** | **0.200** | **48% lower** | 0% |

Pilot 1 pinned at full turn after one step at 0.04 with the old eye. With the contrast eye, even 0.01 never came near pinning.

### Against the pass criteria

| Criterion | Needed | Got | |
|---|---|---|---|
| Training loss vs. "always predict the average" | clearly below the do-nothing loss | fell from 0.27 to **about 0.13** (average of the last 100 steps) and then levelled off. The do-nothing loss on the *training* groups is **0.125** (see note), so this is level with it, not below. | fail |
| Held-out error | below 0.094 | **0.106** (0.30 before training) | fail |
| Match on held-out groups (correlation) | about 0.3 or more | **0.01** | fail |
| Closed loop | seeing clearly beats blind and chance | polarization 0.28, exactly chance (see below) | fail |

Note: pilot 1's write-up compared training loss with 0.094, but 0.094 is the do-nothing loss on the *held-out* groups. The training groups happen to have livelier labels, so their do-nothing loss is 0.125. Pilot 1's conclusion doesn't change: its loss was about 1.09.

### What the brain actually learned: to steer quietly

All of the improvement in loss comes from the brain shrinking its output, none from following the teacher:
- Before training, the brain's steering was random noise of about the same size as the teacher's commands (spread about 0.45, an estimate from the before-training error). Random noise of that size *adds* its own error, which is why the untrained loss (0.30) was three times the do-nothing loss.
- After training, the spread is 0.11, and the correlation with the teacher is still 0.01. Predicted error for "quiet and unrelated": 0.094 + 0.11² ≈ 0.106. Measured: 0.106.

So the brain found the cheapest improvement available, turning its noise down, and stopped there.

### Closed loop (10 flies, 30 s, one starting layout)

| Run | Polarization (chance 0.28) | Largest group | Bumps / fly / min | Steering mean / spread |
|---|---:|---:|---:|---:|
| student, seeing | 0.28 | 0.30 | 2.0 | +0.16 / 0.09 |
| student, blind | 0.15 | 0.30 | 1.5 | +0.24 / 0.00 |
| Boids, seeing | 0.99 | 0.88 | 0 | n/a |
| Boids, blind | 0.18 | 0.30 | 8 | n/a |
| random walkers | 0.27 | 0.34 | 7 | n/a |

- **The student flies like a random walker,** with chance-level alignment, no grouping and no flock.
- **"Seeing" differs from "blind" here, but not because of flocking.** With the contrast eye, a blind fly gets no input at all, so every blind fly turns left at exactly the same constant rate and they all circle in sync. Seeing flies get some input, so their steering wobbles a little. A 0.28 vs 0.15 gap from that is not evidence of alignment.
- **Few bumps (2 per fly per minute vs. 7 for random walkers)** are mostly a side effect of the steady left turn: circling flies cover less ground. Pilot 1's flies circled tightly and never bumped.
- One starting layout and 30 seconds is too little to read small differences either way.

## What this does and doesn't show

**Fixed:** the scaling problem that killed pilot 1. Training is now stable at a 2.5× smaller learning rate than the street task's (0.01 vs 0.04), with no pinning at all.

**Not shown:** that the fly brain can extract anything useful about the teacher's command from its view. After 300 steps it hasn't.

**Possible reasons (not yet tested):**
1. **The task may be hard from these pixels for any learner.** The teacher's command depends on where neighbours are, which the pixels show (direction from blob position, distance from blob size), and on which way they face, which only shows as blob width plus motion over time. Other flies cover only **2.4%** of pixels on average (measured). We don't yet know what *any* network could learn from these views.
2. **The input path is thin.** Each eye neuron reads one random pixel (a frozen map), so at any moment only about 2-3% of them see any fly. Whatever they pass on still has to cross the whole brain to reach the steering (motor) neurons, which are read out with a frozen random weighting.
3. **Too little training.** 300 steps × 4 × 8 is about 9,600 examples, under one pass through the 32,000 training pairs.

## Proposed next step

(Done: the learnability check is in [step3-learnability.md](step3-learnability.md). A small image network learns the task, correlation 0.84.)

1. **Learnability check (minutes):** train a plain neural network (and a small image network) on exactly these pixels and labels. If it beats the do-nothing loss clearly, the task is learnable and the problem is in the fly-brain setup. If it can't, the task or the view needs changing first (e.g. more decisions of history, a fly-shaped stimulus that shows heading, fewer and closer flies).
2. Depending on the answer, either fix the fly-brain input/readout path (for example, an eye map that follows the brain's real eye-column layout) and train longer, or simplify the teaching task.

## Files

- `results/step3-pilot2.json`: everything above, including per-step loss and the pinned share.
- `results/step3-pilot2-sweep1.json`: the first, wrongly judged sweep.
- `runs/step3-pilot2/`: checkpoint (about 600 MB), logs, closed-loop trajectories.
- Command: `caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step3_pilot.py --eye contrast --sweep 0.01,0.004 --name step3-pilot2`
