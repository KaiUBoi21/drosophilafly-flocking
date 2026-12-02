#!/bin/zsh
# Step 4c-seeds: 4-frame plain CNN, 5 training seeds, 12 DAgger rounds each (one GPU job at a time).
cd "$(dirname "$0")/.."
for s in 1 2 3 4 5; do
  ../fly-self-driving/.venv/bin/python scripts/run_step4b_plain_dagger.py --frames 4 --rounds 12 \
    --betas 0.5,0.25,0,0,0,0,0,0,0,0,0,0 --seed $s --name step4c-seed$s --device mps > runs/step4c-seed$s.log 2>&1
done
