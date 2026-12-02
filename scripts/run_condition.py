"""Score one saved readout under one condition, without retraining (TAUGHT readout). One result file, saved after every layout.
usage: run_condition.py --tag T --readout pilot-trunk-real-s2 [--graph measured] [--target vision --kind silence --intact 0.5]
       [--blind] [--shock] [--layouts 200-211]"""
import argparse, json, time
import numpy as np
import torch
from subgraph_common import ROOT, DELAYS, make_policy, load_readout
import run_step5_reservoir as S5
from flocking.metrics import snapshot
from flocking.sim import run

ap = argparse.ArgumentParser()
ap.add_argument('--tag', required=True); ap.add_argument('--readout', required=True); ap.add_argument('--graph', default='measured')
ap.add_argument('--target', choices=['vision', 'brain']); ap.add_argument('--kind', choices=['silence', 'rewire']); ap.add_argument('--intact', type=float, default=1.0)
ap.add_argument('--blind', action='store_true'); ap.add_argument('--shock', action='store_true'); ap.add_argument('--layouts', default='200-211')
ap.add_argument('--steps', type=int, default=400); ap.add_argument('--device', default='mps')
a = ap.parse_args()
# Shock (RQ2, initial picks): 50% of photoreceptors masked for decisions 200-239; recovered = >= 0.9 of earlier polarization for 10 decisions.
SHOCK_START, SHOCK_T, SHOCK_P, REC_FRAC, REC_K = 200, 40, 0.5, 0.9, 10
lo, hi = map(int, a.layouts.split('-'))
path = ROOT/'results'/'subgraph'/f'{a.tag}.json'; path.parent.mkdir(parents=True, exist_ok=True)
rep = json.loads(path.read_text()) if path.exists() else {'tag': a.tag, 'label': 'TAUGHT readout, no retraining', 'config': vars(a), 'runs': []}
have = {r['seed'] for r in rep['runs']}
todo = [s for s in range(lo, hi + 1) if s not in have]
if todo:
    r, w, ids, ids_np = load_readout(a.readout, a.device)
    policy, info = make_policy(a.graph, a.device, a.target, a.kind, a.intact, spare=ids_np)
    rep['damage'] = info
    Base = S5.make_driver(S5.Features(policy, a.device), ids, r, w, DELAYS, a.device)
    signs = policy.input_signs.clone()
    mask = torch.as_tensor(np.random.default_rng(77).random(len(signs)) < SHOCK_P, device=signs.device)

    class Shocked(Base):
        def __init__(self, n, seed=0):
            super().__init__(n); self.t = 0; policy.input_signs.copy_(signs)
        def __call__(self, world, images=None):
            if self.t == SHOCK_START:
                policy.input_signs[mask] = 0
            if self.t == SHOCK_START + SHOCK_T:
                policy.input_signs.copy_(signs)
            self.t += 1
            return super().__call__(world, images)

    for s in todo:
        t0 = time.time()
        m, traj = run(Shocked if a.shock else Base, 10, a.steps, seed=s, see_others=not a.blind)
        phi = np.array([snapshot(traj['pos'][t], traj['heading'][t], traj['size'])['polarization'] for t in range(a.steps)])
        row = {'seed': s, 'seconds': round(time.time() - t0, 1), 'phi_every10': [round(float(phi[i:i + 10].mean()), 4) for i in range(0, a.steps, 10)],
               'phi_var_late': float(phi[a.steps//2:].var())} | {k: m[k] for k in S5.KEYS}
        if a.shock:
            pre = float(phi[120:SHOCK_START].mean()); after = phi[SHOCK_START + SHOCK_T:]
            ok = after >= REC_FRAC*pre
            rec = next((i for i in range(len(ok) - REC_K + 1) if ok[i:i + REC_K].all()), None)
            row |= {'phi_pre': pre, 'phi_min': float(phi[SHOCK_START:].min()), 'dip': pre - float(phi[SHOCK_START:].min()), 'recovery_decisions': rec}
        d = ROOT/'runs'/'subgraph'/a.tag; d.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(d/f'layout-{s}.npz', phi=phi, **traj)
        rep['runs'].append(row)
        p = [x['polarization'] for x in rep['runs']]
        rep['n'] = len(p); rep['polarization'] = float(np.mean(p)); rep['polarization_sd'] = float(np.std(p))
        rep['largest_cluster'] = float(np.mean([x['largest_cluster'] for x in rep['runs']]))
        rep['formation_rate'] = float(np.mean([x >= 0.5 for x in p]))      # share of layouts with polarization >= 0.5 (initial pick)
        rep['complete'] = len(p) == hi - lo + 1
        path.write_text(json.dumps(rep, indent=1))
        print(json.dumps({'tag': a.tag, 'layout': s, 'polarization': round(m['polarization'], 3), 'seconds': row['seconds']}), flush=True)
print('done', a.tag, rep.get('polarization'), flush=True)
