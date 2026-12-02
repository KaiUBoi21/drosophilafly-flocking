"""Graded damage to one region of the connectome (Vision or Brain).

Two kinds, both given as the fraction left INTACT (1.0 = untouched, 0.0 = fully damaged):
  rewire:  that fraction of the region's connections (owned by the SENDING neuron) is left alone, the rest
           are shuffled among themselves by degree-preserving double-edge swaps. Every neuron keeps its in- and
           out-degree; each weight stays with its sender.
  silence: that fraction of the region's neurons is left alone; the rest send nothing (their outgoing weights are
           set to zero, and silenced photoreceptors receive no image). Other connections are not re-normalised.
Damaged sets are nested across levels (the 50% set contains the 25% set). Neurons passed in `spare` (the ones
the readout reads) are never silenced and their outgoing connections are never rewired.
"""
import os, subprocess, tempfile
from pathlib import Path
import numpy as np
import torch
from . import rewire as R

HERE = Path(__file__).resolve().parent
BIN = HERE.parent/'rewires'/'rewire_subset'
SRC = HERE/'rewire_subset.c'
DAMAGE_SEED = 20261202


def _nested(ids, intact, seed):
    """The first (1-intact) share of a fixed random ordering of ids."""
    assert 0.0 <= intact <= 1.0
    order = np.random.default_rng(seed).permutation(len(ids))
    return np.sort(ids[order[:int(round((1 - intact)*len(ids)))]])


def damaged_neurons(region, target, intact, spare=(), seed=DAMAGE_SEED):
    ids = np.flatnonzero(region == target)
    ids = ids[~np.isin(ids, np.asarray(spare, dtype=np.int64))]
    return _nested(ids, intact, seed + {'vision': 1, 'brain': 2}[target])


def movable_edges(pre, region, target, intact, spare=(), seed=DAMAGE_SEED):
    own = region == target
    own[np.asarray(spare, dtype=np.int64)] = False
    return _nested(np.flatnonzero(own[pre]), intact, seed + {'vision': 11, 'brain': 12}[target])


def swap_subset(pre, post, movable, per_edge=10.0, seed=0):
    if not BIN.exists() or BIN.stat().st_mtime < SRC.stat().st_mtime:
        BIN.parent.mkdir(exist_ok=True)
        subprocess.run(['cc', '-O2', '-o', str(BIN), str(SRC)], check=True)
    with tempfile.TemporaryDirectory() as d:
        a, b, m, o = (os.path.join(d, x) for x in ('pre', 'post', 'mv', 'out'))
        pre.astype(np.int32).tofile(a); post.astype(np.int32).tofile(b); movable.astype(np.int32).tofile(m)
        r = subprocess.run([str(BIN), a, b, str(len(pre)), m, str(len(movable)), str(per_edge), str(seed), o], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f'rewire_subset failed ({r.returncode}): {r.stderr}')
        return np.fromfile(o, dtype=np.int32), r.stdout.strip()


def rewire_region(graph, region, target, intact, spare=(), seed=DAMAGE_SEED):
    """Returns (new graph dict, info)."""
    pre, post, w = R.edges_from_graph(graph)
    mv = movable_edges(pre, region, target, intact, spare, seed)
    new, log = swap_subset(pre, post, mv, seed=seed)
    info = {'type': 'rewire', 'target': target, 'intact': intact, 'edges_selected': int(len(mv)),
            'edges_changed': int((new != post).sum()), 'edges_total': int(len(pre)), 'log': log}
    return R.graph_from_edges(pre, new, w, graph['body_ids']), info


def silence_(policy, ids):
    """In place: neurons `ids` send nothing, and silenced photoreceptors get no image."""
    core = policy.core
    gone = torch.zeros(core.n, dtype=torch.bool); gone[torch.as_tensor(ids, dtype=torch.long)] = True
    core.base[gone[core.col.cpu()].to(core.base.device)] = 0
    policy.input_signs[gone[policy.sensory_ids.cpu()].to(policy.input_signs.device)] = 0
    return policy
