#!/usr/bin/env python3
"""Step 1 suite: every stand-in agent, seeing others vs. blind, at several group sizes and seeds.

    ../fly-self-driving/.venv/bin/python scripts/run_step1.py
"""
import argparse, itertools, json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from flocking.agents import AGENTS
from flocking.sim import run

KEYS = ['polarization', 'milling', 'nn_mean', 'nn_min', 'centre_dist', 'largest_cluster', 'contacts_per_fly_minute']


def one(job):
    agent, n, see, seed, steps = job
    metrics, _ = run(AGENTS[agent], n, steps, seed=seed, see_others=see)
    return metrics


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--sizes', type=int, nargs='+', default=[3, 10, 30])
    p.add_argument('--seeds', type=int, default=6)
    p.add_argument('--steps', type=int, default=2400)          # 2 simulated minutes
    p.add_argument('--out', default=str(ROOT/'results'/'step1.json'))
    args = p.parse_args()

    jobs = list(itertools.product(AGENTS, args.sizes, [True, False], range(args.seeds), [args.steps]))
    t = time.perf_counter()
    with Pool(8) as pool:
        runs = pool.map(one, jobs)
    table = []
    for agent, n, see in itertools.product(AGENTS, args.sizes, [True, False]):
        rs = [r for r in runs if r['agent'] == agent and r['n'] == n and r['see_others'] == see]
        row = {'agent': agent, 'n': n, 'see_others': see, 'seeds': len(rs), 'size_mm': rs[0]['size_mm'],
               'random_polarization': rs[0]['random_polarization'], 'centre_dist_if_scattered': rs[0]['centre_dist_if_scattered']}
        for k in KEYS:
            v = np.array([r[k] for r in rs])
            row[k], row[k + '_sd'] = float(v.mean()), float(v.std())
        table.append(row)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps({'steps': args.steps, 'seconds': time.perf_counter() - t, 'table': table, 'runs': runs}, indent=2))

    print(f"{len(jobs)} runs in {time.perf_counter() - t:.0f} s\n")
    print(f"{'agent':7} {'N':>3} {'sees':5} | {'polar':>11} {'rand':>5} | {'mill':>5} | {'cluster':>7} | {'centre':>6} {'scat':>5} | {'nn':>5} | {'contact/min':>11}")
    for r in table:
        print(f"{r['agent']:7} {r['n']:3d} {str(r['see_others']):5} | {r['polarization']:.2f}±{r['polarization_sd']:.2f}  {r['random_polarization']:.2f} | "
              f"{r['milling']:.2f}  | {r['largest_cluster']:7.2f} | {r['centre_dist']:6.1f} {r['centre_dist_if_scattered']:5.1f} | "
              f"{r['nn_mean']:5.1f} | {r['contacts_per_fly_minute']:11.1f}")


if __name__ == '__main__':
    main()
