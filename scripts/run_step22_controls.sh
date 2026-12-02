#!/bin/zsh
# Step 22 controls for the weighted-ridge result: blind (same readout, flies cannot see each other), then rewired brain, same settings.
cd "$(dirname "$0")/.."
PY=../fly-self-driving/.venv/bin/python
FS=100,101,102,103,104,105,106,107,108,109,110,111
$PY scripts/blind_control.py step22-res-g12-w30 > runs/blind-step22-w30.log 2>&1
$PY scripts/run_step5_reservoir.py --teacher local --align-gain 12 --graph shuffled --rounds 4 --seed 2 --label-weight 30 --final-seeds $FS --name step22-res-g12-w30-shuf --device mps > runs/step22-res-g12-w30-shuf.log 2>&1
