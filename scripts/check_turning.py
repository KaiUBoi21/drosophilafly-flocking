"""How hard do the flies turn in each saved condition? Shows whether damage pushes the fixed readout to full lock. CPU only."""
import glob, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
LOCK = 0.3142   # largest heading change per decision seen in any run (radians)
out = {}
for d in sorted((ROOT/'runs'/'subgraph').iterdir()):
    if d.name.startswith('smoke'):
        continue
    t = [np.diff(np.unwrap(np.load(f)['heading'], axis=0), axis=0) for f in sorted(glob.glob(str(d/'layout-*.npz')))]
    if not t:
        continue
    x = np.concatenate(t)
    out[d.name] = {'layouts': len(t), 'mean_abs_turn': float(np.abs(x).mean()), 'mean_signed_turn': float(x.mean()),
                   'spread_across_flies': float(x.std(axis=1).mean()), 'share_at_full_lock': float((np.abs(x) > 0.95*LOCK).mean())}
(ROOT/'results'/'turning-check.json').write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(f"{k:42s} turn {v['mean_abs_turn']:.3f} signed {v['mean_signed_turn']:+.3f} full lock {v['share_at_full_lock']:.2f}")
