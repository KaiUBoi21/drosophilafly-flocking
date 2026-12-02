#!/usr/bin/env python3
"""Step 3 learnability check: can a plain (non-fly) network learn the Boids teacher's command
from the same pixels the fly brain gets?

Same demonstrations as the step-3 pilots (10 groups x 10 flies x 400 decisions, noise 0.15).
Groups 0-6 train, group 7 picks the stopping epoch, groups 8-9 are the held-out test (the
pilots' held-out groups). Input is the contrast eye: 0 for plain sky or floor, 1 for a solid fly.
Models see either the current frame or the last 4 frames (motion shows which way others move).
Also scored: VisualMass, a hand-made pixel-only steering rule, as a reference.
Label: TAUGHT (Boids teacher), imitation only.

    ../fly-self-driving/.venv/bin/python scripts/check_learnability.py
"""
import argparse, json, sys, time
from types import SimpleNamespace
from pathlib import Path
import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from flocking.teach import collect_demos
from flocking.world import IMAGE_H, IMAGE_W, SKY, FLOOR, FLY
from flocking.agents import VisualMass, Boids, Couzin, ParkerBoids

BG = np.where(np.arange(IMAGE_H)[:, None] < IMAGE_H//2, SKY, FLOOR).astype(np.float32)


def contrast(x):
    return np.clip((BG - x.astype(np.float32))/(BG - FLY), 0, 1)


def stack_frames(c, k):
    """c [E, N, T, H, W] -> [E, N, T, k, H, W]: frames t-k+1..t, the first frame repeated before the start."""
    T = c.shape[2]
    idx = np.clip(np.arange(T)[:, None] - np.arange(k)[::-1][None, :], 0, None)
    return c[:, :, idx]


class Dense(nn.Module):
    def __init__(self, k, hidden):
        super().__init__()
        d = k*IMAGE_H*IMAGE_W
        self.net = nn.Sequential(nn.Flatten(), nn.Linear(d, hidden), nn.Tanh(), nn.Linear(hidden, 1)) if hidden else nn.Sequential(nn.Flatten(), nn.Linear(d, 1))

    def forward(self, x):
        return torch.tanh(self.net(x))[:, 0]


class Conv(nn.Module):
    def __init__(self, k):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(k, 16, 5, padding=2), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(32, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Flatten(), nn.Linear(32*(IMAGE_H//8)*(IMAGE_W//8), 64), nn.ReLU(), nn.Linear(64, 1))

    def forward(self, x):
        return torch.tanh(self.net(x))[:, 0]


def score(pred, y, base):
    return {'mse': float(((pred - y)**2).mean()), 'do_nothing_mse': float(((y - base)**2).mean()),
            'corr': float(np.corrcoef(pred, y)[0, 1]), 'r2_vs_do_nothing': float(1 - ((pred - y)**2).mean()/((y - base)**2).mean())}


def fit(model, xtr, ytr, xva, yva, epochs, lr, device, batch=256, seed=0):
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    best, best_state, curve = np.inf, None, []

    def predict(x):
        model.eval()
        with torch.no_grad():
            return torch.cat([model(x[i:i + 2048].to(device)) for i in range(0, len(x), 2048)]).cpu().numpy()

    for ep in range(epochs):
        model.train()
        for b in torch.randperm(len(xtr), generator=g).split(batch):
            loss = (model(xtr[b].to(device)) - ytr[b].to(device)).square().mean()
            opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
        va = float(((predict(xva) - yva.numpy())**2).mean())
        curve.append(va)
        if va < best:
            best, best_state = va, {k: v.detach().clone() for k, v in model.state_dict().items()}
    model.load_state_dict(best_state)
    return predict, curve


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--epochs', type=int, default=30)
    p.add_argument('--teacher', choices=['boids', 'couzin', 'parker'], default='boids')
    p.add_argument('--device', default='mps')
    args = p.parse_args()
    torch.manual_seed(0)
    t_all = time.perf_counter()
    Xn, Yn = collect_demos(10, 10, 400, noise=0.15, teacher_cls={'boids': Boids, 'couzin': Couzin, 'parker': ParkerBoids}[args.teacher])                     # identical to the pilots
    C = contrast(Xn); del Xn
    tr, va, te = slice(0, 7), slice(7, 8), slice(8, 10)
    base = float(Yn[tr].mean())
    report = {'label': f'TAUGHT ({args.teacher} teacher), imitation only; plain networks, not the fly brain',
              'split': 'train groups 0-6, stopping group 7, test groups 8-9', 'input': 'contrast eye', 'models': {}}

    # hand-made pixel rule, scored on its correlation with the teacher (its scale is arbitrary)
    vm, frames = VisualMass(1, noise=0.0), SimpleNamespace(n=C.shape[2])              # one fly's frames as a batch
    vm_out = np.stack([[vm(frames, C_to_images(C[e, f])) for f in range(C.shape[1])] for e in range(8, 10)])
    report['models']['visualmass-rule'] = {'corr': float(np.corrcoef(vm_out.ravel(), Yn[te].ravel())[0, 1]), 'note': 'hand-made, not trained; correlation only'}
    print(json.dumps({'model': 'visualmass-rule', **report['models']['visualmass-rule']}), flush=True)

    for name, k, make, lr in [('linear-1frame', 1, lambda: Dense(1, 0), 1e-3), ('mlp40-1frame', 1, lambda: Dense(1, 40), 1e-3),
                              ('mlp128-4frames', 4, lambda: Dense(4, 128), 1e-3), ('cnn-1frame', 1, lambda: Conv(1), 1e-3),
                              ('cnn-4frames', 4, lambda: Conv(4), 1e-3)]:
        t = time.perf_counter()
        S = stack_frames(C, k)                                           # [E, N, T, k, H, W]
        flat = lambda s: torch.as_tensor(S[s].reshape(-1, k, IMAGE_H, IMAGE_W))
        ys = lambda s: torch.as_tensor(Yn[s].reshape(-1))
        model = make().to(args.device)
        predict, curve = fit(model, flat(tr), ys(tr), flat(va), ys(va), args.epochs, lr, args.device)
        res = {'test': score(predict(flat(te)), Yn[te].ravel(), base), 'train': score(predict(flat(tr)), Yn[tr].ravel(), base),
               'best_epoch': int(np.argmin(curve)) + 1, 'val_curve': curve, 'seconds': time.perf_counter() - t,
               'parameters': sum(q.numel() for q in model.parameters())}
        report['models'][name] = res
        print(json.dumps({'model': name, 'test': res['test'], 'train_mse': res['train']['mse'], 'best_epoch': res['best_epoch'], 'seconds': res['seconds']}), flush=True)
        del S
    report['total_seconds'] = time.perf_counter() - t_all
    (ROOT/'results'/('step3-learnability.json' if args.teacher == 'boids' else f'step3-learnability-{args.teacher}.json')).write_text(json.dumps(report, indent=2))


def C_to_images(c):
    """Back from contrast to brightness, for the hand-made rule that reads images."""
    return BG - c*(BG - FLY)


if __name__ == '__main__':
    main()
