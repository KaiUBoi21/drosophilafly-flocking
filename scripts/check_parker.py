#!/usr/bin/env python3
"""Check the textbook (Parker-constants) Boids teacher in our world, over the one free scale r_sep. Teacher only, no brain."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from flocking.agents import ParkerBoids
from flocking.sim import run
KEYS = ['polarization', 'milling', 'largest_cluster', 'nn_mean', 'contacts_per_fly_minute']
rows = []
for n in (10, 30):
    for r_sep in (2.5, 4.0, 6.0, 10.0):
        ms = [run(ParkerBoids, n, 1200, seed=s, r_sep=r_sep)[0] for s in range(5)]
        r = {'n': n, 'r_sep_mm': r_sep, **{k: float(np.mean([m[k] for m in ms])) for k in KEYS}, 'random_polarization': ms[0]['random_polarization']}
        rows.append(r); print(json.dumps({k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()}), flush=True)
(ROOT/'results'/'step3-teacher-parker.json').write_text(json.dumps(rows, indent=2))
