#!/usr/bin/env python3
"""Step 19: street recipe on the flock task. Trains ALL connectome parameters (25.5M edge gains + leaks) by backprop through time
(window 16, batch 4, Adam lr 0.04), contrast eye + retinotopic map, LocalBoids teacher (gain 12, ours). TAUGHT, pure fly brain
(no front-end). Checks held-out correlation every --eval-every steps; stops if it is not learning. Then DAgger rounds."""
import argparse, functools, json, sys, time
from pathlib import Path
import numpy as np, torch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from flocking.brain import build_policy, ConnectomeDriver, load_policy
from flocking.agents import LocalBoids
from flocking.sim import run
from flocking.teach import collect_demos, collect_dagger, train, predict_sequences

KEYS = ['polarization', 'random_polarization', 'largest_cluster', 'nn_mean', 'contacts_per_fly_minute']
def log(x): print(json.dumps(x), flush=True)

p = argparse.ArgumentParser()
p.add_argument('--graph', default='measured'); p.add_argument('--align-gain', type=float, default=12.0)
p.add_argument('--lr', type=float, default=0.04); p.add_argument('--window', type=int, default=16); p.add_argument('--warm', type=int, default=16)
p.add_argument('--steps', type=int, default=1200); p.add_argument('--eval-every', type=int, default=300)
p.add_argument('--min-corr-600', type=float, default=0.2)
p.add_argument('--rounds', type=int, default=3); p.add_argument('--round-steps', type=int, default=500); p.add_argument('--betas', default='0.5,0.25,0.0')
p.add_argument('--final-seeds', default='100,101,102,103,104,105,106,107,108,109,110,111'); p.add_argument('--loop-steps', type=int, default=400)
p.add_argument('--start', default=''); p.add_argument('--batch', type=int, default=4)
p.add_argument('--name', default='step19-street'); p.add_argument('--device', default='mps')
a = p.parse_args(); dev = a.device
Teacher = functools.partial(LocalBoids, align_gain=a.align_gain)
out = ROOT/'runs'/a.name; out.mkdir(parents=True, exist_ok=True); results = ROOT/'results'/f'{a.name}.json'
torch.manual_seed(123)
report = {'config': vars(a), 'label': 'PURE FLY BRAIN, all connectome gains trained (street recipe), TAUGHT LocalBoids (ours)', 'evals': {}, 'rounds': []}
Xn, Yn = collect_demos(10, 10, 400, noise=0.15, teacher_cls=Teacher)
X, Y = torch.as_tensor(Xn, device=dev), torch.as_tensor(Yn, device=dev)
tr, held = list(range(8)), [8, 9]; yh = Yn[held]
if a.start:
    policy = load_policy(a.start, dev)[0]; log({'stage': 'loaded', 'from': a.start})
else:
    policy = build_policy(a.graph, 123, eye='contrast', retina=True, uniform_signs=True).to(dev).eval()
    log({'stage': 'calibration', **policy.calibrate_sequences(X[0])})
opt = torch.optim.Adam(policy.parameters(), lr=a.lr)

def heldout(tag, eps):
    t = time.perf_counter(); pr = predict_sequences(policy, X, eps); y = Yn[eps]
    r = {'corr': float(np.corrcoef(pr[:, :, 20:].ravel(), y[:, :, 20:].ravel())[0, 1]), 'mse': float(((pr - y)**2).mean()), 'pred_sd': float(pr.std()), 'seconds': time.perf_counter() - t}
    log({'stage': tag, **r}); return r

def loop(tag, seeds):
    runs = []
    for s in seeds:
        m, _ = run(ConnectomeDriver, 10, a.loop_steps, seed=s, policy=policy, name='student')
        runs.append({k: m[k] for k in KEYS} | {'seed': s})
    r = {'runs': runs, 'polarization_all': float(np.mean([q['polarization'] for q in runs])), 'polarization_sd': float(np.std([q['polarization'] for q in runs])),
         'largest_cluster_all': float(np.mean([q['largest_cluster'] for q in runs])), 'bumps_all': float(np.mean([q['contacts_per_fly_minute'] for q in runs])),
         'chance': float(np.mean([q['random_polarization'] for q in runs]))}
    log({'stage': tag, **{k: v for k, v in r.items() if k != 'runs'}}); return r

def save():
    torch.save({'model': policy.state_dict(), 'config': {'model': 'connectome', 'seed': 123, 'graph_mode': a.graph, 'task': 'flocking-taught-street-recipe'}}, out/'checkpoint.pt')
    results.write_text(json.dumps(report, indent=2))

report['evals']['0'] = heldout('eval0', [8]); done = 0; stopped = None
while done < a.steps:
    _, hist = train(policy, X, Y, tr, a.eval_every, window=a.window, batch=a.batch, opt=opt, lr=a.lr, warm=a.warm, seed=123 + done,
                    log=lambda x: log(x) if x['step'] % 25 == 0 else None)
    done += len(hist)
    report['evals'][str(done)] = heldout(f'eval{done}', [8]) | {'loss_last100': float(np.mean([h['loss'] for h in hist[-100:]])), 'pinned_max': max(h['pinned'] for h in hist)}
    save()
    if hist and hist[-1].get('stopped_pinned'):
        stopped = 'pinned at full lock'; break
    if done >= 600 and report['evals'][str(done)]['corr'] < a.min_corr_600:
        stopped = f'held-out corr {report["evals"][str(done)]["corr"]:.2f} < {a.min_corr_600} at step {done}'; break
report['stopped'] = stopped; log({'stage': 'pilot-end', 'stopped': stopped, 'steps': done})
if stopped:
    save(); sys.exit(0)
report['pilot'] = heldout('pilot-heldout', held) | {'closed_loop': loop('pilot-loop', [100, 101, 102])}; save()
betas = [float(b) for b in a.betas.split(',')]; next_seed = 5000; train_eps = list(tr)
for rnd in range(1, a.rounds + 1):
    Xd, Yd = collect_dagger(policy, 4, 10, 400, betas[rnd-1], seed0=next_seed, device=dev, teacher_cls=Teacher); next_seed += 100
    start = X.shape[0]; X = torch.cat([X, torch.as_tensor(Xd, device=dev)]); Y = torch.cat([Y, torch.as_tensor(Yd, device=dev)]); train_eps += list(range(start, X.shape[0]))
    _, hist = train(policy, X, Y, train_eps, a.round_steps, window=a.window, batch=4, opt=opt, lr=a.lr, warm=a.warm, seed=123 + rnd, log=lambda x, r=rnd: log({'round': r, **x}) if x['step'] % 50 == 0 else None)
    e = {'round': rnd, 'train_loss_last100': float(np.mean([h['loss'] for h in hist[-100:]])), 'pinned_max': max(h['pinned'] for h in hist)}
    e |= heldout(f'round{rnd}-heldout', held)
    seeds = [int(s) for s in a.final_seeds.split(',')] if rnd == a.rounds else [100, 101, 102]
    e['closed_loop'] = loop(f'round{rnd}', seeds); report['rounds'].append(e); save()
log({'stage': 'done'})
