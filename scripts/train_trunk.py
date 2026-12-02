"""Train the Trunk-only readout (TAUGHT: LocalBoids gain 12 teacher, imitation + DAgger, weighted ridge) on one frozen graph.
Same recipe as step 23; the only change is which neurons are read (motor + 1500 most active other Trunk neurons).
Resumable: features and readouts are saved after every round.
usage: train_trunk.py --graph measured --seed 2 --name pilot-trunk-real-s2"""
import argparse, functools, json, time
import numpy as np
import torch
from subgraph_common import ROOT, DELAYS, make_policy, trunk_ids
import run_step5_reservoir as S5
from flocking.agents import LocalBoids
from flocking.sim import run
from flocking.teach import collect_demos, collect_dagger_stateless

ap = argparse.ArgumentParser()
ap.add_argument('--graph', default='measured'); ap.add_argument('--seed', type=int, default=2); ap.add_argument('--name', required=True)
ap.add_argument('--layouts', default='100-111'); ap.add_argument('--select', default='trunk', choices=['trunk', 'all']); ap.add_argument('--smoke', action='store_true'); ap.add_argument('--device', default='mps')
a = ap.parse_args()
S5.LABEL_WEIGHT = 30.0; LAM = 100.0; BETAS = [0.5, 0.25, 0.0, 0.0]; K = DELAYS; SETTLE = S5.SETTLE
n_groups, steps, loop_steps, flies, collect_eps = 10, 400, 400, 10, 4
lo, hi = map(int, a.layouts.split('-')); layouts = list(range(lo, hi + 1)); dev_layouts = [100, 101, 102]
if a.smoke:
    BETAS, n_groups, steps, loop_steps, flies, collect_eps, layouts, dev_layouts = [0.5], 4, 40, 40, 3, 1, [100], [100]
out = ROOT/'runs'/a.name; cache = ROOT/'cache'/a.name; out.mkdir(parents=True, exist_ok=True); cache.mkdir(parents=True, exist_ok=True)
results = ROOT/'results'/f'{a.name}.json'
T0 = time.time()


def log(**x):
    print(json.dumps(x | {'t': round(time.time() - T0)}), flush=True)


Teacher = functools.partial(LocalBoids, align_gain=12.0)
policy, _ = make_policy(a.graph, a.device); feats = S5.Features(policy, a.device)
done = json.loads(results.read_text()) if results.exists() else None
report = done or {'name': a.name, 'label': f'TAUGHT (LocalBoids gain 12), imitation + DAgger; frozen connectome, weighted ridge readout, neurons read: {a.select}', 'select': a.select,
                  'graph': a.graph, 'dagger_seed': a.seed, 'lambda': LAM, 'label_weight': 30.0, 'layouts': layouts, 'rounds': []}
if report.get('complete'):
    log(stage='already complete'); raise SystemExit
start_round = len(report['rounds'])
Xn, Yn = collect_demos(n_groups, flies, steps, noise=0.15, teacher_cls=Teacher, device=a.device)
held = [n_groups - 2, n_groups - 1]; train_eps = list(range(n_groups - 2))
if start_round == 0:
    X = torch.as_tensor(Xn, device=a.device)
    sd = feats.run_episodes(X[:1], stats=True); motor = policy.motor_ids.cpu().numpy()
    if a.select == 'trunk':
        ids_np = trunk_ids(policy, sd)
    else:                       # old (step 23) selection: motor + the 1500 most active neurons anywhere
        order = np.argsort(-sd); ids_np = np.concatenate([motor, order[~np.isin(order, motor)][:1500]])
    ids = torch.as_tensor(ids_np, device=a.device)
    log(stage='neurons', n=len(ids_np), sd_motor_mean=float(sd[motor].mean()), sd_top=float(sd[ids_np[len(motor)]]), sd_at_cut=float(sd[ids_np[-1]]))
    F = feats.run_episodes(X, ids); Y = Yn; del X
    np.save(cache/'ids.npy', ids_np); log(stage='features')
else:
    ids_np = np.load(cache/'ids.npy'); ids = torch.as_tensor(ids_np, device=a.device)
    F = np.load(cache/'F.npy'); Y = np.load(cache/'Y.npy'); log(stage='resumed', rounds_done=start_round)
train_eps = [e for e in range(len(F)) if e not in held]


def fit():
    r = S5.Readout(); r.fit_prepare(S5.delayed(F[train_eps], K)[:, :, SETTLE:], Y[train_eps][:, :, SETTLE:])
    return r, r.solve(LAM)


def score(tag, r, w, seeds):
    pred = r.predict(S5.delayed(F[held], K)[:, :, SETTLE:], w); hy = Y[held][:, :, SETTLE:]
    Driver = S5.make_driver(feats, ids, r, w, K, a.device); runs = []
    for s in seeds:
        m, traj = run(Driver, flies, loop_steps, seed=s)
        runs.append({'seed': s} | {k: m[k] for k in S5.KEYS})
        np.savez_compressed(out/f'loop-{tag}-{s}.npz', **traj)
        log(stage=tag, layout=s, polarization=round(m['polarization'], 3))
    return {'tag': tag, 'heldout_mse': float(((pred - hy)**2).mean()), 'heldout_corr': float(np.corrcoef(pred.ravel(), hy.ravel())[0, 1]),
            'do_nothing_mse': float(((hy - Y[train_eps][:, :, SETTLE:].mean())**2).mean()), 'runs': runs,
            'polarization': float(np.mean([x['polarization'] for x in runs])), 'largest_cluster': float(np.mean([x['largest_cluster'] for x in runs]))}


for rnd in range(start_round, len(BETAS) + 1):
    if rnd > start_round or rnd == 0:
        pass
    if rnd > 0:
        r, w = fit()
        Driver = S5.make_driver(feats, ids, r, w, K, a.device)
        Xd, Yd = collect_dagger_stateless(Driver(flies), collect_eps, flies, steps, BETAS[rnd - 1], seed0=5000 + 10000*a.seed + 100*(rnd - 1), teacher_cls=Teacher)
        F = np.concatenate([F, feats.run_episodes(torch.as_tensor(Xd, device=a.device), ids)]); Y = np.concatenate([Y, Yd])
        train_eps = [e for e in range(len(F)) if e not in held]; log(stage='collected', round=rnd)
    r, w = fit()
    final = rnd == len(BETAS)
    np.savez(out/f'readout-round{rnd}.npz', w=w, mu=r.mu, sd=r.sd, ym=r.ym, ids=ids_np)
    entry = score(f'round{rnd}', r, w, layouts if final else dev_layouts)
    np.save(cache/'F.npy', F[:n_groups + collect_eps*rnd]); np.save(cache/'Y.npy', Y[:n_groups + collect_eps*rnd])
    report['rounds'].append(entry)
    if final:
        np.savez(out/'readout.npz', w=w, mu=r.mu, sd=r.sd, ym=r.ym, ids=ids_np); report['complete'] = True
        report['final_polarization'] = entry['polarization']
    results.write_text(json.dumps(report, indent=2))
    log(stage=f'round{rnd}-done', polarization=entry['polarization'], corr=entry['heldout_corr'])
log(stage='done')
