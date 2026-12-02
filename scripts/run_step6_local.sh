#!/bin/zsh
cd "$(dirname "$0")/.."
for f in 4 1; do
  ../fly-self-driving/.venv/bin/python scripts/run_step4b_plain_dagger.py --teacher local --frames $f --rounds 8 --betas 0.5,0.25,0,0,0,0,0,0 \
    --seed 1 --name step6-local-f$f --device mps > runs/step6-local-f$f.log 2>&1
done
