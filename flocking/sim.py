"""Run a group of flies with one controller and record trajectories."""
import time
import numpy as np
from .world import World
from .metrics import summarise


def run(controller_cls, n, steps, seed=0, see_others=True, size=None, **kwargs):
    world = World(n, seed=seed, size=size, see_others=see_others)
    ctrl = controller_cls(n, seed=seed + 1, **kwargs)
    pos, hd, u_log = np.empty((steps, n, 2), np.float32), np.empty((steps, n), np.float32), np.empty((steps, n), np.float32)
    contacts = np.zeros(steps, int)
    t_render = 0.0
    for t in range(steps):
        images = None
        if ctrl.uses_images:
            t0 = time.perf_counter(); images = world.observe(); t_render += time.perf_counter() - t0
        u = ctrl(world, images)
        contacts[t] = world.step(u)
        pos[t], hd[t], u_log[t] = world.pos, world.heading, u
    metrics = summarise(pos, hd, contacts, world.size)
    metrics.update({'agent': ctrl.name, 'n': n, 'steps': steps, 'seed': seed, 'see_others': see_others,
                    'size_mm': world.size, 'render_ms_per_step': 1000*t_render/steps if ctrl.uses_images else None})
    return metrics, {'pos': pos, 'heading': hd, 'u': u_log, 'contacts': contacts, 'size': world.size}
