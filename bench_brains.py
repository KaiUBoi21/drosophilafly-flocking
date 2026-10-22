#!/usr/bin/env python3
"""How many fly brains can this Mac run? Brain-only speed test, no world or rendering.

N flies share one connectome and its weights but each keeps its own 165k-neuron state.
Each decision is 4 neural ticks on a random 64x32 image per fly, forward only.

    ../fly-self-driving/.venv/bin/python bench_brains.py [--sizes 1 3 10 30 100 300]
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch
import pyarrow.feather as feather

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'fly-self-driving'/'tasks'/'street'))
from train_street import StreetPolicy
import street_env as E

p = argparse.ArgumentParser()
p.add_argument('--sizes', type=int, nargs='+', default=[1, 3, 10, 30, 100, 300])
p.add_argument('--decisions', type=int, default=20)
p.add_argument('--device', default='mps')
p.add_argument('--out', default=str(HERE/'results'/'bench-brains.json'))
args = p.parse_args()

graph_dir = HERE.parent/'flyhard'/'data'/'graph-traced-v1'
graph = dict(np.load(graph_dir/'graph.npz'))
classes = np.asarray(feather.read_table(graph_dir/'nodes.feather')['superclass'].fill_null('').to_pylist())
policy = StreetPolicy(graph, np.flatnonzero(classes == 'ol_sensory'), np.flatnonzero(classes == 'vnc_motor')).to(args.device).eval()
sync = torch.mps.synchronize if args.device == 'mps' else (lambda: None)

rows = []
for n in args.sizes:
    if args.device == 'mps':
        torch.mps.empty_cache()
    state = torch.zeros(policy.core.n, n, device=args.device)
    images = torch.rand(n, E.IMAGE_H, E.IMAGE_W, device=args.device)
    with torch.no_grad():
        for _ in range(2):  # warm-up
            state = policy.step_state(state, images); policy.readout(state)
        sync(); t = time.perf_counter()
        for _ in range(args.decisions):
            state = policy.step_state(state, images); steer = policy.readout(state)
        sync(); dt = (time.perf_counter() - t)/args.decisions
    row = {'flies': n, 'seconds_per_decision': dt, 'ms_per_fly_decision': 1000*dt/n,
           'realtime_factor': 0.05/dt,  # >1 means faster than real time (one decision per 50 ms)
           'minutes_per_sim_minute': dt/0.05, 'finite': bool(torch.isfinite(steer).all()),
           'mps_driver_mb': round(torch.mps.driver_allocated_memory()/2**20) if args.device == 'mps' else None}
    rows.append(row); print(json.dumps(row), flush=True)
    del state, images

Path(args.out).parent.mkdir(parents=True, exist_ok=True)
Path(args.out).write_text(json.dumps({'device': args.device, 'decisions': args.decisions, 'ticks_per_decision': 4,
                                      'torch': torch.__version__, 'rows': rows}, indent=2))
