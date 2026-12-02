"""Print the damage table (real-wiring Trunk readout, layouts 200-211) as markdown."""
import json, glob
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
L = lambda p: json.loads(Path(p).read_text())
S = ROOT/'results'/'subgraph'; PRE = 'pilot-trunk-real-s2'
b, i = L(S/f'{PRE}__blind.json'), L(S/f'{PRE}__intact.json')
turn = L(ROOT/'results'/'turning-check.json')
P = lambda r: np.array([x['polarization'] for x in r['runs']])
print('| Condition (% = left intact) | Layouts | Polarization | R | Change from undamaged (standard error) | Full lock |')
print('|---|---|---|---|---|---|')
for f in sorted(glob.glob(str(S/f'{PRE}__*.json'))):
    r = L(f)
    if not r.get('runs'):
        continue
    name = r['tag'].split('__')[1]; n = r['n']
    R = (r['polarization'] - b['polarization'])/(i['polarization'] - b['polarization']) if n == 12 else None
    ref = {x['seed']: x['polarization'] for x in i['runs']}
    d = np.array([x['polarization'] - ref[x['seed']] for x in r['runs']])
    ch = '' if name == 'intact' else f'{d.mean():+.3f} ({d.std(ddof=1)/len(d)**.5:.3f})' if len(d) > 1 else ''
    t = turn.get(r['tag'], {}).get('share_at_full_lock')
    print(f"| {name.replace('-', ' ')} | {n} | {r['polarization']:.3f} | {'' if R is None else f'{R:.2f}'} | {ch} | {'' if t is None else f'{t:.0%}'} |")
sh = S/f'{PRE}__shock.json'
if sh.exists():
    s = L(sh); rows = s['runs']
    rec = [x['recovery_decisions'] for x in rows if x['recovery_decisions'] is not None]
    print(f"\n**Vision shock** (half the eye cells blanked for 2 s, undamaged brain, {len(rows)} layouts): polarization before {np.mean([x['phi_pre'] for x in rows]):.3f}, "
          f"lowest afterwards {np.mean([x['phi_min'] for x in rows]):.3f}; met the recovery rule in {len(rec)} of {len(rows)} layouts" + (f" (median {np.median(rec):.0f} decisions after the shock ended)." if rec else "."))
