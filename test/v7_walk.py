"""V7 A4 walk in real gameplay (preview_v7_walk, sheet = aligned + foot-matched 8): every transition, which sheet/animation
draws Ricardo, no V4 frames inside V7 animations, weapon grip, combat, invincibility. Records a video of the run."""
import time, os, sys
from playwright.sync_api import sync_playwright
errs, fails, log = [], [], []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
VID = '/tmp/v7walk_vid'; os.makedirs(VID, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file:///home/claude/batatas/dist/preview_v7_walk.html'); time.sleep(2); ev = pg.evaluate; kb = pg.keyboard
    ev("__G.lab.view=['all','ricardo'].concat(__B.expKeys()).indexOf('ricardo_exp2')"); ev("__B.labAct('play')"); time.sleep(1.0)
    ok(ev("__G.artKey") == 'ricardo_exp2', 'gameplay with V7 aligned + foot-matched walk')
    ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.p.x=2900; __G.p.y=178; __G.p.dir=1; __G.camX=2720; __G.p.calmT=0; __G.bubbles=[]; __G.ann=null; __G.distT=0")
    # which animation/sheet is drawn right now (same functions the renderer uses)
    STATE = "(()=>{const p=__G.p, d=__B.sheetForRaw(__G.artKey); const [w]=__B.ricardoAnimFor(p); const n=__B.resolveAnimFor(d,w); const a=d.anims[n]; return [p.st, w, n, a&&a.aliasOf||null, p.relaxed||false, Math.round(p.x)]})()"
    def state(): return ev(STATE)
    def hold(keys, secs):
        for k in keys: kb.down(k)
        t0 = time.time(); seen = set()
        while time.time() - t0 < secs: seen.add(tuple(state()[1:4])); time.sleep(0.05)
        for k in keys: kb.up(k)
        return seen
    s = state(); ok(s[1] == 'idle', f'fighting idle at start {s}')
    seen = hold(['d'], 1.6); ok(('walk', 'walk', None) in seen, f'idle -> walk uses the V7 walk {sorted(seen)}')
    x1 = ev("__G.p.x"); ok(abs((x1 - 2900) - 72 * 1.6) < 25, f'world walk speed unchanged (~72 px/s): moved {x1 - 2900:.0f} px in 1.6 s')
    time.sleep(0.5); s = state(); ok(s[1] == 'idle', f'walk -> fighting idle {s}')
    time.sleep(5.2); s = state(); ok(s[4] is True, f'relaxed after ~5 s calm {s}')
    seen = hold(['a'], 1.2); ok(('walk', 'walk', None) in seen and ev("__G.p.dir") == -1, 'relaxed -> walk, direction reversal (facing left)')
    time.sleep(5.6); s = state(); ok(s[4] is True, f'walk -> relaxed after calm {s}')
    seen = hold(['d', 'Shift'], 1.2); ok(any(x[0] == 'run' and x[2] == 'walk' for x in seen), f'walk -> run uses the V7 walk frames (run alias), no V4 swap {sorted(seen)}')
    seen = hold(['d', 'w'], 1.0); ok(('walk', 'walk', None) in seen, 'diagonal walk (up-right) uses the V7 walk')
    y_before = ev("__G.p.y"); seen = hold(['s', 'a'], 1.0); ok(abs(ev("__G.p.y") - y_before) > 10, 'diagonal down-left moves in depth')
    # weapon walking: grip comes from the V7 walk frames
    ev("__G.p.weapon='bate'; __G.p.wdur=9"); kb.down('d'); time.sleep(0.6)
    hands = set()
    for _ in range(12): hands.add(ev("JSON.stringify(__G.p._hand)")); time.sleep(0.05)
    kb.up('d'); ok(len(hands) >= 3, f'weapon-equipped walk: grip follows the V7 walk frames ({len(hands)} grip positions)')
    ev("__G.p.weapon=null")
    # walk -> punch / kick into an enemy, combat timing + invincibility
    ev("__B.spawnGroup(['choro','malandro'])"); time.sleep(0.3)
    for key, nm in (('j', 'punch'), ('k', 'kick')):
        ev("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted); if(e){e.x=__G.p.x+60; e.y=__G.p.y}; __G.p.dir=1})()")
        kb.down('d'); time.sleep(0.35); kb.press(key); kb.up('d')
        st = set()
        for _ in range(8): st.add(state()[0]); time.sleep(0.03)
        ok('atk' in st, f'walk -> {nm} (attack starts from walking)')
        time.sleep(0.5)
    for _ in range(3):
        ev("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted); if(e){e.x=__G.p.x+28; e.y=__G.p.y; __G.p.dir=1}})()")
        for k in 'jjk': kb.press(k); time.sleep(0.22)
    time.sleep(1.5); ok(ev("__G.score") > 0, 'combat registers hits'); ok(ev("__G.p.hp === Infinity"), 'hp Infinity (RICARDO NO RECIBE DAÑO)')
    fps = ev("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<1000) requestAnimationFrame(f); else r(n)} requestAnimationFrame(f)})"); ok(fps >= 50, f'{fps} fps')
    # walking showcase for the video: idle, walk across Plaza Altamira and back
    ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.p.x=2860; __G.p.y=180; __G.p.dir=1; __G.bubbles=[]; __G.ann=null"); time.sleep(0.8)
    t_show = time.time(); hold(['d'], 2.4); time.sleep(0.6); hold(['a'], 1.6); time.sleep(0.8)
    ctx.close(); b.close()
    print('VIDEO', [os.path.join(VID, f) for f in os.listdir(VID)])
print('ERRORS', errs); print('FAILS', fails)
