"""Overnight 2026-12-02: wait for the pilot, then run jobs one at a time on the GPU. A job starts only if its estimate
fits before COMPUTE_END; anything still running at HARD_STOP is killed. Finished work is skipped on restart."""
import datetime as dt, json, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; PY = str(ROOT.parent/'fly-self-driving'/'.venv'/'bin'/'python')
today = dt.date(2026, 12, 2)
COMPUTE_END = dt.datetime.combine(today, dt.time(8, 5)).timestamp()    # estimated finish must be before this
HARD_STOP = dt.datetime.combine(today, dt.time(8, 12)).timestamp()     # everything is killed here
PILOT = 'pilot-trunk-real-s2'; GATE = 0.43
STATUS = ROOT/'results'/'overnight-status.json'
state = {'jobs': [], 'now': '', 'last_line': ''}


def read(p):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return None


def tick(logfile=None):
    if logfile and Path(logfile).exists():
        lines = Path(logfile).read_text().strip().splitlines()
        state['last_line'] = lines[-1][:200] if lines else ''
    STATUS.write_text(json.dumps(state, indent=1))
    subprocess.run([PY, str(ROOT/'scripts'/'progress.py')], capture_output=True)


def clock():
    return time.strftime('%H:%M')


def batt():
    return subprocess.run(['pmset', '-g', 'batt'], capture_output=True, text=True).stdout.strip().replace('\n', ' | ')


def job(name, est, args, done_file):
    """est: minutes. Returns True if the result is complete."""
    j = {'name': name, 'state': 'waiting', 'note': f'estimate {est:.0f} min'}; state['jobs'].append(j)
    d = read(done_file)
    if d and d.get('complete'):
        j['state'] = 'done'; return True
    if time.time() + est*60 > COMPUTE_END:
        j['state'] = 'skipped'; j['note'] = f'would not finish by 08:05 (estimate {est:.0f} min at {clock()})'; tick(); return False
    log = ROOT/'runs'/f'{name}.log'; t0 = time.time()
    j['state'] = 'running'; j['note'] = f'started {clock()}, estimate {est:.0f} min'; state['now'] = f'running {name} (started {clock()})'
    print(clock(), 'start', name, '|', batt(), flush=True)
    with open(log, 'a') as f:
        p = subprocess.Popen([PY] + args, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
        while p.poll() is None:
            tick(log); time.sleep(45)
            if time.time() > HARD_STOP:
                p.kill(); p.wait(); j['note'] = 'killed at the 08:12 hard stop'
    j['minutes'] = round((time.time() - t0)/60, 1); d = read(done_file); ok = bool(d and d.get('complete'))
    j['state'] = 'done' if ok else 'incomplete'
    if ok:
        j['note'] = f"polarization {d.get('final_polarization', d.get('polarization')):.3f}, finished {clock()}"
    print(clock(), j['state'], name, j['note'], flush=True); tick(log)
    return ok


def main():
    j = {'name': PILOT, 'state': 'running', 'note': 'started about 00:30'}; state['jobs'].append(j); t0 = time.time()
    res = ROOT/'results'/f'{PILOT}.json'
    while subprocess.run(['pgrep', '-f', f'train_trunk.py.*--name {PILOT}'], capture_output=True).returncode == 0:
        state['now'] = 'pilot: training the real wiring with the Trunk-only readout'; tick(ROOT/'runs'/f'{PILOT}.log'); time.sleep(45)
        if time.time() > HARD_STOP:
            subprocess.run(['pkill', '-f', f'train_trunk.py.*--name {PILOT}']); break
    d = read(res)
    if not (d and d.get('complete')):
        state['jobs'].pop()
        if not job(PILOT, 90, ['scripts/train_trunk.py', '--graph', 'measured', '--seed', '2', '--name', PILOT], res):
            state['now'] = 'STOPPED: the pilot did not complete'; tick(); return
        d = read(res)
    else:
        j['state'] = 'done'; j['note'] = f"polarization {d['final_polarization']:.3f}, finished {clock()}"
    passed = d['final_polarization'] >= GATE
    readout = PILOT if passed else 'step23-real-s3'
    state['jobs'].append({'name': 'pilot gate', 'state': 'PASS' if passed else 'FAIL', 'note': f"{d['final_polarization']:.3f} vs {GATE}; damage runs use readout {readout}"})
    print(clock(), 'GATE', 'PASS' if passed else 'FAIL', d['final_polarization'], flush=True); tick()
    est = {'cond': 20.0}

    def cond(suffix, extra, graph='measured', ro=None):
        ro = ro or readout; tag = f'{ro}__{suffix}'; f = ROOT/'results'/'subgraph'/f'{tag}.json'; t = time.time()
        have = len((read(f) or {}).get('runs', []))
        ok = job(tag, est['cond']*(12 - have)/12, ['scripts/run_condition.py', '--tag', tag, '--readout', ro, '--graph', graph] + extra, f)
        if ok and have == 0 and time.time() - t > 60:
            est['cond'] = (time.time() - t)/60*1.08

    def dmg(target, kind, intact):
        cond(f'{target}-{kind}-{int(intact*100)}', ['--target', target, '--kind', kind, '--intact', str(intact)])

    cond('blind', ['--blind']); cond('intact', [])
    if passed:
        name = 'trunk-rewire_00-s2'
        pm = read(ROOT/'runs'/'pilot-minutes.json')
        mins = (pm or {}).get('minutes', 115)
        if job(name, mins*1.05, ['scripts/train_trunk.py', '--graph', 'rewire_00', '--seed', '2', '--name', name], ROOT/'results'/f'{name}.json'):
            cond('intact', [], graph='rewire_00', ro=name)
    dmg('vision', 'silence', 0.5); dmg('vision', 'rewire', 0.0); dmg('brain', 'silence', 0.0); dmg('brain', 'rewire', 0.0)
    cond('shock', ['--shock'])
    dmg('vision', 'rewire', 0.5); dmg('vision', 'silence', 0.75); dmg('brain', 'silence', 0.5); dmg('vision', 'silence', 0.25); dmg('brain', 'rewire', 0.5)
    if passed:
        cond('blind', ['--blind'], graph='rewire_00', ro='trunk-rewire_00-s2'); cond('shock', ['--shock'], graph='rewire_00', ro='trunk-rewire_00-s2')
    dmg('vision', 'rewire', 0.75); dmg('vision', 'rewire', 0.25); dmg('brain', 'silence', 0.75); dmg('brain', 'rewire', 0.75)
    state['now'] = f'queue finished {clock()}'; tick()
    print('QUEUE FINISHED', clock(), flush=True)


if __name__ == '__main__':
    main()
