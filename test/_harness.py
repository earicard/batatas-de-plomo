"""Shared regression-harness helpers (Preview 12 housekeeping, HQ Sync V5.5).

- Build selection: BDP_BUILD (path relative to the repo, e.g. dist/preview_v7_arcade_p11.html or a releases/ file)
  overrides each suite's historical default; P_BUILD is still honoured for older invocations.
- Version-aware expectations: the build version is parsed from the file name (…_p11.html -> 11, …_p10_1 -> 10.1,
  …Preview_10_1… -> 10.1, dist/index.html -> 'production'); facts that legitimately change between previews live in
  the HISTORY table below, keyed by the first version that has them. Suites assert the value for *their* build, so an
  unexpected change still fails (no assertion is relaxed to "whatever the manifest says").
- Exit codes: finish(fails, errs) prints the summary and exits 1 when any check failed or the page logged an error.
"""
import os, re, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'   # repository root (was the cloud path /home/claude/batatas/)


def evidence(name):
    """Folder for generated screenshots / reports. Never the archived art/ folders:
    BDP_EVIDENCE (set per suite by run_regression.py, under <out>/evidence/) or, run standalone,
    test/reports/evidence/<name>. Both are ignored by Git."""
    d = os.environ.get('BDP_EVIDENCE') or os.path.join(R, 'test', 'reports', 'evidence', name)
    os.makedirs(d, exist_ok=True); return d


def build(default):
    """Path (relative to the repo) of the build under test."""
    return os.environ.get('BDP_BUILD') or os.environ.get('P_BUILD') or default


def url(default):
    p = build(default)
    return p if p.startswith('file://') else 'file://' + (p if p.startswith('/') else R + p)


def version(path):
    """'11', '10.1', '9.1', 'production' or None (unknown file name)."""
    b = os.path.basename(path)
    if b == 'index.html': return 'production'
    m = re.search(r'(?:arcade_p|Preview_)(\d+)(?:_(\d+))?(?:_|\.html)', b)
    if not m: return None
    return m.group(1) + ('.' + m.group(2) if m.group(2) else '')


def vnum(path):
    v = version(path)
    try: return float(v)
    except (TypeError, ValueError): return None


def title_matches(title, path):
    """The page title names exactly the preview version of the file under test (ARCADE 10 != ARCADE 10.1)."""
    v = version(path)
    if v in (None, 'production'): return True
    m = re.search(r'ARCADE (\d+(?:\.\d+)?)\b', title or '')
    return bool(m) and m.group(1) == v


# Facts that change between previews: {fact: [(first_version, value), ...]} (ascending).
HISTORY = {
    # interiors drawn from an illustrated `room` layer (ENV_04 bakery + ENV_05 gym since P8, ENV_06 Arepera since P11)
    'illustrated_rooms': [(8, {'panaderia', 'gym'}), (11, {'panaderia', 'gym', 'arepera'})],
    # rooms whose art carries the shop sign -> compact location tag instead of the large banner (P9: ENV_04/05; P11: + ENV_06)
    'signed_rooms': [(9, {'panaderia', 'gym'}), (11, {'panaderia', 'gym', 'arepera'})],
    # illustrated vehicle kinds shipped in the build (engine support since P10, first art VEH_01-03 in P12)
    'vehicle_kinds': [(10, set()), (12, {'car', 'jeep', 'bus'})],
    # Ricardo V7 cell batch the preview was assembled from (P11: jab/cross Rev2 + archived crossv1; P12: + kick Rev2 + archived kickv1)
    'ricardo_batch': [(5, 'v7_play'), (11, 'v7_play_p11'), (12, 'v7_play_p12')],
}


def expect(fact, path):
    v = vnum(path); val = None
    if path and os.path.basename(path) == 'index.html': v = None
    for first, x in HISTORY[fact]:
        if v is not None and v >= first: val = x
    return val if val is not None else set()


def await_mayor_call(pg, timeout=9.0):
    """Completing a mission schedules the mayor's payphone call 5.2 s later (retried every 2.5 s while a talk, mission or
    boss is active). A test that keeps going would press its next keys inside that cinematic. Wait for it and skip it."""
    import time
    t0 = time.time(); seen = False
    while time.time() - t0 < timeout:
        if pg.evaluate("__G.mode") == 'cine':
            seen = True; pg.keyboard.press('Escape'); time.sleep(0.5); continue
        if seen and pg.evaluate("__G.mode") == 'play': break
        time.sleep(0.25)
    for _ in range(12):   # the call ends with a short exchange in some versions
        if not pg.evaluate("!!__G.talk"): break
        pg.keyboard.press('j'); time.sleep(0.3)
    return seen


def finish(fails, errs, extra=None):
    print('ERRORS', errs[:8] if isinstance(errs, list) else errs); print('FAILS', fails)
    if extra: print(extra)
    sys.exit(1 if (fails or errs) else 0)
