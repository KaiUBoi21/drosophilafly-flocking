"""Re-run a saved reservoir readout on one layout and save the trajectory (for a video). Usage: replay_reservoir.py RUN GRAPH SEED OUT.npz"""
import sys; from pathlib import Path
import numpy as np, torch
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
from run_step5_reservoir import Features, Readout, make_driver
from flocking.brain import build_policy
from flocking.sim import run
name, graph, seed, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
dev = 'mps'; z = np.load(ROOT/'runs'/name/'readout.npz')
R = Readout(); R.mu, R.sd, R.ym = z['mu'], z['sd'], float(z['ym']); w = z['w']
ids = torch.as_tensor(z['ids'], device=dev)
policy = build_policy(graph, 123, eye='contrast', retina=True, uniform_signs=True).to(dev).eval()
m, traj = run(make_driver(Features(policy, dev), ids, R, w, 4, dev), 10, 400, seed=seed)
print('seed', seed, 'polarization', m['polarization'], 'largest', m['largest_cluster'])
np.savez_compressed(out, **traj)
