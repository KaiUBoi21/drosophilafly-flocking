"""Step 22 (offline): weighted alignment. Fit the alignment component and the cohesion+separation component of the LocalBoids command
as SEPARATE ridge readouts (own lambda each), recombine as cohsep + alpha*align. Same cached trajectories as reservoir_components.py.
TAUGHT, LocalBoids gain 6 (ours). Score: corr with the full gain-6 command, and corr of the alignment part alone."""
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
K=4;tr=list(range(8));te=[8,9]
Ftr,Fte=delayed(F[tr],K)[:,:,SETTLE:],delayed(F[te],K)[:,:,SETTLE:]
P={};
for i,name in [(0,'full'),(1,'align'),(2,'cohsep')]:
    R=Readout(); R.fit_prepare(Ftr,C[tr][:,:,SETTLE:,i]); yte=C[te][:,:,SETTLE:,i]
    for l in [1,3,10,30,100,300]:
        P[(name,l)]=R.predict(Fte,R.solve(l))
        print(name,l,round(float(np.corrcoef(P[(name,l)].ravel(),yte.ravel())[0,1]),3),flush=True)
yf,ya=C[te][:,:,SETTLE:,0],C[te][:,:,SETTLE:,1]
print('--- combos: cohsep(lam) + alpha*align(lam), corr with full / align-part')
for lc in [10,30]:
  for la in [3,10,30,100]:
    for al in [1,1.5,2,3]:
        p=np.clip(P[('cohsep',lc)]+al*P[('align',la)],-1,1)
        print(lc,la,al,'full',round(float(np.corrcoef(p.ravel(),yf.ravel())[0,1]),3),'align-part corr',round(float(np.corrcoef((p-P[('cohsep',lc)]).ravel(),ya.ravel())[0,1]),3),flush=True)
