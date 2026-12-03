"""V7 Arcade Transformation Preview 10 "Caracas Viva" (dist/preview_v7_arcade_p10.html [+ _native]): NPC_01 El Panadero
(named NPC via npcSheets, all states both directions, other staff / civilians untouched, his mission still offered) and the
DOG_BATCH_A candidates dog_v7 / dog_b_v7 through the existing dog-sheet path (owner-follow stand / walk / rest, distance-driven
gait, variant by owner id, mirroring, depth with the owner, night tint, procedural fallback). Vehicles: test/v7_vehicles.py;
night: test/v7_night.py (both mandatory)."""
import time, os, sys, json
import numpy as np
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
from _harness import R, evidence; OUT = evidence('v7_p10_screens')   # generated evidence: ignored run folder, never the archived art/ folders
BUILDS = sys.argv[1:] or ([os.environ['BDP_BUILD']] if os.environ.get('BDP_BUILD') else None) or ['dist/preview_v7_arcade_p10.html', 'dist/preview_v7_arcade_p10_native.html']
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
BB = """(r)=>{const c=__B.backbuffer(); const d=c.getContext('2d').getImageData(r[0],r[1],r[2],r[3]).data; return Array.from(d)}"""
def crop(ev, x, y, w, h): return np.array(ev(BB, [int(x), int(y), int(w), int(h)]), dtype=np.uint8).reshape(int(h), int(w), 4)[..., :3].astype(int)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    for path in BUILDS:
        tag = 'native' if 'native' in path else 'compat'; rep = REP.setdefault(tag, {})
        pg = b.new_page(viewport={'width': 1152, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        ev = pg.evaluate; kb = pg.keyboard
        pg.goto('file://' + R + path, timeout=120000); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=120000)
        ev("localStorage.removeItem('batatas_plomo_v1_v7preview')")
        ok(title_matches(pg.title(), path), f'{tag}: title names the build under test ({pg.title()})')
        C = ev("Object.keys(__B.AM().characters)"); NS = ev("__B.AM().npcSheets")
        ok('civ_panadero_v7' in C and NS.get('panadero') == 'civ_panadero', f'{tag}: civ_panadero_v7 sheet + npcSheets panadero ({NS})')
        ok('dog_v7' in C and 'dog_b_v7' in C and ev("__B.AM().characters.dog_v7.variants") == ['dog_b_v7'], f'{tag}: dog_v7 + variant dog_b_v7 present')
        kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.0)
        for _ in range(8):
            if ev("__G.mode") == 'play': break
            if ev("__G.mode") == 'cine': ev("__G.cine && (__G.cine.si = __G.cine.shots.length - 1)"); kb.press('Escape')
            kb.press('Enter'); time.sleep(0.6)
        if ev("__G.mode") != 'play': ev("__G.mode='play'")
        # ---------------- 1. El Panadero
        ev("__B.enterScene('panaderia', 200)"); time.sleep(1.0)
        staff = ev("__G.sc.ents.filter(e=>e.kind==='npc').map(e=>[e.npcId||'', e.role, __B.sheetKey(e)])")
        pan = [s for s in staff if s[0] == 'panadero']; others = [s for s in staff if s[0] != 'panadero']
        ok(len(pan) == 1 and pan[0][2] == 'civ_panadero_v7', f'{tag}: the named panadero is drawn from civ_panadero_v7 {pan}')
        ok(not any(s[2] == 'civ_panadero_v7' for s in others), f'{tag}: the other panadería NPCs keep their art {others}')
        ev("(()=>{const e=__G.sc.ents.find(e=>e.npcId==='panadero'); window.__P=e; window.__P0={x:e.x,y:e.y,st:e.st,fixed:e.fixed,dir:e.dir}; e.x=__G.p.x+50; e.y=__G.p.y; e.fixed=true})()")
        def state(st, extra=''):
            ev(f"(()=>{{const e=window.__P; __G.talk=null; __G.bubbles=[]; e.sayCD=99; e.st='{st}'; e.stT=0; e.moving={'true' if st in ('walk','flee') else 'false'}; e.z=0; e.vz=0; {extra} }})()"); time.sleep(0.25); return ev("window.__P._an")
        for dd in (1, -1):
            got = {}; ev(f"window.__P.dir={dd}; window.__P.faceDir={dd}")
            got['idle'] = state('idle', 'e.x=window.__P0.x; e.tx=e.x; e.vx=0; e.fixed=false;'); ev("window.__P.x=__G.p.x+50; window.__P.fixed=true")
            ev("window.__P.fixed=false"); got['walk'] = state('walk', f'e.spd=28; e.tx=e.x+{dd}*300;'); ev("window.__P.fixed=true")
            ev("__B.runTalk([[window.__P, '¡Pan caliente, papá!|Hot bread!']])"); time.sleep(0.35); got['talk'] = ev("window.__P._an")
            if dd == 1: pg.screenshot(path=f'{OUT}/{tag}_panadero_talk.png')
            ev("__G.talk=null; __G.bubbles=[]")
            got['flee'] = state('flee'); got['hurt'] = state('hurt'); got['ko'] = state('kod')
            if dd == 1: pg.screenshot(path=f'{OUT}/{tag}_panadero_ko.png')
            ok(got == {'idle': 'idle', 'walk': 'walk', 'talk': 'talk', 'flee': 'flee', 'hurt': 'hurt', 'ko': 'ko'}, f'{tag}: panadero dir {dd}: six states from his V7 sheet {got}')
            rep[f'panadero_dir{dd}'] = got
        ev("(()=>{const e=window.__P, o=window.__P0; Object.assign(e,o); e.moving=false; e.stT=0})()"); time.sleep(0.4)
        ok(ev("window.__P._an") in ('idle', 'work'), f'{tag}: panadero back behind the counter ({ev("window.__P._an")}, x {ev("window.__P.x|0")})')
        pg.screenshot(path=f'{OUT}/{tag}_panadero_counter.png')
        ev("__B.talkTo(window.__P)"); time.sleep(0.6)
        ok(ev("!!(__G.talk || __G.offer || (__G.bubbles && __G.bubbles.length))"), f'{tag}: talking to the panadero still works (marroncito giver)')
        ev("__G.talk=null; __G.offer=null; __G.bubbles=[]; __G.mode='play'")
        # generic civilians never get his sheet
        ev("__B.enterScene('street', 900)"); time.sleep(1.0)
        keys = ev("__G.sc.ents.filter(e=>e.kind==='npc').map(e=>__B.sheetKey(e))"); ok('civ_panadero_v7' not in keys, f'{tag}: no street civilian uses the panadero sheet ({len(keys)} civilians)')
        # ---------------- 2. dogs (owner-follow, existing path)
        ev("__B.enterScene('street', 1960)"); time.sleep(1.0)
        ok(ev("__G.sc.ents.filter(e=>e.dog).length") == 1, f'{tag}: one dog-walker señora on Av. Miranda (unchanged population)')
        ev("""(()=>{ const p=__G.p, o=__G.sc.ents.find(e=>e.dog); window.__O=o;
            for (const e of __G.sc.ents) if (e!==o && e.kind!=='ricardo') { e.x=-9999; }
            __G.cars=[]; o.x=p.x+60; o.y=p.y-6; o.fixed=true; o.st='idle'; o.stT=0; o.moving=false; o.dir=1; o.faceDir=1; o.dogX=o.x+14; o.dogOdo=0; })()""")
        time.sleep(0.4)
        d0 = ev("window.__O._dog"); ok(d0 and d0[0] in ('dog_v7', 'dog_b_v7') and d0[1] == 'stand', f'{tag}: owner stopped -> dog stands, drawn from the sheet {d0}')
        # variant by owner id
        vs = {}
        for i in (10, 11):
            ev(f"window.__O.id={i}"); time.sleep(0.15); vs[i] = ev("window.__O._dog[0]")
        ok(vs == {10: 'dog_v7', 11: 'dog_b_v7'}, f'{tag}: coat variant chosen by the owner id {vs}')
        ev("window.__O.id=10")
        # rest after 4 s still
        ev("window.__O.stT=4.5"); time.sleep(0.2); dr = ev("window.__O._dog"); ok(dr[1] == 'rest', f'{tag}: owner still > 4 s -> dog rests {dr}')
        ev("window.__O.stT=0"); time.sleep(0.15)
        pg.screenshot(path=f'{OUT}/{tag}_dog_stand.png')
        # real owner walk: dogOdo grows with her speed
        ev("window.__O.fixed=false; window.__O.dogOdo=0; window.__O.st='walk'; window.__O.spd=28; window.__O.tx=window.__O.x+400"); time.sleep(1.0)
        od = ev("[window.__O.dogOdo, window.__O._dog[1], window.__O.x|0, (window.__O.dogX|0)]")
        ok(od[1] == 'walk' and 10 < od[0] < 60, f'{tag}: walking owner -> dog walks and accumulates distance {od}')
        sy = []
        for _ in range(8):
            time.sleep(0.09); sy.append(ev("[window.__O._dog[1], window.__O._dog[3], window.__O.dogOdo/28]"))
        dev = max(abs(t - o) for n, t, o in sy if n == 'walk') if sy else 9
        ok(all(n == 'walk' for n, _, _ in sy) and dev < 0.2, f'{tag}: walk cells are driven by the distance walked (anim time = dogOdo / 28, max deviation {dev:.3f} s)')
        ok(0 < od[3] - od[2] <= 16, f'{tag}: dog keeps its place slightly ahead of the owner (dogX - x = {od[3] - od[2]})')
        pg.screenshot(path=f'{OUT}/{tag}_dog_walk.png')
        # mirroring + depth: hook the dog sheet's drawImage (transform sign, draw order inside the owner's slot)
        ev("""(()=>{ window.__DD=[]; const o=CanvasRenderingContext2D.prototype.drawImage;
          if(!window.__HK){ window.__HK=1; CanvasRenderingContext2D.prototype.drawImage=function(x,...a){ if(window.__DD && a.length===8 && a[2]===112 && a[3]===72 && x.width===448) window.__DD.push(this.getTransform().a); return o.call(this,x,...a) } } })()""")
        ev("(()=>{const o=window.__O; o.fixed=true; o.moving=false; o.st='idle'; o.stT=0; o.x=__G.p.x+60; o.tx=o.x; o.dir=1; o.faceDir=1; o.dogX=o.x+14})()"); time.sleep(0.25)
        ev("window.__DD=[]"); time.sleep(0.3); r1 = ev("window.__DD.slice(-3)")
        ev("(()=>{const o=window.__O; o.dir=-1; o.faceDir=-1; o.dogX=o.x-14})()"); time.sleep(0.25); ev("window.__DD=[]"); time.sleep(0.2); r2 = ev("window.__DD.slice(-3)")
        ok(r1 and r2 and all(v > 0 for v in r1) and all(v < 0 for v in r2), f'{tag}: dog mirrored with its owner (transform x-scale {r1[:1]} / {r2[:1]})')
        ev("(()=>{const o=window.__O; o.dir=1; o.dogX=o.x+14})()"); time.sleep(0.2)
        def dogcrop():
            sx = ev("Math.round((window.__O.dogX - __G.camX))"); sy = ev("Math.round(window.__O.y + 4)")
            return crop(ev, (sx - 26) * 2, (sy - 26) * 2, 52 * 2, 30 * 2), sx
        def fg(a): return (np.abs(a - np.median(a.reshape(-1, 3), 0)).sum(2) > 60)
        a1, _ = dogcrop(); m1 = fg(a1); ok(m1.sum() > 150, f'{tag}: dog visible on screen ({m1.sum()} px)'); rep['dog_px'] = int(m1.sum())
        # night: the dog is in the tinted foreground layer (NIGHT-001); rain / outage draw without errors
        ev("window.__D0=__G.day; __G.day=0.45; __G.rain=0; __G.outage=0"); time.sleep(0.3); day, _ = dogcrop()
        ev("__G.day=0.95"); time.sleep(0.3); nig, _ = dogcrop(); pg.screenshot(path=f'{OUT}/{tag}_dog_night.png')
        lum = lambda a: float(a[m1].mean()) if m1.any() else 0
        ok(lum(nig) < 0.8 * lum(day), f'{tag}: dog night-tinted with the foreground (mean {lum(day):.0f} -> {lum(nig):.0f})')
        ev("__G.rain=1"); time.sleep(0.3); ev("__G.outage=1"); time.sleep(0.3); pg.screenshot(path=f'{OUT}/{tag}_dog_night_rain_outage.png')
        ok(ev("window.__O._dog[0]") in ('dog_v7', 'dog_b_v7'), f'{tag}: dog still drawn at night + rain + outage')
        ev("__G.day=window.__D0; __G.rain=0; __G.outage=0"); time.sleep(0.2)
        # fallback: without the dog sheets the procedural dog is drawn again, no errors
        ev("(()=>{ const C=__B.AM().characters; window.__DS=[C.dog_v7, C.dog_b_v7]; delete C.dog_v7; delete C.dog_b_v7; window.__O._dog=null })()"); time.sleep(0.3)
        fb = ev("window.__O._dog"); a3, _ = dogcrop(); m3 = fg(a3)
        ok(fb is None and m3.sum() > 20, f'{tag}: fallback -> procedural dog ({m3.sum()} px, sheet draw {fb})')
        ev("(()=>{ const C=__B.AM().characters; C.dog_v7=window.__DS[0]; C.dog_b_v7=window.__DS[1]; })()")
        # no combat: the dog has no hitbox / is not an entity
        ok(ev("__G.sc.ents.every(e=>e.kind!=='dog')"), f'{tag}: dog is not an entity (no hitbox, no combat)')
        ok(ev("__G.p.hp===Infinity"), f'{tag}: hp Infinity')
        pg.close()
    b.close()
print('ERRORS', errs); print('FAILS', fails)
json.dump({'report': REP, 'errors': errs, 'fails': fails}, open(OUT + '/report.json', 'w'), indent=1)
finish(fails, errs)
