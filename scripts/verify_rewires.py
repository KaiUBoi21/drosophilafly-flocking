"""Verify the rewire ensemble against the original graph and summarize it (writes rewires/summary.json)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np, pyarrow.feather as feather
from flocking import rewire as R

OUT = pathlib.Path(__file__).resolve().parent.parent/'rewires'
G = OUT.parent.parent/'flyhard'/'data'/'graph-traced-v1'
g = dict(np.load(G/'graph.npz')); pre, post, w = R.edges_from_graph(g); n = len(g['body_ids'])
cls = np.asarray(feather.read_table(G/'nodes.feather')['superclass'].fill_null('').to_pylist())
sens, motor = np.flatnonzero(cls == 'ol_sensory'), np.flatnonzero(cls == 'vnc_motor')


def bfs_mean_dist(pre, post, sources, targets):
    """Mean over target nodes of the min directed hop count from any source node (unreachable targets reported separately)."""
    order = np.argsort(pre, kind='stable'); nxt = post[order]; ptr = np.zeros(n + 1, dtype=np.int64); np.cumsum(np.bincount(pre, minlength=n), out=ptr[1:])
    dist = np.full(n, -1, dtype=np.int32); dist[sources] = 0; fr = np.asarray(sources); lvl = 0
    while len(fr):
        lens = ptr[fr + 1] - ptr[fr]; tot = int(lens.sum())
        if tot == 0: break
        idx = np.repeat(ptr[fr] - np.cumsum(lens) + lens, lens) + np.arange(tot)
        cand = np.unique(nxt[idx]); cand = cand[dist[cand] < 0]; lvl += 1; dist[cand] = lvl; fr = cand
    d = dist[targets]; ok = d >= 0
    return float(d[ok].mean()), float(ok.mean())


def strength_stats(post0, post1):
    s0 = np.bincount(post0, weights=w, minlength=n); s1 = np.bincount(post1, weights=w, minlength=n)
    return float(np.corrcoef(s0, s1)[0, 1])


rows = [dict(id='original', **R.diagnostics(pre, post, pre, post, n))]
rows[0]['sens_to_motor_dist'], rows[0]['motor_reachable'] = bfs_mean_dist(pre, post, sens, motor)
for f in sorted(OUT.glob('rewire_*_post.npy')):
    i = int(f.stem.split('_')[1]); new = np.load(f)
    r = dict(id=i, **R.diagnostics(pre, post, pre, new, n))
    r['sens_to_motor_dist'], r['motor_reachable'] = bfs_mean_dist(pre, new, sens, motor)
    r['in_strength_corr_with_orig'] = strength_stats(post, new)
    r['seed'] = json.load(open(OUT/f'rewire_{i:02d}.json'))['seed']
    rows.append(r); print(i, {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items() if k != 'id'}, flush=True)
RW = rows[1:]
ok = all(r['in_degree_equal'] and r['out_degree_equal'] and r['n_duplicates'] == 0 and r['self_loops_new'] == r['self_loops_orig'] for r in RW)
pw = {k: [min(r[k] for r in RW), max(r[k] for r in RW)] for k in ('edge_overlap_frac', 'reciprocity_new', 'sens_to_motor_dist', 'in_strength_corr_with_orig')}
# are the 20 rewires distinct from each other?
posts = [np.load(f) for f in sorted(OUT.glob('rewire_*_post.npy'))[:3]]
pair = float(np.mean(posts[0] == posts[1])) if len(posts) > 1 else None
json.dump({'n_rewires': len(RW), 'all_checks_pass': bool(ok), 'ranges': pw, 'pairwise_same_target_frac_0_1': pair, 'rows': rows}, open(OUT/'summary.json', 'w'), indent=1)
print('ALL CHECKS PASS' if ok else 'CHECK FAILED', len(RW), pw, 'pairwise same-target fraction (0,1):', pair)
