#!/bin/zsh
cd "$(dirname "$0")/.."
for g in measured shuffled; do
  ../fly-self-driving/.venv/bin/python scripts/run_step5_reservoir.py --teacher local --graph $g --rounds 4 --seed 1 \
    --final-seeds 100,101,102,103,104,105,106,107,108,109,110,111 --name step6-res-$g --device mps > runs/step6-res-$g.log 2>&1
done
