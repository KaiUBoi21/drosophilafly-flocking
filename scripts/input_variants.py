"""Step 11: which way of feeding the image to the photoreceptors makes the frozen brain's states most informative?
4 train / 2 test groups (LocalBoids gain 6 demos, cached), 1500+708 neurons, 2 delays. Variants: gain, motion (temporal difference), random signs."""
import sys, time; from pathlib import Path
import numpy as np, torch
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(ROOT/'scripts'))
from run_step5_reservoir import delayed, Readout, SETTLE
from flocking.brain import build_policy
from flocking.world import SKY, FLOOR, FLY
dev='mps'; variant=sys.argv[1]
X=torch.as_tensor(np.load(ROOT/'cache'/'demo-X.npy')[:6],device=dev); Y=np.load(ROOT/'cache'/'feat-measured.npz')['Y'][:6]
signs = variant == 'randsigns'
pol=build_policy('measured',123,eye='contrast',retina=True,uniform_signs=not signs).to(dev).eval()
prev=[None]; gain=1.0; a=0.0
if variant.startswith('gain'): gain=float(variant[4:])
if variant.startswith('motion'): a=float(variant[6:])
def drive_for(images):
    f=((pol.background-images.flatten(1))/(pol.background-FLY)).clamp(0,1)
    g=f if prev[0] is None else f+a*(f-prev[0])
    prev[0]=f
    d=torch.zeros(pol.core.n,len(images),device=images.device)
    d[pol.sensory_ids]=(g*gain)[:,pol.feature_ids].T*pol.input_signs[:,None]
    return d
pol.drive_for=drive_for
def episodes(ids=None, stats=False):
    out=[]; s1=s2=0; cnt=0
    with torch.no_grad():
        for e in range(len(X)):
            state=torch.zeros(pol.core.n,X.shape[1],device=dev); prev[0]=None; rows=[]
            for t in range(X.shape[2]):
                state=pol.step_state(state,X[e][:,t].float())
                if stats and t>=SETTLE:
                    sc=state.cpu().double(); s1=s1+sc.sum(1); s2=s2+sc.square().sum(1); cnt+=sc.shape[1]
                if ids is not None: rows.append(state[ids].T.cpu())
            if ids is not None: out.append(torch.stack(rows,1).numpy())
            if stats: break
    if stats:
        m=s1/cnt; return (s2/cnt-m**2).clamp_min(0).sqrt().numpy()
    return np.stack(out)
sd=episodes(stats=True); motor=pol.motor_ids.cpu().numpy(); order=np.argsort(-sd); order=order[~np.isin(order,motor)]
ids=torch.as_tensor(np.concatenate([motor,order[:1500]]),device=dev)
F=episodes(ids); tr,te=[0,1,2,3],[4,5]; K=2
R=Readout(); R.fit_prepare(delayed(F[tr],K)[:,:,SETTLE:],Y[tr][:,:,SETTLE:])
res={l:float(np.corrcoef(R.predict(delayed(F[te],K)[:,:,SETTLE:],R.solve(l)).ravel(),Y[te][:,:,SETTLE:].ravel())[0,1]) for l in [0.3,1,3,10]}
print(variant,res,flush=True)
