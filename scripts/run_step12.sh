#!/bin/zsh
# Step 12: reservoir + DAgger, LocalBoids. (a) gain 24 real wiring, (b) gain 12 rewired control, (c) gain 24 rewired control. Same protocol as step10.
cd "$(dirname "$0")/.."
while pgrep -f input_variants >/dev/null; do sleep 20; done
PY=../fly-self-driving/.venv/bin/python
FS=100,101,102,103,104,105,106,107,108,109,110,111
run() { $PY scripts/run_step5_reservoir.py --teacher local --align-gain $1 --graph $2 --rounds 4 --seed 1 --final-seeds $FS --name $3 --device mps > runs/$3.log 2>&1; }
run 24 measured step12-res-g24
run 12 shuffled step12-res-g12-shuf
run 24 shuffled step12-res-g24-shuf
