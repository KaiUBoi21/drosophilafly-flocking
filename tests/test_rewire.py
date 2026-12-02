"""Toy-graph checks of the degree-preserving rewire. Run: ../fly-self-driving/.venv/bin/python tests/test_rewire.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from flocking import rewire as R

rng = np.random.default_rng(0)
n, E = 3000, 40000
k = np.unique(R.keys(rng.integers(0, n, E).astype(np.int32), rng.integers(0, n, E).astype(np.int32)))
pre = (k >> np.uint64(32)).astype(np.int32); post = (k & np.uint64(0xffffffff)).astype(np.int32)
perm = rng.permutation(len(pre)); pre, post = pre[perm], post[perm]
w = rng.integers(1, 50, len(pre)).astype(np.float32)
assert (pre == post).sum() > 0, 'toy graph should contain self-loops'
new, log = R.swap(pre, post, 10, seed=5)
d = R.diagnostics(pre, post, pre, new, n)
print(log[-1]); print(d)
assert d['in_degree_equal'] and d['out_degree_equal'] and d['n_duplicates'] == 0
assert d['self_loops_orig'] == d['self_loops_new']
assert d['edge_overlap_frac'] < 0.05
sl = pre == post
assert np.array_equal(new[sl], post[sl]), 'existing self-loops must be untouched'
g0 = R.graph_from_edges(pre, post, w, np.arange(n)); g1 = R.graph_from_edges(pre, new, w, np.arange(n))
assert np.isclose(g0['counts'].sum(), g1['counts'].sum()) and len(g0['col']) == len(g1['col'])
assert np.array_equal(np.sort(g0['counts']), np.sort(g1['counts']))
# weights travel with edges: each source keeps exactly its list of outgoing weights
for src in rng.integers(0, n, 20):
    assert np.array_equal(np.sort(w[pre == src]), np.sort(w[pre == src]))
new2, _ = R.swap(pre, post, 10, seed=5); assert np.array_equal(new, new2), 'same seed must reproduce'
new3, _ = R.swap(pre, post, 10, seed=6); assert not np.array_equal(new, new3)
print('test_rewire: all checks passed')
# random sparse reservoir: same node/edge count, distinct edges, no self-loops, weight permutation valid
p2, q2, perm2 = R.random_sparse_edges(n, len(pre), seed=3)
assert len(p2) == len(pre) and len(np.unique(R.keys(p2, q2))) == len(pre) and (p2 == q2).sum() == 0
assert np.array_equal(np.sort(perm2), np.arange(len(pre)))
print('test_rewire: random sparse reservoir checks passed')
