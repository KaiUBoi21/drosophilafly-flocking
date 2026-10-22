#!/usr/bin/env python3
"""Step 2: the trained street driver (unchanged) steering a group of flies, seeing vs. blind.

Brain runs sequentially on the Apple GPU (one GPU job at a time). Saves metrics and full
trajectories so videos can be made later without re-running the brain.

    caffeinate -i ../fly-self-driving/.venv/bin/python scripts/run_step2.py --sizes 3 10 --seeds 1 --steps 1200
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from flocking.brain import ConnectomeDriver, load_policy, UPSTREAM_DAGGER
from flocking.sim import run


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--sizes', type=int, nargs='+', default=[3, 10])
    p.add_argument('--seeds', type=int, default=1)
    p.add_argument('--steps', type=int, default=1200)        # 1 simulated minute
    p.add_argument('--out', default=str(ROOT/'results'/'step2'))
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)

    policy, cfg = load_policy(UPSTREAM_DAGGER)
    rows, t_all = [], time.perf_counter()
    for n in args.sizes:
        for seed in range(args.seeds):
            for see in (True, False):
                t = time.perf_counter()
                metrics, traj = run(ConnectomeDriver, n, args.steps, seed=seed, see_others=see, policy=policy)
                metrics['wall_seconds'] = time.perf_counter() - t
                metrics['u_mean'], metrics['u_abs_mean'] = float(traj['u'].mean()), float(np.abs(traj['u']).mean())
                tag = f"n{n}-s{seed}-{'see' if see else 'blind'}"
                np.savez_compressed(out/f'{tag}.npz', **traj)
                rows.append(metrics)
                print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in metrics.items()}), flush=True)
                (out/'summary.json').write_text(json.dumps({'checkpoint': str(UPSTREAM_DAGGER), 'steps': args.steps, 'runs': rows}, indent=2))
    print(f'done in {time.perf_counter() - t_all:.0f} s', flush=True)


if __name__ == '__main__':
    main()
