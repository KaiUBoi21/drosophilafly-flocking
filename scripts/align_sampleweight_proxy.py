"""Step 22b (offline): weighted LOSS. Ridge on the full gain-6 command with per-sample weights 1 + c*|alignment part|/sd (emphasise decisions
where alignment matters). Same cached data as align_weighted_offline.py. TAUGHT, LocalBoids (ours)."""
import sys; from pathlib import Path
import numpy as np, torch
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(ROOT/'scripts'))
from check_teacher_ablation import Rules
from run_step5_reservoir import delayed, SETTLE
from flocking.world import World
from flocking.agents import LocalBoids
d=np.load(ROOT/'cache'/'feat-measured.npz'); F,Y=d['F'],d['Y']
C=np.zeros(Y.shape+(2,),np.float32)
for e in range(10):
    w=World(10,seed=1000+e); lb=LocalBoids(10,seed=1000+e,noise=0.0); rng=np.random.default_rng(1007+e)
    r={'full':Rules(10,radius=20.0,w3=6.0),'align':Rules(10,radius=20.0,w1=0,w2=0,w3=6.0)}
    for t in range(Y.shape[2]):
        im=w.observe(); lab=lb(w,im)
        for i,k in enumerate(r): C[e,:,t,i]=r[k](w)
        w.step(np.clip(lab+0.15*rng.standard_normal(10),-1,1))
K=4;tr=list(range(8));te=[8,9]
Ftr,Fte=delayed(F[tr],K)[:,:,SETTLE:],delayed(F[te],K)[:,:,SETTLE:]
Xf=Ftr.reshape(-1,Ftr.shape[-1]); mu,sd=Xf.mean(0),Xf.std(0)+1e-30
Z=torch.as_tensor((Xf-mu)/sd,dtype=torch.float32)
yf=C[tr][:,:,SETTLE:,0].reshape(-1); ya=np.abs(yf-yf.mean()); ya=ya/ya.std()   # PROXY: label magnitude only
Zte=((Fte.reshape(-1,Fte.shape[-1])-mu)/sd); yte=C[te][:,:,SETTLE:,0].reshape(-1); yate=C[te][:,:,SETTLE:,1].reshape(-1)
for c in [0,1,3,10,30]:
    sw=torch.as_tensor(np.sqrt(1+c*ya),dtype=torch.float32)
    Zw=Z*sw[:,None]; ymw=float((yf*sw.numpy()**2).sum()/(sw.numpy()**2).sum())
    A=(Zw.T@Zw).double(); b=(Zw.T@(torch.as_tensor(yf-ymw,dtype=torch.float32)*sw)).double()
    ev,Q=torch.linalg.eigh(A); qb=Q.T@b
    for l in [10,30,100]:
        wv=(Q@(qb/(ev+l*len(yf)/1000))).float().numpy(); p=np.clip(Zte@wv+ymw,-1,1)
        print('c',c,'lam',l,'full corr',round(float(np.corrcoef(p,yte)[0,1]),3),'corr on high-align half',round(float(np.corrcoef(p[np.abs(yate)>np.median(np.abs(yate))],yte[np.abs(yate)>np.median(np.abs(yate))])[0,1]),3),flush=True)
