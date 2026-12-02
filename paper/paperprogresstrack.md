# Paper progress track

Running record of everything done for the paper. **Due: 2026-12-31.** Newest log entries go at the top of the log.

All flocking results here are **TAUGHT** (the teacher sees true positions; the fly brain sees pixels only).

## Goal and decisions

| Date | Decision |
|---|---|
| 2026-11-24 | RQ1 (main): does the real wiring, beyond its degree structure, help flocking? RQ2: stability, robustness and recovery after disruption |
| 2026-11-27 | Subgraph damage study (Vision / Brain / Trunk), 20 degree-preserving rewires, level = % intact, readout from Trunk neurons only, pilot gate polarization >= 0.43 in 2D, 428 conditions across 2D and 3D |
| 2026-12-02 | Damage rule: a connection belongs to the sending neuron's region |
| 2026-12-02 | Submit by Dec 31. 3D is to be used. To confirm: 3D alongside 2D (the Nov 27 plan), or 3D only |

## Status

| Item | State |
|---|---|
| 2D world, taught flocking with frozen connectome | Done: polarization 0.75 (3 training seeds, 12 layouts); blind 0.23; chance 0.28 |
| One rewired graph (older, not degree-preserving, 1 seed) | Done: 0.605 |
| 20 degree-preserving rewires | Built and verified; no flocking runs yet |
| Random sparse graph generator | Built; not trained |
| Sensory shuffle control | Done on one readout: intact 0.726, shuffled 0.321 |
| Subgraph labels and damage | Built and tested (2026-12-02) |
| Trunk-only readout | Pilot marginal (0.432); confirmed 0.580 vs blind 0.323; teacher correlation near zero, unexplained |
| First degree-preserving rewire, Trunk readout | Done: 0.705 vs real 0.580, but confounded (rewiring wires eyes to the read neurons) |
| Damage conditions (real wiring) | 6 run, all at or below blind; 9 not run |
| Vision shock and recovery measures | Run once; shock too weak/early to be informative |
| 3D world, vision, teacher, metrics | Not built |
| Paper text | Not started |

## 2D build plan

1. Label every neuron Vision, Brain, Trunk or unassigned (unassigned are never damaged).
2. Damage tool: target (Vision or Brain), type (rewire or silence), % intact, seed. The neurons being read are never damaged. A connection that crosses two belongs to the SENDING neuron's region (decided 2026-12-02).
3. Readout from Trunk only: 708 motor neurons plus the 1,500 most active nerve-cord neurons.
4. Experiment runner: resumable, one saved result per condition, summary table.
5. Vision shock and recovery measures (50% of photoreceptors, 40 decisions; recovered = at least 0.9 of earlier polarization for 10 decisions). Values are initial picks.
6. Sensory shuffle kept as a control only, off by default.
7. Final test layouts 200-239, not used for tuning.
8. Tests for labels, damage and measures.
9. Pilot: real wiring, new readout. Gate: polarization >= 0.43. If it fails, use today's readout with its neurons spared and report RQ2's hypothesis as weaker.

## 3D additions (proposal, not yet agreed in detail)

Positions in a wrap-around box; flies steer left/right and up/down (so two readout outputs); other flies drawn above or below the horizon in the same 32x64 view; 3D collisions, teacher and polarization; recompute chance, blind and the pilot gate.

Open for the user: how "rewired" is defined (whole graph vs within region-to-region groups); whether to recalibrate signals after damage; shock timing; 2D+3D vs 3D only; review protocol amendment 1.

## Target schedule (estimates)

| Dates | Work | Checkpoint |
|---|---|---|
| Dec 2-7 | 2D build, pilot; start intro and methods | Dec 8: pilot gate |
| Dec 8-16 | 2D training and main runs; build 3D | Dec 16: does real wiring flock in 3D? |
| Dec 17-23 | 3D runs; 2D analysis and figures | Dec 23: all runs stop |
| Dec 24-31 | Writing, group review | Dec 31: submit |

Run time estimate (2026-11-27): about 250 GPU hours for 428 conditions. 3D speed is unmeasured.

## Log

### 2026-12-02, overnight (00:25 onward)
- **07:59, all computing stopped.** Damage on the real wiring (200-211; undamaged 0.580, blind 0.323): vision silence 75% / 50% intact 0.280 / 0.231; brain silence 75% / 0% 0.244 / 0.214; vision rewire 0% 0.189; brain rewire 0% 0.330 (flies at full lock). Every condition is at blind level or below. Shock: 0.554, not informative (flock still forming). Nine damage conditions and the rewired-graph shock not run. Report: `MORNING-REPORT.md`.
- 07:01: reordered remaining damage runs (75% levels first) after seeing the heavy ones collapse.
- 05:40, rewired graph blind (200-211): 0.323, so sight adds +0.383 (se 0.068, 11 of 12), against +0.257 for the real wiring. Blind polarization is identical layout by layout in both graphs and equals the starting headings' polarization: blind flies never change their relative headings. Damage runs on the real wiring started 05:40.
- 05:20, rewired graph on comparison layouts 200-211: **0.705** vs real 0.580; paired difference rewired minus real +0.126 (se 0.066), rewired higher on 9 of 12. One rewire, one training seed, and confounded (below).
- **05:00, first degree-preserving rewire (1 graph, 1 training seed, layouts 100-111): 0.681, higher than the real wiring's 0.432.** Teacher correlation 0.42 vs 0.025. Opposite to the RQ1 hypothesis, but see the next line.
- **05:10, likely design flaw (CPU check, `results/read-input-check.json`):** in the real wiring the neurons being read get 0.15% of their input from Vision neurons (8% of them have any direct Vision input; median 3 steps from the eyes). After rewiring the whole graph it is 44% (99.8%; 1 step). The global rewire connects the eyes straight to the read neurons, so with a Trunk-only readout this comparison does not isolate "wiring beyond degree".
- 05:15: built a prototype rewire that swaps connections only within the same region-to-region group (`scripts/make_block_rewire.py`): degrees kept, Vision share of read-neuron input stays 0.18%. NOT trained and not adopted; **user to decide**.
- 05:00: queue restarted to add a blind run for the rewired graph.
- Built region labels, damage tool (connection owned by the SENDING neuron), Trunk-only readout, scorer, job queue, progress views (`PROGRESS.md`, `progress.html`). Details: `../docs/step26-subgraph-tools.md`. 2D protocol written before comparison layouts were used: `protocol-2D.md`.
- Corrections to the plan: unassigned neurons are 564 (not 565).
- **Pilot (00:30-02:25, 115 min measured):** Trunk-only readout, real wiring, layouts 100-111: polarization **0.432** (gate 0.43, passes by 0.002; chance 0.28). Teacher correlation only 0.025; rounds 0.23, 0.46, 0.42, 0.20, 0.43. Treated as marginal.
- 02:26: added a confirmation on new layouts 200-211 before using this readout (protocol amendment 1; **user to review**). New finding: the old readout's 1,500 "most active" extra neurons are 1,497 Vision neurons.
- **Confirmation (layouts 200-211, 03:05): PASS.** Trunk readout intact 0.580 vs blind 0.323; paired difference +0.257 (se 0.048), higher on 12 of 12. The damage study uses the Trunk readout. Teacher correlation is still near zero, so how it flocks needs a closer look. First degree-preserving rewire training started 03:05.
- GitHub: pushed under the user's name; three notes naming another person held back.

### 2026-12-02
- Checked whether a PC with an RX 6700 XT could run the work: likely big enough, AMD software support uncertain. Nothing run on it.
- Estimated remaining time and drafted the schedule above.
- Read the brain, training, world and rewiring code; wrote the build plan. Created this file. No experiments run.

### Before 2026-12-02
- Steps 1-25: see `fly-flocking/docs/` and `fly-flocking/debrief.md`. Plan slides: `fly-flocking/slides/plan-3slides-2026-11-24.md`. Spec: `experiment_spec.md`.
