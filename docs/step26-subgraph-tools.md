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
