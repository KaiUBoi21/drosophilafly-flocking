#!/usr/bin/env python3
"""Step 7 prep: record frozen-brain features for LocalBoids demos once and save them, so readouts can be tried offline."""
import sys, time, json
from pathlib import Path
import numpy as np, torch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
from run_step5_reservoir import Features
from flocking.agents import LocalBoids
from flocking.brain import build_policy
from flocking.teach import collect_demos

graph, dev = sys.argv[1], 'mps'; flip = (sys.argv[2] == '1', sys.argv[3] == '1'); tag = sys.argv[4]
Xn, Yn = collect_demos(10, 10, 400, noise=0.15, teacher_cls=LocalBoids)
X = torch.as_tensor(Xn, device=dev)
policy = build_policy(graph, 123, eye='contrast', retina=True, retina_flip=flip, uniform_signs=True).to(dev).eval()
f = Features(policy, dev)
sd = f.run_episodes(X[:1], stats=True)
motor = policy.motor_ids.cpu().numpy()
order = np.argsort(-sd); order = order[~np.isin(order, motor)]
ids_np = np.concatenate([motor, order[:1500]])
t = time.time()
F = f.run_episodes(X, torch.as_tensor(ids_np, device=dev))
print('features', F.shape, time.time()-t, flush=True)
np.savez(ROOT/'cache'/f'feat-{graph}-{tag}.npz', F=F, Y=Yn, ids=ids_np)
