"""Sensory-shuffle control (RQ1/RQ2): the saved readout (real wiring) on layouts 100-111, intact vs each fly seeing a panorama
recorded from a DIFFERENT group (layout seed+1, same fly index, same time step). Images exist and have the right statistics but are
not about the fly's own neighbours. Usage: shuffle_control.py RUNNAME [first_layout last_layout_exclusive]"""
import sys, json, time; from pathlib import Path
import numpy as np, torch
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
from run_step5_reservoir import Features, Readout, make_driver
from flocking.brain import build_policy
from flocking.sim import run
name = sys.argv[1]; lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (100, 112); dev = 'mps'
z = np.load(ROOT/'runs'/name/'readout.npz'); R = Readout(); R.mu, R.sd, R.ym = z['mu'], z['sd'], float(z['ym']); w = z['w']; ids = torch.as_tensor(z['ids'], device=dev)
policy = build_policy('measured', 123, eye='contrast', retina=True, uniform_signs=True).to(dev).eval()
Base = make_driver(Features(policy, dev), ids, R, w, 4, dev)
STORE = {}
def recorder(tag):
    class Rec(Base):
        def __init__(self, n, seed=0): super().__init__(n); self.log = []; STORE[tag] = self.log
        def __call__(self, world, images=None): self.log.append(np.array(images, copy=True)); return super().__call__(world, images)
    return Rec
def replayer(tag):
    class Rep(Base):
        def __init__(self, n, seed=0): super().__init__(n); self.t = 0
        def __call__(self, world, images=None):
            img = STORE[tag][self.t]; self.t += 1; return super().__call__(world, img)
    return Rep
intact, shuf, t0 = {}, {}, time.time()
for s in range(lo, hi):          # record every intact run, then replay each layout with its neighbour's recording
    m, _ = run(recorder(s), 10, 400, seed=s); intact[s] = m['polarization']; print('intact', s, round(intact[s], 3), f'{time.time()-t0:.0f}s', flush=True)
out = []
for s in range(lo, hi):
    donor = lo + (s - lo + 1) % (hi - lo)
    m, _ = run(replayer(donor), 10, 400, seed=s); shuf[s] = m['polarization']
    out.append({'seed': s, 'donor_seed': donor, 'intact': intact[s], 'shuffled': shuf[s], 'random_polarization': m['random_polarization']})
    print(json.dumps(out[-1]), f'{time.time()-t0:.0f}s', flush=True)
a, b = np.array([o['intact'] for o in out]), np.array([o['shuffled'] for o in out])
print(f'INTACT mean {a.mean():.3f}  SHUFFLED mean {b.mean():.3f}', flush=True)
(ROOT/'results'/f'shuffle-{name}.json').write_text(json.dumps(out, indent=2))
