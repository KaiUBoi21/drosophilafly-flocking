"""Teaching flocking (main goal): Boids teacher with true positions, fly connectome student with pixels only.

Demonstrations: groups steered by Boids with noise added to the steering they actually
perform; the label is always the teacher's clean command. Each fly's run is one sequence
of (its panorama, teacher's command for it). The student is trained like the street
driver: truncated backprop through time over windows of consecutive decisions, brain
state carried across them. Warm-up is 16 decisions without gradient (the street used 2),
because in the arena the brain's readout takes tens of decisions to settle.
"""
import time
import numpy as np
import torch
from .world import World
from .agents import Boids
from .brain import E


def collect_demos(episodes, n, steps, noise=0.15, seed0=1000, controller=None, device='mps', teacher_cls=Boids):
    """Teacher-driven (or, with `controller`, student-driven) groups labelled by Boids.
    Returns images [E, N, T, H, W] float16 and teacher commands [E, N, T] float32 (numpy)."""
    X, Y = [], []
    for e in range(episodes):
        seed = seed0 + e
        world = World(n, seed=seed)
        teacher = teacher_cls(n, seed=seed, noise=0.0)
        rng = np.random.default_rng(seed + 7)
        driver = controller(n) if controller is not None else None
        xs, ys = [], []
        for _ in range(steps):
            images = world.observe()
            label = teacher(world, images)
            if driver is None:
                u = np.clip(label + noise*rng.standard_normal(n), -1, 1)
            else:
                u = driver(world, images)
            xs.append(images.astype(np.float16)); ys.append(label.astype(np.float32))
            world.step(u)
        X.append(np.stack(xs, 1)); Y.append(np.stack(ys, 1))
    return np.stack(X), np.stack(Y)


def train(policy, X, Y, episodes, steps, window=8, batch=4, lr=0.04, seed=123, opt=None, log=print, history=None, warm=16,
          pin_stop=0.9, pin_window=10):
    """X, Y on the device: [E, N, T, H, W] half, [E, N, T]. Trains on the listed episodes.

    Saturation guard: logs the fraction of outputs at full lock (|u| > 0.98) each step and
    stops early once its mean over the last `pin_window` steps exceeds `pin_stop`."""
    device = X.device
    rng = np.random.default_rng(seed)
    opt = opt or torch.optim.Adam(policy.parameters(), lr=lr)
    history = [] if history is None else history
    _, n, T = Y.shape
    t0 = time.perf_counter()
    for _ in range(steps):
        e = rng.choice(episodes, batch); f = rng.integers(0, n, batch); s = rng.integers(0, T - window - warm + 1, batch)
        idx = torch.as_tensor(s[None, :] + np.arange(window + warm)[:, None], device=device)   # [warm+window, batch]
        e, f = torch.as_tensor(e, device=device)[None, :], torch.as_tensor(f, device=device)[None, :]
        seq = X[e, f, idx].float()                                                  # [warm+window, batch, H, W]
        target = Y[e, f, idx][warm:]*E.MAX_STEER
        opt.zero_grad(set_to_none=True)
        state = torch.zeros(policy.core.n, batch, device=device)
        with torch.no_grad():
            for k in range(warm):
                state = policy.step_state(state, seq[k])
        pred, _ = policy.run_window(seq[warm:], state)
        loss = ((pred - target)/E.MAX_STEER).square().mean()
        assert torch.isfinite(loss); loss.backward()
        torch.nn.utils.clip_grad_norm_(policy.parameters(), 1.0); opt.step()
        pinned = float((pred.detach().abs() > 0.98*E.MAX_STEER).float().mean())
        history.append({'step': len(history) + 1, 'loss': float(loss.detach()), 'pinned': pinned, 'elapsed_seconds': time.perf_counter() - t0})
        if len(history) % 25 == 0 or len(history) <= 3:
            log(history[-1])
        recent = [h['pinned'] for h in history[-pin_window:]]
        if len(recent) == pin_window and np.mean(recent) > pin_stop:
            log({'stopped': 'output pinned at full lock', **history[-1]}); history[-1]['stopped_pinned'] = True
            break
    return opt, history


def predict_sequences(policy, X, episodes):
    """Run the brain statefully over whole recorded sequences (no gradient). Returns [E, N, T] commands in u units."""
    device = X.device
    _, n, T = X.shape[:3]
    xs = X[episodes].reshape(len(episodes)*n, T, *X.shape[3:])
    state = torch.zeros(policy.core.n, len(xs), device=device)
    out = []
    with torch.no_grad():
        for t in range(T):
            state = policy.step_state(state, xs[:, t].float())
            out.append(policy.readout(state)/E.MAX_STEER)
    return torch.stack(out, 1).reshape(len(episodes), n, T).cpu().numpy()


def collect_dagger(policy, episodes, n, steps, beta, noise=0.15, seed0=5000, device='mps', teacher_cls=Boids):
    """DAgger collection: the student's own brain steers; each fly, each decision, is handed to the
    noisy teacher with probability `beta` (beta 0 = pure student). Labels are always the teacher's
    clean command, computed from true positions. Every fly's brain state advances on every image,
    whoever steers, so the student sees the states it actually gets into. Same return shapes as collect_demos."""
    X, Y = [], []
    for e in range(episodes):
        seed = seed0 + e
        world = World(n, seed=seed)
        teacher = teacher_cls(n, seed=seed, noise=0.0)
        rng = np.random.default_rng(seed + 7)
        state = torch.zeros(policy.core.n, n, device=device)
        xs, ys = [], []
        for _ in range(steps):
            images = world.observe()
            label = teacher(world, images)
            with torch.no_grad():
                state = policy.step_state(state, torch.as_tensor(images, device=device))
                student = np.clip(policy.readout(state).cpu().numpy()/E.MAX_STEER, -1, 1)
            hand = rng.random(n) < beta
            u = np.where(hand, np.clip(label + noise*rng.standard_normal(n), -1, 1), student)
            xs.append(images.astype(np.float16)); ys.append(label.astype(np.float32))
            world.step(u)
        X.append(np.stack(xs, 1)); Y.append(np.stack(ys, 1))
    return np.stack(X), np.stack(Y)


def collect_dagger_stateless(act, episodes, n, steps, beta, noise=0.15, seed0=5000, teacher_cls=Boids):
    """Like collect_dagger, for a student with no internal state: `act(images [n, H, W]) -> u [n] in [-1, 1]`."""
    X, Y = [], []
    for e in range(episodes):
        seed = seed0 + e
        world = World(n, seed=seed)
        teacher = teacher_cls(n, seed=seed, noise=0.0)
        rng = np.random.default_rng(seed + 7)
        if hasattr(act, 'reset'):
            act.reset()
        xs, ys = [], []
        for _ in range(steps):
            images = world.observe()
            label = teacher(world, images)
            hand = rng.random(n) < beta
            u = np.where(hand, np.clip(label + noise*rng.standard_normal(n), -1, 1), act(images))
            xs.append(images.astype(np.float16)); ys.append(label.astype(np.float32))
            world.step(u)
        X.append(np.stack(xs, 1)); Y.append(np.stack(ys, 1))
    return np.stack(X), np.stack(Y)
