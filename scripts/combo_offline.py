import sys; from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts')); sys.path.insert(0,str(ROOT))
from run_step5_reservoir import delayed, Readout, SETTLE
from flocking.world import SKY, FLOOR, FLY
d=np.load(ROOT/'cache'/'feat-measured.npz'); F,Y=d['F'],d['Y']
X=np.load(ROOT/'cache'/'demo-X.npy')
bg=np.where(np.arange(32)[:,None]<16,SKY,FLOOR)*np.ones((1,64))
C=np.clip((bg-X)/(bg-FLY),0,1).astype(np.float32)
C=C.reshape(*C.shape[:3],16,2,32,2).mean((4,6)).reshape(*C.shape[:3],-1)
tr=[0,1,2,3,4,5,6,7];te=[8,9]
Ytr,Yte=Y[tr][:,:,SETTLE:],Y[te][:,:,SETTLE:]
A=np.concatenate([F,C],-1)
Ftr,Fte=delayed(A[tr],4)[:,:,SETTLE:],delayed(A[te],4)[:,:,SETTLE:]
R=Readout();R.fit_prepare(Ftr,Ytr)
for lam in [3,10,30,100,300]:
    p=R.predict(Fte,R.solve(lam)); print('brain+pixels',lam,'corr %.3f'%np.corrcoef(p.ravel(),Yte.ravel())[0,1],flush=True)
