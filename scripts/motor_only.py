import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from run_step5_reservoir import delayed, Readout, SETTLE
d = np.load(ROOT/'cache'/'feat-measured.npz'); F, Y = d['F'], d['Y']
tr, te = list(range(8)), [8, 9]
for name, sl in [('motor708', slice(0, 708)), ('all2208', slice(0, 2208))]:
    for K in (1, 4):
        Ftr, Fte = delayed(F[tr][..., sl], K)[:, :, SETTLE:], delayed(F[te][..., sl], K)[:, :, SETTLE:]
        Ytr, Yte = Y[tr][:, :, SETTLE:], Y[te][:, :, SETTLE:]
        R = Readout(); R.fit_prepare(Ftr, Ytr)
        for lam in (1, 10, 100, 1000):
            p = R.predict(Fte, R.solve(lam))
            print(name, 'K', K, 'lam', lam, 'corr %.3f' % np.corrcoef(p.ravel(), Yte.ravel())[0, 1], flush=True)
