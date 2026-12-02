#!/usr/bin/env python3
"""Step 5: the connectome as a FIXED reservoir, only a linear (ridge) readout is trained. Label: TAUGHT (ParkerBoids), imitation + DAgger.

Idea taken from ENSOphilia (nicpittman/ENSOphilia RESULTS.md): keep the measured wiring frozen, run it as a recurrent
reservoir, fit a ridge readout on many neurons' states in closed form, and compare with rewired wiring. No
back-propagation through the brain, so it is fast and cannot saturate. Motion comes for free: the readout sees the
reservoir state at the last `--delays` decisions (the brain's own leak makes each state a short memory, the delayed
copies give an explicit frame-to-frame difference), the same signal the 4-frame plain network had.

Same data as steps 4b/4c: 10 teacher groups of 10 flies (groups 9-10 held out), DAgger rounds with 4 student-driven
groups each (teacher share 0.5, 0.25, 0, ...), closed loop 10 flies x 400 decisions.

    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step5_reservoir.py --graph measured --name step5-measured
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from flocking.agents import ParkerBoids, LocalBoids
from flocking.brain import build_policy
from flocking.sim import run
from flocking.teach import collect_demos, collect_dagger_stateless

KEYS = ['polarization', 'random_polarization', 'largest_cluster', 'nn_mean', 'contrast_dummy', 'contacts_per_fly_minute']
KEYS = [k for k in KEYS if k != 'contrast_dummy']
LABEL_WEIGHT = 0.0   # set by --label-weight
SETTLE = 20      # the brain's readout takes tens of decisions to settle; those are dropped from fitting


def log(x):
    print(json.dumps(x), flush=True)


def delayed(F, K):
    """F [E, N, T, D] -> [E, N, T, K*D]: states at decisions t, t-1, ... t-K+1 (first one repeated before the start)."""
    T = F.shape[2]
    return np.concatenate([F[:, :, np.clip(np.arange(T) - j, 0, None)] for j in range(K)], -1)


class Features:
    """Frozen brain -> chosen neurons' states per fly per decision."""
    def __init__(self, policy, device):
        self.policy, self.device = policy, device
        self.ids = None

    def run_episodes(self, X, ids=None, stats=False):
        """X [E, N, T, H, W] on device. Returns [E, N, T, D] float32 (CPU) of states[ids]; with stats=True also per-neuron sd over time."""
        out, s1, s2, cnt = [], 0, 0, 0
        with torch.no_grad():
            for e in range(len(X)):
                seq = X[e]
                state = torch.zeros(self.policy.core.n, seq.shape[0], device=self.device); rows = []
                for t in range(seq.shape[1]):
                    state = self.policy.step_state(state, seq[:, t].float())
                    if stats and t >= SETTLE:
                        sc = state.cpu().double()          # float64 on the CPU: the signal (1e-8) sits on a constant of similar size
                        s1 = s1 + sc.sum(1); s2 = s2 + sc.square().sum(1); cnt += sc.shape[1]
                    if ids is not None:
                        rows.append(state[ids].T.cpu())
                if ids is not None:
                    out.append(torch.stack(rows, 1).numpy())
        if stats:
            mean = s1/cnt
            return (s2/cnt - mean**2).clamp_min(0).sqrt().numpy()
        return np.stack(out)


class Readout:
    """Standardise features, ridge fit via one eigendecomposition (all lambdas cheap)."""
    def fit_prepare(self, F, Y):
        Xf, yf = F.reshape(-1, F.shape[-1]), Y.reshape(-1)
        self.mu, self.sd = Xf.mean(0), Xf.std(0) + 1e-30
        Z = torch.as_tensor((Xf - self.mu)/self.sd, dtype=torch.float32)
        if LABEL_WEIGHT > 0:       # step 22: emphasise decisions with a large steering command (proxy for 'alignment matters'); weighted ridge
            sw = 1 + LABEL_WEIGHT*np.abs(yf - yf.mean())/yf.std()
            self.ym = float((yf*sw).sum()/sw.sum()); swr = torch.as_tensor(np.sqrt(sw), dtype=torch.float32)
            Z = Z*swr[:, None]
            y = torch.as_tensor(yf - self.ym, dtype=torch.float32)*swr
        else:
            self.ym = float(yf.mean())
            y = torch.as_tensor(yf - self.ym, dtype=torch.float32)
        A = (Z.T @ Z).double(); b = (Z.T @ y).double()
        ev, Q = torch.linalg.eigh(A)
        self.n = len(yf); self.ev, self.Q, self.qb = ev, Q, Q.T @ b

    def solve(self, lam):
        return (self.Q @ (self.qb/(self.ev + lam*self.n/1000))).float().numpy()

    def predict(self, F, w):
        Xf = F.reshape(-1, F.shape[-1])
        return np.clip(((Xf - self.mu)/self.sd) @ w + self.ym, -1, 1).reshape(F.shape[:-1])


LAMS = [1e-1, 1, 10, 1e2, 1e3, 1e4, 1e5]


def pick_lambda(F, Y, tr, va, K):
    """Fit on groups tr, score on groups va for each lambda."""
    R = Readout(); R.fit_prepare(delayed(F[tr], K)[:, :, SETTLE:], Y[tr][:, :, SETTLE:])
    Fv, Yv = delayed(F[va], K)[:, :, SETTLE:], Y[va][:, :, SETTLE:]
    res = {lam: float(((R.predict(Fv, R.solve(lam)) - Yv)**2).mean()) for lam in LAMS}
    return min(res, key=res.get), res


def make_driver(feats, ids, R, w, K, device):
    class Driver:
        name, uses_images = 'reservoir-readout', True
        def __init__(self, n, seed=0):
            self.reset(n)
        def reset(self, n=None):
            self.n = n or self.n
            self.state = torch.zeros(feats.policy.core.n, self.n, device=device); self.hist = None
        def __call__(self, world, images=None):
            if images is None:
                images = world
            with torch.no_grad():
                self.state = feats.policy.step_state(self.state, torch.as_tensor(images, device=device).float())
                f = self.state[ids].T.cpu().numpy()
            self.hist = [f]*K if self.hist is None else [f] + self.hist[:-1]
            return R.predict(np.concatenate(self.hist, -1)[None, :, :], w)[0].astype(float)
    return Driver


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--graph', default='measured', choices=['measured', 'shuffled'])
    p.add_argument('--delays', type=int, default=4)
    p.add_argument('--neurons', type=int, default=1500)
    p.add_argument('--rounds', type=int, default=4)
    p.add_argument('--betas', default='0.5,0.25,0,0,0,0')
    p.add_argument('--collect-eps', type=int, default=4)
    p.add_argument('--flies', type=int, default=10)
    p.add_argument('--demo-steps', type=int, default=400)
    p.add_argument('--loop-steps', type=int, default=400)
    p.add_argument('--loop-seeds', default='100,101,102')
    p.add_argument('--final-seeds', default='', help='extra layouts for the last round only, e.g. 100,...,111')
    p.add_argument('--teacher', default='parker', choices=['parker', 'local'])
    p.add_argument('--align-gain', type=float, default=6.0, help='LocalBoids alignment gain')
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--lam', type=float, default=0.0, help='fix the ridge lambda (skip validation choice); 0 = choose by validation')
    p.add_argument('--label-weight', type=float, default=0.0, help='step 22: weighted ridge, weight 1 + c*|y|/sd')
    p.add_argument('--smoke', action='store_true', help='tiny sizes for a quick check')
    p.add_argument('--name', default='step5-measured')
    p.add_argument('--device', default='mps')
    a = p.parse_args()
    global LABEL_WEIGHT; LABEL_WEIGHT = a.label_weight
    import functools
    Teacher = {'parker': ParkerBoids, 'local': functools.partial(LocalBoids, align_gain=a.align_gain)}[a.teacher]
    if a.smoke:
        a.rounds, a.demo_steps, a.loop_steps, a.loop_seeds, a.neurons, a.flies = 1, 40, 40, '100', 200, 3
    out = ROOT/'runs'/a.name; out.mkdir(parents=True, exist_ok=True)
    results = ROOT/'results'/f'{a.name}.json'
    betas = [float(b) for b in a.betas.split(',')]; seeds = [int(s) for s in a.loop_seeds.split(',')]
    K, dev = a.delays, a.device
    n_groups = 6 if a.smoke else 10
    report = {'config': vars(a), 'label': 'TAUGHT (parker teacher), imitation + DAgger; frozen connectome reservoir + ridge readout', 'rounds': []}

    Xn, Yn = collect_demos(n_groups, a.flies, a.demo_steps, noise=0.15, teacher_cls=Teacher)
    held, train_eps = [n_groups - 2, n_groups - 1], list(range(n_groups - 2))
    X = torch.as_tensor(Xn, device=dev)
    policy = build_policy(a.graph, 123, eye='contrast', retina=True, uniform_signs=True).to(dev).eval()
    feats = Features(policy, dev)

    t = time.perf_counter()
    sd = feats.run_episodes(X[:1], stats=True)           # which neurons move most? (group 0 only)
    motor = policy.motor_ids.cpu().numpy()
    order = np.argsort(-sd); order = order[~np.isin(order, motor)]
    ids_np = np.concatenate([motor, order[:a.neurons]])
    ids = torch.as_tensor(ids_np, device=dev)
    log({'stage': 'neuron-selection', 'seconds': time.perf_counter() - t, 'n_features': len(ids_np), 'sd_top': float(sd[order[0]]), 'sd_at_cut': float(sd[order[a.neurons - 1]]), 'sd_motor_mean': float(sd[motor].mean())})

    t = time.perf_counter()
    F = feats.run_episodes(X, ids)
    log({'stage': 'features', 'seconds': time.perf_counter() - t, 'shape': list(F.shape)})
    Y = Yn
    held_y = Y[held][:, :, SETTLE:]
    log({'stage': 'baselines', 'do_nothing_mse': float(((held_y - Y[train_eps][:, :, SETTLE:].mean())**2).mean())})

    def fit_all(F, Y, eps, lam):
        R = Readout(); R.fit_prepare(delayed(F[eps], K)[:, :, SETTLE:], Y[eps][:, :, SETTLE:])
        return R, R.solve(lam)

    lam, lam_res = pick_lambda(F, Y, train_eps[:-2], train_eps[-2:], K)
    if a.lam > 0:
        lam = a.lam
    log({'stage': 'lambda', 'chosen': lam, 'val_mse': lam_res})
    report['lambda'] = {'chosen': lam, 'val_mse': lam_res}

    def score(tag, R, w, save=False, seeds=seeds):
        pred = R.predict(delayed(F[held], K)[:, :, SETTLE:], w)
        r = {'heldout_mse': float(((pred - held_y)**2).mean()), 'heldout_corr': float(np.corrcoef(pred.ravel(), held_y.ravel())[0, 1])}
        Driver = make_driver(feats, ids, R, w, K, dev)
        runs = []
        for s in seeds:
            m, traj = run(Driver, a.flies, a.loop_steps, seed=s)
            runs.append({k: m[k] for k in KEYS} | {'seed': s})
            if save and s == seeds[0]:
                np.savez_compressed(out/f'loop-{tag}.npz', **traj)
        cl = {'runs': runs, 'polarization_all': float(np.mean([x['polarization'] for x in runs])),
              'largest_cluster_all': float(np.mean([x['largest_cluster'] for x in runs])),
              'bumps_all': float(np.mean([x['contacts_per_fly_minute'] for x in runs])),
              'chance': float(np.mean([x['random_polarization'] for x in runs]))}
        r['closed_loop'] = cl
        log({'stage': tag, 'heldout_mse': r['heldout_mse'], 'heldout_corr': r['heldout_corr'], **{k: v for k, v in cl.items() if k != 'runs'}})
        return r

    t = time.perf_counter()
    R, w = fit_all(F, Y, train_eps, lam)
    log({'stage': 'round0-fit', 'seconds': time.perf_counter() - t})
    report['round0'] = score('round0', R, w, save=True)
    results.write_text(json.dumps(report, indent=2))

    next_seed = 5000 + 10000*a.seed
    for rnd in range(1, a.rounds + 1):
        t = time.perf_counter()
        Driver = make_driver(feats, ids, R, w, K, dev)
        Xd, Yd = collect_dagger_stateless(Driver(a.flies), a.collect_eps, a.flies, a.demo_steps, betas[rnd - 1], seed0=next_seed, teacher_cls=Teacher)
        next_seed += 100
        Fd = feats.run_episodes(torch.as_tensor(Xd, device=dev), ids)
        start = F.shape[0]
        F = np.concatenate([F, Fd]); Y = np.concatenate([Y, Yd]); train_eps += list(range(start, F.shape[0]))
        c_sec = time.perf_counter() - t
        t = time.perf_counter()
        R, w = fit_all(F, Y, train_eps, lam)
        entry = {'round': rnd, 'beta': betas[rnd - 1], 'pool_groups': len(train_eps), 'collect_seconds': c_sec, 'fit_seconds': time.perf_counter() - t}
        fs = [int(x) for x in a.final_seeds.split(',')] if (a.final_seeds and rnd == a.rounds) else seeds
        entry |= score(f'round{rnd}', R, w, save=rnd == a.rounds, seeds=fs)
        if rnd == a.rounds:
            np.savez(out/'readout.npz', w=w, mu=R.mu, sd=R.sd, ym=R.ym, ids=ids_np)
        report['rounds'].append(entry)
        results.write_text(json.dumps(report, indent=2))
    log({'stage': 'done'})


if __name__ == '__main__':
    main()
