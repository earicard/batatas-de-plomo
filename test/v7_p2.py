"""V7 Arcade Transformation Preview 2 fixes, on the preview build AND the production build:
(1) one Escape skips the whole introduction (Operación Batata + bakery), world initialised, no attack leaks;
(2) timed-mission restore keeps the exact saved time (valid / expired / missing / invalid);
(3) preview saves use their own storage key; production key never written by the preview; explicit import copies it;
(4) optional combat feedback (preview only, F3) — mechanics unchanged; production has none.
RICARDO NO RECIBE DAÑO."""
import time, os, json, sys
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
errs, fails = [], []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
PREV = h_url('dist/preview_v7_arcade_p4.html'); from _harness import R; PROD = 'file://' + R + 'dist/index.html'
VID = '/tmp/v7p2_vid'; os.makedirs(VID, exist_ok=True)
for f in os.listdir(VID): os.remove(os.path.join(VID, f))
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    ev = pg.evaluate; kb = pg.keyboard
    def boot(url):
        pg.goto(url); time.sleep(1.8)
    # ---------------- (1) single full-introduction skip
    for url, nm in ((PREV, 'preview'), (PROD, 'production')):
        boot(url); ev("localStorage.clear()"); boot(url)
        kb.press('Enter'); time.sleep(0.6); kb.press('Enter'); time.sleep(2.0)
        ok(ev("__G.mode") == 'cine' and ev("__G.cine && __G.cine.id") == 'operacion', f'{nm}: New Game plays Operación Batata')
        kb.press('Escape'); time.sleep(0.25)
        trace = []
        for _ in range(20): trace.append(ev("[__G.mode, __G.p.st, !!__G.paused]")); time.sleep(0.05)
        modes = {t[0] for t in trace}; sts = {t[1] for t in trace}
        ok(modes == {'play'}, f'{nm}: ONE Escape -> gameplay (modes after skip {modes})')
        ok('atk' not in sts and not any(t[2] for t in trace), f'{nm}: the skip press is not an attack / pause (states {sts})')
        w = ev("({sc:__G.sc.id, x:Math.round(__G.p.x), choros:__G.sc.ents.filter(e=>e.kind==='enemy').length, ents:__G.sc.ents.length, dist:__G.curDist, cine:!!__G.cine, intro:!!__G.introChoros})")
        ok(w['sc'] == 'street' and w['choros'] >= 2 and w['ents'] > 10 and w['dist'] == 'altamira' and not w['cine'], f'{nm}: world initialised like after the intro {w}')
        ok(ev("__G.p.hp === Infinity"), f'{nm}: hp Infinity')
        # the intro alone (not skipped) still ends on its own / with one press
        if nm == 'preview':
            ev("__B.startIntro()"); time.sleep(1.0); kb.press('Escape'); time.sleep(0.3)
            ok(ev("__G.mode") == 'play', 'bakery intro on its own still skips with one press')
    # ---------------- (2) timed-mission restore (preview build)
    boot(PREV); ev("localStorage.clear()"); boot(PREV)
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.5); kb.press('Escape'); time.sleep(0.6)
    ok(ev("__G.mode") == 'play', 'timer test: in gameplay')
    ev("__B.startMission('reto')"); time.sleep(0.3)
    st = ev("JSON.stringify(__B.curStep())"); t0 = ev("__G.mission && __G.mission.d.timer")
    ok(t0 is not None and abs(t0 - 40) < 1, f'reto combo step starts with its 40 s clock ({t0}) {st}')
    cases = (('valid', 23.5, lambda t: t is not None and abs(t - 23.5) < 0.6),
             ('valid small (was raised to 10 before)', 3.2, lambda t: t is not None and abs(t - 3.2) < 0.6),
             ('missing', None, lambda t: t is not None and abs(t - 40) < 0.6),
             ('invalid', 'abc', lambda t: t is not None and abs(t - 40) < 0.6))
    for name, val, check in cases:
        ev("__B.startMission('reto')") if not ev("__G.mission") else None
        ev("__B.saveWorld(); __B.saveGame()")
        if val is None: ev("(()=>{delete __G.sv.world.mission.d.timer; __B.saveGame()})()")
        else: ev(f"(()=>{{__G.sv.world.mission.d.timer={json.dumps(val)}; __B.saveGame()}})()")
        stored = ev("JSON.parse(localStorage.getItem(__B.saveKeys[0])).world.mission.d.timer")
        ev("__B.startGame()"); time.sleep(0.05)
        t = ev("__G.mission && __G.mission.id==='reto' ? __G.mission.d.timer : null")
        ok(check(t), f'timer restore, {name}: saved {stored!r} -> restored {t}')
    # expired: the step fails as it would have (no free 10 s)
    ev("__B.saveWorld(); __G.sv.world.mission.d.timer = -0.5; __B.saveGame(); __B.startGame()"); time.sleep(0.05)
    t = ev("__G.mission && __G.mission.d.timer")
    ok(t is not None and t <= 0, f'timer restore, expired: stays expired ({t}), not raised to 10 s')
    ev("__B.enterScene && __B.enterScene('gym')"); time.sleep(1.2)
    ok(ev("!__G.mission || __G.mission.id!=='reto'") and not ev("__G.sv.missions.reto"), f'expired clock: the challenge fails cleanly once it runs (mission {ev("__G.mission && __G.mission.id")}), can be retried')
    # ---------------- (3) storage isolation
    boot(PROD); ev("localStorage.clear()"); boot(PROD)
    keys_prod = ev("__B.saveKeys"); ok(keys_prod[0] == keys_prod[1] == 'batatas_plomo_v1', f'production saves to batatas_plomo_v1 {keys_prod}')
    ev("__G.sv.played = 7; __G.sv.score = 12345; __B.saveGame()"); prod_before = ev("localStorage.getItem('batatas_plomo_v1')")
    boot(PREV); keys_prev = ev("__B.saveKeys"); ok(keys_prev[0] == 'batatas_plomo_v1_v7preview' and keys_prev[1] == 'batatas_plomo_v1', f'preview saves to its own key {keys_prev}')
    ok(ev("__G.sv.played") == 0, 'preview starts with its own (empty) progress, not production progress')
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.5); kb.press('Escape'); time.sleep(0.6)
    kb.down('d'); time.sleep(0.6); kb.up('d'); ev("__G.sv.score = 999; __B.saveWorld(); __B.saveGame(); __B.toTitle()"); time.sleep(0.4)
    ok(ev("localStorage.getItem('batatas_plomo_v1')") == prod_before, 'playing + saving in the preview never touches the production save')
    ok(ev("!!localStorage.getItem('batatas_plomo_v1_v7preview')"), 'preview progress stored under batatas_plomo_v1_v7preview')
    # explicit import (title menu item, preview only): copies production -> preview, production unchanged
    ev("__G.started = 1; __G.sub = null; __G.sel = 7"); time.sleep(0.2); kb.press('Enter'); time.sleep(0.4)
    ok(ev("__G.sv.played") == 7 and ev("__G.sv.score") == 12345, 'Import progress: copy of the production save loaded in the preview')
    ok(ev("localStorage.getItem('batatas_plomo_v1')") == prod_before, 'import is one-way (production save unchanged)')
    boot(PROD); ok(ev("__G.sv.played") == 7, 'production still loads its own progress')
    # ---------------- (4) combat feedback: preview on (F3 toggles), production off; mechanics unchanged
    for url, nm, want in ((PREV, 'preview', True), (PROD, 'production', False)):
        boot(url); kb.press('Enter'); time.sleep(0.5)
        ev("__G.sel = 1") if ev("__G.sv.played > 0") else None
        kb.press('Enter'); time.sleep(1.5)
        if ev("__G.mode") != 'play': kb.press('Escape'); time.sleep(0.6)
        ok(ev("!!__G.juice") == want, f'{nm}: combat feedback {"on" if want else "off"} by default')
        # the bakery tutorial talk and the post-cinematic input lock (0.35 s) both swallow the first J by design: wait them out so the
        # combo below measures combat, not dialogue (this was the long-standing "J J J first-burst miss")
        for _ in range(12):
            if not ev("!!__G.talk") and ev("__G.mode") == 'play': break
            kb.press('Escape' if ev("__G.mode") == 'cine' else 'j'); time.sleep(0.4)
        # "Continuar" restores the saved scene (an interior in this save); x=2900 only exists on the street, so put Ricardo there first
        # (without this the first J of the combo was thrown while the engine clamped him back into the room: the old first-burst "miss")
        ev("__B.enterScene('street', 2900)"); time.sleep(0.8)
        ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.p.x=2900; __G.p.y=176; __G.p.dir=1; __G.camX=2720; __G.bubbles=[]"); time.sleep(0.8)
        ok(ev("__G.sc.id") == 'street', f'{nm}: combo test runs on the street')
        ok(not ev("!!__G.talk") and ev("(__G.inputLock||0) <= 0"), f'{nm}: no dialogue / input lock active before the combo test')
        res = []
        for key in 'jjk':
            # target held at 20 px (inside every attack's range): the approach AI otherwise drifts to 25–27 px, right at the jab's 26-px
            # edge, which made this check hit or miss at random (the old "first-burst miss"); range itself is verified in v7_p11 / v7_p12
            ev("(()=>{__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __B.spawnGroup(['choro']); const e=__G.sc.ents.filter(e=>e.kind==='enemy').pop(); e.x=__G.p.x+20; e.y=__G.p.y; e.vx=0; e.hp=200; e.cd=99; window.__E=e; const X=e.x, Y=e.y; clearInterval(window.__pin); window.__pin=setInterval(()=>{ if(e.st==='approach'||e.st==='idle'){ e.x=X; e.y=Y; e.cd=99 } }, 16)})()")
            hp0 = ev("__E.hp"); parts0 = ev("__G.parts.length"); pre = ev("[__G.sc.id, Math.round(__G.p.x), Math.round(__E.x), __G.p.st, __G.p._an, +(__G.inputLock||0).toFixed(2), +(__G.freeze||0).toFixed(2), __G.mode, !!__G.talk, __E.st]")
            ev("window.__mx={f:0,vx:0,rec:0,types:{}}; (function f(){ const e=window.__E; __mx.f=Math.max(__mx.f,__G.freeze||0); __mx.vx=Math.max(__mx.vx,Math.abs(e.vx)); __mx.rec=Math.max(__mx.rec,e.recoilT||0); __G.parts.forEach(q=>{ if(q.type) __mx.types[q.type]=1 }); if(window.__E===e && performance.now()-(window.__t0||(window.__t0=performance.now()))<600) requestAnimationFrame(f); else window.__t0=0 })()")
            kb.press(key); time.sleep(0.65)
            res.append(dict(key=key, dmg=hp0 - ev("__E.hp"), pre=pre, **ev("__mx")))
        print(f'  {nm}:', res)
        dm = [r['dmg'] for r in res]
        ok(all(r['dmg'] > 0 for r in res), f'{nm}: jab / jab / kick connect (dmg {dm})')
        fx = set().union(*[set(r['types']) for r in res])
        if want: ok({'burst', 'streak'} <= fx and any(r['rec'] > 0 for r in res), f'{nm}: sparks / speed lines / recoil present {sorted(fx)}')
        else: ok(not ({'burst', 'streak', 'oval', 'star'} & fx) and all(r['rec'] == 0 for r in res), f'{nm}: no extra effects {sorted(fx)}')
        ok(ev("__G.p.hp === Infinity"), f'{nm}: hp Infinity')
        if want:
            kb.press('F3'); time.sleep(0.2); ok(ev("__G.juice") is False, 'preview: F3 turns combat feedback off'); kb.press('F3'); time.sleep(0.2)
    # mechanics identical on/off: same ATK table, same knockback velocity on a scripted hit
    boot(PREV)
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.5)
    if ev("__G.mode") != 'play': kb.press('Escape'); time.sleep(0.6)
    out = {}
    for on in (True, False):
        out[on] = ev(f"""(()=>{{__G.juice={str(on).lower()}; __B.spawnGroup(['choro']); const e=__G.sc.ents.filter(e=>e.kind==='enemy').pop(); e.x=__G.p.x+20; e.y=__G.p.y; e.hp=500; e.vx=0;
            const A=__B.ATK.kick; const r=Math.random; Math.random=()=>0.5; __B.hitEnt(e, A, __G.p); Math.random=r; return [500-e.hp, e.vx, e.st]}})()""")
    ok(out[True] == out[False], f'kick hit with feedback on/off: same damage, knockback velocity and state {out}')
    ctx.close(); b.close()
finish(fails, errs)
