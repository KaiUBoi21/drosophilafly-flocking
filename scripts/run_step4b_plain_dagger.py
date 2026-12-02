#!/usr/bin/env python3
"""Step 4b: the same DAgger loop as step 4, with a plain image network (not the fly brain) as the student.

Question: if a network that learns the teacher well (89% of its variation) is put through the same
teacher-labelled student-driven rounds, does it flock? Yes -> the loop works and the fly brain is the
limit. No -> the loop or the teacher needs work. Label: TAUGHT (ParkerBoids), imitation + DAgger.

Same as step 4: the same 10 teacher-driven groups (groups 9-10 held out; groups 1-8 train), the same
student-driven collection (4 groups per round, teacher share beta 0.5, 0.25, 0 ...), the same closed-loop
scoring (10 flies, 400 decisions, seeds 100, 101 = matched; extra seeds added because this is cheap).
Student: the 1-frame CNN of scripts/check_learnability.py on the contrast eye (no memory). Differences
from step 4, forced by the student: it has no brain state, and it trains in epochs (20 at round 0, 8 per
round over the whole pool) instead of 400 window steps per round.

    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step4b_plain_dagger.py
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from flocking.agents import ParkerBoids, LocalBoids
from flocking.sim import run
from flocking.teach import collect_demos, collect_dagger_stateless
from flocking.world import IMAGE_H, IMAGE_W, SKY, FLOOR, FLY

KEYS = ['polarization', 'random_polarization', 'largest_cluster', 'nn_mean', 'contacts_per_fly_minute']


def log(x):
    print(json.dumps(x), flush=True)


class Conv(nn.Module):
    """Same as check_learnability.Conv(1)."""
    def __init__(self, k=1):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(k, 16, 5, padding=2), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(32, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Flatten(), nn.Linear(32*(IMAGE_H//8)*(IMAGE_W//8), 64), nn.ReLU(), nn.Linear(64, 1))

    def forward(self, x):
        return torch.tanh(self.net(x))[:, 0]


def make_bg(device):
    return torch.as_tensor(np.where(np.arange(IMAGE_H)[:, None] < IMAGE_H//2, SKY, FLOOR)*np.ones((1, IMAGE_W)), dtype=torch.float32, device=device)


def contrast(x, bg):
    """x [B, (k,) H, W] brightness -> [B, k, H, W]: 0 for plain sky/floor, 1 for a solid fly."""
    c = ((bg - x.float())/(bg - FLY)).clamp(0, 1)
    return c if c.ndim == 4 else c[:, None]


def frames_at(xs, flat, K):
    """xs [E, N, T, H, W]; flat indices over E*N*T -> [B, K, H, W]: frames t-K+1..t, the first repeated before the start."""
    E_, N_, T_ = xs.shape[:3]
    e, f, t = flat//(N_*T_), (flat//T_) % N_, flat % T_
    return torch.stack([xs[e, f, (t - j).clamp(min=0)] for j in range(K - 1, -1, -1)], 1)


def fit(model, opt, X, Y, eps, epochs, bg, K=1, batch=256, seed=0):
    """X [E, N, T, H, W] half on device, Y [E, N, T]. One pass = every decision of the listed groups once."""
    xs, ys = X[eps], Y[eps].reshape(-1)
    g = torch.Generator().manual_seed(seed)
    losses = []
    model.train()
    for _ in range(epochs):
        tot = 0.0
        for b in torch.randperm(len(ys), generator=g).split(batch):
            b = b.to(xs.device)
            loss = (model(contrast(frames_at(xs, b, K), bg)) - ys[b]).square().mean()
            opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
            tot += float(loss.detach())*len(b)
        losses.append(tot/len(ys))
    return losses


def predict(model, X, eps, bg, K=1):
    model.eval()
    xs = X[eps]
    n = xs.shape[0]*xs.shape[1]*xs.shape[2]
    with torch.no_grad():
        return torch.cat([model(contrast(frames_at(xs, torch.arange(i, min(i + 2048, n), device=xs.device), K), bg)) for i in range(0, n, 2048)]).cpu().numpy().reshape(len(eps), *X.shape[1:3])


def make_driver(model, bg, device, K=1):
    class Driver:
        name, uses_images = 'plain-cnn', True
        def __init__(self, n, seed=0):
            self.hist = None
        def reset(self):
            self.hist = None
        def __call__(self, world, images=None):
            if images is None:          # called as act(images) by the collector
                images, world = world, None
            x = torch.as_tensor(images, device=device)
            self.hist = x[:, None].repeat(1, K, 1, 1) if self.hist is None else torch.cat([self.hist[:, 1:], x[:, None]], 1)
            model.eval()
            with torch.no_grad():
                return model(contrast(self.hist, bg)).cpu().numpy().astype(float)
    return Driver


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--frames', type=int, default=1, help='how many of the latest frames the student sees (1 = no motion)')
    p.add_argument('--rounds', type=int, default=5)
    p.add_argument('--betas', default='0.5,0.25,0.0,0.0,0.0')
    p.add_argument('--collect-eps', type=int, default=4)
    p.add_argument('--flies', type=int, default=10)
    p.add_argument('--demo-steps', type=int, default=400)
    p.add_argument('--epochs0', type=int, default=20)
    p.add_argument('--epochs', type=int, default=8)
    p.add_argument('--lr', type=float, default=1e-3)
    p.add_argument('--loop-steps', type=int, default=400)
    p.add_argument('--loop-seeds', default='100,101,102,103,104,105')
    p.add_argument('--seed', type=int, default=0, help='training seed: model init, batch order, student-driven collection layouts')
    p.add_argument('--teacher', default='parker', choices=['parker', 'local'])
    p.add_argument('--name', default='step4b-plain-dagger')
    p.add_argument('--device', default='mps')
    args = p.parse_args()
    Teacher = {'parker': ParkerBoids, 'local': LocalBoids}[args.teacher]
    out = ROOT/'runs'/args.name; out.mkdir(parents=True, exist_ok=True)
    results = ROOT/'results'/f'{args.name}.json'
    betas = [float(b) for b in args.betas.split(',')]
    assert len(betas) >= args.rounds
    seeds = [int(s) for s in args.loop_seeds.split(',')]
    torch.manual_seed(args.seed)
    bg = make_bg(args.device)
    report = {'config': vars(args), 'label': 'TAUGHT (parker teacher), imitation + DAgger; PLAIN image network, not the fly brain', 'rounds': []}

    Xn, Yn = collect_demos(10, args.flies, args.demo_steps, noise=0.15, teacher_cls=Teacher)   # identical to step 4
    held, train_eps = [8, 9], list(range(8))
    yh = Yn[held]
    X, Y = torch.as_tensor(Xn, device=args.device), torch.as_tensor(Yn, device=args.device)
    K = args.frames
    model = Conv(K).to(args.device)
    opt = torch.optim.Adam(model.parameters(), lr=args.lr, weight_decay=1e-4)
    log({'stage': 'baselines', 'do_nothing_mse': float(((yh - Yn[train_eps].mean())**2).mean()), 'parameters': sum(q.numel() for q in model.parameters())})

    def score(tag, save_traj=False):
        pred = predict(model, X, held, bg, K)
        r = {'heldout_mse': float(((pred - yh)**2).mean()), 'heldout_corr': float(np.corrcoef(pred.ravel(), yh.ravel())[0, 1])}
        Driver = make_driver(model, bg, args.device, K)
        runs = []
        for s in seeds:
            m, traj = run(Driver, args.flies, args.loop_steps, seed=s)
            runs.append({k: m[k] for k in KEYS} | {'seed': s})
            if save_traj and s == seeds[0]:
                np.savez_compressed(out/f'loop-{tag}.npz', **traj)
        matched = runs[:2]
        r['closed_loop'] = {'runs': runs, 'polarization_all': float(np.mean([x['polarization'] for x in runs])),
                            'largest_cluster_all': float(np.mean([x['largest_cluster'] for x in runs])),
                            'polarization_matched': float(np.mean([x['polarization'] for x in matched])),
                            'largest_cluster_matched': float(np.mean([x['largest_cluster'] for x in matched])),
                            'bumps_matched': float(np.mean([x['contacts_per_fly_minute'] for x in matched])),
                            'chance': float(np.mean([x['random_polarization'] for x in runs]))}
        log({'stage': tag, 'heldout_mse': r['heldout_mse'], 'heldout_corr': r['heldout_corr'], **{k: v for k, v in r['closed_loop'].items() if k != 'runs'}})
        return r

    t = time.perf_counter()
    losses = fit(model, opt, X, Y, train_eps, args.epochs0, bg, K, seed=args.seed)
    log({'stage': 'round0-trained', 'seconds': time.perf_counter() - t, 'loss_first': losses[0], 'loss_last': losses[-1]})
    report['round0'] = {'train_seconds': time.perf_counter() - t, 'train_loss': losses} | score('round0', True)
    results.write_text(json.dumps(report, indent=2))

    Driver = make_driver(model, bg, args.device, K)
    next_seed = 5000 + 10000*args.seed
    for rnd in range(1, args.rounds + 1):
        t = time.perf_counter()
        d = Driver(args.flies)
        Xd, Yd = collect_dagger_stateless(d, args.collect_eps, args.flies, args.demo_steps, betas[rnd-1], seed0=next_seed, teacher_cls=Teacher)
        next_seed += 100
        c_sec = time.perf_counter() - t
        start = X.shape[0]
        X = torch.cat([X, torch.as_tensor(Xd, device=args.device)]); Y = torch.cat([Y, torch.as_tensor(Yd, device=args.device)])
        train_eps += list(range(start, X.shape[0]))
        t = time.perf_counter()
        losses = fit(model, opt, X, Y, train_eps, args.epochs, bg, K, seed=1000*args.seed + rnd)
        entry = {'round': rnd, 'beta': betas[rnd-1], 'pool_groups': len(train_eps), 'collect_seconds': c_sec,
                 'train_seconds': time.perf_counter() - t, 'train_loss': losses}
        entry |= score(f'round{rnd}', save_traj=rnd == 3)
        report['rounds'].append(entry)
        results.write_text(json.dumps(report, indent=2))
    torch.save({'model': model.state_dict(), 'config': {'model': 'plain-cnn', 'frames': K, 'task': 'flocking-taught-parker-dagger'}}, out/'checkpoint.pt')
    log({'stage': 'done'})


if __name__ == '__main__':
    main()
