"""PROTOTYPE, not part of the approved design and not trained: degree-preserving rewire that keeps regions apart.
Connections are swapped only with others that go from the same region to the same region (e.g. vision->brain with
vision->brain), so eyes are not wired straight into the nerve cord. Every neuron keeps its in- and out-degree. CPU only."""
import json, time
import numpy as np
from subgraph_common import ROOT, base_graph
from flocking import damage as D, rewire as R
from flocking.subgraphs import regions

SEED = 0
t0 = time.time(); reg = regions(); g = base_graph('measured')
pre, post, w = R.edges_from_graph(g); new = post.copy()
for k, (a, b) in enumerate((a, b) for a in ('vision', 'brain', 'trunk') for b in ('vision', 'brain', 'trunk')):
    mv = np.flatnonzero((reg[pre] == a) & (reg[post] == b))
    if len(mv) < 2:
        continue
    new, _ = D.swap_subset(pre, new, mv, seed=SEED*100 + k)
    print(f'{a}->{b}: {len(mv)} edges, changed {(new[mv] != post[mv]).mean():.3f}, {time.time()-t0:.0f} s', flush=True)
n = len(reg)
assert np.array_equal(np.bincount(new, minlength=n), np.bincount(post, minlength=n))
assert np.array_equal(reg[new], reg[post])
key = pre.astype(np.int64)*n + new
assert len(np.unique(key)) == len(key)
np.save(ROOT/'rewires'/f'block_{SEED:02d}_post.npy', new)

run = np.load(ROOT/'runs'/'pilot-trunk-real-s2'/'readout.npz')['ids']      # the neurons read from the real graph
read = np.zeros(n, bool); read[run] = True; into = read[new]; a = np.abs(w.astype(np.float64))
share = {r: float(a[into & (reg[pre] == r)].sum()/a[into].sum()) for r in ('vision', 'brain', 'trunk')}
out = {'seed': SEED, 'edges_changed': float((new != post).mean()), 'read_input_share_by_region': share,
       'read_neurons_with_a_direct_vision_input': float(np.isin(run, new[reg[pre] == 'vision']).mean())}
print(json.dumps(out))
(ROOT/'results'/'block-rewire-check.json').write_text(json.dumps(out, indent=1))
