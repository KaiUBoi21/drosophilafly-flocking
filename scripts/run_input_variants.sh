#!/bin/zsh
cd "$(dirname "$0")/.."
for v in gain0.3 motion3 randsigns motion10; do ../fly-self-driving/.venv/bin/python scripts/input_variants.py $v 2>&1 | tail -1 >> runs/step11-variants.log; done
