#!/usr/bin/env python3
"""Sanity checks for the world, vision and metrics. Run: ../fly-self-driving/.venv/bin/python tests/test_world.py"""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flocking import world as W
from flocking.metrics import snapshot, random_polarization


def dark_columns(img):
    """Columns where the eye-level row is visibly darker than the floor (any partial blob counts)."""
    return np.flatnonzero(img[W.IMAGE_H//2] < W.FLOOR - 0.05)


def test_fly_ahead_is_centred():
    img = W.render(np.array([[50., 50.], [60., 50.]]), np.array([0., 0.]), 100)[0]
    cols = dark_columns(img)
    assert len(cols) and abs(cols.mean() - (W.IMAGE_W - 1)/2) < 1.0, cols


def test_left_is_left():
    # other fly at +90 degrees (to the viewer's left) appears in the left half of the image
    img = W.render(np.array([[50., 50.], [50., 60.]]), np.array([0., 0.]), 100)[0]
    assert dark_columns(img).mean() < W.IMAGE_W/2


def test_behind_is_invisible():
    img = W.render(np.array([[50., 50.], [30., 50.]]), np.array([0., 0.]), 100)[0]
    assert len(dark_columns(img)) == 0


def test_closer_looks_bigger():
    sizes = []
    for dist in (3., 6., 12.):
        img = W.render(np.array([[50., 50.], [50. + dist, 50.]]), np.array([0., 0.]), 100)[0]
        sizes.append((img < 0.5).sum())
    assert sizes[0] > sizes[1] > sizes[2], sizes


def test_wraparound_vision():
    # a fly 4 mm ahead across the wrap edge is seen as 4 mm ahead, not 96 mm behind
    img = W.render(np.array([[98., 50.], [2., 50.]]), np.array([0., 0.]), 100)[0]
    assert abs(dark_columns(img).mean() - (W.IMAGE_W - 1)/2) < 1.0


def test_blind_sees_nothing():
    img = W.render(np.array([[50., 50.], [55., 50.]]), np.array([0., 0.]), 100, see_others=False)[0]
    assert len(dark_columns(img)) == 0


def test_motion_and_turning():
    w = W.World(1, seed=0); w.heading[:] = 0; p0 = w.pos.copy()
    w.step([0.]); assert np.allclose((w.pos - p0) % w.size, [W.SPEED*W.DT, 0])
    w.step([1.]); assert np.isclose(w.heading[0], W.MAX_TURN_RATE*W.DT)


def test_flies_do_not_overlap():
    # head-on: noses 0.5 mm apart, each walks 0.5 mm per step
    w = W.World(2, seed=0, size=100.); w.pos[:] = [[50., 50.], [53., 50.]]; w.heading[:] = [0., np.pi]
    contacts = sum(w.step([0., 0.]) for _ in range(5))
    depth, _ = w.overlaps()
    assert contacts == 1 and depth.max() < 0.05, (contacts, depth.max())


def test_side_on_looks_wider():
    pos = np.array([[50., 50.], [58., 50.]])
    side = W.render(pos, np.array([0., np.pi/2]), 100)[0]     # other fly crosses the viewer's path
    end = W.render(pos, np.array([0., 0.]), 100)[0]           # other fly walks straight away
    assert (side < 0.5).sum() > 1.5*(end < 0.5).sum(), ((side < 0.5).sum(), (end < 0.5).sum())


def test_oval_collision_side_by_side():
    # two parallel flies 0.8 mm apart side by side overlap (bodies are 1 mm wide) and get pushed apart
    w = W.World(2, seed=0, size=100.); w.pos[:] = [[50., 50.], [50., 50.8]]; w.heading[:] = [0., 0.]
    w.step([0., 0.])
    assert np.hypot(*W.min_image(w.pos[0] - w.pos[1], w.size)) >= W.BODY_WIDTH - 0.05


def test_metrics():
    pos = np.random.default_rng(0).uniform(0, 100, (10, 2))
    assert np.isclose(snapshot(pos, np.zeros(10), 100)['polarization'], 1)
    ang = np.linspace(0, 2*np.pi, 12, endpoint=False)
    ring = np.stack([50 + 10*np.cos(ang), 50 + 10*np.sin(ang)], 1)
    s = snapshot(ring, ang + np.pi/2, 100)      # everyone moving around the circle
    assert s['milling'] > 0.99 and s['polarization'] < 0.01
    assert abs(random_polarization(3) - 0.52) < 0.03          # 3 random headings already give about 0.5


if __name__ == '__main__':
    tests = [v for k, v in dict(globals()).items() if k.startswith('test_')]
    for t in tests:
        t(); print('ok  ', t.__name__)
    print(f'{len(tests)} passed')
