#!/usr/bin/env python3
"""Diagnostic: does the UNTRAINED fly brain's state carry the teacher's command?

Run the frozen, untrained brain forward over Couzin-teacher demonstrations, record the states of
(a) its motor neurons and (b) a random 4,000-neuron sample of the whole brain, and fit a ridge-regression
linear readout from those states to the teacher's command on training groups. Score on held-out groups.
No brain weights are trained. Also fits the same readout on raw contrast pixels (1 frame, and 4 frames
pooled) as a reference. Label: TAUGHT (Couzin teacher), diagnostic only.

    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/diagnose_readout.py --device mps
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from flocking.brain import build_policy
from flocking.agents import Couzin
from flocking.teach import collect_demos

SETUPS = {'retina+ones (pilot 4)': dict(retina=True, uniform_signs=True), 'random map (pilots 1-2)': dict(retina=False, uniform_signs=False)}


def features(policy, X, ep_idx, hidden_ids, device, settle):
    """X [E,N,T,H,W]: per episode run all N flies as a batch, statefully. Returns motor [E,N,T',M], hidden [E,N,T',K]."""
    mot, hid = [], []
    with torch.no_grad():
        for e in ep_idx:
            seq = X[e]; state = torch.zeros(policy.core.n, seq.shape[0], device=device); m, h = [], []
            for t in range(seq.shape[1]):
                state = policy.step_state(state, seq[:, t].float())
                if t >= settle:
                    m.append(state[policy.motor_ids].T.cpu().numpy()); h.append(state[hidden_ids].T.cpu().numpy())
            mot.append(np.stack(m, 1)); hid.append(np.stack(h, 1))
    return np.stack(mot), np.stack(hid)


def ridge_eval(F, Y, tr, va, te):
    """F [E,N,T,D], Y [E,N,T]. Standardise on train, pick lambda on val, report test."""
    flat = lambda idx: (F[idx].reshape(-1, F.shape[-1]).astype(np.float64), Y[idx].reshape(-1).astype(np.float64))
    (Xt, yt), (Xv, yv), (Xe, ye) = flat(tr), flat(va), flat(te)
    mu, sd = Xt.mean(0), Xt.std(0)
    keep = sd > 1e-6*sd.max()                       # drop features that never vary (they blow up when standardised)
    mu, sd = mu[keep], np.maximum(sd[keep], 0.1*np.median(sd[keep]))      # floor: a feature that barely varies in training must not explode on test
    Xt, Xv, Xe = (Xt[:, keep] - mu)/sd, (Xv[:, keep] - mu)/sd, (Xe[:, keep] - mu)/sd
    ym = yt.mean(); A = Xt.T @ Xt; b = Xt.T @ (yt - ym)
    best = None
    for lam in [1e0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7]:
        w = np.linalg.solve(A + lam*len(Xt)/1000*np.eye(len(A)), b)
        mse = float(((Xv @ w + ym - yv)**2).mean())
        if best is None or mse < best[0]: best = (mse, lam, w)
    _, lam, w = best; p = Xe @ w + ym
    return {'lambda': lam, 'test_mse': float(((p - ye)**2).mean()), 'do_nothing_mse': float(((ye - ym)**2).mean()),
            'corr': float(np.corrcoef(p, ye)[0, 1]), 'r2': float(1 - ((p - ye)**2).mean()/((ye - ym)**2).mean())}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--device', default='mps'); ap.add_argument('--episodes', type=int, default=7)
    ap.add_argument('--steps', type=int, default=200); ap.add_argument('--pixels-only', action='store_true'); a = ap.parse_args()
    settle = 20; t0 = time.perf_counter()
    Xn, Yn = collect_demos(a.episodes, 10, a.steps, noise=0.15, teacher_cls=Couzin)
    X = torch.as_tensor(Xn, device=a.device); Y = Yn[:, :, settle:]
    tr, va, te = list(range(a.episodes - 2)), [a.episodes - 2], [a.episodes - 1]
    report = {'label': 'TAUGHT (Couzin teacher), diagnostic only, brain untrained', 'episodes': a.episodes, 'steps': a.steps, 'settle': settle}
    # pixel reference
    bg = np.where(np.arange(32)[:, None] < 16, 0.85, 0.6)
    C = np.clip((bg - Xn[:, :, settle:].astype(np.float32))/(bg - 0.1), 0, 1)
    pool = C.reshape(*C.shape[:3], 8, 4, 16, 4).mean((4, 6)).reshape(*C.shape[:3], -1)           # 8x16 pooled
    f1 = pool; f4 = np.concatenate([np.roll(pool, k, axis=2) for k in range(4)], -1)      # (first 3 decisions wrap; negligible)
    report['pixels_8x16_1frame'] = ridge_eval(f1, Y, tr, va, te); report['pixels_8x16_4frames'] = ridge_eval(f4, Y, tr, va, te)
    print(json.dumps({'ref': 'pixels', '1frame': report['pixels_8x16_1frame'], '4frames': report['pixels_8x16_4frames']}), flush=True)
    if a.pixels_only:
        return
    for name, kw in SETUPS.items():
        policy = build_policy('measured', 123, eye='contrast', **kw).to(a.device)
        policy.calibrate_sequences(X[tr[0]])
        rng = np.random.default_rng(0); hidden = torch.as_tensor(rng.choice(policy.core.n, 4000, replace=False), device=a.device)
        t = time.perf_counter(); M, H = features(policy, X, range(a.episodes), hidden, a.device, settle)
        r = {'feature_seconds': time.perf_counter() - t, 'motor_dims': M.shape[-1],
             'motor_state_sd_over_time': float(M.std(2).mean()), 'motor_state_mean': float(np.abs(M).mean()),
             'motor': ridge_eval(M, Y, tr, va, te), 'hidden4000': ridge_eval(H, Y, tr, va, te)}
        report[name] = r; print(json.dumps({name: r}), flush=True)
    report['total_seconds'] = time.perf_counter() - t0
    (ROOT/'results'/'step3-diagnose-readout.json').write_text(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
