"""Stand-in controllers used to test the world and the metrics before any fly brain runs.

Each controller maps the world (and/or the flies' images) to steering commands u in [-1, 1].

- RandomWalker: smooth random turning. Sees nothing. The floor for every metric.
- Boids: Reynolds' three rules (separation, alignment, cohesion) using TRUE positions and
  headings of neighbours. It cheats on purpose: it is the "this is what flocking looks like"
  yardstick, never a fly model.
- VisualMass: a vision-only rule in the spirit of Bastien & Romanczuk (2020). It sees only
  the same pixels a fly brain gets: turn away from how much of the view is filled by
  others (strong when close, since near flies look big) and toward the edges of others
  (count does not depend on distance, so it wins when far). It has no alignment term.
"""
import numpy as np
from .world import min_image, wrap_angle, COL_CENTRE, IMAGE_H, FLY, SKY, FLOOR, MAX_TURN_RATE, DT


class RandomWalker:
    name = 'random'
    uses_images = False

    def __init__(self, n, seed=0, persistence=0.9, noise=0.35):
        self.rng, self.p, self.noise = np.random.default_rng(seed), persistence, noise
        self.u = np.zeros(n)

    def __call__(self, world, images=None):
        self.u = self.p*self.u + self.noise*self.rng.standard_normal(len(self.u))
        return np.clip(self.u, -1, 1)


class Boids:
    name = 'boids'
    uses_images = False

    def __init__(self, n, seed=0, r_sep=4.0, r_view=15.0, w_sep=1.5, w_align=1.0, w_coh=0.6, noise=0.05):
        self.rng = np.random.default_rng(seed)
        self.r_sep, self.r_view, self.w = r_sep, r_view, (w_sep, w_align, w_coh)
        self.noise = noise

    def __call__(self, world, images=None):
        pos, hd = world.pos, world.heading
        h = np.stack([np.cos(hd), np.sin(hd)], 1)
        u = np.zeros(world.n)
        if world.see_others:
            d = min_image(pos[None] - pos[:, None], world.size)          # i -> j
            dist = np.hypot(d[..., 0], d[..., 1]); np.fill_diagonal(dist, np.inf)
            near, close = dist < self.r_view, dist < self.r_sep
            sep = -(d*close[..., None]/np.maximum(dist, 1e-9)[..., None]**2).sum(1)
            align = (h[None]*near[..., None]).sum(1)
            coh = (d*near[..., None]).sum(1)/np.maximum(near.sum(1), 1)[:, None]
            desire = h + self.w[0]*sep + self.w[1]*align/np.maximum(near.sum(1), 1)[:, None] + self.w[2]*coh/self.r_view
            u = wrap_angle(np.arctan2(desire[:, 1], desire[:, 0]) - hd)/(MAX_TURN_RATE*DT)
        return np.clip(u + self.noise*self.rng.standard_normal(world.n), -1, 1)


class VisualMass:
    name = 'visual'
    uses_images = True

    # A fly narrower than one pixel adds the same to both terms (both scale with its angular size),
    # so far away attraction wins when 2*attract > repel. Once it is wider than 2*attract/repel
    # pixels (5 px, about 26 degrees, about 4.4 mm away) repulsion wins: a preferred spacing of
    # roughly two body lengths emerges from pixels alone.
    def __init__(self, n, seed=0, repel=0.2, attract=0.5, noise=0.05):
        self.rng, self.repel, self.attract, self.noise = np.random.default_rng(seed), repel, attract, noise
        self.sin = np.sin(COL_CENTRE)

    def __call__(self, world, images):
        horizon = images[:, IMAGE_H//2 - 1:IMAGE_H//2 + 1].mean(1)               # [N, W] the rows at eye level
        bg = 0.5*(SKY + FLOOR)
        occ = np.clip((bg - horizon)/(bg - FLY), 0, 1)                           # 0 = nothing, 1 = fully a fly
        edges = np.abs(np.diff(occ, axis=1, prepend=0, append=0))
        edges = 0.5*(edges[:, 1:] + edges[:, :-1])                               # edge strength per column
        turn = -self.repel*(occ*self.sin).sum(1) + self.attract*(edges*self.sin).sum(1)
        return np.clip(turn + self.noise*self.rng.standard_normal(world.n), -1, 1)


AGENTS = {a.name: a for a in (RandomWalker, Boids, VisualMass)}
