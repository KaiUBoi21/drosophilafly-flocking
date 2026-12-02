# Step 3 teacher candidate: Bastien & Romanczuk 2020 vision-only model (2026-10-23): does not flock here

**Label: TAUGHT candidate, teacher check only; no fly brain involved.** Class `BastienRomanczuk` in `flocking/agents.py`; sweep `scripts/check_br.py`; results `results/step3-teacher-br.json`.

## What was implemented

Eq. 4 of Bastien & Romanczuk (2020), Science Advances 6:eaay0792 (equation text read from the open-access paper): heading rate = beta0 x integral of sin(phi) x ( -V(phi) + beta1 x (dV/dphi)^2 ) dphi, where V is the binary field "something blocks the view in direction phi". The first term repels, the edge term attracts; the temporal-derivative term is 0, as in the paper. It is computed from the fly's own pixels (the two eye-level rows, thresholded to binary), so the command is a function of what the fly sees. That was the reason for trying it: it should be learnable by construction.

Not used: the paper's speed equation (eq. 3). Our flies move at constant speed. Also: our view is 330 degrees in 64 columns, not a full circle. The paper gives no value of beta0 that transfers to our units, so beta0 and beta1 were swept.

## Result (10 flies, 5 seeds, 1,200 decisions; chance polarization 0.28)

| beta0 | beta1 | Polarization | Largest group | Bumps / fly / min |
|---|---:|---:|---:|---:|
| 1-100 | 0.04-0.08 | 0.21-0.31 | 0.16-0.40 | 0.0-5.6 |
| 10 | 0.2 | 0.29 | 0.83 | 22.6 |
| 30 | 0.2 | 0.27 | 0.95 | 25.5 |
| 100 | 0.2 | 0.26 | 0.98 | 25.4 |

(15 settings in total; all in the results file.)

- **No setting aligns.** Polarization never leaves chance (0.21-0.31).
- **The strongest edge setting (beta1 0.2) groups (83-98% in one cluster) but bumps constantly (22-25 per fly per minute) and is still unaligned.** That is a swarm, like the midge swarms in `research-notes.md`, not a flock.
- Consistent with this being a missing-ingredient result: in the paper, alignment appears when heading and speed both respond to vision. With speed fixed, the heading law alone only gives clustering.

## What it means

As a flocking teacher in our constant-speed world, it fails the first test (alignment), so its learnability was not measured; there is no point teaching the brain a rule that does not flock. This is not a failure of the paper: the paper's model is not what we ran, since the speed equation is the part we left out.

Getting it to work would mean letting flies change speed (a second output, a world change that touches the metrics and the one-output brain interface). That is a larger change than swapping a teacher.

## Options

1. Add speed control to the world and brain, then use the full B&R model. Most faithful to the paper, largest change.
2. Use a textbook Reynolds Boids with a published parameter set, check its learnability next to Couzin (80 s per check).
3. The ladder of easier Couzin sub-rules (separation only, then + attraction).
