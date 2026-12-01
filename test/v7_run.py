"""V7 A5 run: (1) planted-foot slide measured in real gameplay at the engine's run speed (135 game px/s, unchanged) for
matched durations, 70 ms, 13/14/15/16 fps (dist/preview_v7_run_fps.html); (2) run transitions in the consolidated
milestone build (dist/preview_v7_arcade_p4.html). RICARDO NO RECIBE DAÑO."""
import time, os, json
from playwright.sync_api import sync_playwright
errs, fails = [], []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
VID = '/tmp/v7run_vid'; os.makedirs(VID, exist_ok=True)
for f in os.listdir(VID): os.remove(os.path.join(VID, f))
# grounded boot (lowest 3 rows) per run cell, sheet px [left, right]; cells 1 and 4 are airborne
CONTACT = {2: (40, 76), 3: (26, 55), 5: (40, 75), 6: (30, 63)}
STANCES = ((2, 3), (5, 6))
REC = """(()=>{window.__rec=[]; window.__recOn=true;
  (function f(){ if(!window.__recOn) return; const p=__G.p, key=__G.artKey, d=__B.sheetForRaw(key||'ricardo'); const [w,s]=__B.ricardoAnimFor(p); const n=__B.resolveAnimFor(d,w); const a=n&&d.anims[n];
    const dl=d.delivered||[], v7=!!(key&&a&&(dl.includes(n)||(a.aliasOf&&dl.includes(a.aliasOf)))); let cell=null;
    window.__rec.push({st:p.st, w, n, v7, x:+p.x.toFixed(2), y:+p.y.toFixed(2), dir:p.dir, t:performance.now(), atk:p.atk&&p.st==='atk'?p.atk.A.pose:null, cell:window.__cellOf?window.__cellOf(n):null, hp:p.hp}); requestAnimationFrame(f); })(); })()"""
# cell actually drawn: wrap the renderer's frame lookup (render-only hook installed from the test)
HOOK = """(()=>{ if(window.__hooked) return; window.__hooked=1; const orig=__B.animFrame; window.__lastFrame={};
  window.__cellOf=(n)=>{ const p=__G.p, d=__B.sheetForRaw(__G.artKey||'ricardo'), a=d.anims[n]; if(!a||a.aliasOf||!(__G.artKey)) return null; const [w,s]=__B.ricardoAnimFor(p);
    const fr=__B.animFrame(d,n,p.p_animT||p.t,s); const is=a.frames.map(f=>typeof f==='number'?f:f.i); const base=a.cells?Math.max(...is)-a.cells+1:Math.min(...is); return fr.i-base+1; }; })()"""
REPORT = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    ev = pg.evaluate; kb = pg.keyboard
    def hold(keys, secs):
        for k in keys: kb.down(k)
        time.sleep(secs)
        for k in keys: kb.up(k)
    def record(fn, tail=0.15):
        ev(HOOK); ev(REC); fn(); time.sleep(tail); ev("window.__recOn=false"); return ev("window.__rec")
    # ---------- (1) slide at the real run speed, every timing variant
    pg.goto('file:///home/claude/batatas/dist/preview_v7_run_fps.html'); time.sleep(2)
    ev("__B.labAct('play')"); time.sleep(0.8)
    keys = ev("__B.expKeys()")
    ok(ev("__G.mode") == 'play', 'run timing preview: gameplay')
    for key in keys:
        lab = ev(f"__B.sheetForRaw('{key}').label"); ev(f"__G.artKey='{key}'; __G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.p.x=1400; __G.p.y=176; __G.p.dir=1; __G.camX=1210; __G.bubbles=[]")
        time.sleep(0.3); x0 = ev("__G.p.x")
        rec = record(lambda: hold(['d', 'Shift'], 2.6))
        run = [r for r in rec if r['n'] == 'run' and r['cell']]
        speed = (run[-1]['x'] - run[0]['x']) / ((run[-1]['t'] - run[0]['t']) / 1000)
        # stance slide: world heel/toe from the first display frame of the landing cell to the last of the push-off cell
        slides, steps, i = [], [], 0
        while i < len(run):
            c = run[i]['cell']
            st = next((s for s in STANCES if s[0] == c), None)
            if st and (i == 0 or run[i - 1]['cell'] != c):
                j = i; seq = []
                while j < len(run) and run[j]['cell'] in st: seq.append(run[j]); j += 1
                if seq and seq[-1]['cell'] == st[1] and j < len(run):
                    wf = [r['x'] + (sum(CONTACT[r['cell']]) / 2 - 80) / 2 for r in seq]
                    slides.append(max(wf) - min(wf))
                    k = next(q for q in range(1, len(seq)) if seq[q]['cell'] == st[1])
                    steps.append(abs(wf[k] - wf[0]))   # net stance slide: world foot at push-off start vs landing start (A4 metric)
                i = j
            else: i += 1
        dfr = {}
        for r in run: dfr[r['cell']] = dfr.get(r['cell'], 0) + 1
        REPORT[lab] = {'speed': round(speed, 1), 'stance_range_game_px': round(sum(slides) / max(1, len(slides)), 2), 'cell_change_error_game_px': round(sum(steps) / max(1, len(steps)), 2), 'stances': len(slides), 'display_frames_per_cell': dfr}
        print(f'  {lab}: speed {speed:.1f} px/s, stance drift {REPORT[lab]["stance_range_game_px"]} game px, net stance slide {REPORT[lab]["cell_change_error_game_px"]} game px ({len(slides)} stances), frames/cell {dfr}')
        ok(abs(speed - 135) < 4, f'{lab}: world run speed unchanged ({speed:.1f} px/s)')
        ok(all(r['v7'] for r in rec if r['n'] in ('run', 'walk', 'idle')), f'{lab}: run drawn with V7 cells only')
    # ---------- (2) transitions in the consolidated milestone build
    pg.goto('file:///home/claude/batatas/dist/preview_v7_arcade_p4.html'); time.sleep(2)
    ok(ev("__G.artKey") == 'ricardo_exp', 'milestone build: V7 Ricardo')
    kb.press('Enter'); time.sleep(0.6); kb.press('Enter'); time.sleep(2.5)
    for _ in range(3):
        if ev("__G.mode") != 'play': kb.press('Escape'); time.sleep(1.2)
    if ev("__G.mode") != 'play': kb.press('j'); time.sleep(1.2)
    ok(ev("__G.mode") == 'play', 'new game -> gameplay')
    def clear(x=2860): ev(f"__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.bubbles=[]; __G.ann=null; __G.p.x={x}; __G.p.y=176; __G.p.dir=1; __G.camX={x}-180; __G.p.weapon=null")
    def enemy_at(dx):
        ev(f"(()=>{{let e=__G.sc.ents.find(e=>e.kind==='enemy'&&e.hp>0); if(!e){{__B.spawnGroup(['choro']); e=__G.sc.ents.find(e=>e.kind==='enemy')}} e.x=__G.p.x+{dx}*__G.p.dir; e.y=__G.p.y; e.vx=0; e.hp=Math.max(e.hp,60)}})()")
    def runs(rec):  # compressed (state, anim, attack) sequence
        s = [(r['st'], r['n'], r['atk']) for r in rec]; return [x for i, x in enumerate(s) if i == 0 or x != s[i - 1]]
    clear(); time.sleep(0.4); MARK = {}
    T0 = time.time()
    # walk -> run -> walk -> stop
    rec = record(lambda: (kb.down('d'), time.sleep(0.8), kb.down('Shift'), time.sleep(1.2), kb.up('Shift'), time.sleep(0.8), kb.up('d'), time.sleep(0.5)))
    sq = [x[1] for x in runs(rec)]; print('  walk>run>walk', sq)
    ok('walk' in sq and 'run' in sq and sq.index('walk') < sq.index('run') and 'walk' in sq[sq.index('run'):] and sq[-1] == 'idle', 'walk -> run -> walk -> idle')
    # idle -> run, abrupt stop: idle on the very next frames after release
    clear(); time.sleep(0.6)
    rec = record(lambda: (hold(['d', 'Shift'], 1.0), time.sleep(0.3)))
    sq = [x[1] for x in runs(rec)]; ok(sq[0] in ('idle', 'relaxed') and 'run' in sq and sq[-1] in ('idle', 'relaxed'), f'idle -> run -> abrupt stop -> standing idle (relaxed once calm > 5 s, existing behaviour) {sq}')
    last_run = max(i for i, r in enumerate(rec) if r['n'] == 'run'); after = [r['n'] for r in rec[last_run + 1:last_run + 6]]
    ok(all(n in ('idle', 'relaxed', 'to_relaxed', 'to_fight') for n in after) and all(r['v7'] for r in rec), f'abrupt stop: standing V7 idle immediately, all frames V7 {after}')
    # reversal + diagonals while running
    clear(); time.sleep(0.3)
    rec = record(lambda: (hold(['d', 'Shift'], 0.7), hold(['a', 'Shift'], 0.7), hold(['d', 'w', 'Shift'], 0.6), hold(['a', 's', 'Shift'], 0.6)))
    dirs = {r['dir'] for r in rec if r['n'] == 'run'}; ys = [r['y'] for r in rec]
    ok(dirs == {1, -1} and max(ys) - min(ys) > 12 and all(r['v7'] for r in rec if r['n'] == 'run'), f'running reversal and diagonals: V7 run both directions, depth moved {max(ys) - min(ys):.0f}')
    # run -> (release) -> jab, run -> (release) -> kick
    for key, pose in (('j', 'punch'), ('k', 'kick')):
        clear(); enemy_at(80); time.sleep(0.2)
        rec = record(lambda: (kb.down('d'), kb.down('Shift'), time.sleep(0.45), kb.up('Shift'), kb.up('d'), enemy_at(22), kb.press(key), time.sleep(0.5)))
        sq = runs(rec); at = [x for x in sq if x[0] == 'atk']
        ok(any(x[1] == 'run' for x in sq) and at and at[0][2] == pose and all(r['v7'] for r in rec if r['st'] == 'atk'), f'run -> {pose} (V7) {[x[1] for x in sq]}')
    # running + punch = Pechazo, running + kick = Barrigazo Nacional (existing moves, whole live animations)
    for key, pose, anim in (('j', 'charge', 'pechazo'), ('k', 'barrigazo', 'barrigazo')):
        clear(); enemy_at(70); time.sleep(0.2)
        rec = record(lambda: (kb.down('d'), kb.down('Shift'), time.sleep(0.4), kb.press(key), time.sleep(0.2), kb.up('Shift'), kb.up('d'), time.sleep(0.6)))
        at = [r for r in rec if r['st'] == 'atk']
        ok(at and at[0]['atk'] == pose and all(r['n'] == anim and not r['v7'] for r in at), f'run -> {anim} (existing move, whole live animation) {sorted({(r["atk"], r["n"], r["v7"]) for r in at})}')
    # running with a weapon: V7 run, grip follows the run cells
    clear(); ev("__G.p.weapon='bate'; __G.p.wdur=9"); time.sleep(0.2)
    hands = set(); kb.down('d'); kb.down('Shift'); time.sleep(0.4)
    for _ in range(14): hands.add(json.dumps(ev("__G.p._hand"))); time.sleep(0.04)
    kb.up('Shift'); kb.up('d')
    ok(len(hands) >= 4 and ev("__G.p.weapon") == 'bate', f'running with the bat: grip follows the V7 run cells ({len(hands)} grip positions)')
    ev("__G.p.weapon=null")
    # invincibility while running through enemies
    clear(); ev("__B.spawnGroup(['choro','malandro','choro'])"); time.sleep(0.3)
    rec = record(lambda: (hold(['d', 'Shift'], 1.2), hold(['a', 'Shift'], 1.2), time.sleep(1.5)))
    ok(ev("__G.p.hp === Infinity") and not any(r['st'] in ('ko', 'down') for r in rec), 'hp = Infinity while running through enemies (RICARDO NO RECIBE DAÑO)')
    fps = ev("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<1000) requestAnimationFrame(f); else r(n)} requestAnimationFrame(f)})"); ok(fps >= 50, f'{fps} fps')
    # showcase for the GIF: walk, run across Plaza Altamira, turn, run back, stop, jab/cross/kick
    clear(2700); time.sleep(0.6); MARK['showcase'] = round(time.time() - T0, 2)
    hold(['d'], 0.8); hold(['d', 'Shift'], 1.6); hold(['a', 'Shift'], 1.0); hold(['a'], 0.5); time.sleep(0.3)
    ev("__G.p.dir=1"); enemy_at(22)
    for k in 'jjk': kb.press(k); time.sleep(0.17)
    time.sleep(0.6); MARK['showcase_end'] = round(time.time() - T0, 2)
    ctx.close(); b.close()
    print('VIDEO', [os.path.join(VID, f) for f in os.listdir(VID)])
REPORT['marks'] = MARK
json.dump(REPORT, open('/tmp/v7run_report.json', 'w'), indent=1)
print('ERRORS', errs); print('FAILS', fails)
