#!/usr/bin/env python3
"""CPU diagnostic: which rule of the Boids teacher produces alignment, and does a LOCAL version (only neighbours within a radius) still flock?
Teacher only, no brain, no network. 10 flies, 400 decisions, 6 layouts."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from flocking.agents import ParkerBoids
from flocking.world import SPEED, DT, MAX_TURN_RATE, BODY_LENGTH
from flocking.sim import run
from flocking.world import min_image, wrap_angle

class Rules:
    """Parker rules with switchable terms and an optional neighbour radius (mm; None = all flies, as Parker)."""
    uses_images = False
    def __init__(self, n, seed=0, r_sep=4.0, w1=1.0, w2=1.0, w3=1.0, radius=None, **kw):
        self.r_sep, self.w, self.radius, self.name = r_sep, (w1, w2, w3), radius, 'rules'
    def __call__(self, world, images=None):
        n, hd = world.n, world.heading
        v = SPEED*DT*np.stack([np.cos(hd), np.sin(hd)], 1)
        d = min_image(world.pos[None] - world.pos[:, None], world.size)
        dist = np.hypot(d[..., 0], d[..., 1]); np.fill_diagonal(dist, np.inf)
        m = (dist < (self.radius if self.radius else np.inf))
        k = m.sum(1, keepdims=True)
        has = (k[:, 0] > 0)[:, None]; k = np.maximum(k, 1)
        v1 = (d*m[..., None]).sum(1)/k/100.0
        v2 = -(d*(dist < self.r_sep)[..., None]).sum(1)
        meanv = (m[..., None]*v[None]).sum(1)/k
        v3 = (meanv - v)/8.0
        new = v + has*(self.w[0]*v1 + self.w[2]*v3) + self.w[1]*v2
        return np.clip(wrap_angle(np.arctan2(new[:, 1], new[:, 0]) - hd)/(MAX_TURN_RATE*DT), -1, 1)

if __name__ == '__main__':
    cfgs = {'parker (global, all 3)': {}, 'no alignment': dict(w3=0), 'no cohesion': dict(w1=0), 'alignment only': dict(w1=0, w2=0),
            'local r=20mm': dict(radius=20), 'local r=40mm': dict(radius=40), 'local r=80mm': dict(radius=80),
            'local r=40 no alignment': dict(radius=40, w3=0)}
    for name, kw in cfgs.items():
        ms = [run(Rules, 10, 400, seed=s, **kw)[0] for s in range(100, 106)]
        print(f"{name:26s} pol {np.mean([m['polarization'] for m in ms]):.2f} (chance {ms[0]['random_polarization']:.2f})  largest group {np.mean([m['largest_cluster'] for m in ms]):.2f}  bumps {np.mean([m['contacts_per_fly_minute'] for m in ms]):.1f}", flush=True)
