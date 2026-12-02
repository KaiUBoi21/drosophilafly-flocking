#!/usr/bin/env python3
"""Overfit test: can the training path drive the loss down on 4 fixed sequences (no held-out data)?

Uses the pilot-4 setup (retina map, uniform signs, Couzin teacher, frozen readout). The 4 windows
(4 flies x 24 decisions, last 8 are scored) are the same every step. A working training path must
get well below the do-nothing loss (mean square of the targets). Label: TAUGHT (Couzin), diagnostic only.

    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/overfit_test.py --lrs 0.003,0.01,0.03
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from flocking.brain import build_policy
from flocking.agents import Couzin
from flocking.teach import collect_demos, train

ap = argparse.ArgumentParser(); ap.add_argument('--lrs', default='0.003,0.01,0.03'); ap.add_argument('--steps', type=int, default=40)
ap.add_argument('--device', default='mps'); a = ap.parse_args()
Xn, Yn = collect_demos(2, 10, 140, noise=0.15, teacher_cls=Couzin)
sl = (slice(0, 1), slice(0, 4), slice(100, 124))
X, Y = torch.as_tensor(Xn[sl], device=a.device), torch.as_tensor(Yn[sl], device=a.device)
target = Yn[sl][..., 16:]; do_nothing = float((target**2).mean()); print(json.dumps({'do_nothing_loss': do_nothing, 'target_sd': float(target.std())}), flush=True)
policy = build_policy('measured', 123, eye='contrast', retina=True, uniform_signs=True).to(a.device)
policy.calibrate_sequences(torch.as_tensor(Xn[0], device=a.device))
fresh = {k: v.detach().cpu().clone() for k, v in policy.state_dict().items()}
out = {'label': 'TAUGHT (Couzin), diagnostic only', 'do_nothing_loss': do_nothing, 'runs': []}
for lr in [float(x) for x in a.lrs.split(',')]:
    policy.load_state_dict(fresh); t = time.perf_counter()
    _, h = train(policy, X, Y, [0], a.steps, window=8, batch=4, lr=lr, log=lambda x: None, warm=16)
    l = [x['loss'] for x in h]
    r = {'lr': lr, 'first5': float(np.mean(l[:5])), 'mid': float(np.mean(l[15:25])), 'last5': float(np.mean(l[-5:])), 'min': float(min(l)),
         'last5_pinned': float(np.mean([x['pinned'] for x in h[-5:]])), 'seconds': time.perf_counter() - t, 'losses': l}
    out['runs'].append(r); print(json.dumps({k: v for k, v in r.items() if k != 'losses'}), flush=True)
(ROOT/'results'/'step3-overfit-test.json').write_text(json.dumps(out, indent=2))
