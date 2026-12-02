#!/bin/zsh
# Step 13 (overnight): gain-12 rewired control, then a second DAgger-seed repeat of gain 12 for real and rewired wiring.
cd "$(dirname "$0")/.."
PY=../fly-self-driving/.venv/bin/python
FS=100,101,102,103,104,105,106,107,108,109,110,111
run() { $PY scripts/run_step5_reservoir.py --teacher local --align-gain 12 --graph $1 --rounds 4 --seed $2 --final-seeds $FS --name $3 --device mps > runs/$3.log 2>&1; }
run shuffled 1 step13-res-g12-shuf-s1
run measured 2 step13-res-g12-s2
run shuffled 2 step13-res-g12-shuf-s2
