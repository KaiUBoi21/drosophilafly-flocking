#!/bin/zsh
cd "$(dirname "$0")/.."
for g in measured shuffled; do
  ../fly-self-driving/.venv/bin/python scripts/run_step5_reservoir.py --graph $g --rounds 4 --name step5-$g --device mps > runs/step5-$g.log 2>&1
done
