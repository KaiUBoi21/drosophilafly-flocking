#!/usr/bin/env python3
"""Top-down video of a run, with fly 0's panoramic view along the bottom.

    ../fly-self-driving/.venv/bin/python scripts/render_topdown.py --agent boids --n 10 --seconds 30 --out videos/boids-10.mp4
    ../fly-self-driving/.venv/bin/python scripts/render_topdown.py --replay results/step2/n10-s0-see.npz --label "street driver" --out videos/x.mp4
"""
import argparse, sys
from pathlib import Path
import numpy as np
import imageio.v2 as imageio
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from flocking.agents import AGENTS
from flocking.world import World, BODY_LENGTH, BODY_WIDTH, DT, render, IMAGE_W, IMAGE_H
from flocking.metrics import snapshot

PX = 640


def frame(world, trails, metrics, label):
    s = PX/world.size
    img = Image.new('RGB', (PX, PX + 160), (246, 244, 238))
    dr = ImageDraw.Draw(img)
    for i, tr in enumerate(trails):
        pts = [(x*s, y*s) for x, y in tr]
        for a, b in zip(pts, pts[1:]):
            if abs(a[0] - b[0]) < PX/2 and abs(a[1] - b[1]) < PX/2:   # don't draw across the wrap
                dr.line([a, b], fill=(200, 196, 186) if i else (240, 170, 120), width=2)
    ang = np.linspace(0, 2*np.pi, 24, endpoint=False)
    for i, ((x, y), h) in enumerate(zip(world.pos, world.heading)):
        a, b = max(BODY_LENGTH/2*s, 4), max(BODY_WIDTH/2*s, 2)      # oval, at least visible at small scales
        ex, ey = a*np.cos(ang), b*np.sin(ang)
        poly = [(x*s + px*np.cos(h) - py*np.sin(h), y*s + px*np.sin(h) + py*np.cos(h)) for px, py in zip(ex, ey)]
        col = (210, 90, 30) if i == 0 else (40, 40, 40)
        dr.polygon(poly, fill=col)
        hx, hy = x*s + 0.8*a*np.cos(h), y*s + 0.8*a*np.sin(h)            # light dot marks the head
        dr.ellipse([hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5], fill=(250, 220, 120))
    eye = render(world.pos, world.heading, world.size, world.see_others)[0]
    eye_img = Image.fromarray((eye*255).astype(np.uint8)).resize((IMAGE_W*8, IMAGE_H*3), Image.NEAREST).convert('RGB')
    img.paste(eye_img, ((PX - IMAGE_W*8)//2, PX + 40))
    dr.text((10, PX + 8), f"{label}   t={world.t*DT:5.1f}s   polarization {metrics['polarization']:.2f}   "
                          f"largest group {metrics['largest_cluster']:.0%}", fill=(20, 20, 20))
    dr.text(((PX - IMAGE_W*8)//2, PX + 26), "orange fly's view (330 deg, left ... ahead ... right)", fill=(90, 90, 90))
    return np.asarray(img)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--agent', choices=list(AGENTS))
    p.add_argument('--replay', default=None, help='saved trajectory (.npz from sim.run) instead of a live agent')
    p.add_argument('--label', default=None)
    p.add_argument('--n', type=int, default=10)
    p.add_argument('--seconds', type=float, default=30)
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--blind', action='store_true')
    p.add_argument('--out', required=True)
    p.add_argument('--png', default=None, help='also save the last frame')
    args = p.parse_args()

    if args.replay:
        traj = np.load(args.replay)
        blind = args.blind or args.replay.endswith('blind.npz')
        args.n = traj['pos'].shape[1]
        world = World(args.n, size=float(traj['size']), see_others=not blind)
        steps = min(int(args.seconds/DT), len(traj['pos']))
    else:
        blind = args.blind
        world = World(args.n, seed=args.seed, see_others=not blind)
        ctrl = AGENTS[args.agent](args.n, seed=args.seed + 1)
        steps = int(args.seconds/DT)
    trails = [[] for _ in range(args.n)]
    label = f"{args.label or args.agent}{' (blind)' if blind else ''}, {args.n} flies"
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with imageio.get_writer(args.out, fps=20, codec='libx264', quality=7) as vid:
        for t in range(steps):
            if args.replay:
                world.pos, world.heading, world.t = traj['pos'][t].astype(float), traj['heading'][t].astype(float), t + 1
            else:
                world.step(ctrl(world, world.observe() if ctrl.uses_images else None))
            for i in range(args.n):
                trails[i] = (trails[i] + [tuple(world.pos[i])])[-40:]
            f = frame(world, trails, snapshot(world.pos, world.heading, world.size), label)
            vid.append_data(f)
    if args.png:
        Path(args.png).parent.mkdir(parents=True, exist_ok=True)
        imageio.imwrite(args.png, f)


if __name__ == '__main__':
    main()
