#!/usr/bin/env python3
"""Per-round closed-loop table for several runs: python summarize_seeds.py runs/step4c-seed*.log"""
import json, sys
import numpy as np
tabs = []
for f in sys.argv[1:]:
    rows = [json.loads(l) for l in open(f) if l.startswith('{')]
    rows = [r for r in rows if 'polarization_all' in r]
    tabs.append(rows)
    print(f, ' '.join(f"{r['polarization_all']:.2f}" for r in rows))
n = min(len(t) for t in tabs)
if len(tabs) > 1:
    P = np.array([[r['polarization_all'] for r in t[:n]] for t in tabs])
    print('mean over runs', ' '.join(f'{x:.2f}' for x in P.mean(0)), '| chance', f"{tabs[0][0]['chance']:.2f}")
    print('late (last 4 rounds) mean per run', ' '.join(f'{x:.2f}' for x in P[:, -4:].mean(1)))
