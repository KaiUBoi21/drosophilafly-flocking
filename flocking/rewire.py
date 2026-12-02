"""Degree-preserving rewires of the connectome (RQ1 null ensemble).

Directed double-edge swap: (a->b),(c->d) -> (a->d),(c->b). Each edge slot keeps its source and its weight
(synapse count); only the target changes, so every neuron keeps its in- and out-degree and each weight
travels with its edge. Proposals that create duplicates or self-loops, or touch an existing self-loop,
are rejected. The heavy loop is in rewire_swap.c (compiled to rewires/rewire_swap).
"""
import subprocess, tempfile, os
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
BIN = HERE.parent/'rewires'/'rewire_swap'
SRC = HERE/'rewire_swap.c'


def compile_binary():
    BIN.parent.mkdir(exist_ok=True)
    subprocess.run(['cc', '-O2', '-o', str(BIN), str(SRC)], check=True)


def edges_from_graph(graph):
    """CSR (row = postsynaptic, col = presynaptic) -> (pre, post, weight) int32/int32/float32."""
    crow, col = graph['crow'], graph['col']
    post = np.repeat(np.arange(len(crow) - 1, dtype=np.int64), np.diff(crow)).astype(np.int32)
    return col.astype(np.int32), post, graph['counts'].astype(np.float32)


def graph_from_edges(pre, post, w, body_ids):
    """Edge list -> CSR graph dict in the same format as graph.npz (sorted by post, then pre)."""
    n = len(body_ids)
    order = np.lexsort((pre, post))
    crow = np.zeros(n + 1, dtype=np.int64)
    np.cumsum(np.bincount(post, minlength=n), out=crow[1:])
    return {'crow': crow, 'col': pre[order].astype(np.int64), 'counts': w[order].astype(np.float32), 'body_ids': body_ids}


def swap(pre, post, per_edge=10.0, seed=0, workdir=None):
    """Run the C swap loop; returns (new_post, log_lines)."""
    if not BIN.exists():
        compile_binary()
    E = len(pre)
    with tempfile.TemporaryDirectory(dir=workdir) as d:
        a, b, o = (os.path.join(d, x) for x in ('pre.bin', 'post.bin', 'out.bin'))
        pre.astype(np.int32).tofile(a); post.astype(np.int32).tofile(b)
        r = subprocess.run([str(BIN), a, b, str(E), str(per_edge), str(seed), o], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f'rewire_swap failed ({r.returncode}): {r.stderr}')
        return np.fromfile(o, dtype=np.int32), r.stdout.strip().splitlines()


def keys(pre, post):
    return pre.astype(np.uint64) << np.uint64(32) | post.astype(np.uint64)


def diagnostics(pre0, post0, pre, post, n):
    """Structural checks of a rewire against the original edge list."""
    k0, k1 = keys(pre0, post0), keys(pre, post)
    s0, s1 = np.sort(k0), np.sort(k1)
    rev1 = keys(post, pre)
    return {
        'in_degree_equal': bool(np.array_equal(np.bincount(post0, minlength=n), np.bincount(post, minlength=n))),
        'out_degree_equal': bool(np.array_equal(np.bincount(pre0, minlength=n), np.bincount(pre, minlength=n))),
        'n_duplicates': int(len(s1) - len(np.unique(s1))),
        'self_loops_orig': int((pre0 == post0).sum()), 'self_loops_new': int((pre == post).sum()),
        'edge_overlap_frac': float(np.isin(k1, s0, assume_unique=False).mean()),
        'slots_unchanged_frac': float((post == post0).mean()),
        'reciprocity_orig': float(np.isin(keys(post0, pre0), s0).mean()),
        'reciprocity_new': float(np.isin(rev1, s1).mean()),
    }


def random_sparse_edges(n, E, seed=0):
    """Random sparse reservoir control: E distinct directed edges between uniformly random neuron pairs (no self-loops), same node and
    edge count as the connectome (same density). Degrees are then Poisson-like: hubs and the biological degree structure are gone.
    Weights are the original weights randomly reassigned to the new edges (same weight distribution)."""
    rng = np.random.default_rng(seed); got = np.empty(0, dtype=np.uint64)
    while len(got) < E:
        a = rng.integers(0, n, int((E - len(got))*1.1) + 10, dtype=np.int64); b = rng.integers(0, n, len(a), dtype=np.int64)
        keep = a != b
        got = np.unique(np.concatenate([got, (a[keep].astype(np.uint64) << np.uint64(32)) | b[keep].astype(np.uint64)]))
    got = got[rng.permutation(len(got))[:E]]
    pre = (got >> np.uint64(32)).astype(np.int32); post = (got & np.uint64(0xffffffff)).astype(np.int32)
    return pre, post, rng.permutation(E)
