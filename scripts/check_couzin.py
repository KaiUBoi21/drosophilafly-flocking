#!/usr/bin/env python3
"""Check the Couzin 2002 teacher in our world: sweep zone widths and turn limit, report flock scores.
Label: teacher only (true positions); no fly brain. Run: ../fly-self-driving/.venv/bin/python scripts/check_couzin.py"""
import json, sys, itertools
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from flocking.agents import Couzin
from flocking.sim import run
KEYS = ['polarization', 'milling', 'largest_cluster', 'nn_mean', 'contacts_per_fly_minute']
rows = []
for n, d_ro, d_ra, turn in itertools.product([10], [2, 6, 10], [4, 8], [100, 360]):
    ms = [run(Couzin, n, 1200, seed=s, d_ro=d_ro, d_ra=d_ra, turn_deg_s=turn)[0] for s in range(5)]
    r = {'n': n, 'd_ro': d_ro, 'd_ra': d_ra, 'turn_deg_s': turn, **{k: float(np.mean([m[k] for m in ms])) for k in KEYS}, 'random_polarization': ms[0]['random_polarization']}
    rows.append(r); print(json.dumps({k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()}), flush=True)
(ROOT/'results'/'step3-teacher-couzin.json').write_text(json.dumps(rows, indent=2))
