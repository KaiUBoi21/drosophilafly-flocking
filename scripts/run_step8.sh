#!/bin/zsh
# Step 8: pilot 7 recipe with the LocalBoids teacher (alignment gain 6), then 3 DAgger rounds. TAUGHT.
cd "$(dirname "$0")/.."
PY=../fly-self-driving/.venv/bin/python
$PY scripts/run_step3_pilot.py --teacher local --eye contrast --retina --signs ones --lr 0.03 --steps 1200 --name step8-pilot > runs/step8-pilot.log 2>&1
$PY scripts/run_step4_dagger.py --teacher local --start runs/step8-pilot/checkpoint.pt --rounds 3 --steps 400 --loop-seeds 100,101,102 --name step8-dagger > runs/step8-dagger.log 2>&1
