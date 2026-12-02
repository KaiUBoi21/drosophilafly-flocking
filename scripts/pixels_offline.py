import sys; from pathlib import Path
import numpy as np, torch
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts')); sys.path.insert(0,str(ROOT))
from run_step5_reservoir import delayed, Readout, SETTLE
from flocking.world import SKY, FLOOR, FLY
X=np.load(ROOT/'cache'/'demo-X.npy'); Y=np.load(ROOT/'cache'/'feat-measured.npz')['Y']
print(X.shape,X.dtype)
bg=np.where(np.arange(32)[:,None]<16,SKY,FLOOR)*np.ones((1,64))
C=np.clip((bg-X)/(bg-FLY),0,1).reshape(X.shape[0],X.shape[1],X.shape[2],-1).astype(np.float32)
# pool 2x2 to keep size manageable
C=C.reshape(*C.shape[:3],16,2,32,2).mean((4,6)).reshape(*C.shape[:3],-1) if False else C.reshape(*C.shape[:3],16,2,32,2).mean((4,6)).reshape(*C.shape[:3],-1)
K=4;tr=list(range(8));te=[8,9]
Ftr,Fte=delayed(C[tr],K)[:,:,SETTLE:],delayed(C[te],K)[:,:,SETTLE:]
Ytr,Yte=Y[tr][:,:,SETTLE:],Y[te][:,:,SETTLE:]
R=Readout();R.fit_prepare(Ftr,Ytr)
for lam in [1,10,100,1000]:
    p=R.predict(Fte,R.solve(lam)); print('pixels ridge',lam,((p-Yte)**2).mean(),np.corrcoef(p.ravel(),Yte.ravel())[0,1])
