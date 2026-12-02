# Project progress

Updated 2026-12-02 05:40. Deadline: paper 2026-12-31. All flocking results are **TAUGHT**.

**Now:** running pilot-trunk-real-s2__vision-silence-50 (started 05:40)



## Overnight jobs
| Job | State | Minutes | Note |
|---|---|---|---|
| pilot-trunk-real-s2 | done |  | polarization 0.432, finished 02:25 |
| pilot gate (layouts 100-111) | PASS, marginal |  | 0.432 vs 0.43; teacher correlation 0.025, so confirming on new layouts (protocol amendment 1) |
| pilot-trunk-real-s2__blind | done |  | polarization 0.323 (finished earlier) |
| pilot-trunk-real-s2__intact | done |  | polarization 0.580 (finished earlier) |
| Trunk readout confirmation (layouts 200-211) | PASS |  | intact 0.580, blind 0.323 |
| trunk-rewire_00-s2 | done |  | polarization 0.681 (finished earlier) |
| trunk-rewire_00-s2__intact | done | 19.5 | polarization 0.705, finished 05:20 |
| trunk-rewire_00-s2__blind | done | 19.5 | polarization 0.323, finished 05:40 |
| pilot-trunk-real-s2__vision-silence-50 | running |  | started 05:40, estimate 21 min |

## Training
| Training run | Round | Layouts | Polarization | Held-out corr |
|---|---|---|---|---|
| pilot-trunk-real-s2 | round0 | 3 | 0.227 | 0.08 |
| pilot-trunk-real-s2 | round1 | 3 | 0.460 | 0.07 |
| pilot-trunk-real-s2 | round2 | 3 | 0.419 | 0.07 |
| pilot-trunk-real-s2 | round3 | 3 | 0.203 | 0.03 |
| pilot-trunk-real-s2 | round4 | 12 | 0.432 | 0.03 |
| trunk-rewire_00-s2 | round0 | 3 | 0.376 | 0.42 |
| trunk-rewire_00-s2 | round1 | 3 | 0.268 | 0.45 |
| trunk-rewire_00-s2 | round2 | 3 | 0.372 | 0.47 |
| trunk-rewire_00-s2 | round3 | 3 | 0.552 | 0.43 |
| trunk-rewire_00-s2 | round4 | 12 | 0.681 | 0.42 |

## Damage conditions (2D, layouts 200-211)
| Condition | Layouts | Polarization | Largest group | Formation rate | R (retained) |
|---|---|---|---|---|---|
| pilot-trunk-real-s2__blind | 12 | 0.323 (sd 0.17) | 0.30 | 0.25 | 0.00 |
| pilot-trunk-real-s2__intact | 12 | 0.580 (sd 0.16) | 0.35 | 0.75 | 1.00 |
| trunk-rewire_00-s2__blind | 12 | 0.323 (sd 0.17) | 0.29 | 0.25 |  |
| trunk-rewire_00-s2__intact | 12 | 0.705 (sd 0.18) | 0.56 | 0.83 |  |

## Graphs
![training](figures/training.svg)

Each bar is a round of training; dots are single layouts.

![conditions](figures/conditions.svg)

Number in brackets = layouts finished.

![timecourse-1](figures/timecourse-1.svg)

Grey band (if shown) = vision shock window; it applies only to the shock condition.


Raw numbers: `data/conditions.csv`, `data/training.csv`. Plan and log: `paperprogresstrack.md`.