"""Step 9: which part of the LocalBoids command can the frozen-brain ridge readout read? (same trajectories as the cached features)"""
import sys; from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(ROOT/'scripts'))
from check_teacher_ablation import Rules
from run_step5_reservoir import delayed, Readout, SETTLE
from flocking.world import World
from flocking.agents import LocalBoids
d=np.load(ROOT/'cache'/'feat-measured.npz'); F,Y=d['F'],d['Y']
C=np.zeros(Y.shape+(3,),np.float32)
for e in range(10):
    w=World(10,seed=1000+e); lb=LocalBoids(10,seed=1000+e,noise=0.0); rng=np.random.default_rng(1007+e)
    r={'full':Rules(10,radius=20.0,w3=6.0),'align':Rules(10,radius=20.0,w1=0,w2=0,w3=6.0),'cohsep':Rules(10,radius=20.0,w3=0)}
    for t in range(Y.shape[2]):
        im=w.observe(); lab=lb(w,im)
        for i,k in enumerate(r): C[e,:,t,i]=r[k](w)
        w.step(np.clip(lab+0.15*rng.standard_normal(10),-1,1))
print('full vs cached label max abs diff',np.abs(C[...,0]-Y).max())
K=4;tr=list(range(8));te=[8,9]
Ftr,Fte=delayed(F[tr],K)[:,:,SETTLE:],delayed(F[te],K)[:,:,SETTLE:]
R=Readout();
for i,name in enumerate(['full','alignment-only','cohesion+separation-only']):
    ytr,yte=C[tr][:,:,SETTLE:,i],C[te][:,:,SETTLE:,i]
    R.fit_prepare(Ftr,ytr)
    best=max((np.corrcoef(R.predict(Fte,R.solve(l)).ravel(),yte.ravel())[0,1],l) for l in [3,10,30,100])
    print(name,'label sd',round(float(yte.std()),3),'brain ridge held-out corr',best,flush=True)
