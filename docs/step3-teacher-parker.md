# Step 3 teacher: textbook Reynolds Boids with Parker's constants (2026-10-23)

**Label: TAUGHT (true positions and velocities).** Class `ParkerBoids` in `flocking/agents.py`; checks `scripts/check_parker.py` (`results/step3-teacher-parker.json`) and `scripts/check_learnability.py --teacher parker` (`results/step3-learnability-parker.json`).

## What it is

Reynolds' three boids rules with the constants of Conrad Parker's widely used pseudocode (vergenet.net/~conrad/boids/pseudocode.html; constants read from the page): cohesion = (perceived centre of the others - position) / 100; separation = minus the sum of displacements to boids closer than a threshold; alignment = (perceived mean velocity of the others - velocity) / 8; velocity = velocity + the three. All other boids count (no neighbourhood radius), with wrap-around distances.

Adaptations (our world has constant speed and steering only):
- Only the **direction** of the new velocity is used; the fly turns toward it at up to the world's maximum turn rate. The source gives no velocity limit value.
- Velocity is in mm per decision (0.5), positions in mm. The pseudocode's separation distance (100 screen units) has no physical scale, so `r_sep` is set to 4.0 mm (1.6 body lengths), the one free choice, picked from the sweep below.

## Flocking check in our world (5 seeds, 1,200 decisions)

| Flies | r_sep (mm) | Polarization (chance) | Largest group | Bumps / fly / min |
|---|---:|---:|---:|---:|
| 10 | 2.5 | 0.98 (0.28) | 1.00 | 0.85 |
| **10** | **4.0 (chosen)** | **0.95 (0.28)** | **1.00** | **0.05** |
| 10 | 6.0 | 0.83 | 1.00 | 0.15 |
| 10 | 10 | 0.61 | 0.32 | 0.1 |
| 30 | 4.0 | 0.24 (0.16) | 1.00 | 33.6 |

It flocks well at 10 flies (the size used for all training so far). **It does not hold up at 30 flies** (alignment collapses, many bumps): with every boid counted, cohesion pulls everyone together faster than separation spaces them. Larger groups need another teacher or settings.

## Learnability from pixels (plain networks, same 10x10x400 demonstrations and held-out groups as before)

| Model | Correlation | Share of variation explained | Same models, Couzin teacher |
|---|---:|---:|---:|
| linear, 1 frame | 0.71 | 51% | none |
| dense 40, 1 frame | 0.74 | 55% | none |
| dense 128, 4 frames | 0.79 | 63% | 8% |
| image network, 1 frame | 0.94 | 89% | 4% |
| image network, 4 frames | 0.94 | 88% | 37% |
| VisualMass hand rule | 0.42 | n/a | 0.06 |

This is by far the easiest teacher: even a **linear** readout of one frame explains half of it, where Couzin gave nothing. A position-based rule (turn away from close neighbours, toward the group) needs no motion.

## Caveats

- **Labels are strong and near bang-bang:** spread 0.64, a third of commands at full lock (Couzin: spread 0.17, none at full lock). Big targets are easier to fit, but the full-lock share is close to what pinned the output in pilot 1; the pilot script's saturation guard stays on.
- Alignment is only a small part of what the command depends on, so imitation success here shows the brain can learn the position-based part of flocking. Alignment would show up in the closed loop (polarization), not in the imitation score.
- It is "textbook Boids with published constants", not a tested parameter set for 2D, constant-speed, walking flies; the adaptations above are ours.

## Next

Pilot 6: the pilot-4 setup (retina map, uniform signs, frozen readout) with this teacher and a learning-rate sweep of 0.03,0.1. About 45 min (estimate, as pilot 4 plus one sweep rate). Pass bar: held-out correlation about 0.3 or more and error below the do-nothing 0.44 (a plain image network gets 0.05).
