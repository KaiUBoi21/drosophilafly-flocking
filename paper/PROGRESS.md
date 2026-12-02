# Project progress

Updated 2026-12-02 08:00. Deadline: paper 2026-12-31. All flocking results are **TAUGHT**.

**Now:** all computing stopped 07:59

> Read with care: (1) real vs rewired is confounded, because rewiring the whole graph wires the eyes straight to the neurons being read; (2) R below 0 means worse than the blind control, which simply keeps the starting headings; (3) one rewired graph, one training seed.



## Overnight jobs
| Job | State | Minutes | Note |
|---|---|---|---|
| pilot-trunk-real-s2 | done |  | polarization 0.432, finished 02:25 |
| pilot gate (layouts 100-111) | PASS, marginal |  | 0.432 vs 0.43; teacher correlation 0.025, so confirming on new layouts (protocol amendment 1) |
| pilot-trunk-real-s2__blind | done |  | polarization 0.323 (finished earlier) |
| pilot-trunk-real-s2__intact | done |  | polarization 0.580 (finished earlier) |
| Trunk readout confirmation (layouts 200-211) | PASS |  | intact 0.580, blind 0.323 |
| trunk-rewire_00-s2 | done |  | polarization 0.681 (finished earlier) |
| trunk-rewire_00-s2__intact | done |  | polarization 0.705 (finished earlier) |
| trunk-rewire_00-s2__blind | done |  | polarization 0.323 (finished earlier) |
| pilot-trunk-real-s2__vision-silence-50 | done |  | polarization 0.231 (finished earlier) |
| pilot-trunk-real-s2__brain-silence-0 | done |  | polarization 0.214 (finished earlier) |
| pilot-trunk-real-s2__vision-rewire-0 | done |  | polarization 0.189 (finished earlier) |
| pilot-trunk-real-s2__brain-rewire-0 | done |  | polarization 0.330 (finished earlier) |
| pilot-trunk-real-s2__shock | done | 19.5 | polarization 0.554, finished 07:20 |
| pilot-trunk-real-s2__vision-silence-75 | done | 19.5 | polarization 0.280, finished 07:40 |
| pilot-trunk-real-s2__brain-silence-75 | done | 19.5 | polarization 0.244, finished 07:59 |
| pilot-trunk-real-s2__vision-rewire-75 | skipped |  | would not finish by 08:05 (estimate 21 min at 07:59) |
| pilot-trunk-real-s2__brain-rewire-75 | skipped |  | would not finish by 08:05 (estimate 21 min at 07:59) |
| pilot-trunk-real-s2__vision-rewire-50 | skipped |  | would not finish by 08:05 (estimate 21 min at 07:59) |
| pilot-trunk-real-s2__brain-silence-50 | skipped |  | would not finish by 08:05 (estimate 21 min at 07:59) |
| pilot-trunk-real-s2__brain-rewire-50 | skipped |  | would not finish by 08:05 (estimate 21 min at 07:59) |
| pilot-trunk-real-s2__vision-silence-25 | skipped |  | would not finish by 08:05 (estimate 21 min at 07:59) |
| pilot-trunk-real-s2__vision-rewire-25 | skipped |  | would not finish by 08:05 (estimate 21 min at 07:59) |
| trunk-rewire_00-s2__shock | skipped |  | would not finish by 08:05 (estimate 21 min at 07:59) |
| pilot-trunk-real-s2__brain-silence-25 | skipped |  | would not finish by 08:05 (estimate 21 min at 07:59) |
| pilot-trunk-real-s2__brain-rewire-25 | skipped |  | would not finish by 08:05 (estimate 21 min at 07:59) |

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
| pilot-trunk-real-s2__brain-rewire-0 | 12 | 0.330 (sd 0.17) | 0.26 | 0.25 | 0.03 |
| pilot-trunk-real-s2__brain-silence-0 | 12 | 0.214 (sd 0.05) | 0.24 | 0.00 | -0.42 |
| pilot-trunk-real-s2__brain-silence-75 | 12 | 0.244 (sd 0.09) | 0.47 | 0.00 | -0.31 |
| pilot-trunk-real-s2__intact | 12 | 0.580 (sd 0.16) | 0.35 | 0.75 | 1.00 |
| pilot-trunk-real-s2__shock | 12 | 0.554 (sd 0.15) | 0.33 | 0.75 | 0.90 |
| pilot-trunk-real-s2__vision-rewire-0 | 12 | 0.189 (sd 0.04) | 0.58 | 0.00 | -0.52 |
| pilot-trunk-real-s2__vision-silence-50 | 12 | 0.231 (sd 0.08) | 0.30 | 0.00 | -0.36 |
| pilot-trunk-real-s2__vision-silence-75 | 12 | 0.280 (sd 0.04) | 0.48 | 0.00 | -0.17 |
| trunk-rewire_00-s2__blind | 12 | 0.323 (sd 0.17) | 0.29 | 0.25 |  |
| trunk-rewire_00-s2__intact | 12 | 0.705 (sd 0.18) | 0.56 | 0.83 |  |

## Graphs
![training](figures/training.svg)

Each bar is a round of training; dots are single layouts.

![conditions](figures/conditions.svg)

Number in brackets = layouts finished.

![timecourse-1](figures/timecourse-1.svg)

Grey band (if shown) = vision shock window; it applies only to the shock condition.

![timecourse-2](figures/timecourse-2.svg)

Grey band (if shown) = vision shock window; it applies only to the shock condition.


Raw numbers: `data/conditions.csv`, `data/training.csv`. Plan and log: `paperprogresstrack.md`.