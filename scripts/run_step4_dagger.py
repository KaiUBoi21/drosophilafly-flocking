#!/usr/bin/env python3
"""Step 4: DAgger rounds for taught flocking (label: TAUGHT, ParkerBoids teacher with true positions).

Start from the pilot 7 checkpoint and the same teacher demonstrations (regenerated from the same
seeds: 10 groups, groups 9-10 held out). Each round: (1) student-driven groups, teacher-labelled
(teacher takes over a fraction `beta` of decisions), added to the pool; (2) train on the whole pool;
(3) score: held-out correlation on the original teacher-driven held-out groups, plus closed-loop
polarization / largest group on fresh layouts (seeds 100, 101), same as round 0 (= pilot 7).

    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step4_dagger.py --name step4-dagger
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from flocking.brain import ConnectomeDriver, load_policy
from flocking.agents import ParkerBoids, LocalBoids
from flocking.sim import run
from flocking.teach import collect_demos, collect_dagger, train, predict_sequences

KEYS = ['polarization', 'random_polarization', 'largest_cluster', 'nn_mean', 'contacts_per_fly_minute']


def log(x):
    print(json.dumps(x), flush=True)


def closed_loop(policy, flies, steps, seeds):
    out = []
    for s in seeds:
        m, _ = run(ConnectomeDriver, flies, steps, seed=s, policy=policy, name='student')
        out.append({k: m[k] for k in KEYS} | {'seed': s})
    return {'runs': out, 'polarization': float(np.mean([r['polarization'] for r in out])),
            'largest_cluster': float(np.mean([r['largest_cluster'] for r in out])),
            'chance': float(np.mean([r['random_polarization'] for r in out]))}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--start', default=str(ROOT/'runs'/'step3-pilot7'/'checkpoint.pt'))
    p.add_argument('--rounds', type=int, default=3)
    p.add_argument('--betas', default='0.5,0.25,0.0', help='teacher share of decisions during collection, per round')
    p.add_argument('--collect-eps', type=int, default=4)
    p.add_argument('--flies', type=int, default=10)
    p.add_argument('--demo-steps', type=int, default=400)
    p.add_argument('--steps', type=int, default=400, help='training steps per round')
    p.add_argument('--window', type=int, default=8)
    p.add_argument('--batch', type=int, default=4)
    p.add_argument('--lr', type=float, default=0.03)
    p.add_argument('--warm', type=int, default=16)
    p.add_argument('--loop-steps', type=int, default=400)
    p.add_argument('--loop-seeds', default='100,101')
    p.add_argument('--skip-round0', action='store_true')
    p.add_argument('--teacher', choices=['parker', 'local'], default='parker')
    p.add_argument('--name', default='step4-dagger')
    p.add_argument('--device', default='mps')
    args = p.parse_args()
    Teacher = {'parker': ParkerBoids, 'local': LocalBoids}[args.teacher]
    out = ROOT/'runs'/args.name; out.mkdir(parents=True, exist_ok=True)
    results = ROOT/'results'/f'{args.name}.json'
    betas = [float(b) for b in args.betas.split(',')]
    assert len(betas) >= args.rounds
    seeds = [int(s) for s in args.loop_seeds.split(',')]
    torch.manual_seed(123)
    report = {'config': vars(args), 'label': f'TAUGHT ({args.teacher} teacher), imitation + DAgger', 'rounds': []}

    # original teacher demos (same seeds as pilot 7); groups 9-10 held out
    Xn, Yn = collect_demos(10, args.flies, args.demo_steps, noise=0.15, teacher_cls=Teacher)
    train_np, held = list(range(8)), [8, 9]
    yh = Yn[held]
    X, Y = torch.as_tensor(Xn, device=args.device), torch.as_tensor(Yn, device=args.device)
    train_eps = list(range(8))
    policy, _ = load_policy(args.start, args.device)       # weights_only=True; model stays in eval()
    opt = torch.optim.Adam(policy.parameters(), lr=args.lr)

    def score(tag):
        pred = predict_sequences(policy, X, held)
        r = {'heldout_mse': float(((pred - yh)**2).mean()), 'heldout_corr': float(np.corrcoef(pred.ravel(), yh.ravel())[0, 1])}
        t = time.perf_counter(); r['closed_loop'] = closed_loop(policy, args.flies, args.loop_steps, seeds); r['loop_seconds'] = time.perf_counter() - t
        log({'stage': tag, **{k: v for k, v in r.items() if k != 'closed_loop'}, 'polarization': r['closed_loop']['polarization'],
             'largest_cluster': r['closed_loop']['largest_cluster'], 'chance': r['closed_loop']['chance']})
        return r

    if not args.skip_round0:
        report['round0_pilot7'] = score('round0')
        results.write_text(json.dumps(report, indent=2))

    next_seed = 5000
    for rnd in range(1, args.rounds + 1):
        t = time.perf_counter()
        Xd, Yd = collect_dagger(policy, args.collect_eps, args.flies, args.demo_steps, betas[rnd-1], seed0=next_seed, device=args.device, teacher_cls=Teacher)
        next_seed += 100
        c_sec = time.perf_counter() - t
        start = X.shape[0]
        X = torch.cat([X, torch.as_tensor(Xd, device=args.device)]); Y = torch.cat([Y, torch.as_tensor(Yd, device=args.device)])
        train_eps += list(range(start, X.shape[0]))
        log({'stage': 'collected', 'round': rnd, 'beta': betas[rnd-1], 'seconds': c_sec, 'pool_groups': len(train_eps),
             'new_label_mean': float(Yd.mean()), 'new_label_sd': float(Yd.std())})
        t = time.perf_counter()
        _, hist = train(policy, X, Y, train_eps, args.steps, window=args.window, batch=args.batch, lr=args.lr, opt=opt,
                        log=lambda x, r=rnd: log({'round': r, **x}), warm=args.warm, seed=123 + rnd)
        entry = {'round': rnd, 'beta': betas[rnd-1], 'collect_seconds': c_sec, 'train_seconds': time.perf_counter() - t,
                 'train_loss_mean': float(np.mean([h['loss'] for h in hist])), 'train_loss_last100': float(np.mean([h['loss'] for h in hist[-100:]])),
                 'pinned_max': max(h['pinned'] for h in hist)}
        entry |= score(f'round{rnd}')
        report['rounds'].append(entry)
        torch.save({'model': policy.state_dict(), 'config': {'model': 'connectome', 'seed': 123, 'task': 'flocking-taught-parker-dagger', 'round': rnd,
                    'graph_mode': 'measured'}}, out/'checkpoint.pt')
        results.write_text(json.dumps(report, indent=2))
    log({'stage': 'done'})


if __name__ == '__main__':
    main()
