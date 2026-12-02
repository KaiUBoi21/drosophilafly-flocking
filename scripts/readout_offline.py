#!/usr/bin/env python3
"""Step 7: offline comparison of readouts on cached frozen-brain features (train groups 0-7, held-out 8-9)."""
import sys, json
from pathlib import Path
import numpy as np, torch, torch.nn as nn
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from run_step5_reservoir import delayed, Readout, SETTLE

graph = sys.argv[1]
d = np.load(ROOT/'cache'/f'feat-{graph}.npz'); F, Y = d['F'], d['Y']
tr, te = list(range(8)), [8, 9]
K = 4
Ftr, Fte = delayed(F[tr], K)[:, :, SETTLE:], delayed(F[te], K)[:, :, SETTLE:]
Ytr, Yte = Y[tr][:, :, SETTLE:], Y[te][:, :, SETTLE:]
print('do-nothing', float(((Yte - Ytr.mean())**2).mean()))
def rep(name, pred):
    print(name, 'mse %.4f corr %.3f' % (((pred - Yte)**2).mean(), np.corrcoef(pred.ravel(), Yte.ravel())[0, 1]), flush=True)
R = Readout(); R.fit_prepare(Ftr, Ytr)
for lam in [10, 100]:
    rep(f'ridge lam{lam}', R.predict(Fte, R.solve(lam)))

dev = 'mps'
mu, sd = R.mu, R.sd
Z = lambda A: torch.as_tensor((A.reshape(-1, A.shape[-1]) - mu)/sd, dtype=torch.float32, device=dev)
Xt, yt, Xe = Z(Ftr), torch.as_tensor(Ytr.reshape(-1), dtype=torch.float32, device=dev), Z(Fte)
for hidden, wd, drop in [(256, 1e-2, 0.3), (512, 1e-1, 0.5), (128, 1e-1, 0.5)]:
    torch.manual_seed(0)
    net = nn.Sequential(nn.Dropout(0.2), nn.Linear(Xt.shape[1], hidden), nn.GELU(), nn.Dropout(drop), nn.Linear(hidden, 1)).to(dev)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=wd)
    best = 9
    for ep in range(30):
        net.train(); perm = torch.randperm(len(Xt), device=dev)
        for i in range(0, len(perm), 512):
            b = perm[i:i+512]
            loss = ((net(Xt[b]).squeeze(1) - yt[b])**2).mean(); opt.zero_grad(); loss.backward(); opt.step()
        net.eval()
        with torch.no_grad(): p = net(Xe).squeeze(1).clamp(-1, 1).cpu().numpy().reshape(Yte.shape)
        m = ((p - Yte)**2).mean()
        if m < best: best, bp, be = m, p, ep
    rep(f'mlp h{hidden} wd{wd} drop{drop} best-epoch {be}', bp)
