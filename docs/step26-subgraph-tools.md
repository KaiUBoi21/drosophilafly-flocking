# Step 26: region labels, damage tool, Trunk-only readout (2D)

**Label: TAUGHT flocking.** Built 2026-12-02. Results of the runs are in `../paper/PROGRESS.md`.

## What was built, in plain words
- **Region labels** (`flocking/subgraphs.py`): every neuron is Vision (103,270), Brain (38,546), Trunk (22,742) or unassigned (564: no label, gut neurons, one unclassified nerve-cord neuron).
- **Damage tool** (`flocking/damage.py`, `flocking/rewire_subset.c`): damages Vision or Brain only. A connection belongs to the region of the neuron that sends it. Vision owns 13,126,640 connections, Brain 8,542,634, Trunk 3,890,865, unassigned 3,058.
  - *Silence*: some neurons stop sending anything; silenced eye cells receive no image.
  - *Rewire*: some connections swap targets with each other, so every neuron keeps the same number of inputs and outputs.
- **Trunk-only readout** (`scripts/train_trunk.py`): steering is read from the 708 motor neurons and the 1,500 most active other Trunk neurons, so Vision or Brain damage never touches a neuron being read.
- **Scorer** (`scripts/run_condition.py`): scores a saved readout under one damage condition without retraining; includes the blind control and the vision shock.
- **Queue and progress views** (`scripts/overnight_queue.py`, `scripts/progress.py`).

## Why
RQ2 asks how flocking holds up when parts of the brain are damaged. Damaging by region needs labels, a graded and repeatable damage rule, and a readout that the damage cannot directly delete.

## Checks done
- `tests/test_damage.py` (small toy graph): in- and out-degrees kept, no duplicate connections, only the target region's connections change, levels nested, read neurons spared.
- Full connectome: 100% rewiring of Vision changes 13,126,228 of 13,126,640 selected connections, 38 s; degrees preserved and the eye map identical.
- `tests/test_world.py` (11 passed) and `tests/test_rewire.py` pass.
- Full-size read neurons are all Trunk (2,208).

## Things to keep in mind for the paper
- The Trunk signals are much weaker than those the old readout used: the 1,500th most active Trunk neuron varies by about 8e-7 (old readout: about 1e-2).
- Rewiring changes targets, so each neuron's input normalisation changes with it (weights stay with the sender).
- Silencing does not re-normalise the remaining inputs.
- The eye map (which pixel each eye cell sees) always comes from the real wiring, for every graph.

## What the first runs showed (overnight 2026-12-02)
- Pilot (Trunk readout, real wiring, layouts 100-111): 0.432 against a gate of 0.43; teacher correlation 0.025. Confirmed on layouts 200-211: 0.580 with sight, 0.323 blind (higher on 12 of 12).
- One degree-preserving rewire: 0.681 (100-111) and 0.705 (200-211), blind 0.323; teacher correlation 0.42. Higher than the real wiring, but confounded (next point).
- `scripts/check_read_inputs.py`: the read neurons get 0.15% of their input from Vision in the real wiring and 44% after rewiring the whole graph. `scripts/make_block_rewire.py` (prototype, untrained) swaps within region-to-region groups only and keeps it at 0.18%.
- Damage on the real wiring: every condition run, including 75%-intact silencing, drops flocking to blind level or below. After full rewiring flies turn at full lock (`scripts/check_turning.py`), so part of the collapse is the fixed readout being driven out of range. Table: `../paper/MORNING-REPORT.md`.
- The 2-second vision shock barely lowers polarization; the flock was still forming when it hit, so the shock timing and strength need revisiting.

## What this means
The tools work. Before more training, the rewired comparison needs a definition that does not short-circuit eyes to the read neurons, and the Trunk readout (which flocks without copying the teacher) needs explaining.
