"""Step 7: does a larger input gain make the frozen brain's states more informative? 4 train groups, 2 test groups."""
import sys, time; from pathlib import Path
import numpy as np, torch
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(ROOT/'scripts'))
from run_step5_reservoir import Features, delayed, Readout, SETTLE
from flocking.brain import build_policy
dev='mps'; gain=float(sys.argv[1])
X=torch.as_tensor(np.load(ROOT/'cache'/'demo-X.npy')[:6],device=dev); Y=np.load(ROOT/'cache'/'feat-measured.npz')['Y'][:6]
pol=build_policy('measured',123,eye='contrast',retina=True,uniform_signs=True).to(dev).eval()
orig=pol.drive_for; pol.drive_for=lambda im: orig(im)*gain
f=Features(pol,dev); sd=f.run_episodes(X[:1],stats=True)
motor=pol.motor_ids.cpu().numpy(); order=np.argsort(-sd); order=order[~np.isin(order,motor)]
ids=np.concatenate([motor,order[:1500]])
F=f.run_episodes(X,torch.as_tensor(ids,device=dev))
tr,te=[0,1,2,3],[4,5]; K=2
R=Readout(); R.fit_prepare(delayed(F[tr],K)[:,:,SETTLE:],Y[tr][:,:,SETTLE:])
for l in [1,10,100]:
    p=R.predict(delayed(F[te],K)[:,:,SETTLE:],R.solve(l)); print('gain',gain,'lam',l,'corr',np.corrcoef(p.ravel(),Y[te][:,:,SETTLE:].ravel())[0,1],flush=True)
