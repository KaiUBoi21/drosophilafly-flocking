"""Shared pieces for the subgraph study: graphs, the policy for a (graph, damage) pair, and the Trunk readout. TAUGHT flocking."""
import json, sys
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
from flocking import damage as D, rewire as R
from flocking.brain import build_policy, GRAPH
from flocking.subgraphs import regions

N_ACTIVE = 1500
DELAYS = 4


def base_graph(spec):
    """'measured', 'rewire_XX' (degree-preserving ensemble) or 'random' (random sparse, same size)."""
    g = dict(np.load(GRAPH/'graph.npz'))
    if spec == 'measured':
        return g
    pre, post, w = R.edges_from_graph(g)
    if spec.startswith('rewire_'):
        return R.graph_from_edges(pre, np.load(ROOT/'rewires'/f'{spec}_post.npy'), w, g['body_ids'])
    assert spec == 'random', spec
    p, q, perm = R.random_sparse_edges(len(g['body_ids']), len(pre), seed=0)
    return R.graph_from_edges(p, q, w[perm], g['body_ids'])


def make_policy(spec, device='mps', target=None, kind=None, intact=1.0, spare=()):
    """Frozen brain for graph `spec`, optionally damaged. Eye map and input signs are the same for every graph."""
    g = base_graph(spec); info = None
    if target and kind == 'rewire' and intact < 1:
        g, info = D.rewire_region(g, regions(), target, intact, spare)
    policy = build_policy('measured', 123, eye='contrast', retina=True, uniform_signs=True, graph=g)
    if target and kind == 'silence' and intact < 1:
        ids = D.damaged_neurons(regions(), target, intact, spare)
        D.silence_(policy, ids)
        info = {'type': 'silence', 'target': target, 'intact': intact, 'neurons_silenced': int(len(ids))}
    return policy.to(device).eval(), info


def trunk_ids(policy, sd):
    """All motor neurons plus the N_ACTIVE other Trunk neurons that vary most (sd over time)."""
    motor = policy.motor_ids.cpu().numpy()
    trunk = np.flatnonzero(regions() == 'trunk'); trunk = trunk[~np.isin(trunk, motor)]
    top = trunk[np.argsort(-sd[trunk])][:N_ACTIVE]
    return np.concatenate([motor, top])


def load_readout(run, device='mps'):
    from run_step5_reservoir import Readout
    z = np.load(ROOT/'runs'/run/'readout.npz')
    r = Readout(); r.mu, r.sd, r.ym = z['mu'], z['sd'], float(z['ym'])
    return r, z['w'], torch.as_tensor(z['ids'], device=device), z['ids']
