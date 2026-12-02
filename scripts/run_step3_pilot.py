#!/usr/bin/env python3
"""Step 3 pilot: can a fresh fly connectome start learning flocking from pixels?

Teacher: Boids (true positions). Student: fresh connectome (measured wiring; only edge
gains and leaks learn; frozen random eye map and steering readout). Imitation only,
no DAgger. Then: loss vs. do-nothing baseline, held-out match, short closed loop.

With --sweep, first trains a copy of the fresh student for --sweep-steps at each listed
learning rate, plus a no-learning reference (lr 0), all on the same batches. Batch
difficulty varies a lot (loss 0.08-0.78 on one brain), so each rate is judged against the
reference on the same batches: it keeps the rate with the lowest late loss (last 20 steps)
that is at least 10% below the reference's and never pinned; otherwise stops before the
full run. (The do-nothing baseline is for the full run; 40 steps need not reach it.)

    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step3_pilot.py                       # pilot 1
    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step3_pilot.py --eye contrast \
        --sweep 0.01,0.004 --name step3-pilot2                                                 # pilot 2
    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step3_pilot.py --eye contrast --retina \
        --sweep 0.01,0.004 --name step3-pilot3                                                 # pilot 3 (retinotopic)
    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step3_pilot.py --eye contrast --retina --signs ones \
        --teacher couzin --sweep 0.01,0.004 --name step3-pilot4                                 # pilot 4
    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step3_pilot.py --eye contrast --retina --signs ones \
        --teacher couzin --trainable-readout --sweep 0.01,0.004 --name step3-pilot5            # pilot 5
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from flocking.brain import ConnectomeDriver, build_policy
from flocking.agents import Boids, Couzin, ParkerBoids, LocalBoids, RandomWalker
from flocking.sim import run
from flocking.teach import collect_demos, train, predict_sequences

TEACHERS = {'boids': Boids, 'couzin': Couzin, 'parker': ParkerBoids, 'local': LocalBoids}
KEYS = ['polarization', 'random_polarization', 'milling', 'largest_cluster', 'centre_dist', 'nn_mean', 'contacts_per_fly_minute']


def log(x):
    print(json.dumps(x), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--episodes', type=int, default=10)
    p.add_argument('--heldout', type=int, default=2)
    p.add_argument('--flies', type=int, default=10)
    p.add_argument('--demo-steps', type=int, default=400)
    p.add_argument('--noise', type=float, default=0.15)
    p.add_argument('--steps', type=int, default=300)
    p.add_argument('--window', type=int, default=8)
    p.add_argument('--batch', type=int, default=4)
    p.add_argument('--lr', type=float, default=0.04)
    p.add_argument('--warm', type=int, default=16)
    p.add_argument('--loop-steps', type=int, default=600)
    p.add_argument('--loop-seed', type=int, default=100)
    p.add_argument('--graph-mode', choices=['measured', 'shuffled'], default='measured')
    p.add_argument('--eye', choices=['raw', 'contrast'], default='raw')
    p.add_argument('--retina', action='store_true', help='retinotopic eye map: each photoreceptor reads the pixel at its real eye column')
    p.add_argument('--teacher', choices=['boids', 'couzin', 'parker', 'local'], default='boids', help='couzin = Couzin et al. 2002 zonal model (published), boids = our earlier Reynolds-style rules')
    p.add_argument('--signs', choices=['random', 'ones'], default='random', help='ones: every photoreceptor excites (no random +-1)')
    p.add_argument('--trainable-readout', action='store_true', help='learn a per-motor-neuron gain on the readout (frozen random otherwise)')
    p.add_argument('--sweep', default='', help='comma-separated learning rates to try first; overrides --lr')
    p.add_argument('--sweep-steps', type=int, default=40)
    p.add_argument('--name', default='step3-pilot', help='run folder and results file name')
    p.add_argument('--device', default='mps')
    args = p.parse_args()
    out = ROOT/'runs'/args.name; out.mkdir(parents=True, exist_ok=True)
    results = ROOT/'results'/f'{args.name}.json'; results.parent.mkdir(exist_ok=True)
    torch.manual_seed(123)
    t_all = time.perf_counter()
    report = {'config': vars(args), 'label': f'TAUGHT ({args.teacher} teacher), imitation only, no DAgger'}

    # 1. demonstrations
    t = time.perf_counter()
    Xn, Yn = collect_demos(args.episodes, args.flies, args.demo_steps, noise=args.noise, teacher_cls=TEACHERS[args.teacher])
    report['demos'] = {'pairs': int(Yn.size), 'seconds': time.perf_counter() - t, 'mb': Xn.nbytes/2**20,
                       'label_mean': float(Yn.mean()), 'label_sd': float(Yn.std()), 'label_saturated': float((np.abs(Yn) > 0.99).mean())}
    log({'stage': 'demos', **report['demos']})
    X, Y = torch.as_tensor(Xn, device=args.device), torch.as_tensor(Yn, device=args.device)
    train_eps, held_eps = list(range(args.episodes - args.heldout)), list(range(args.episodes - args.heldout, args.episodes))

    # 2. fresh student
    policy = build_policy(args.graph_mode, 123, eye=args.eye, retina=args.retina, uniform_signs=args.signs == 'ones', trainable_readout=args.trainable_readout).to(args.device)
    report['calibration'] = policy.calibrate_sequences(X[train_eps[0]])          # one training episode, all flies
    log({'stage': 'calibration', **report['calibration']})

    # do-nothing baselines on held-out labels
    yh = Yn[held_eps]
    report['baselines'] = {'predict_train_mean_mse': float(((yh - Yn[train_eps].mean())**2).mean()), 'predict_zero_mse': float((yh**2).mean())}
    pred0 = predict_sequences(policy, X, held_eps)
    report['heldout_before'] = {'mse': float(((pred0 - yh)**2).mean()), 'corr': float(np.corrcoef(pred0.ravel(), yh.ravel())[0, 1])}
    log({'stage': 'before', **report['baselines'], **report['heldout_before']})

    # 2b. learning-rate sweep, each from the same fresh calibrated student
    if args.sweep:
        fresh = {k: v.detach().cpu().clone() for k, v in policy.state_dict().items()}
        base, sweep = report['baselines']['predict_train_mean_mse'], []
        for lr in [0.0] + [float(x) for x in args.sweep.split(',')]:
            policy.load_state_dict(fresh)
            _, h = train(policy, X, Y, train_eps, args.sweep_steps, window=args.window, batch=args.batch, lr=lr,
                         log=lambda x, lr=lr: log({'stage': 'sweep', 'lr': lr, **x}), warm=args.warm)
            late = h[-20:]
            sweep.append({'lr': lr, 'steps_run': len(h), 'early_loss': float(np.mean([x['loss'] for x in h[:5]])),
                          'late_loss': float(np.mean([x['loss'] for x in late])),
                          'late_pinned': float(np.mean([x['pinned'] for x in late])),
                          'max_pinned': max(x['pinned'] for x in h), 'stopped_pinned': bool(h[-1].get('stopped_pinned')), 'history': h})
            log({'stage': 'sweep-result', **{k: v for k, v in sweep[-1].items() if k != 'history'}})
        ref = sweep[0]['late_loss']
        ok = [r for r in sweep[1:] if not r['stopped_pinned'] and r['late_loss'] < 0.9*ref and r['late_pinned'] < 0.5]
        report['sweep'] = {'baseline': base, 'no_learning_late_loss': ref, 'runs': sweep, 'chosen_lr': min(ok, key=lambda r: r['late_loss'])['lr'] if ok else None}
        if not ok:
            report['total_seconds'] = time.perf_counter() - t_all
            results.write_text(json.dumps(report, indent=2))
            log({'stage': 'stopped', 'reason': 'no learning rate beat the no-learning reference by 10% without pinning'})
            return
        args.lr = report['sweep']['chosen_lr']; report['config']['lr'] = args.lr
        policy.load_state_dict(fresh); del fresh
        log({'stage': 'sweep-chosen', 'lr': args.lr})

    # 3. imitation
    t = time.perf_counter()
    _, history = train(policy, X, Y, train_eps, args.steps, window=args.window, batch=args.batch, lr=args.lr, log=log, warm=args.warm)
    report['train_seconds'] = time.perf_counter() - t
    report['history'] = history
    torch.save({'model': policy.state_dict(), 'config': {**vars(args), 'model': 'connectome', 'seed': 123, 'readout': f'centred (FlockPolicy), {args.eye} eye',
                'task': f'flocking-taught-{args.teacher}', 'steps': args.steps}}, out/'checkpoint.pt')

    # 4a. held-out match
    pred = predict_sequences(policy, X, held_eps)
    report['heldout_after'] = {'mse': float(((pred - yh)**2).mean()), 'corr': float(np.corrcoef(pred.ravel(), yh.ravel())[0, 1]),
                               'pred_sd': float(pred.std()), 'label_sd': float(yh.std())}
    log({'stage': 'heldout', **report['heldout_after']})

    # 4b. closed loop: student vs. teacher vs. random, same start
    loop = {}
    for name, cls, kw in [('student', ConnectomeDriver, {'policy': policy, 'name': 'student'}), (args.teacher, TEACHERS[args.teacher], {}), ('random', RandomWalker, {})]:
        for see in (True, False):
            if name == 'random' and not see:
                continue
            t = time.perf_counter()
            m, traj = run(cls, args.flies, args.loop_steps, seed=args.loop_seed, see_others=see, **kw)
            tag = f"{name}-{'see' if see else 'blind'}"
            loop[tag] = {k: m[k] for k in KEYS} | {'seconds': time.perf_counter() - t}
            if name == 'student':
                np.savez_compressed(out/f'loop-{tag}.npz', **traj)
                loop[tag]['u_sd'] = float(traj['u'].std()); loop[tag]['u_mean'] = float(traj['u'].mean())
            log({'stage': 'loop', 'run': tag, **loop[tag]})
    report['closed_loop'] = loop
    report['total_seconds'] = time.perf_counter() - t_all
    results.write_text(json.dumps(report, indent=2))
    log({'stage': 'done', 'total_seconds': report['total_seconds']})


if __name__ == '__main__':
    main()
