#!/usr/bin/env python3
"""Step 14: HYBRID student (trainable conv front-end + frozen connectome + trainable readout gain). TAUGHT, LocalBoids gain 12.
Imitation, then DAgger rounds. Not a pure fly brain: label every result 'hybrid'."""
import argparse, functools, json, sys, time
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from flocking.hybrid import build_hybrid
from flocking.agents import LocalBoids
from flocking.brain import ConnectomeDriver
from flocking.sim import run
from flocking.teach import collect_demos, collect_dagger, train, predict_sequences

KEYS = ['polarization', 'random_polarization', 'largest_cluster', 'nn_mean', 'contacts_per_fly_minute']


def log(x):
    print(json.dumps(x), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--graph', choices=['measured', 'shuffled'], default='measured')
    p.add_argument('--align-gain', type=float, default=12.0)
    p.add_argument('--steps', type=int, default=600)
    p.add_argument('--rounds', type=int, default=3)
    p.add_argument('--round-steps', type=int, default=300)
    p.add_argument('--betas', default='0.5,0.25,0.0,0.0')
    p.add_argument('--lr-conv', type=float, default=0.003)
    p.add_argument('--lr-gain', type=float, default=0.02)
    p.add_argument('--window', type=int, default=8)
    p.add_argument('--batch', type=int, default=4)
    p.add_argument('--warm', type=int, default=16)
    p.add_argument('--flies', type=int, default=10)
    p.add_argument('--demo-steps', type=int, default=400)
    p.add_argument('--final-seeds', default='100,101,102')
    p.add_argument('--loop-seeds', default='100,101,102')
    p.add_argument('--loop-steps', type=int, default=400)
    p.add_argument('--name', default='step14-hybrid')
    p.add_argument('--device', default='mps')
    a = p.parse_args()
    Teacher = functools.partial(LocalBoids, align_gain=a.align_gain)
    out = ROOT/'runs'/a.name; out.mkdir(parents=True, exist_ok=True)
    results = ROOT/'results'/f'{a.name}.json'
    betas = [float(b) for b in a.betas.split(',')]
    torch.manual_seed(123)
    report = {'config': vars(a), 'label': 'HYBRID (trainable conv front-end + frozen connectome + readout gain), TAUGHT LocalBoids (ours), imitation + DAgger', 'rounds': []}
    Xn, Yn = collect_demos(10, a.flies, a.demo_steps, noise=0.15, teacher_cls=Teacher)
    held = [8, 9]; yh = Yn[held]; train_eps = list(range(8))
    X, Y = torch.as_tensor(Xn, device=a.device), torch.as_tensor(Yn, device=a.device)
    policy = build_hybrid(a.graph).to(a.device)
    policy.eval()
    cal = policy.calibrate_sequences(X[0]); log({'stage': 'calibration', **cal})
    groups = [{'params': list(policy.frontend.parameters()), 'lr': a.lr_conv}, {'params': [policy.decoder_gain], 'lr': a.lr_gain}]
    opt = torch.optim.Adam(groups)
    loop_seeds = [int(s) for s in a.loop_seeds.split(',')]

    def score(tag, seeds):
        pred = predict_sequences(policy, X, held)
        r = {'heldout_mse': float(((pred - yh)**2).mean()), 'heldout_corr': float(np.corrcoef(pred.ravel(), yh.ravel())[0, 1])}
        runs = []
        for s in seeds:
            m, _ = run(ConnectomeDriver, a.flies, a.loop_steps, seed=s, policy=policy, name='hybrid')
            runs.append({k: m[k] for k in KEYS} | {'seed': s})
        r['closed_loop'] = {'runs': runs, 'polarization_all': float(np.mean([q['polarization'] for q in runs])),
                            'largest_cluster_all': float(np.mean([q['largest_cluster'] for q in runs])),
                            'bumps_all': float(np.mean([q['contacts_per_fly_minute'] for q in runs])), 'chance': float(np.mean([q['random_polarization'] for q in runs]))}
        log({'stage': tag, **{k: v for k, v in r.items() if k != 'closed_loop'}, **{k: v for k, v in r['closed_loop'].items() if k != 'runs'}})
        return r

    pred0 = predict_sequences(policy, X, held)
    log({'stage': 'before', 'heldout_corr': float(np.corrcoef(pred0.ravel(), yh.ravel())[0, 1])})
    t = time.perf_counter()
    _, hist = train(policy, X, Y, train_eps, a.steps, window=a.window, batch=a.batch, opt=opt, log=log, warm=a.warm)
    report['pilot'] = {'train_seconds': time.perf_counter() - t, 'loss_last100': float(np.mean([h['loss'] for h in hist[-100:]])), 'pinned_max': max(h['pinned'] for h in hist)}
    report['pilot'] |= score('round0', loop_seeds[:2])
    torch.save(policy.state_dict(), out/'checkpoint.pt'); results.write_text(json.dumps(report, indent=2))
    next_seed = 5000
    for rnd in range(1, a.rounds + 1):
        last = rnd == a.rounds
        t = time.perf_counter()
        Xd, Yd = collect_dagger(policy, 4, a.flies, a.demo_steps, betas[rnd-1], seed0=next_seed, device=a.device, teacher_cls=Teacher)
        next_seed += 100
        start = X.shape[0]
        X = torch.cat([X, torch.as_tensor(Xd, device=a.device)]); Y = torch.cat([Y, torch.as_tensor(Yd, device=a.device)])
        train_eps += list(range(start, X.shape[0]))
        log({'stage': 'collected', 'round': rnd, 'seconds': time.perf_counter() - t, 'pool': len(train_eps)})
        _, hist = train(policy, X, Y, train_eps, a.round_steps, window=a.window, batch=a.batch, opt=opt, log=lambda x, r=rnd: log({'round': r, **x}), warm=a.warm, seed=123 + rnd)
        e = {'round': rnd, 'train_loss_last100': float(np.mean([h['loss'] for h in hist[-100:]])), 'pinned_max': max(h['pinned'] for h in hist)}
        e |= score(f'round{rnd}', [int(s) for s in a.final_seeds.split(',')] if last else loop_seeds[:2])
        report['rounds'].append(e)
        torch.save(policy.state_dict(), out/'checkpoint.pt'); results.write_text(json.dumps(report, indent=2))
    log({'stage': 'done'})


if __name__ == '__main__':
    main()
