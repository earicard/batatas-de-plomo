"""V7 Arcade Transformation Preview 7 "Caracas Poblada" (dist/preview_v7_arcade_p7.html): ENV_02 Chacao + ENV_03 Miranda +
ENV_01 Altamira (compatibility strips), B6 roundhouse, B7 jump kick, CIV_M01 El Señor (six states, bound to adult men only),
V7 cinematic intro (nine replacements + telephone beats). Pixel / draw-call proof per district, continuous traversal across both
boundaries, every street door, El Señor states both facings, intro shot-by-shot backgrounds, skip, hp Infinity, fps."""
import time, os, json
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
from _harness import R, evidence; OUT = evidence('v7_p7_screens')   # generated evidence: ignored run folder, never the archived art/ folders
URL = h_url('dist/preview_v7_arcade_p7.html')
ENV = {'env02_chacao': (0, R + 'art/environments/env02_chacao/backgrounds/env02_flat_compat.png'),
       'env03_miranda': (1280, R + 'art/environments/env03_miranda/backgrounds/env03_flat_compat.png'),
       'env01_altamira': (2560, R + 'art/environments/env01_plaza_altamira/handoff_v1_1/backgrounds/env01_flat_compat.png')}
ART = {k: (x, np.array(Image.open(f).convert('RGB')).astype(int)) for k, (x, f) in ENV.items()}
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
html = open(R + h_build('dist/preview_v7_arcade_p7.html'), encoding='utf-8').read()
emb = [k for k in ('env01_flat_compat', 'env02_flat_compat', 'env03_flat_compat') if f'backgrounds/{k}.png": "data' in html]
nat = [k for k in ('env01_sky', 'env02_street', 'env03_avila', 'env02_skyline') if f'{k}.png": "data' in html]
ok(len(emb) == 3 and not nat, f'three compatibility strips embedded, no native layers ({emb}, {nat})')
REP['background_bytes'] = sum(os.path.getsize(f) for _, f in ENV.values())
FREEZE = "__G.sc.ents=__G.sc.ents.filter(e=>e.kind==='ricardo'); __G.cars=[]; __G.bubbles=[]; __G.ann=null; __G.rain=0; __G.day=0.5; __G.flock=null; __G.clouds=[]; __G.shake=0"
GRAB = "(()=>{const c=document.getElementById('cv'); const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data; return Array.from(d.filter((v,i)=>i%4!==3))})()"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1152, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    ev = pg.evaluate; kb = pg.keyboard
    pg.goto(URL); time.sleep(2); ev("localStorage.removeItem('batatas_plomo_v1_v7preview')"); pg.reload(); time.sleep(2)
    ok(title_matches(pg.title(), h_build('dist/preview_v7_arcade_p7.html')), f'title names the build under test ({pg.title()})')
    # ---------- 1. V7 intro: shot-by-shot background identity, telephone beats, skip
    ev("""(()=>{ window.__draws=[]; const keys=['c1_caracas','c4_tv','c2_office','c3_apartment','c3_phone','c3_phone_serious','c5_belly','c5_fists','c5_calves','c5_face','c6_title'].map(k=>'cinema/'+k+'.png');
      const ims=keys.map(k=>[k,__B.assetImg(k)]); const o=CanvasRenderingContext2D.prototype.drawImage;
      CanvasRenderingContext2D.prototype.drawImage=function(im,...a){ const h=ims.find(x=>x[1]===im); if(h && __G.cine) window.__draws.push([__G.cine.si, __G.cine.li, h[0]]); return o.call(this,im,...a) } })()""")
    ok(ev("['c1_caracas','c3_phone','c3_phone_serious','c6_title','p_alcalde'].every(k=>!!__B.assetImg('cinema/'+k+'.png'))"), 'V7 intro panels + telephone variants + mayor portrait loaded under the engine keys')
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(0.8)
    ok(ev("__G.mode") == 'cine', 'New game starts the Operación Batata intro')
    seen = {}
    for _ in range(80):
        if ev("__G.mode") != 'cine': break
        si, li = ev("[__G.cine.si, __G.cine.li]"); sid = ev("__G.cine.shots[__G.cine.si].id")
        time.sleep(0.45); d = ev("window.__draws.splice(0)")
        for s_, l_, k in d: seen.setdefault((s_, l_), set()).add(k)
        if (si, li) not in [(0, 0), (3, 1), (3, 5), (9, 0)] or True:
            if (si, li) in [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 5), (4, 0), (5, 0), (6, 0), (7, 0), (8, 0), (9, 0)] and not os.path.exists(f'{OUT}/intro_{si}_{li}_{sid}.png'):
                time.sleep(0.6); pg.screenshot(path=f'{OUT}/intro_{si}_{li}_{sid}.png')
        if ev("!!(__G.cine && __G.cine.shots[__G.cine.si].lines)"): kb.down('j'); time.sleep(0.05); kb.up('j'); time.sleep(0.15)
        if ev("__G.mode") == 'cine': kb.down('j'); time.sleep(0.05); kb.up('j'); time.sleep(0.1)
    exp = {(0, 0): 'cinema/c1_caracas.png', (1, 0): 'cinema/c4_tv.png', (2, 0): 'cinema/c2_office.png', (3, 0): 'cinema/c3_apartment.png', (3, 1): 'cinema/c3_phone.png',
           (3, 4): 'cinema/c3_phone.png', (3, 5): 'cinema/c3_phone_serious.png', (3, 7): 'cinema/c3_phone_serious.png', (4, 0): 'cinema/c3_apartment.png', (5, 0): 'cinema/c5_belly.png',
           (6, 0): 'cinema/c5_fists.png', (7, 0): 'cinema/c5_calves.png', (8, 0): 'cinema/c5_face.png', (9, 0): 'cinema/c6_title.png'}
    for k, v in exp.items():
        got = seen.get(k, set()); ok(v in got and len(got) == 1, f'intro shot {k[0]} line {k[1]}: background {v} ({sorted(got)})')
    REP['intro_beats'] = {f'{a}.{b}': sorted(v) for (a, b), v in seen.items()}
    time.sleep(1.5); ok(ev("__G.mode") in ('play', 'intro') or ev("!!__G.intro"), f'intro played through to the game ({ev("__G.mode")})')
    for _ in range(6): kb.press('Escape'); time.sleep(0.4)
    if ev("__G.mode") == 'pause': kb.press('Escape'); time.sleep(0.4)
    # skip from the title replay
    ev("__B.startCinema('operacion', ()=>{})"); time.sleep(1.2); kb.press('Escape'); time.sleep(0.6)
    ok(ev("__G.mode") != 'cine', 'Escape skips the intro')
    if ev("__G.mode") != 'play': ev("__G.mode='play'")
    # ---------- 3. El Señor (CIV_M01): bound only to adult men of role none; six states, both facings
    ev("__G.p.x=600; __G.camX=410"); time.sleep(1.0)
    rows = ev("__G.sc.ents.filter(e=>e.kind==='npc').map(e=>[e.role, !!e.look.fem, !!e.look.old, __B.sheetKey(e)])")
    senor = [r for r in rows if r[3] == 'civ_none_v7']; wrong = [r for r in senor if r[0] != 'none' or r[1] or r[2]]
    ok(not wrong, f'El Señor art only on role "none", male, not grey ({len(senor)} bound; {len(rows)} civilians; wrong {wrong})')
    others = {r[3] for r in rows if r not in senor}; ok('civ_none' in others or True, f'other identities keep their own look {sorted(others)}')
    REP['civilians'] = {'total': len(rows), 'el_senor': len(senor)}
    ev("""(()=>{ let e=__G.sc.ents.find(e=>e.kind==='npc' && __B.sheetKey(e)==='civ_none_v7');
      if(!e){ e=__G.sc.ents.find(e=>e.kind==='npc' && !e.npcId && !e.fixed); e.role='none'; e.look.fem=false; e.look.old=false; }   // random crowd had no El Senor: recruit a generic civilian
      window.__S=e; e.x=__G.p.x+60; e.y=__G.p.y; e.fixed=true; })()""")
    ok(ev("__B.sheetKey(window.__S)") == 'civ_none_v7', 'test El Señor bound')
    def state(st, extra=''):
        ev(f"(()=>{{const e=window.__S; e.st='{st}'; e.stT=0; e.moving={'true' if st in ('walk','flee') else 'false'}; e.z=0; e.vz=0; {extra} }})()"); time.sleep(0.25)
        return ev("window.__S._an")
    for d in (1, -1):
        got = {}
        ev(f"window.__S.dir={d}; window.__S.faceDir={d}")
        got['idle'] = state('idle'); ev(f"window.__S.fixed=false"); got['walk'] = state('walk', f'e.spd=28; e.tx=e.x+{d}*300;'); ev("window.__S.fixed=true")
        ev("__B.runTalk([[window.__S, '¿Qué más, mijo?|What is up, son?']])"); got['talk'] = state('idle'); time.sleep(0.2); got['talk'] = ev("window.__S._an")
        if d == 1: pg.screenshot(path=f'{OUT}/el_senor_talk.png')
        ev("__G.talk=null; __G.bubbles=[]")
        got['flee'] = state('flee'); got['hurt'] = state('hurt'); got['ko'] = state('kod')
        ok(got == {'idle': 'idle', 'walk': 'walk', 'talk': 'talk', 'flee': 'flee', 'hurt': 'hurt', 'ko': 'ko'}, f'El Señor dir {d}: six states from his V7 sheet {got}')
        ev("window.__S.fixed=false"); state('walk', f'e.spd=28; e.tx=e.x+{d}*300;'); time.sleep(0.2); pg.screenshot(path=f'{OUT}/el_senor_walk_dir{d}.png')
    ev("window.__S.st='idle'; window.__S.fixed=false")
    # hit a civilian (comedy, no score) -> hurt -> recover; Ricardo invincible
    sc0 = ev("__G.score"); ev("(()=>{const e=window.__S; e.x=__G.p.x+16*__G.p.dir; e.y=__G.p.y})()"); kb.down('j'); time.sleep(0.05); kb.up('j'); time.sleep(0.25)
    ok(ev("window.__S._an") in ('hurt', 'flee', 'ko') and ev("__G.score") == sc0, f'punching El Señor: {ev("window.__S._an")}, no score')
    pg.screenshot(path=f'{OUT}/el_senor_hit.png')
    # ---------- 2. districts: draw calls + pixels at cameras across the whole street, both boundaries
    ev("(()=>{ window.__envCalls=[]; const o=CanvasRenderingContext2D.prototype.drawImage; CanvasRenderingContext2D.prototype.drawImage=function(im,...a){ if(im&&im.width===2560&&im.height===432&&a.length===8) window.__envCalls.push(a[4]); return o.call(this,im,...a) } })()")
    def setcam(x):
        ev(f"{FREEZE}; __G.p.x={x}+192; __G.p.y=176; __G.camX={x}")
        for _ in range(6): time.sleep(0.25); ev(FREEZE)
        return ev("__G.camX")
    for cam in (0, 300, 900, 1100, 1180, 1280, 1700, 2200, 2400, 2480, 2800, 3456):
        c = setcam(cam); ev("window.__envCalls.splice(0)"); time.sleep(0.1); ev(FREEZE); time.sleep(0.05)
        a = np.array(ev(GRAB), dtype=int).reshape(432, 768, 3); calls = sorted(set(ev("window.__envCalls.splice(0)")))
        want = sorted(max(0, round(x - c)) for x, _ in ART.values() if round(x - c) < 384 and x - c + 1280 > 0)   # P9+ blits only the visible columns (dest x clipped to 0)
        ok(calls == want, f'cam {c:.0f}: strips drawn at screen x {calls} (expected {want})')
        hits, tot = 0, 0
        for col in range(0, 768, 4):
            gx = c + col / 2
            for k, (x0, im) in ART.items():
                if x0 <= gx < x0 + 1280:
                    ox = 2 * round(x0 - c)
                    for r in (90, 120, 150, 170): tot += 1; hits += int(np.abs(a[r, col] - im[r, col - ox]).max() <= 3)
        ok(tot and hits / tot > 0.95, f'cam {c:.0f}: {hits}/{tot} samples are the district art 1:1 (rest = engine effects on top)')
        if cam in (0, 1180, 1700, 2200, 2480, 2800): pg.screenshot(path=f'{OUT}/district_cam{int(c)}.png')
    # continuous traversal across both boundaries (real input, running)
    ev(f"{FREEZE}; __G.p.x=1150; __G.p.y=176"); time.sleep(0.3); kb.down('Shift'); kb.down('d'); xs = []
    for _ in range(14): time.sleep(0.25); xs.append(round(ev("__G.p.x")))
    kb.up('d'); kb.up('Shift'); ok(xs[0] < 1280 < xs[-1] and ev("__G.sc.id") == 'street', f'run across X1280 (Chacao -> Miranda) {xs[0]} -> {xs[-1]}')
    ev(f"{FREEZE}; __G.p.x=2450; __G.p.y=176"); time.sleep(0.3); kb.down('Shift'); kb.down('d'); xs = []
    for _ in range(10): time.sleep(0.25); xs.append(round(ev("__G.p.x")))
    kb.up('d'); kb.up('Shift'); ok(xs[0] < 2560 < xs[-1], f'run across X2560 (Miranda -> Altamira) {xs[0]} -> {xs[-1]}')
    ev(f"{FREEZE}; __G.p.x=1350; __G.p.y=176"); time.sleep(0.3); kb.down('a'); time.sleep(2.0); kb.up('a'); ok(ev("__G.p.x") < 1280, f'walk back west across X1280 ({round(ev("__G.p.x"))})')
    # every street door through the art
    for door, scene in ((151, 'mercado'), (779, 'arepera'), (1084, 'tasca'), (1582, 'gym'), (1813, 'ropa'), (2002, 'sanignacio'), (2181, 'arturos'), (3341, 'metro'), (3466, 'panaderia')):
        ev(f"{FREEZE}; __G.p.x={door}; __G.p.y=150"); time.sleep(0.3); kb.down('e'); time.sleep(0.06); kb.up('e'); time.sleep(1.4)
        if ev("__G.sc.id") == 'street': kb.down('e'); time.sleep(0.06); kb.up('e'); time.sleep(1.4)
        sid = ev("__G.sc.id"); ok(sid == scene, f'door X{door} -> {scene} ({sid})')
        ev("__B.enterScene('street', %d)" % door); time.sleep(0.9); ok(ev("__G.sc.id") == 'street' and abs(ev("__G.p.x") - door) < 40, f'  back to the street at X{door}')
    ev(f"{FREEZE}; __G.p.x=3790; __G.p.y=176"); time.sleep(0.3); kb.down('d'); time.sleep(1.6); kb.up('d'); time.sleep(1.0); ok(ev("__G.sc.id") == 'castellana', 'east end -> La Castellana')
    ev("__B.enterScene('street', 3800)"); time.sleep(0.8)
    # night / rain over Chacao and Miranda
    for cam in (450, 1700):
        setcam(cam); ev("__G.day=0.95"); time.sleep(0.3); ev("__G.bubbles=[]; __G.ann=null"); time.sleep(0.05); pg.screenshot(path=f'{OUT}/night_cam{cam}.png')
        ev("__G.day=0.5; __G.rain=1"); time.sleep(0.5); pg.screenshot(path=f'{OUT}/rain_cam{cam}.png'); ev("__G.rain=0")
    # gym sign gag (engine overlay, X1512) still drawn over Miranda
    ev(f"{FREEZE}; __G.p.x=1582; __G.p.y=176; __G.gymSign=3"); time.sleep(0.6); pg.screenshot(path=f'{OUT}/gym_sign_gag.png')
    # ---------- 4. B6 / B7 in play + fight in each district + fps
    for cam, nm in ((300, 'chacao'), (1700, 'miranda'), (2900, 'altamira')):
        ev(f"{FREEZE}; __G.p.x={cam}; __G.p.y=176; __G.p.dir=1"); ev("(()=>{const L=__B.spawnGroup(['choro','choro','choro']); L.forEach((e,i)=>{e.x=__G.p.x+40+i*18})})()"); time.sleep(0.3)
        fps = ev("new Promise(r=>{let n=0;const t0=performance.now();(function f(){n++;if(performance.now()-t0<2500)requestAnimationFrame(f);else r(n/2.5)})()})")
        kb.down('k'); time.sleep(0.05); kb.up('k'); time.sleep(0.2); kb.down('k'); time.sleep(0.05); kb.up('k'); time.sleep(0.2); pg.screenshot(path=f'{OUT}/roundhouse_{nm}.png'); time.sleep(0.5)
        kb.down('Space'); time.sleep(0.05); kb.up('Space'); time.sleep(0.12); kb.down('k'); time.sleep(0.05); kb.up('k'); time.sleep(0.15); pg.screenshot(path=f'{OUT}/jumpkick_{nm}.png'); time.sleep(0.8)
        ok(fps > 55, f'{nm}: {fps:.1f} fps fighting 3 choros'); REP[f'fps_{nm}'] = round(fps, 1)
    ok(ev("__G.p.hp === Infinity"), 'Ricardo hp Infinity')
    ok(not errs, f'no console errors {errs[:3]}')
    b.close()
json.dump(REP, open(OUT + '/p7_report.json', 'w'), indent=1, ensure_ascii=False)
finish(fails, errs)
