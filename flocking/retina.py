"""Retinotopic eye map: feed each photoreceptor the pixel at its real eye column.

Photoreceptors (superclass ol_sensory) have no column coordinates in nodes.feather. Each is
placed on the column of the neuron it connects to most strongly (either direction) that does
have one (assignedOlHex1/2). Each eye's columns are laid out on a hexagonal lattice, rotated
to the eye's long axis (long axis = azimuth, short = elevation) and stretched to fill that
eye's half of the 330-degree view. Orientation is an ASSUMPTION (see build_feature_ids):
the data fixes which columns are neighbours, not which way is front or up.
"""
import numpy as np
import pyarrow.feather as feather
from .world import IMAGE_H, IMAGE_W


def _lattice_xy(h1, h2, sign):
    return np.stack([h1 + sign*0.5*h2, 0.8660254*h2], 1)


def _best_sign(h1, h2):
    """Hex axes could be 60 or 120 degrees apart; keep the sign whose 6 nearest neighbours are most equidistant."""
    pts = np.unique(np.stack([h1, h2], 1), axis=0)
    best = None
    for s in (1.0, -1.0):
        xy = _lattice_xy(pts[:, 0], pts[:, 1], s)
        d = np.sqrt(((xy[:, None] - xy[None])**2).sum(-1)); d.sort(1)
        spread = float((d[:, 1:7].std(1)/d[:, 1:7].mean(1)).mean())
        best = (spread, s) if best is None or spread < best[0] else best
    return best[1], best[0]


def column_of_sensory(graph, nodes_path, sensory_ids):
    """Return (h1, h2, side) per sensory neuron from its strongest coordinate-bearing partner; NaN if none."""
    t = feather.read_table(nodes_path)
    h1 = np.asarray(t['assignedOlHex1'].to_numpy(zero_copy_only=False), dtype=float)
    h2 = np.asarray(t['assignedOlHex2'].to_numpy(zero_copy_only=False), dtype=float)
    inst = np.asarray(t['instance'].fill_null('').to_pylist())
    side = np.array([i[-1:] for i in inst])
    has = ~np.isnan(h1)
    crow, col, cnt = graph['crow'], graph['col'], graph['counts'].astype(float)
    post = np.repeat(np.arange(len(crow) - 1), np.diff(crow))        # row = postsynaptic neuron
    is_s = np.zeros(len(crow) - 1, bool); is_s[sensory_ids] = True
    best_w = np.zeros(len(crow) - 1); best_p = -np.ones(len(crow) - 1, dtype=np.int64)
    for a, b in ((col, post), (post, col)):                           # a = sensory end, b = partner end
        m = is_s[a] & has[b]
        order = np.argsort(cnt[m])                                    # later writes win = strongest
        aa, bb, ww = a[m][order], b[m][order], cnt[m][order]
        # sum weights per (sensory, partner) pair first, so one strong synapse bundle beats many weak ones
        key = aa.astype(np.int64)*len(is_s) + bb
        uk, inv = np.unique(key, return_inverse=True)
        tot = np.bincount(inv, ww)
        ua, ub = uk//len(is_s), uk % len(is_s)
        for i in np.argsort(tot):
            if tot[i] > best_w[ua[i]]:
                best_w[ua[i]], best_p[ua[i]] = tot[i], ub[i]
    p = best_p[sensory_ids]
    ok = p >= 0
    out_h1 = np.where(ok, h1[np.where(ok, p, 0)], np.nan); out_h2 = np.where(ok, h2[np.where(ok, p, 0)], np.nan)
    out_side = np.where(ok, side[np.where(ok, p, 0)], '')
    return out_h1, out_h2, out_side


def build_feature_ids(graph, nodes_path, sensory_ids, fallback_ids, flip_azimuth=False, flip_elevation=False):
    """Pixel index (row*IMAGE_W + col) for each sensory neuron; neurons with no column keep `fallback_ids`.

    Assumed orientation (not in the data): in each eye the PCA long axis runs front -> back and the
    short axis bottom -> top, with the sign fixed by the data's own coordinate order (larger h1/h2
    after rotation = back / top). flip_* reverse either axis to test the assumption.
    Left eye -> left half of the panorama (image columns 0-31, front at 31), right eye -> columns 32-63.
    """
    h1, h2, side = column_of_sensory(graph, nodes_path, sensory_ids)
    feat = np.array(fallback_ids, copy=True)
    info = {'sensory': int(len(sensory_ids)), 'placed': int((~np.isnan(h1)).sum())}
    for s in ('L', 'R'):
        m = (side == s)
        sign, spread = _best_sign(h1[m], h2[m])
        xy = _lattice_xy(h1[m], h2[m], sign)
        uniq = np.unique(xy, axis=0)
        c = uniq.mean(0); u, sv, vt = np.linalg.svd(uniq - c, full_matrices=False)
        az_axis, el_axis = vt[0], vt[1]
        a = (xy - c) @ az_axis; e = (xy - c) @ el_axis
        ua_, ue_ = (uniq - c) @ az_axis, (uniq - c) @ el_axis
        fa = (a - ua_.min())/(ua_.max() - ua_.min()); fe = (e - ue_.min())/(ue_.max() - ue_.min())
        if flip_azimuth: fa = 1 - fa
        if flip_elevation: fe = 1 - fe
        half = IMAGE_W//2
        # fa: 0 = front, 1 = back. Left eye: front at column half-1, back at column 0; right eye: front at half, back at W-1.
        cols = np.round((half - 1)*(1 - fa)).astype(int) if s == 'L' else half + np.round((half - 1)*fa).astype(int)
        rows = np.round((IMAGE_H - 1)*(1 - fe)).astype(int)           # fe: 0 = bottom -> last row
        feat[np.flatnonzero(m)] = rows*IMAGE_W + cols
        info[s] = {'neurons': int(m.sum()), 'columns': int(len(uniq)), 'lattice_sign': sign, 'neighbour_spread': spread,
                   'axis_ratio': float(sv[0]/sv[1])}
    return feat, info
