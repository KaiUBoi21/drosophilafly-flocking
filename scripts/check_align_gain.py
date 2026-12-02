#!/usr/bin/env python3
"""CPU: local Boids (radius 20 mm) with the alignment term multiplied by g. Does it still flock, and how big is the alignment part of the command?"""
import sys; from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
from check_teacher_ablation import Rules
from flocking.sim import run
for g in (1, 3, 6, 12, 24):
    for n in (10, 30):
        ms = [run(Rules, n, 600, seed=s, radius=20.0, w3=g)[0] for s in range(100, 105)]
        print(f"gain {g:2d} n={n:2d} pol {np.mean([m['polarization'] for m in ms]):.2f} (chance {ms[0]['random_polarization']:.2f}) largest {np.mean([m['largest_cluster'] for m in ms]):.2f} nn {np.mean([m['nn_mean'] for m in ms]):.1f} bumps {np.mean([m['contacts_per_fly_minute'] for m in ms]):.1f}", flush=True)
