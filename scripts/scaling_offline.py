import sys; from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from run_step5_reservoir import delayed, Readout, SETTLE
d=np.load(ROOT/'cache'/'feat-measured.npz'); F,Y=d['F'],d['Y']
tr=list(range(8));te=[8,9]
for nf,K in [(708+300,4),(708+800,4),(2208,1),(2208,2),(2208,4),(2208,8)]:
    G=F[...,:nf]
    Ftr,Fte=delayed(G[tr],K)[:,:,SETTLE:],delayed(G[te],K)[:,:,SETTLE:]
    R=Readout();R.fit_prepare(Ftr,Y[tr][:,:,SETTLE:])
    best=max(((np.corrcoef(R.predict(Fte,R.solve(l)).ravel(),Y[te][:,:,SETTLE:].ravel())[0,1]),l) for l in [3,10,30,100])
    print(nf,K,best,flush=True)
