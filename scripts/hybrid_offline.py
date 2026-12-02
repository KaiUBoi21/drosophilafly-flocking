"""Step 15 (offline): CNN on 4 contrast frames, with / without the frozen-brain ridge prediction as one extra input. HYBRID, TAUGHT."""
import sys, json; from pathlib import Path
import numpy as np, torch
from torch import nn
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts')); sys.path.insert(0,str(ROOT))
from run_step5_reservoir import delayed, Readout, SETTLE
from flocking.world import SKY, FLOOR, FLY
dev='mps'
d=np.load(ROOT/'cache'/'feat-measured.npz'); F,Y=d['F'],d['Y']
X=np.load(ROOT/'cache'/'demo-X.npy')
bg=np.where(np.arange(32)[:,None]<16,SKY,FLOOR)*np.ones((1,64))
C=np.clip((bg-X)/(bg-FLY),0,1).astype(np.float32)           # [E,N,T,32,64]
K=4; tr=list(range(8)); te=[8,9]
def ridge_preds(lam=10):
    out=np.zeros(Y.shape,np.float32)
    folds=[tr[i::4] for i in range(4)]
    for f in folds:                                           # out-of-fold for train groups
        fit=[g for g in tr if g not in f]
        R=Readout(); R.fit_prepare(delayed(F[fit],K)[:,:,SETTLE:],Y[fit][:,:,SETTLE:])
        out[f,:,SETTLE:]=R.predict(delayed(F[f],K)[:,:,SETTLE:],R.solve(lam))
    R=Readout(); R.fit_prepare(delayed(F[tr],K)[:,:,SETTLE:],Y[tr][:,:,SETTLE:])
    out[te,:,SETTLE:]=R.predict(delayed(F[te],K)[:,:,SETTLE:],R.solve(lam))
    return out
P=ridge_preds()
def stack(eps,t0=SETTLE):                                     # frames t-3..t
    idx=[(e,n,t) for e in eps for n in range(Y.shape[1]) for t in range(t0,Y.shape[2])]
    return np.array(idx)
class Net(nn.Module):
    def __init__(s,use_brain):
        super().__init__(); s.use=use_brain
        s.c=nn.Sequential(nn.Conv2d(4,16,5,stride=2,padding=2),nn.ReLU(),nn.Conv2d(16,32,5,stride=2,padding=2),nn.ReLU(),nn.Conv2d(32,32,3,stride=2,padding=1),nn.ReLU(),nn.Flatten())
        s.h=nn.Sequential(nn.Linear(32*4*8+(1 if use_brain else 0),128),nn.ReLU(),nn.Dropout(0.3),nn.Linear(128,1))
    def forward(s,x,p):
        z=s.c(x)
        if s.use: z=torch.cat([z,p[:,None]],1)
        return s.h(z)[:,0]
Ct=torch.as_tensor(C,device=dev); Pt=torch.as_tensor(P,device=dev); Yt=torch.as_tensor(Y,device=dev)
def batch(idx):
    e,n,t=[torch.as_tensor(idx[:,i],device=dev) for i in range(3)]
    x=torch.stack([Ct[e,n,t-k] for k in range(4)],1)
    return x,Pt[e,n,t],Yt[e,n,t]
def run(use_brain,shuffle=False,epochs=12,seed=0):
    torch.manual_seed(seed); np.random.seed(seed)
    net=Net(use_brain).to(dev); opt=torch.optim.AdamW(net.parameters(),1e-3,weight_decay=1e-2)
    itr,ite=stack(tr),stack(te)
    if shuffle: perm=np.random.permutation(len(itr))
    for ep in range(epochs):
        net.train(); order=np.random.permutation(len(itr))
        for i in range(0,len(order),256):
            b=itr[order[i:i+256]]; x,p,y=batch(b)
            if shuffle: p=Pt[tuple(torch.as_tensor(itr[perm[order[i:i+256]]][:,j],device=dev) for j in range(3))]
            loss=((net(x,p)-y)**2).mean(); opt.zero_grad(); loss.backward(); opt.step()
    net.eval(); pr=[]
    with torch.no_grad():
        for i in range(0,len(ite),1024):
            x,p,y=batch(ite[i:i+1024]); pr.append(net(x,p).clamp(-1,1).cpu().numpy())
    pr=np.concatenate(pr); yt=Yt[tuple(torch.as_tensor(ite[:,j],device=dev) for j in range(3))].cpu().numpy()
    return float(np.corrcoef(pr,yt)[0,1]), float(((pr-yt)**2).mean())
yte=Y[te][:,:,SETTLE:]; print('ridge-only held-out corr',float(np.corrcoef(P[te][:,:,SETTLE:].ravel(),yte.ravel())[0,1]),flush=True)
for name,kw in [('cnn pixels only',dict(use_brain=False)),('cnn + brain',dict(use_brain=True)),('cnn + shuffled brain',dict(use_brain=True,shuffle=True))]:
    for seed in (0,1):
        print(name,'seed',seed,run(seed=seed,**kw),flush=True)
