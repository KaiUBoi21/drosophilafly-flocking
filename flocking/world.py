"""2D wrap-around floor with constant-speed flies that only steer, and what each fly sees.

Units are millimetres and seconds. Headings are radians, counter-clockwise from +x.
A steering command u in [-1, 1] turns the fly left (positive) or right (negative)
at up to MAX_TURN_RATE. The floor wraps at its edges (a torus), so there are no
walls to follow; distances and directions always use the nearest wrapped copy.

Bodies are fly-sized ovals, BODY_LENGTH x BODY_WIDTH, pointing along the heading.
For collisions each body is three overlapping circles (head, thorax, abdomen).

Vision: each fly gets a 32x64 grayscale panorama (same shape as the street task,
so the connectome policy can take it unchanged). Columns span 330 degrees of
azimuth around the fly (a 30-degree blind spot behind), about 5.2 degrees per
column, close to a real fly's ~5 degree spacing between ommatidia. Rows span
+-60 degrees of elevation. Other flies are dark blobs centred on the horizon.
A blob's width depends on distance AND on which way that fly faces: side-on it
looks BODY_LENGTH wide, head- or tail-on BODY_WIDTH. Its height is BODY_HEIGHT.
Partial pixel coverage is shaded. Flies see nothing else: no positions,
distances or headings.
"""
import numpy as np

BODY_LENGTH = 2.5          # mm, a real fruit fly is about 2.5 mm long
BODY_WIDTH = 1.0           # mm
BODY_HEIGHT = 1.0          # mm, apparent height of a fly seen from another fly's eye level
SPEED = 10.0               # mm/s, a typical walking speed (4 body lengths per second)
DT = 0.05                  # s per decision (20 Hz), as in the street task
MAX_TURN_RATE = 2*np.pi    # rad/s at |u| = 1
AREA_PER_FLY = 400.0       # mm^2, sets the default arena size (20 mm x 20 mm per fly)

# collision model: three circles along the body axis
_PART_R = BODY_WIDTH/2
PART_OFFSETS = np.array([-(BODY_LENGTH/2 - _PART_R), 0.0, BODY_LENGTH/2 - _PART_R])

IMAGE_H, IMAGE_W = 32, 64
FOV = np.deg2rad(330.0)
VFOV = np.deg2rad(120.0)
SKY, FLOOR, FLY = 0.85, 0.6, 0.1   # brightness of background above/below horizon, and of flies


def default_size(n):
    return float(np.sqrt(n*AREA_PER_FLY))


def wrap_angle(a):
    return (a + np.pi) % (2*np.pi) - np.pi


def min_image(d, size):
    """Shortest wrapped displacement."""
    return d - size*np.round(d/size)


def apparent_half_width(sight, heading_other):
    """Half-width (mm) of an oval seen along direction `sight`: BODY_LENGTH/2 side-on, BODY_WIDTH/2 end-on."""
    a, b = BODY_LENGTH/2, BODY_WIDTH/2
    th = sight - heading_other
    return np.sqrt((a*np.sin(th))**2 + (b*np.cos(th))**2)


# Pixel grids: column k covers azimuth [hi_k - w, hi_k], left (+) to right (-) as seen by the fly.
_COL_W = FOV/IMAGE_W
COL_HI = FOV/2 - _COL_W*np.arange(IMAGE_W)
COL_CENTRE = COL_HI - _COL_W/2
_ROW_W = VFOV/IMAGE_H
ROW_HI = VFOV/2 - _ROW_W*np.arange(IMAGE_H)


def _overlap(centre, half, hi, width):
    """Fraction of each pixel interval [hi-width, hi] covered by [centre-half, centre+half]."""
    lo_obj, hi_obj = centre - half, centre + half
    return np.clip(np.minimum(hi_obj, hi) - np.maximum(lo_obj, hi - width), 0, None)/width


def render(pos, heading, size, see_others=True):
    """Panoramas for all flies: float32 array [N, IMAGE_H, IMAGE_W] in [0, 1]."""
    n = len(pos)
    base = np.where(np.arange(IMAGE_H)[:, None] < IMAGE_H//2, SKY, FLOOR).astype(np.float32)
    images = np.broadcast_to(base, (n, IMAGE_H, IMAGE_W)).copy()
    if not see_others or n < 2:
        return images
    d = min_image(pos[None, :, :] - pos[:, None, :], size)            # [viewer, other, 2]
    dist = np.hypot(d[..., 0], d[..., 1])
    np.fill_diagonal(dist, np.inf)
    sight = np.arctan2(d[..., 1], d[..., 0])
    rel = wrap_angle(sight - heading[:, None])
    near = np.maximum(dist, BODY_WIDTH/2)
    half_w = np.arctan2(apparent_half_width(sight, heading[None, :]), near)
    half_h = np.arctan2(BODY_HEIGHT/2, near)
    half_w[~np.isfinite(dist)] = 0; half_h[~np.isfinite(dist)] = 0
    # azimuth coverage, including copies shifted by +-2pi for blobs straddling the blind spot
    col = sum(_overlap(rel[..., None] + s, half_w[..., None], COL_HI, _COL_W) for s in (0, 2*np.pi, -2*np.pi))
    col = np.minimum(col, 1)                                             # [viewer, other, W]
    row = _overlap(0.0, half_h[..., None], ROW_HI, _ROW_W)              # [viewer, other, H]
    for i in range(n):
        vis = np.flatnonzero(col[i].any(axis=1))
        if len(vis):
            cover = 1 - np.prod(1 - row[i, vis, :, None]*col[i, vis, None, :], axis=0)
            images[i] = images[i]*(1 - cover) + FLY*cover
    return images


def body_parts(pos, heading):
    """Centres of each fly's three collision circles: [N, 3, 2]."""
    axis = np.stack([np.cos(heading), np.sin(heading)], 1)
    return pos[:, None, :] + PART_OFFSETS[None, :, None]*axis[:, None, :]


class World:
    """N flies on a wrap-around floor. step(u) moves them one decision and returns new touches."""

    def __init__(self, n, seed=0, size=None, see_others=True):
        self.n, self.size = n, size or default_size(n)
        self.see_others = see_others
        rng = np.random.default_rng(seed)
        self.pos = self._spread(rng)
        self.heading = rng.uniform(-np.pi, np.pi, n)
        self.touching = np.zeros((n, n), bool)
        self.t = 0

    def _spread(self, rng):
        """Random start positions at least two body lengths apart."""
        pos = np.empty((self.n, 2))
        for i in range(self.n):
            for _ in range(10000):
                p = rng.uniform(0, self.size, 2)
                if i == 0 or np.hypot(*min_image(pos[:i] - p, self.size).T).min() > 2*BODY_LENGTH:
                    break
            pos[i] = p
        return pos

    def observe(self):
        return render(self.pos, self.heading, self.size, self.see_others)

    def step(self, u):
        u = np.clip(np.asarray(u, float), -1, 1)
        self.heading = wrap_angle(self.heading + u*MAX_TURN_RATE*DT)
        self.pos = (self.pos + SPEED*DT*np.stack([np.cos(self.heading), np.sin(self.heading)], 1)) % self.size
        new_contacts = self._resolve_overlaps()
        self.t += 1
        return new_contacts

    def overlaps(self):
        """Per fly pair: deepest circle overlap (mm, 0 if apart) and the push direction j->i summed over parts."""
        parts = body_parts(self.pos, self.heading)                                       # [N, 3, 2]
        d = min_image(parts[:, None, :, None, :] - parts[None, :, None, :, :], self.size)  # [i, j, pi, pj, 2]
        dist = np.hypot(d[..., 0], d[..., 1])
        pen = np.clip(2*_PART_R - dist, 0, None)
        idx = np.arange(self.n); pen[idx, idx] = 0
        push = (pen[..., None]*d/np.maximum(dist, 1e-9)[..., None]).sum((2, 3))      # [i, j, 2], pushes i away from j
        return pen.max((2, 3)), push

    def _resolve_overlaps(self, iterations=4):
        """Push overlapping flies apart (they are solid). Returns the number of new touching pairs."""
        depth, push = self.overlaps()
        touching = depth > 0
        new = int(np.triu(touching & ~self.touching).sum())
        self.touching = touching
        for _ in range(iterations):
            if not (depth > 1e-6).any():
                break
            self.pos = (self.pos + 0.5*push.sum(1)) % self.size
            depth, push = self.overlaps()
        return new
