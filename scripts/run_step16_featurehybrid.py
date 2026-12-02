#!/usr/bin/env python3
"""Step 16: HYBRID. Trainable conv front-end -> frozen connectome -> ridge-initialised linear readout on 2,208 neurons.
TAUGHT (LocalBoids gain 6, cached demos). Checks held-out correlation as the front-end trains."""
import argparse, json, sys, time
from pathlib import Path
import numpy as np, torch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
from run_step5_reservoir import Readout, SETTLE
from flocking.hybrid import build_hybrid, attach_feature_readout
from flocking.teach import train, predict_sequences

def log(x): print(json.dumps(x), flush=True)

p = argparse.ArgumentParser()
p.add_argument('--graph', default='measured'); p.add_argument('--steps', type=int, default=450); p.add_argument('--eval-every', type=int, default=150)
p.add_argument('--lr-conv', type=float, default=0.003); p.add_argument('--lr-w', type=float, default=0.0003)
p.add_argument('--warm', type=int, default=16); p.add_argument('--name', default='step16-fh')
a = p.parse_args(); dev = 'mps'
d = np.load(ROOT/'cache'/f'feat-{a.graph}.npz'); F, Y, ids = d['F'], d['Y'], d['ids']
X = torch.as_tensor(np.load(ROOT/'cache'/'demo-X.npy'), device=dev); Yt = torch.as_tensor(Y, device=dev)
tr, held = list(range(8)), [8]
R = Readout(); R.fit_prepare(F[tr][:, :, SETTLE:], Y[tr][:, :, SETTLE:]); w = R.solve(10.0)
policy = build_hybrid(a.graph).to(dev).eval()
attach_feature_readout(policy, ids, R.mu, R.sd, w, R.ym, dev)
yh = Y[held]
def score(tag):
    t = time.perf_counter(); pr = predict_sequences(policy, X, held)
    c = float(np.corrcoef(pr[:, :, SETTLE:].ravel(), yh[:, :, SETTLE:].ravel())[0, 1]); log({'stage': tag, 'heldout_corr': c, 'mse': float(((pr - yh)**2).mean()), 'seconds': time.perf_counter() - t}); return c
res = {'config': vars(a), 'evals': {}}
res['evals']['0'] = score('eval0')
opt = torch.optim.Adam([{'params': list(policy.frontend.parameters()), 'lr': a.lr_conv}, {'params': [policy.feat_w, policy.feat_b], 'lr': a.lr_w}])
done = 0
while done < a.steps:
    train(policy, X, Yt, tr, a.eval_every, window=8, batch=4, opt=opt, log=lambda x: log(x) if x['step'] % 25 == 0 else None, warm=a.warm, seed=123 + done)
    done += a.eval_every
    res['evals'][str(done)] = score(f'eval{done}')
    torch.save(policy.state_dict(), ROOT/'runs'/f'{a.name}.pt'); (ROOT/'results'/f'{a.name}.json').write_text(json.dumps(res, indent=2))
log({'stage': 'done'})
