"""Blind control: the saved gain-12 reservoir readout (real wiring) on the same 12 layouts, but flies cannot see each other. Usage: blind_control.py RUNNAME"""
import sys, json; from pathlib import Path
import numpy as np, torch
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
from run_step5_reservoir import Features, Readout, make_driver
from flocking.brain import build_policy
from flocking.sim import run
name = sys.argv[1]; dev = 'mps'; z = np.load(ROOT/'runs'/name/'readout.npz')
R = Readout(); R.mu, R.sd, R.ym = z['mu'], z['sd'], float(z['ym']); w = z['w']; ids = torch.as_tensor(z['ids'], device=dev)
policy = build_policy('measured', 123, eye='contrast', retina=True, uniform_signs=True).to(dev).eval()
D = make_driver(Features(policy, dev), ids, R, w, 4, dev); out = []
for s in range(100, 112):
    m, _ = run(D, 10, 400, seed=s, see_others=False)
    out.append({'seed': s, 'polarization': m['polarization'], 'random_polarization': m['random_polarization'], 'largest_cluster': m['largest_cluster'], 'bumps': m['contacts_per_fly_minute']})
    print(json.dumps(out[-1]), flush=True)
p = np.array([o['polarization'] for o in out]); print('BLIND mean', p.mean(), 'sd', p.std(), flush=True)
(ROOT/'results'/f'blind-{name}.json').write_text(json.dumps(out, indent=2))
