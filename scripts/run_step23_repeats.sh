#!/bin/zsh
# Step 23 (overnight 31 Oct -> 1 Nov): repeat the step-22 weighted-ridge result with other DAgger seeds + matched controls.
# Each job starts only if it can finish before DEADLINE (06:30 local, 1 Nov). Estimates (measured step 22): real run ~120 min, rewired ~110 min, blind ~20 min.
cd "$(dirname "$0")/.."
PY=../fly-self-driving/.venv/bin/python
FS=100,101,102,103,104,105,106,107,108,109,110,111
DEADLINE=$(date -j -v+1d -f "%Y-%m-%d %H:%M" "$(date +%Y-%m-%d) 06:30" +%s 2>/dev/null)
[ $(date +%H) -lt 12 ] && DEADLINE=$(date -j -f "%Y-%m-%d %H:%M" "$(date +%Y-%m-%d) 06:30" +%s)
fits() { [ $(( $(date +%s) + $1*60 )) -le $DEADLINE ]; }
common="--teacher local --align-gain 12 --rounds 4 --label-weight 30 --final-seeds $FS --device mps"
real() { fits 125 || { echo "skip real $1" >> runs/step23.log; return; }; $PY scripts/run_step5_reservoir.py ${=common} --graph measured --seed $1 --name step23-real-s$1 > runs/step23-real-s$1.log 2>&1
         fits 25 && $PY scripts/blind_control.py step23-real-s$1 > runs/blind-step23-s$1.log 2>&1; }
real 3
real 4
# matched rewired control (lambda fixed at 100 like the real run) for the step-22 seed 2
fits 115 && $PY scripts/run_step5_reservoir.py ${=common} --graph shuffled --seed 2 --lam 100 --name step23-shuf-lam100-s2 > runs/step23-shuf-lam100-s2.log 2>&1
real 5
echo "chain finished $(date)" >> runs/step23.log
