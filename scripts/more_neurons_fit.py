import sys; from pathlib import Path
import numpy as np, torch
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from run_step5_reservoir import SETTLE
d=np.load(ROOT/'cache'/'feat8000.npz'); F=d['F'].astype(np.float32); Y=np.load(ROOT/'cache'/'feat-measured.npz')['Y'][:6]
tr,te=[0,1,2,3],[4,5]
def prep(G): return G[:,:,SETTLE:].reshape(-1,G.shape[-1])
for nf in [2208,8708]:
    A,B=prep(F[tr][...,:nf]),prep(F[te][...,:nf]); mu,sd=A.mean(0),A.std(0)+1e-30
    Z=torch.as_tensor((A-mu)/sd);Zt=torch.as_tensor((B-mu)/sd);y=torch.as_tensor(prep(Y[tr][...,None])[:,0]);yt=prep(Y[te][...,None])[:,0]
    y=y-y.mean()
    # dual ridge: n samples ~ 30k
    K=(Z@Z.T).double(); ev,Q=torch.linalg.eigh(K); qy=Q.T@y.double()
    for lam in [0.01,0.1,0.3,1]:
        a=Q@(qy/(ev+lam*nf/1000*len(y)/1000)); p=(Zt@(Z.T@a.float())).numpy()+float(prep(Y[tr][...,None]).mean())
        print(nf,lam,np.corrcoef(np.clip(p,-1,1),yt)[0,1],flush=True)
