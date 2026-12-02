"""How directly do the read (Trunk) neurons receive Vision input, in the real and the rewired graph? CPU only.
Shares are of incoming synapse counts. Hops = shortest directed path from any photoreceptor (ol_sensory)."""
import json
import numpy as np
from subgraph_common import ROOT, base_graph
from flocking import rewire as R
from flocking.subgraphs import regions, superclasses

reg, cls = regions(), superclasses()
out = {}
for graph, run in (('measured', 'pilot-trunk-real-s2'), ('rewire_00', 'trunk-rewire_00-s2')):
    pre, post, w = R.edges_from_graph(base_graph(graph))
    pre, post, w = np.asarray(pre), np.asarray(post), np.abs(np.asarray(w, dtype=np.float64))
    ids = np.load(ROOT/'runs'/run/'readout.npz')['ids']
    read = np.zeros(len(reg), bool); read[ids] = True
    into = read[post]; total = w[into].sum()
    share = {r: float(w[into & (reg[pre] == r)].sum()/total) for r in ('vision', 'brain', 'trunk')}
    reached = cls == 'ol_sensory'; hop = np.full(len(reg), -1); hop[reached] = 0
    for h in range(1, 13):
        new = np.zeros(len(reg), bool); new[post[reached[pre]]] = True; new &= ~reached
        hop[new] = h; reached |= new
        if not new.any():
            break
    hr = hop[ids]
    out[graph] = {'read_neurons': int(len(ids)), 'input_share_by_region': share,
                  'read_neurons_with_a_direct_vision_input': float(np.isin(ids, post[reg[pre] == 'vision']).mean()),
                  'median_hops_from_photoreceptors': float(np.median(hr[hr >= 0])),
                  'share_within_4_hops': float(((hr >= 0) & (hr <= 4)).mean()), 'share_unreached': float((hr < 0).mean())}
    print(graph, json.dumps(out[graph]), flush=True)
(ROOT/'results'/'read-input-check.json').write_text(json.dumps(out, indent=1))
