import sys; from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from run_step5_reservoir import delayed, Readout, SETTLE
tags=sys.argv[1:]
Fs=[np.load(ROOT/'cache'/('feat-measured.npz' if t=='base' else f'feat-measured-{t}.npz')) for t in tags]
Y=Fs[0]['Y']; tr=list(range(8)); te=[8,9]
Ytr,Yte=Y[tr][:,:,SETTLE:],Y[te][:,:,SETTLE:]
def go(name,F):
    Ftr,Fte=delayed(F[tr],4)[:,:,SETTLE:],delayed(F[te],4)[:,:,SETTLE:]
    R=Readout(); R.fit_prepare(Ftr,Ytr)
    print(name,{lam:round(float(np.corrcoef(R.predict(Fte,R.solve(lam)).ravel(),Yte.ravel())[0,1]),3) for lam in (3,10,30,100,300)},flush=True)
for t,f in zip(tags,Fs): go(t,f['F'])
go('concat',np.concatenate([f['F'] for f in Fs],-1))
