#!/usr/bin/env python3
"""Diagnostic: can a small NON-linear readout recover the teacher's command from the frozen, untrained brain?

Same data and split as diagnose_readout.py (Couzin teacher; groups 0-4 fit, 5 early-stops, 6 tests). Features
are cached so they are computed once. Readouts: ridge (fixed scaling) and a 1-hidden-layer MLP, on brain motor
states and on 4,000 random neurons; plus the same MLP on pooled pixels (1 and 4 frames) as the bar.
Brain weights are never trained. Label: TAUGHT (Couzin teacher), diagnostic only.

    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/probe_nonlinear.py --cache <dir>
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
from flocking.brain import build_policy
from flocking.agents import Couzin
from flocking.teach import collect_demos
from diagnose_readout import features, ridge_eval


def mlp_eval(F, Y, tr, va, te, hidden=128, epochs=60, seed=0, device='cpu'):
    torch.manual_seed(seed)
    flat = lambda idx: (F[idx].reshape(-1, F.shape[-1]).astype(np.float64), Y[idx].reshape(-1).astype(np.float32))
    (Xt, yt), (Xv, yv), (Xe, ye) = flat(tr), flat(va), flat(te)
    mu, sd = Xt.mean(0), Xt.std(0); sd = np.maximum(sd, 0.1*np.median(sd[sd > 0]))
    T = lambda x: torch.as_tensor(((x - mu)/sd).clip(-8, 8), dtype=torch.float32, device=device)
    Xt, Xv, Xe = T(Xt), T(Xv), T(Xe); yt_, yv_ = torch.as_tensor(yt, device=device), torch.as_tensor(yv, device=device)
    net = nn.Sequential(nn.Dropout(0.2), nn.Linear(Xt.shape[1], hidden), nn.Tanh(), nn.Linear(hidden, 1)).to(device)
    opt = torch.optim.Adam(net.parameters(), 1e-3, weight_decay=1e-3); best = (1e9, None, 0)
    for ep in range(epochs):
        net.train(); perm = torch.randperm(len(Xt), device=device)
        for i in range(0, len(Xt), 256):
            b = perm[i:i + 256]; opt.zero_grad(); nn.functional.mse_loss(net(Xt[b])[:, 0], yt_[b]).backward(); opt.step()
        net.eval()
        with torch.no_grad():
            v = float(nn.functional.mse_loss(net(Xv)[:, 0], yv_))
        if v < best[0]: best = (v, {k: x.clone() for k, x in net.state_dict().items()}, ep)
    net.load_state_dict(best[1]); net.eval()
    with torch.no_grad():
        p = net(Xe)[:, 0].cpu().numpy()
    return {'best_epoch': best[2], 'test_mse': float(((p - ye)**2).mean()), 'do_nothing_mse': float(((ye - yt.mean())**2).mean()),
            'corr': float(np.corrcoef(p, ye)[0, 1]), 'r2': float(1 - ((p - ye)**2).mean()/((ye - yt.mean())**2).mean())}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cache', required=True); ap.add_argument('--device', default='mps')
    ap.add_argument('--episodes', type=int, default=7); ap.add_argument('--steps', type=int, default=200); a = ap.parse_args()
    cache = Path(a.cache); cache.mkdir(parents=True, exist_ok=True); settle = 20; t0 = time.perf_counter()
    Xn, Yn = collect_demos(a.episodes, 10, a.steps, noise=0.15, teacher_cls=Couzin); Y = Yn[:, :, settle:]
    tr, va, te = list(range(a.episodes - 2)), [a.episodes - 2], [a.episodes - 1]
    report = {'label': 'TAUGHT (Couzin teacher), diagnostic only, brain untrained', 'setup': 'retina + uniform signs (pilot 4)'}
    bg = np.where(np.arange(32)[:, None] < 16, 0.85, 0.6)
    C = np.clip((bg - Xn[:, :, settle:].astype(np.float32))/(bg - 0.1), 0, 1)
    pool = C.reshape(*C.shape[:3], 8, 4, 16, 4).mean((4, 6)).reshape(*C.shape[:3], -1)
    f4 = np.concatenate([np.concatenate([pool[:, :, :1].repeat(k, 2), pool[:, :, :pool.shape[2] - k]], 2) if k else pool for k in range(4)], -1)
    for nm, F in (('pixels_1frame', pool), ('pixels_4frames', f4)):
        report[nm] = {'ridge': ridge_eval(F, Y, tr, va, te), 'mlp': mlp_eval(F, Y, tr, va, te)}; print(json.dumps({nm: report[nm]}), flush=True)
    f = cache/'feats.npz'
    if f.exists():
        d = np.load(f); M, H = d['M'], d['H']
    else:
        X = torch.as_tensor(Xn, device=a.device)
        policy = build_policy('measured', 123, eye='contrast', retina=True, uniform_signs=True).to(a.device)
        policy.calibrate_sequences(X[tr[0]])
        hidden = torch.as_tensor(np.random.default_rng(0).choice(policy.core.n, 4000, replace=False), device=a.device)
        M, H = features(policy, X, range(a.episodes), hidden, a.device, settle)
        np.savez(f, M=M.astype(np.float32), H=H.astype(np.float32))
    report['brain_seconds_total'] = time.perf_counter() - t0
    for nm, F in (('brain_motor', M), ('brain_hidden4000', H)):
        report[nm] = {'ridge': ridge_eval(F, Y, tr, va, te), 'mlp': mlp_eval(F, Y, tr, va, te)}; print(json.dumps({nm: report[nm]}), flush=True)
    report['total_seconds'] = time.perf_counter() - t0
    (ROOT/'results'/'step3-probe-nonlinear.json').write_text(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
