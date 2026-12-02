"""Rebuild the progress views from result files: paper/progress.html, paper/PROGRESS.md, paper/figures/*.svg, paper/data/*.csv."""
import csv, glob, html, json, re, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; P = ROOT/'paper'; (P/'figures').mkdir(parents=True, exist_ok=True); (P/'data').mkdir(exist_ok=True)
GATE, CHANCE = 0.43, 0.282
CARE = ('Read with care: (1) real vs rewired is confounded, because rewiring the whole graph wires the eyes straight to the neurons being read; '
        '(2) R below 0 means worse than the blind control, which simply keeps the starting headings; (3) one rewired graph, one training seed.')


def load(p):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return None


def esc(s):
    return html.escape(str(s))


def bars(rows, title, lines):
    """Horizontal bar chart. rows: (label, mean, sd, [points]). Returns SVG text."""
    W, L, h = 860, 300, 26; H = 50 + h*len(rows) + 30; X = lambda v: L + v*(W - L - 70)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" font-family="sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#fff"/><text x="10" y="20" font-size="14" fill="#111">{esc(title)}</text>']
    for v in (0, .25, .5, .75, 1):
        s.append(f'<line x1="{X(v)}" y1="36" x2="{X(v)}" y2="{H-26}" stroke="#ddd"/><text x="{X(v)}" y="{H-10}" text-anchor="middle" fill="#555">{v}</text>')
    for i, (lab, m, sd, pts) in enumerate(rows):
        y = 42 + i*h
        s.append(f'<text x="{L-8}" y="{y+14}" text-anchor="end" fill="#111">{esc(lab)}</text><rect x="{L}" y="{y+3}" width="{max(m,0)*(W-L-70):.1f}" height="16" fill="#4a78b5" opacity="0.75"/>')
        s += [f'<circle cx="{X(p):.1f}" cy="{y+11}" r="2.4" fill="#16324f"/>' for p in pts]
        s.append(f'<text x="{W-62}" y="{y+16}" fill="#111">{m:.3f}</text>')
    for v, lab, col in lines:
        s.append(f'<line x1="{X(v)}" y1="36" x2="{X(v)}" y2="{H-26}" stroke="{col}" stroke-dasharray="5 4"/><text x="{X(v)+3}" y="34" fill="{col}">{esc(lab)}</text>')
    return ''.join(s) + '</svg>'


def curves(series, title, xlab, shade=None):
    """series: (label, [y]) on a shared x of 10-decision bins."""
    W, H = 860, 330; cols = ['#4a78b5', '#c0504d', '#5b8f4a', '#8064a2', '#d08a2e', '#2e9aa6', '#7a7a7a', '#b5467a']
    n = max(len(y) for _, y in series); X = lambda i: 50 + i*(W - 300)/max(n - 1, 1); Y = lambda v: H - 40 - v*(H - 80)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" font-family="sans-serif" font-size="12"><rect width="{W}" height="{H}" fill="#fff"/><text x="10" y="20" font-size="14" fill="#111">{esc(title)}</text>']
    if shade:
        s.append(f'<rect x="{X(shade[0])}" y="{Y(1)}" width="{X(shade[1])-X(shade[0])}" height="{Y(0)-Y(1)}" fill="#eee"/>')
    for v in (0, .25, .5, .75, 1):
        s.append(f'<line x1="50" y1="{Y(v)}" x2="{X(n-1)}" y2="{Y(v)}" stroke="#ddd"/><text x="42" y="{Y(v)+4}" text-anchor="end" fill="#555">{v}</text>')
    for k, (lab, y) in enumerate(series):
        c = cols[k % len(cols)]
        s.append(f'<polyline fill="none" stroke="{c}" stroke-width="2" points="' + ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(y)) + '"/>')
        s.append(f'<rect x="{W-240}" y="{40+k*18}" width="12" height="12" fill="{c}"/><text x="{W-222}" y="{50+k*18}" fill="#111">{esc(lab)}</text>')
    return ''.join(s) + f'<text x="{X(n//2)}" y="{H-12}" text-anchor="middle" fill="#555">{esc(xlab)}</text></svg>'


def main():
    status = load(ROOT/'results'/'overnight-status.json') or {}
    trains = [t for t in (load(p) for p in sorted(glob.glob(str(ROOT/'results'/'*trunk*.json')) + glob.glob(str(ROOT/'results'/'oldrecipe*.json')))) if t and not t['name'].startswith('smoke')]
    conds = [c for c in (load(p) for p in sorted(glob.glob(str(ROOT/'results'/'subgraph'/'*.json')))) if c and c.get('runs') and not c['tag'].startswith('smoke')]
    figs = []

    def fig(name, svg, caption):
        (P/'figures'/f'{name}.svg').write_text(svg); figs.append((name, caption))
    rows = []
    for t in trains:
        for e in t['rounds']:
            rows.append((f"{t['name']} {e['tag']} ({len(e['runs'])} layouts)", e['polarization'], 0, [r['polarization'] for r in e['runs']]))
    if rows:
        fig('training', bars(rows, 'Training rounds: polarization (TAUGHT, 2D)', [(CHANCE, 'chance', '#888'), (GATE, 'gate', '#c0504d')]), 'Each bar is a round of training; dots are single layouts.')
    if conds:
        fig('conditions', bars([(f"{c['tag']} ({c['n']})", c['polarization'], c['polarization_sd'], [r['polarization'] for r in c['runs']]) for c in conds],
                               'Damage conditions: polarization, no retraining (TAUGHT, 2D)', [(CHANCE, 'chance', '#888')]), 'Number in brackets = layouts finished.')
        ser = []
        for c in conds:
            m = [sum(v)/len(v) for v in zip(*[r['phi_every10'] for r in c['runs']])]
            ser.append((c['tag'], m))
        for k in range(0, len(ser), 8):
            fig(f'timecourse-{k//8+1}', curves(ser[k:k+8], 'Polarization over time (mean over finished layouts)', 'time (each step = 10 decisions = 0.5 s)', (20, 24) if any('shock' in t for t, _ in ser[k:k+8]) else None), 'Grey band (if shown) = vision shock window; it applies only to the shock condition.')
    with open(P/'data'/'conditions.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['tag', 'readout', 'graph', 'target', 'kind', 'intact', 'blind', 'shock', 'layout', 'polarization', 'chance', 'largest_cluster', 'nn_mean_mm', 'contacts_per_fly_minute', 'phi_var_late', 'phi_pre', 'dip', 'recovery_decisions'])
        for c in conds:
            g = c['config']
            for r in c['runs']:
                w.writerow([c['tag'], g['readout'], g['graph'], g['target'], g['kind'], g['intact'], g['blind'], g['shock'], r['seed'], r['polarization'], r['random_polarization'], r['largest_cluster'], r['nn_mean'], r['contacts_per_fly_minute'], r['phi_var_late'], r.get('phi_pre'), r.get('dip'), r.get('recovery_decisions')])
    with open(P/'data'/'training.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['run', 'graph', 'dagger_seed', 'round', 'layout', 'polarization', 'largest_cluster', 'heldout_corr', 'heldout_mse'])
        for t in trains:
            for e in t['rounds']:
                for r in e['runs']:
                    w.writerow([t['name'], t['graph'], t['dagger_seed'], e['tag'], r['seed'], r['polarization'], r['largest_cluster'], e['heldout_corr'], e['heldout_mse']])
    byt = {c['tag']: c for c in conds}
    table = ['| Condition | Layouts | Polarization | Largest group | Formation rate | R (retained) |', '|---|---|---|---|---|---|']
    for c in conds:
        pre = c['config']['readout']; b = byt.get(f'{pre}__blind'); i = byt.get(f'{pre}__intact'); R = ''
        if b and i and c['config']['graph'] == 'measured' and abs(i['polarization'] - b['polarization']) > 0.05:
            R = f"{(c['polarization'] - b['polarization'])/(i['polarization'] - b['polarization']):.2f}"
        table.append(f"| {c['tag']} | {c['n']} | {c['polarization']:.3f} (sd {c['polarization_sd']:.2f}) | {c['largest_cluster']:.2f} | {c['formation_rate']:.2f} | {R} |")
    now = time.strftime('%Y-%m-%d %H:%M')
    jobs = status.get('jobs', [])
    jt = ['| Job | State | Minutes | Note |', '|---|---|---|---|'] + [f"| {j['name']} | {j['state']} | {j.get('minutes', '')} | {j.get('note', '')} |" for j in jobs]
    tr = ['| Training run | Round | Layouts | Polarization | Held-out corr |', '|---|---|---|---|---|'] + [f"| {t['name']} | {e['tag']} | {len(e['runs'])} | {e['polarization']:.3f} | {e['heldout_corr']:.2f} |" for t in trains for e in t['rounds']]
    live = status.get('last_line', '')
    md = [f'# Project progress', '', f'Updated {now}. Deadline: paper 2026-12-31. All flocking results are **TAUGHT**.', '',
          f"**Now:** {status.get('now', 'pilot training')}", '', f'> {CARE}', '', f'Latest output: `{live}`' if live else '', '', '## Overnight jobs', *jt, '',
          '## Training', *tr, '', '## Damage conditions (2D, layouts 200-211)', *(table if conds else ['None yet.']), '',
          '## Graphs', *[f'![{n}](figures/{n}.svg)\n\n{c}\n' for n, c in figs], '', 'Raw numbers: `data/conditions.csv`, `data/training.csv`. Plan and log: `paperprogresstrack.md`.']
    (P/'PROGRESS.md').write_text('\n'.join(md))

    def htable(t):
        r = [x.strip('|').split('|') for x in t if not x.startswith('|---')]
        return '<table>' + ''.join('<tr>' + ''.join(f'<{"th" if k == 0 else "td"}>{esc(c.strip())}</{"th" if k == 0 else "td"}>' for c in row) + '</tr>' for k, row in enumerate(r)) + '</table>'
    body = f'''<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="60"><title>Fly flocking progress</title>
<style>body{{font-family:sans-serif;max-width:900px;margin:20px auto;padding:0 16px;color:#111;background:#fff}}table{{border-collapse:collapse;width:100%;font-size:13px}}td,th{{border:1px solid #ccc;padding:4px 8px;text-align:left}}figure{{margin:20px 0}}</style>
<h1>Fly flocking: project progress</h1><p>Updated {now} (this page reloads every minute). Paper due 2026-12-31. All flocking results are <b>TAUGHT</b>.</p>
<p><b>Now:</b> {esc(status.get('now', 'pilot training'))}<br><code>{esc(live)}</code></p>
<p><i>{esc(CARE)}</i></p>
<h2>Overnight jobs</h2>{htable(jt)}<h2>Training</h2>{htable(tr)}<h2>Damage conditions (2D)</h2>{htable(table) if conds else '<p>None yet.</p>'}
<h2>Graphs</h2>{''.join(f'<figure>{(P/"figures"/(n+".svg")).read_text()}<figcaption>{esc(c)}</figcaption></figure>' for n, c in figs)}'''
    (P/'progress.html').write_text(body)


if __name__ == '__main__':
    main()
