"""Build the degree-preserving rewire ensemble (RQ1 null). Writes rewires/rewire_XX_post.npy (new target of every edge slot,
int32; sources and weights are those of the original edge list) and rewires/rewire_XX.json (seed, swap log, diagnostics).
usage: make_rewires.py --ids 0 1 2 ...   (seed = 1000 + id; 10 swap attempts per edge)"""
import sys, json, time, argparse, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from flocking import rewire as R

ap = argparse.ArgumentParser(); ap.add_argument('--ids', type=int, nargs='+', required=True); ap.add_argument('--per-edge', type=float, default=10.0)
a = ap.parse_args()
OUT = pathlib.Path(__file__).resolve().parent.parent/'rewires'; OUT.mkdir(exist_ok=True)
g = dict(np.load(OUT.parent.parent/'flyhard'/'data'/'graph-traced-v1'/'graph.npz'))
pre, post, w = R.edges_from_graph(g); n = len(g['body_ids'])
for i in a.ids:
    seed = 1000 + i; t = time.time()
    new, log = R.swap(pre, post, a.per_edge, seed=seed, workdir=str(OUT))
    secs = time.time() - t
    np.save(OUT/f'rewire_{i:02d}_post.npy', new)
    d = R.diagnostics(pre, post, pre, new, n)
    json.dump({'id': i, 'seed': seed, 'per_edge': a.per_edge, 'seconds': round(secs, 1), 'log': log, 'diagnostics': d}, open(OUT/f'rewire_{i:02d}.json', 'w'), indent=1)
    print(i, f'{secs:.0f}s', d, flush=True)
