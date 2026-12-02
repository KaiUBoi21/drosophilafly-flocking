# Step 3 teacher: switching to the Couzin 2002 zonal model (2026-10-22)

**Label: TAUGHT.** The teacher sees true positions and velocities. The fly brain still sees pixels only.

## Why

Pilots 1-3 imitated our own "Boids": Reynolds' three rules with hand-picked weights (separation 1.5, alignment 1.0, cohesion 0.6, radii 4 and 15 mm) and a heading-blend update we wrote ourselves. It flocks, but it is not a published, studied parameter set. The goal is to adapt the fly connectome to a flocking model that has been tested and studied before.

## What we use now

Couzin, Krause, James, Ruxton & Franks (2002), *Collective memory and spatial sorting in animal groups*, J. Theor. Biol. 218:1-11. Equations 1-3 and the update rule were checked against the paper text (not from memory):

- Repulsion (highest priority): d = minus the sum of unit vectors to neighbours closer than r_r.
- Otherwise, orientation d_o = sum of neighbours' unit headings in the orientation zone (including the fly's own), attraction d_a = sum of unit vectors to neighbours in the attraction zone; use d_o, d_a, or their average depending on which zones are occupied; keep going straight if nothing is perceived.
- Blind cone behind the fly (field of perception alpha), Gaussian angular noise, turning towards d at no more than a fixed turn rate, constant speed.

It suits our world: constant speed, steering only, a blind spot behind. It is implemented as `Couzin` in `flocking/agents.py`. The old `Boids` class is kept so pilots 1-3 stay reproducible.

## Where we differ from the paper (forced by our world)

| Setting | Paper | Here | Reason |
|---|---|---|---|
| Space | 3D | 2D | design decision, step 1 |
| Decision step | 0.1 s | 0.05 s | matches the street task |
| Repulsion radius r_r | 1 unit | 1.6 body lengths (4 mm) | paper's agents are points; ours are 2.5 mm ovals that touch |
| Field of perception | 270 deg in Fig. 3 | 330 deg | matches our fly eye |
| Orientation / attraction widths | explored 0-15 | 6 / 4 body lengths | chosen from the sweep below |
| Turn rate | 40 deg/s in Fig. 3 (range 10-100) | 100 deg/s | top of the paper's range; steering command at most 0.28 of our world's maximum |
| Noise | 0.05 rad | 0.05 rad | same |
| Speed | 3 units/s | 4 body lengths/s | within the paper's 1-5 |

A "unit" in the paper is one body length. Our body length is 2.5 mm.

## Check in our world (10 flies, 5 seeds, 1,200 decisions; `scripts/check_couzin.py`, `results/step3-teacher-couzin.json`)

Chance polarization for 10 flies is 0.28. Selected rows (full table in the results file):

| Orientation / attraction width, turn limit | Polarization | Largest group | Milling | Bumps / fly / min |
|---|---:|---:|---:|---:|
| **6 / 4, 100 deg/s (chosen)** | **1.00** | **0.90** | 0.05 | **0.0** |
| 6 / 4, 360 deg/s | 1.00 | 0.99 | 0.04 | 0.0 |
| 2 / 4, 100 deg/s | 0.95 | 0.94 | 0.10 | 0.8 |
| 2 / 8, 100 deg/s | 0.73 | 0.95 | 0.29 | 2.3 |
| 10 / 4, 100 deg/s | 1.00 | 0.30 | 0.07 | 0.0 |

Narrow orientation zones give a torus-like, milling-prone group (milling 0.29), as the paper describes; wide ones aligned but fragmented groups (cluster 0.3, arena only 63 mm across). The chosen setting is aligned, together, and bump-free. It was picked from this small grid, not tuned further.

## Consequence for the fly brain

Teacher commands are now small (at most 0.28 of full lock), so the do-nothing baselines, label spread and the plain-network bar all change. They must be re-measured, and pilot 4 is compared only with a plain network trained on these labels, not with pilots 1-3.
