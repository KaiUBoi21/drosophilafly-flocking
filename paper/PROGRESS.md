# Project progress

Updated 2026-12-02 02:26. Deadline: paper 2026-12-31. All flocking results are **TAUGHT**.

**Now:** running pilot-trunk-real-s2__blind (started 02:26)



## Overnight jobs
| Job | State | Minutes | Note |
|---|---|---|---|
| pilot-trunk-real-s2 | done |  | polarization 0.432, finished 02:25 |
| pilot gate (layouts 100-111) | PASS, marginal |  | 0.432 vs 0.43; teacher correlation 0.025, so confirming on new layouts (protocol amendment 1) |
| pilot-trunk-real-s2__blind | running |  | started 02:26, estimate 20 min |

## Training
| Training run | Round | Layouts | Polarization | Held-out corr |
|---|---|---|---|---|
| pilot-trunk-real-s2 | round0 | 3 | 0.227 | 0.08 |
| pilot-trunk-real-s2 | round1 | 3 | 0.460 | 0.07 |
| pilot-trunk-real-s2 | round2 | 3 | 0.419 | 0.07 |
| pilot-trunk-real-s2 | round3 | 3 | 0.203 | 0.03 |
| pilot-trunk-real-s2 | round4 | 12 | 0.432 | 0.03 |

## Damage conditions (2D, layouts 200-211)
None yet.

## Graphs
![training](figures/training.svg)

Each bar is a round of training; dots are single layouts.


Raw numbers: `data/conditions.csv`, `data/training.csv`. Plan and log: `paperprogresstrack.md`.