"""Tests for region labels and graded damage. Run: ../fly-self-driving/.venv/bin/python tests/test_damage.py"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flocking import damage as D, rewire as R
from flocking.subgraphs import regions, superclasses, VISION, BRAIN, TRUNK

rng = np.random.default_rng(0)
n = 300
pre, post, _ = R.random_sparse_edges(n, 3000, seed=1)
g = R.graph_from_edges(pre, post, rng.integers(1, 20, 3000).astype(np.float32), np.arange(n))
region = np.array(['vision', 'brain', 'trunk'])[np.arange(n) % 3]
spare = np.arange(0, 30)
pre, post, w = R.edges_from_graph(g)
prev = set()
for intact in (1.0, 0.75, 0.5, 0.25, 0.0):
    g2, info = D.rewire_region(g, region, 'vision', intact, spare)
    p2, q2, w2 = R.edges_from_graph(g2)
    assert len(p2) == len(pre)
    assert np.array_equal(np.bincount(p2, minlength=n), np.bincount(pre, minlength=n)), 'out-degree changed'
    assert np.array_equal(np.bincount(q2, minlength=n), np.bincount(post, minlength=n)), 'in-degree changed'
    assert len(np.unique(R.keys(p2, q2))) == len(p2), 'duplicate edges'
    old = set(zip(pre.tolist(), post.tolist(), w.tolist())); new = set(zip(p2.tolist(), q2.tolist(), w2.tolist()))
    assert all(region[a] == 'vision' and a not in spare for a, _, _ in old - new), 'an edge outside the target changed'
    if intact == 1.0:
        assert old == new
    mv = set(D.movable_edges(pre, region, 'vision', intact, spare).tolist())
    assert prev <= mv, 'levels not nested'; prev = mv
    ids = D.damaged_neurons(region, 'vision', intact, spare)
    assert not np.isin(ids, spare).any() and (region[ids] == 'vision').all()
    print(f'intact {intact}: selected {info["edges_selected"]}, changed {info["edges_changed"]}, silenced neurons {len(ids)}')

import torch
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'fly-self-driving'/'tasks'/'street'))
from flocking.brain import FlockPolicy
pol = FlockPolicy(g, np.arange(0, n, 3), np.arange(2, 62, 3))
base0 = pol.core.base.clone()
D.silence_(pol, np.array([0, 3, 4]))
hit = np.isin(pol.core.col.numpy(), [0, 3, 4])
assert (pol.core.base[hit] == 0).all() and torch.equal(pol.core.base[~hit], base0[~hit])
assert pol.input_signs[0] == 0 and pol.input_signs[1] == 0 and pol.input_signs[2] != 0

c = superclasses(); reg = regions(c)
assert not (VISION & BRAIN) and not (VISION & TRUNK) and not (BRAIN & TRUNK)
print({k: int((reg == k).sum()) for k in ('vision', 'brain', 'trunk', 'none')}, 'total', len(reg))
print('unassigned classes:', sorted(set(c[reg == 'none'])))
print('ALL DAMAGE TESTS PASSED')
