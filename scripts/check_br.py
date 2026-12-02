#!/usr/bin/env python3
"""Check the Bastien-Romanczuk 2020 vision-only teacher in our constant-speed world: sweep gain beta0 and spacing beta1.
Label: teacher only (reads the fly's own pixels); no fly brain. Run: ../fly-self-driving/.venv/bin/python scripts/check_br.py"""
import json, sys, itertools
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from flocking.agents import BastienRomanczuk
from flocking.sim import run
KEYS = ['polarization', 'milling', 'largest_cluster', 'nn_mean', 'contacts_per_fly_minute']
rows = []
for beta0, beta1 in itertools.product([1, 3, 10, 30, 100], [0.04, 0.08, 0.2]):
    ms = [run(BastienRomanczuk, 10, 1200, seed=s, beta0=beta0, beta1=beta1, noise=0.05)[0] for s in range(5)]
    r = {'beta0': beta0, 'beta1': beta1, **{k: float(np.mean([m[k] for m in ms])) for k in KEYS}, 'random_polarization': ms[0]['random_polarization']}
    rows.append(r); print(json.dumps({k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()}), flush=True)
(ROOT/'results'/'step3-teacher-br.json').write_text(json.dumps(rows, indent=2))
