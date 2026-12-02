"""Step 9: do many more recorded neurons raise the frozen brain's readout? 6 groups, top-6000 neurons by variance."""
import sys, time; from pathlib import Path
import numpy as np, torch
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(ROOT/'scripts'))
from run_step5_reservoir import Features
from flocking.brain import build_policy
dev='mps'
X=torch.as_tensor(np.load(ROOT/'cache'/'demo-X.npy')[:6],device=dev)
pol=build_policy('measured',123,eye='contrast',retina=True,uniform_signs=True).to(dev).eval()
f=Features(pol,dev); sd=f.run_episodes(X[:1],stats=True)
motor=pol.motor_ids.cpu().numpy(); order=np.argsort(-sd); order=order[~np.isin(order,motor)]
ids=np.concatenate([motor,order[:8000]])
t=time.time(); F=f.run_episodes(X,torch.as_tensor(ids,device=dev)).astype(np.float16)
print('rec',F.shape,time.time()-t,flush=True)
np.savez(ROOT/'cache'/'feat8000.npz',F=F,ids=ids,sd=sd[ids])
