#!/usr/bin/env python3
"""Can a plain CNN read each rule's steering command from pixels? Groups are driven by the full LOCAL Boids teacher (radius 20 mm,
noise 0.15); each decision is labelled three ways: full command, alignment-only command, cohesion+separation-only command.
One CNN per (label, 1 or 4 frames); held-out groups 8,9. Label: TAUGHT diagnostic, plain network."""
import json, sys
from pathlib import Path
import numpy as np, torch
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
from check_teacher_ablation import Rules
from run_step4b_plain_dagger import Conv, make_bg, fit, predict
from flocking.world import World

def collect(radius, episodes=10, n=10, steps=400):
    X, Y = [], []
    for e in range(episodes):
        w = World(n, seed=1000 + e); rng = np.random.default_rng(1007 + e)
        t = {'full': Rules(n, radius=radius), 'align': Rules(n, radius=radius, w1=0, w2=0), 'cohsep': Rules(n, radius=radius, w3=0)}
        xs, ys = [], []
        for _ in range(steps):
            im = w.observe(); lab = [t[k](w) for k in ('full', 'align', 'cohsep')]
            xs.append(im.astype(np.float16)); ys.append(np.stack(lab, -1).astype(np.float32))
            w.step(np.clip(lab[0] + 0.15*rng.standard_normal(n), -1, 1))
        X.append(np.stack(xs, 1)); Y.append(np.stack(ys, 1))
    return np.stack(X), np.stack(Y)          # [E,N,T,H,W], [E,N,T,3]

if __name__ == '__main__':
    dev = 'mps'; torch.manual_seed(0)
    Xn, Yn = collect(20.0)
    X, bg = torch.as_tensor(Xn, device=dev), make_bg(dev)
    for li, lname in enumerate(['full', 'alignment-only', 'cohesion+separation-only']):
        Y = torch.as_tensor(Yn[..., li], device=dev); yh = Yn[8:10, ..., li]
        print(lname, 'label sd', round(float(yh.std()), 3), flush=True)
        for K in (1, 4):
            m = Conv(K).to(dev); opt = torch.optim.Adam(m.parameters(), 1e-3, weight_decay=1e-4)
            fit(m, opt, X, Y, list(range(8)), 20, bg, K)
            p = predict(m, X, [8, 9], bg, K)
            print(f'  {K} frame(s): held-out corr {np.corrcoef(p.ravel(), yh.ravel())[0,1]:.3f}  mse {((p-yh)**2).mean():.3f} (do-nothing {((yh-Yn[:8,...,li].mean())**2).mean():.3f})', flush=True)
