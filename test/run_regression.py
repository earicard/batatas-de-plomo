#!/usr/bin/env python3
"""Reproducible regression run for a preview candidate (HQ Sync V5.5 housekeeping).

  python3 test/run_regression.py --build releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_11.html \
      [--native <native build>] [--out test/reports/P11] [--par 3] [--only v7_p11,mission]

- Heavy Playwright suites run at most --par at a time (default 3).
- Every suite's own exit code decides PASS / FAIL (suites exit 1 on any failed check or page error, see _harness.finish).
- A suite that fails in the grouped run is rerun once in isolation: FAIL (fails again) or FLAKY (passes alone).
  Both results are reported; nothing is hidden.
- Output: <out>/summary.json, <out>/summary.md, <out>/logs/<suite>[.isolated].log, <out>/evidence/<suite>[.isolated]/ (screenshots), plus build hashes.
  Default <out> = test/reports/runs/P<version> (ignored by Git); archived evidence under art/ is never written.
"""
import argparse, concurrent.futures as cf, hashlib, json, os, subprocess, sys, time

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = 'dist/index.html'


def sha(p):
    h = hashlib.sha256()
    with open(os.path.join(R, p), 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def suites(build, native):
    """(name, argv, env). Preview suites take the candidate; production smoke suites run on dist/index.html."""
    C, N = build, native
    pv = {'BDP_BUILD': C, 'BDP_BUILD_NATIVE': N}
    S = [
        ('v7_night', ['test/v7_night.py'], pv),                       # NIGHT-001 (mandatory): production + compat + native
        ('v7_p13', ['test/v7_p13.py', C], {}),                       # Preview 13 art milestone route (props / weapon / Abuelito / Rev3 dogs)
        ('v7_p12', ['test/v7_p12.py', C, N], {}),
        ('v7_p11', ['test/v7_p11.py', C, N], {}),
        ('v7_p10_1', ['test/v7_p10_1.py', C, N], {}),                # resting dogs
        ('v7_p10', ['test/v7_p10.py', C, N], {}),                    # Panadero + owner-follow dogs
        ('v7_vehicles', ['test/v7_vehicles.py', C], {}),
        ('v7_vehicles_native', ['test/v7_vehicles.py', N], {}),
        ('v7_p9', ['test/v7_p9.py'], pv),
        ('v7_p8', ['test/v7_p8.py'], {'BDP_BUILD': C}),
        ('v7_p7', ['test/v7_p7.py'], {'BDP_BUILD': C}),
        ('v7_p5', ['test/v7_p5.py'], {'BDP_BUILD': C}),
        ('v7_p2', ['test/v7_p2.py'], {'BDP_BUILD': C}),
        ('mission', ['test/mission.py'], {'BDP_BUILD': C}),
        ('v4_nav_save', ['test/v4_nav_save.py'], {'BDP_BUILD': C}),
        ('v4_cine', ['test/v4_cine.py'], {'BDP_BUILD': C}),
        ('mobile', ['test/mobile.py'], {'BDP_BUILD': C}),
        ('v4_cine_native', ['test/v4_cine.py'], {'BDP_BUILD': N}),
        ('v4_nav_save_native', ['test/v4_nav_save.py'], {'BDP_BUILD': N}),
        ('mobile_native', ['test/mobile.py'], {'BDP_BUILD': N}),
        ('v3', ['test/v3.py'], {'BDP_BUILD': C}),
        ('v2', ['test/v2.py'], {'BDP_BUILD': C}),
        ('run', ['test/run.py'], {'BDP_BUILD': C}),
        # production smoke (the live game must stay as it is)
        ('prod_run', ['test/run.py'], {'BDP_BUILD': PROD}),
        ('prod_mission', ['test/mission.py'], {'BDP_BUILD': PROD}),
        ('prod_v2', ['test/v2.py'], {'BDP_BUILD': PROD}),
        ('prod_v3', ['test/v3.py'], {'BDP_BUILD': PROD}),
        ('prod_mobile', ['test/mobile.py'], {'BDP_BUILD': PROD}),
        ('prod_v4_cine', ['test/v4_cine.py'], {'BDP_BUILD': PROD}),
        ('prod_v4_nav_save', ['test/v4_nav_save.py'], {'BDP_BUILD': PROD}),
    ]
    return S


def run1(name, argv, env, logdir, tag, timeout):
    e = dict(os.environ); e.update(env); t0 = time.time(); log = os.path.join(logdir, name + tag + '.log')
    e['BDP_EVIDENCE'] = os.path.join(os.path.dirname(logdir), 'evidence', name + tag)   # screenshots of this suite run only
    with open(log, 'w') as f:
        try:
            r = subprocess.run([sys.executable] + argv, cwd=R, env=e, stdout=f, stderr=subprocess.STDOUT, timeout=timeout); code = r.returncode
        except subprocess.TimeoutExpired: code = 'timeout'
    txt = open(log, encoding='utf-8', errors='replace').read()
    return {'exit': code, 'pass': txt.count('\nPASS ') + txt.startswith('PASS '), 'fail_lines': [l for l in txt.splitlines() if l.startswith('FAIL ')][:20],
            'seconds': round(time.time() - t0, 1), 'log': os.path.relpath(log, R)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--build', required=True); ap.add_argument('--native')
    ap.add_argument('--out'); ap.add_argument('--par', type=int, default=3); ap.add_argument('--only'); ap.add_argument('--timeout', type=int, default=2400)
    a = ap.parse_args()
    native = a.native or (a.build.replace('.html', '_Native_Parallax.html') if 'releases/' in a.build else a.build.replace('.html', '_native.html'))
    sys.path.insert(0, os.path.join(R, 'test')); from _harness import version
    out = os.path.join(R, a.out or f'test/reports/runs/P{version(a.build)}'); logs = os.path.join(out, 'logs'); os.makedirs(logs, exist_ok=True)
    S = suites(a.build, native)
    if a.only: keep = set(a.only.split(',')); S = [s for s in S if s[0] in keep]
    res = {}
    with cf.ThreadPoolExecutor(max_workers=a.par) as ex:
        fut = {ex.submit(run1, n, argv, env, logs, '', a.timeout): n for n, argv, env in S}
        for f in cf.as_completed(fut): res[fut[f]] = {'grouped': f.result()}; print(f'{fut[f]:22s} grouped exit {res[fut[f]]["grouped"]["exit"]}', flush=True)
    for n, argv, env in S:   # isolated reruns, one at a time
        if res[n]['grouped']['exit'] != 0:
            res[n]['isolated'] = run1(n, argv, env, logs, '.isolated', a.timeout); print(f'{n:22s} isolated exit {res[n]["isolated"]["exit"]}', flush=True)
        g = res[n]['grouped']['exit'] == 0; i = res[n].get('isolated', {}).get('exit') == 0
        res[n]['status'] = 'PASS' if g else ('FLAKY (passes alone)' if i else 'FAIL')
    summ = {'build': a.build, 'build_sha256': sha(a.build), 'native': native, 'native_sha256': sha(native), 'production_sha256': sha(PROD),
            'git': subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=R, capture_output=True, text=True).stdout.strip(),
            'parallel': a.par, 'suites': {n: res[n] for n, _, _ in S}}
    json.dump(summ, open(os.path.join(out, 'summary.json'), 'w'), indent=1)
    md = [f'# Regression summary — {a.build}', '', f'git `{summ["git"]}` · compat sha256 `{summ["build_sha256"]}` · native sha256 `{summ["native_sha256"]}` · production sha256 `{summ["production_sha256"]}` · ≤{a.par} suites in parallel', '',
          '| Suite | Status | Grouped (exit / PASS lines) | Isolated rerun | Failing checks |', '|---|---|---|---|---|']
    for n, _, _ in S:
        r = res[n]; g = r['grouped']; i = r.get('isolated')
        md.append(f"| {n} | {r['status']} | {g['exit']} / {g['pass']} | {(str(i['exit']) + ' / ' + str(i['pass'])) if i else '—'} | {'; '.join((i or g)['fail_lines'])[:300]} |")
    open(os.path.join(out, 'summary.md'), 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md)); sys.exit(0 if all(res[n]['status'] == 'PASS' for n, _, _ in S) else 1)


if __name__ == '__main__':
    main()
