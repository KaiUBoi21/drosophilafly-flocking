"""Step 11: does more demonstration data raise the frozen-brain readout? Train on 1..8 groups, test on groups 8-9 (cached gain-6 features)."""
import sys; from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from run_step5_reservoir import delayed, Readout, SETTLE
d=np.load(ROOT/'cache'/'feat-measured.npz'); F,Y=d['F'],d['Y']; K=4; te=[8,9]
Fte=delayed(F[te],K)[:,:,SETTLE:]; yte=Y[te][:,:,SETTLE:]
for n in [1,2,4,6,8]:
    R=Readout(); R.fit_prepare(delayed(F[:n],K)[:,:,SETTLE:],Y[:n][:,:,SETTLE:])
    r=max((np.corrcoef(R.predict(Fte,R.solve(l)).ravel(),yte.ravel())[0,1],l) for l in [3,10,30,100,300])
    tr=np.corrcoef(R.predict(delayed(F[:n],K)[:,:,SETTLE:],R.solve(r[1])).ravel(),Y[:n][:,:,SETTLE:].ravel())[0,1]
    print(n,'groups: test corr %.3f (lam %g), train corr %.3f'%(r[0],r[1],tr),flush=True)
