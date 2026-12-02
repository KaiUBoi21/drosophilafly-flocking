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
from .world import SPEED, FOV, IMAGE_W, min_image, wrap_angle, BODY_LENGTH, COL_CENTRE, IMAGE_H, FLY, SKY, FLOOR, MAX_TURN_RATE, DT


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


class Couzin:
    """Couzin et al. 2002 zonal model (J. Theor. Biol. 218:1-11), equations 1-3 and the update rule.

    Per fly, from TRUE positions and velocities of neighbours it can perceive (within the field of
    perception alpha; behind it is a blind cone):
      repulsion  d_r = -sum_j r_ij                  (neighbours with |c_j - c_i| < r_r)  -- takes priority
      else orientation d_o = sum_j v_j/|v_j|        (r_r <= dist < r_o, includes the fly itself)
           attraction  d_a = sum_j r_ij             (r_o <= dist < r_a)
           d = d_o, d_a, or (d_o + d_a)/2 depending on which zones have neighbours; d = v if nothing.
    r_ij is the unit vector to neighbour j. Noise rotates d by a Gaussian angle (sd sigma). The fly
    turns toward d at no more than `turn_deg_s` degrees per second. Constant speed, as in the paper.
    Zone sizes are in body lengths (BODY_LENGTH = 2.5 mm), the paper's "units".

    Deviations from the paper's setup, all forced by our world: 2D; our decision step is 0.05 s (paper 0.1);
    flies are ovals that can touch, so r_r defaults to 1.6 body lengths (paper: 1, for point-like agents);
    alpha defaults to 330 degrees to match the fly eye (paper's Fig. 3: 270). Zone widths (6 and 4 body
    lengths) and the 100 deg/s turn limit (top of the paper's 10-100 range) were chosen from
    scripts/check_couzin.py; see docs/step3-teacher.md.
    """
    name = 'couzin'
    uses_images = False

    def __init__(self, n, seed=0, r_r=1.6, d_ro=6.0, d_ra=4.0, alpha_deg=330.0, turn_deg_s=100.0, noise=0.05):
        self.rng = np.random.default_rng(seed)
        self.r_r, self.r_o, self.r_a = r_r*BODY_LENGTH, (r_r + d_ro)*BODY_LENGTH, (r_r + d_ro + d_ra)*BODY_LENGTH
        self.half_alpha, self.u_max, self.noise = np.deg2rad(alpha_deg)/2, np.deg2rad(turn_deg_s)/(MAX_TURN_RATE), noise

    def __call__(self, world, images=None):
        n, hd = world.n, world.heading
        v = np.stack([np.cos(hd), np.sin(hd)], 1)
        d = v.copy()
        if world.see_others and n > 1:
            r = min_image(world.pos[None] - world.pos[:, None], world.size)         # i -> j
            dist = np.hypot(r[..., 0], r[..., 1]); np.fill_diagonal(dist, np.inf)
            unit = r/np.maximum(dist, 1e-9)[..., None]
            seen = (unit*v[:, None]).sum(-1) >= np.cos(self.half_alpha)             # inside the field of perception
            zr, zo, za = seen & (dist < self.r_r), seen & (dist >= self.r_r) & (dist < self.r_o), seen & (dist >= self.r_o) & (dist < self.r_a)
            d_r = -(unit*zr[..., None]).sum(1)
            d_o = (v[None]*zo[..., None]).sum(1) + v                                   # neighbours' headings + own
            d_a = (unit*za[..., None]).sum(1)
            has_r, has_o, has_a = zr.any(1), zo.any(1), za.any(1)
            social = np.where((has_o & has_a)[:, None], 0.5*(d_o + d_a), np.where(has_o[:, None], d_o, d_a))
            des = np.where(has_r[:, None], d_r, social)
            ok = (has_r | has_o | has_a) & (np.hypot(des[:, 0], des[:, 1]) > 1e-9)   # zero vector or no neighbours: keep going
            d = np.where(ok[:, None], des, v)
        ang = np.arctan2(d[:, 1], d[:, 0]) + self.noise*self.rng.standard_normal(n)
        turn = wrap_angle(ang - hd)/(MAX_TURN_RATE*DT)
        return np.clip(turn, -self.u_max, self.u_max)


class ParkerBoids:
    """Textbook Reynolds (1987) boids with the constants of Conrad Parker's widely used pseudocode
    (vergenet.net/~conrad/boids/pseudocode.html). Per boid j, using all other boids:
      rule 1 cohesion:   (perceived centre of the others - position) / 100
      rule 2 separation: minus the sum of displacements to boids closer than `r_sep`
      rule 3 alignment:  (perceived mean velocity of the others - velocity) / 8
      velocity = velocity + rule1 + rule2 + rule3
    The velocity limit is not given a value in the source and our flies move at constant speed, so only the
    DIRECTION of the new velocity is used: the fly turns toward it at up to the world's maximum turn rate.
    Velocity is in mm per decision (SPEED*DT), positions in mm, wrapped distances. r_sep is in mm: the
    pseudocode's 100 is in screen units with no physical scale, so it is set here (default 1.6 body lengths).
    """
    name = 'parker'
    uses_images = False

    def __init__(self, n, seed=0, r_sep=1.6*BODY_LENGTH, noise=0.0):
        self.rng, self.r_sep, self.noise = np.random.default_rng(seed), r_sep, noise

    def __call__(self, world, images=None):
        n, hd = world.n, world.heading
        v = SPEED*DT*np.stack([np.cos(hd), np.sin(hd)], 1)
        new = v.copy()
        if world.see_others and n > 1:
            d = min_image(world.pos[None] - world.pos[:, None], world.size)                # i -> j
            dist = np.hypot(d[..., 0], d[..., 1]); np.fill_diagonal(dist, np.inf)
            v1 = d.sum(1)/(n - 1)/100.0
            v2 = -(d*(dist < self.r_sep)[..., None]).sum(1)
            v3 = ((v.sum(0)[None] - v)/(n - 1) - v)/8.0
            new = v + v1 + v2 + v3
        ang = np.arctan2(new[:, 1], new[:, 0]) + self.noise*self.rng.standard_normal(n)
        return np.clip(wrap_angle(ang - hd)/(MAX_TURN_RATE*DT), -1, 1)


class LocalBoids:
    """Parker-style Reynolds rules (same constants as ParkerBoids) with two changes, both ours, not published:
      1. LOCAL: cohesion and alignment use only neighbours within `r_view` mm (default 20 mm, 8 body lengths); separation as before.
         A fly with a limited view cannot know the whole group's centre or mean velocity.
      2. alignment gain `align_gain` (default 6) on Parker's 1/8. Found with scripts/check_align_gain.py: at gain 1 the alignment part of
         the steering command is tiny next to cohesion/separation, so an imitating network can ignore it (and then clumps, polarization at chance).
    Teacher with true positions (TAUGHT goal only). Constant speed: only the direction of the new velocity is used."""
    name = 'local-boids'
    uses_images = False

    def __init__(self, n, seed=0, r_sep=1.6*BODY_LENGTH, r_view=20.0, align_gain=6.0, noise=0.0):
        self.rng, self.r_sep, self.r_view, self.g, self.noise = np.random.default_rng(seed), r_sep, r_view, align_gain, noise

    def __call__(self, world, images=None):
        n, hd = world.n, world.heading
        v = SPEED*DT*np.stack([np.cos(hd), np.sin(hd)], 1)
        new = v.copy()
        if world.see_others and n > 1:
            d = min_image(world.pos[None] - world.pos[:, None], world.size)
            dist = np.hypot(d[..., 0], d[..., 1]); np.fill_diagonal(dist, np.inf)
            m = dist < self.r_view
            k = np.maximum(m.sum(1, keepdims=True), 1); has = (m.sum(1) > 0)[:, None]
            v1 = (d*m[..., None]).sum(1)/k/100.0
            v2 = -(d*(dist < self.r_sep)[..., None]).sum(1)
            v3 = ((m[..., None]*v[None]).sum(1)/k - v)/8.0
            new = v + has*(v1 + self.g*v3) + v2
        ang = np.arctan2(new[:, 1], new[:, 0]) + self.noise*self.rng.standard_normal(n)
        return np.clip(wrap_angle(ang - hd)/(MAX_TURN_RATE*DT), -1, 1)


class BastienRomanczuk:
    """Bastien & Romanczuk 2020 (Science Advances 6:eaay0792), heading law of the vision-only model, eq. 4:
        dpsi/dt = beta0 * integral sin(phi) * ( -V(phi) + beta1 * (dV/dphi)^2 ) dphi
    V(phi) is the BINARY visual projection field (1 where another fly blocks the view in direction phi, else 0);
    phi is the angle from the fly's heading, positive = left. The -V term turns away from what fills the view
    (repulsion); the edge term turns toward the edges of what is seen (attraction). The temporal-derivative
    term is set to 0, as in the paper's results. beta1 = 1/(2 L_eq/BL) fixes the preferred spacing
    L_eq = BL/(2 beta1) (paper default beta1 = 1/12.5 per body length gives 6.25 BL).

    The teacher reads the fly's own rendered pixels: the two rows at eye level, thresholded at half
    coverage to make V binary. So its command is an exact function of what the fly sees (no true positions).
    A square edge has (dV/dphi)^2 integrating to 1/dphi; with the paper's equilibrium BL/(2 beta1) this means
    each edge contributes beta1 (we count edges, one unit each).

    Deviations: the paper's speed equation (eq. 3) is not used: our flies move at constant speed. Our view is
    330 degrees in 64 columns, not a full circle. beta0 (a gain, in 1/s) is not given a value that transfers
    to our time units; it is chosen from scripts/check_br.py. See docs/step3-teacher-br.md.
    """
    name = 'br'
    uses_images = True

    def __init__(self, n, seed=0, beta0=10.0, beta1=0.08, noise=0.0):
        self.rng, self.beta0, self.beta1, self.noise = np.random.default_rng(seed), beta0, beta1, noise
        self.sin = np.sin(COL_CENTRE)
        self.dphi = FOV_STEP

    def command(self, images):
        horizon = images[:, IMAGE_H//2 - 1:IMAGE_H//2 + 1].mean(1)               # [N, W]
        bg = 0.5*(SKY + FLOOR)
        V = (np.clip((bg - horizon)/(bg - FLY), 0, 1) > 0.5).astype(float)
        edge = np.diff(V, axis=1)                                                # +-1 between columns k and k+1
        sin_edge = np.sin(0.5*(COL_CENTRE[:-1] + COL_CENTRE[1:]))
        psi_dot = self.beta0*(-(V*self.sin).sum(1)*self.dphi + self.beta1*(np.abs(edge)*sin_edge).sum(1))
        return psi_dot/MAX_TURN_RATE

    def __call__(self, world, images):
        return np.clip(self.command(images) + self.noise*self.rng.standard_normal(world.n), -1, 1)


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


FOV_STEP = FOV/IMAGE_W
AGENTS = {a.name: a for a in (RandomWalker, Boids, Couzin, ParkerBoids, BastienRomanczuk, VisualMass)}
