#!/usr/bin/env python3
"""Step 21 (reference, NOT a fly brain): the same ridge + DAgger pipeline as step 10, but the features are pooled contrast pixels
(512 per frame, last 4 frames) instead of connectome neurons. Asks: does the brain's 0.52 polarization beat a linear readout of the raw pixels?
TAUGHT LocalBoids gain 12 (ours)."""
import argparse, functools, json, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
from run_step5_reservoir import delayed, Readout, SETTLE, pick_lambda, KEYS
from flocking.agents import LocalBoids
from flocking.sim import run
from flocking.teach import collect_demos, collect_dagger_stateless
from flocking.world import SKY, FLOOR, FLY

def log(x): print(json.dumps(x), flush=True)
bg = np.where(np.arange(32)[:, None] < 16, SKY, FLOOR)*np.ones((1, 64))
def feat(img):                      # img [..., 32, 64] -> [..., 512]
    c = np.clip((bg - img.astype(np.float32))/(bg - FLY), 0, 1)
    return c.reshape(*c.shape[:-2], 16, 2, 32, 2).mean((-3, -1)).reshape(*c.shape[:-2], -1)

p = argparse.ArgumentParser(); p.add_argument('--align-gain', type=float, default=12.0); p.add_argument('--lam', type=float, default=0); p.add_argument('--rounds', type=int, default=4)
p.add_argument('--name', default='step21-pixel-ridge'); p.add_argument('--final-seeds', default='100,101,102,103,104,105,106,107,108,109,110,111'); a = p.parse_args()
Teacher = functools.partial(LocalBoids, align_gain=a.align_gain); K = 4; betas = [0.5, 0.25, 0, 0]
Xn, Yn = collect_demos(10, 10, 400, noise=0.15, teacher_cls=Teacher)
F = feat(Xn); Y = Yn; held, tr = [8, 9], list(range(8)); hy = Y[held][:, :, SETTLE:]
lam, res = pick_lambda(F, Y, tr[:-2], tr[-2:], K); lam = a.lam or lam; log({'stage': 'lambda', 'chosen': lam})
def fit(F, Y, eps):
    R = Readout(); R.fit_prepare(delayed(F[eps], K)[:, :, SETTLE:], Y[eps][:, :, SETTLE:]); return R, R.solve(lam)
def driver(R, w):
    class D:
        name, uses_images = 'pixel-ridge', True
        def __init__(self, n, seed=0): self.reset(n)
        def reset(self, n=None): self.n = n or self.n; self.hist = None
        def __call__(self, world, images=None):
            f = feat(world if images is None else images)
            self.hist = [f]*K if self.hist is None else [f] + self.hist[:-1]
            return R.predict(np.concatenate(self.hist, -1)[None], w)[0].astype(float)
    return D
def score(tag, R, w, seeds):
    pred = R.predict(delayed(F[held], K)[:, :, SETTLE:], w)
    runs = []
    for s in seeds:
        m, _ = run(driver(R, w), 10, 400, seed=s); runs.append({k: m[k] for k in KEYS} | {'seed': s})
    pol = [q['polarization'] for q in runs]
    r = {'heldout_corr': float(np.corrcoef(pred.ravel(), hy.ravel())[0, 1]), 'polarization_all': float(np.mean(pol)), 'polarization_sd': float(np.std(pol)),
         'largest_cluster_all': float(np.mean([q['largest_cluster'] for q in runs])), 'bumps_all': float(np.mean([q['contacts_per_fly_minute'] for q in runs])),
         'chance': float(np.mean([q['random_polarization'] for q in runs])), 'runs': runs}
    log({'stage': tag, **{k: v for k, v in r.items() if k != 'runs'}}); return r
report = {'config': vars(a), 'label': 'REFERENCE: linear ridge on pooled pixels, TAUGHT LocalBoids (ours)', 'rounds': []}
R, w = fit(F, Y, tr); report['round0'] = score('round0', R, w, [100, 101, 102])
nxt = 5000
for rnd in range(1, a.rounds + 1):
    Xd, Yd = collect_dagger_stateless(driver(R, w)(10), 4, 10, 400, betas[rnd-1], seed0=nxt, teacher_cls=Teacher); nxt += 100
    s0 = F.shape[0]; F = np.concatenate([F, feat(Xd)]); Y = np.concatenate([Y, Yd]); tr += list(range(s0, F.shape[0]))
    R, w = fit(F, Y, tr)
    fs = [int(x) for x in a.final_seeds.split(',')] if rnd == a.rounds else [100, 101, 102]
    report['rounds'].append({'round': rnd} | score(f'round{rnd}', R, w, fs))
    (ROOT/'results'/f'{a.name}.json').write_text(json.dumps(report, indent=2))
log({'stage': 'done'})
