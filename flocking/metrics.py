"""Group measurements on a wrap-around floor: separation, cohesion, alignment, milling."""
import numpy as np
from .world import min_image

CLUSTER_LINK = 10.0   # mm; flies closer than this are in the same group (about 4 body lengths)


def periodic_centre(pos, size):
    """Centre of mass on a torus (mean of each coordinate as an angle)."""
    theta = 2*np.pi*pos/size
    ang = np.arctan2(np.sin(theta).mean(0), np.cos(theta).mean(0))
    return (ang % (2*np.pi))*size/(2*np.pi)


def largest_cluster(pos, size, link=CLUSTER_LINK):
    n = len(pos)
    d = min_image(pos[None] - pos[:, None], size)
    adj = np.hypot(d[..., 0], d[..., 1]) < link
    seen, best = np.zeros(n, bool), 0
    for s in range(n):
        if seen[s]:
            continue
        stack, count = [s], 0
        seen[s] = True
        while stack:
            k = stack.pop(); count += 1
            for m in np.flatnonzero(adj[k] & ~seen):
                seen[m] = True; stack.append(m)
        best = max(best, count)
    return best/n


def snapshot(pos, heading, size):
    """Metrics for one moment."""
    h = np.stack([np.cos(heading), np.sin(heading)], 1)
    polar = float(np.hypot(*h.mean(0)))
    r = min_image(pos - periodic_centre(pos, size), size)
    rn = np.hypot(r[:, 0], r[:, 1])
    rhat = r/np.maximum(rn, 1e-9)[:, None]
    mill = float(abs((rhat[:, 0]*h[:, 1] - rhat[:, 1]*h[:, 0]).mean()))
    d = min_image(pos[None] - pos[:, None], size)
    dist = np.hypot(d[..., 0], d[..., 1]); np.fill_diagonal(dist, np.inf)
    nn = dist.min(1)
    return {'polarization': polar, 'milling': mill, 'nn_mean': float(nn.mean()), 'nn_min': float(nn.min()),
            'centre_dist': float(rn.mean()), 'largest_cluster': largest_cluster(pos, size)}


def random_polarization(n, samples=20000, seed=0):
    """Mean polarization of n independent random headings: the 'no alignment' floor."""
    a = np.random.default_rng(seed).uniform(-np.pi, np.pi, (samples, n))
    return float(np.hypot(np.cos(a).mean(1), np.sin(a).mean(1)).mean())


# Note: a time-shuffled baseline (each fly given a random time offset) was tried and dropped.
# It fails when flies hold a steady heading (aligned boids kept 0.95 of their 0.999 polarization
# after shuffling). The baseline for "is there alignment?" is the same controller run blind to
# the others, over several seeds, plus random_polarization(n).


def summarise(positions, headings, contacts, size, burn_frac=0.2, every=5):
    """Average metrics over a run, skipping the first burn_frac. positions [T, N, 2], headings [T, N]."""
    T, n = headings.shape
    burn = int(T*burn_frac)
    snaps = [snapshot(positions[t], headings[t], size) for t in range(burn, T, every)]
    out = {k: float(np.mean([s[k] for s in snaps])) for k in snaps[0]}
    out['nn_min'] = float(np.min([s['nn_min'] for s in snaps]))
    minutes = (T - burn)*0.05/60
    out['contacts_per_fly_minute'] = float(contacts[burn:].sum()*2/n/max(minutes, 1e-9))
    out['random_polarization'] = random_polarization(n)
    out['centre_dist_if_scattered'] = 0.3826*size   # mean distance to centre of a uniformly filled square
    return out
