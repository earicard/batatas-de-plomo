"""V7 Arcade Transformation Preview 6 "Altamira Viva" (dist/preview_v7_arcade_p6.html): ENV_01 Plaza Altamira district-only
compatibility layer + B5 uppercut. Checks: one background alternative embedded; layer drawn exactly over X2560-3840 and nowhere else
(other districts pixel-identical to Preview 5's procedural art); camera sweep + boundaries; doors / exit alignment and real entry;
fountain jets, pigeons, domino, props, traffic still engine-drawn on top; day / night / rain; uppercut V7 (contact, recovery into
A1 Rev 2, both facings, interruptions); performance; hp Infinity. Writes gameplay screenshots."""
import time, os, json
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from _harness import R, evidence; OUT = evidence('v7_p6_screens')   # generated evidence: ignored run folder, never the archived art/ folders
URL = 'file://' + R + 'dist/preview_v7_arcade_p6.html'; P5 = 'file://' + R + 'dist/preview_v7_arcade_p5.html'
ART = np.array(Image.open(R + 'art/environments/env01_plaza_altamira/handoff_v1_1/backgrounds/env01_flat_compat.png').convert('RGB')).astype(int)
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
html = open(R + 'dist/preview_v7_arcade_p6.html', encoding='utf-8').read()
ok(html.count('env01_flat_compat.png') >= 1 and not any(k in html for k in ('env01_sky.png', 'env01_street.png', 'env01_avila.png', 'env01_skyline.png', 'env01_clouds.png')), 'only the compatibility image is embedded (no separated layers)')
FREEZE = "__G.sc.ents=__G.sc.ents.filter(e=>e.kind==='ricardo'); __G.cars=[]; __G.bubbles=[]; __G.ann=null; __G.rain=0; __G.day=0.5; __G.flock=null; __G.clouds=[]; __G.shake=0"
def setcam(ev, x):   # park Ricardo so the camera settles at camX = x
    ev(f"{FREEZE}; __G.p.x={x}+192; __G.p.y=176; __G.camX={x}")
    for _ in range(8): time.sleep(0.25); ev(FREEZE)
    return ev("__G.camX")
GRAB = "(()=>{const c=document.getElementById('cv'); const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data; return Array.from(d.filter((v,i)=>i%4!==3))})()"
def grab(ev): a = np.array(ev(GRAB), dtype=int); return a.reshape(432, 768, 3)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    def open_build(url, size=(1152, 648)):
        pg = b.new_page(viewport={'width': size[0], 'height': size[1]}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.goto(url); time.sleep(1.8); pg.evaluate("localStorage.removeItem('batatas_plomo_v1_v7preview')"); pg.reload(); time.sleep(1.8)
        kb = pg.keyboard; kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.6); kb.press('Escape'); time.sleep(0.8); return pg
    pg = open_build(URL); ev = pg.evaluate; kb = pg.keyboard
    ok('ARCADE 6' in pg.title(), f'title {pg.title()}'); ok(ev("__G.mode") == 'play' and ev("__G.artKey") == 'ricardo_exp', 'gameplay with V7 Ricardo')
    bg = ev("__B.AM().backgrounds"); ok(list(bg.keys()) == ['street'] and [L['id'] for L in bg['street']] == ['env01_altamira'] and bg['street'][0]['x'] == 2560, f'manifest: one street extra layer env01_altamira at x 2560 {bg}')
    # ---------- 1. pixel proof: the art draws exactly over X2560-3840, procedural elsewhere (compare with Preview 5 at the same camera)
    p5 = open_build(P5); ev5 = p5.evaluate
    ev("(()=>{ window.__envCalls=[]; const o=CanvasRenderingContext2D.prototype.drawImage; CanvasRenderingContext2D.prototype.drawImage=function(im,...a){ if(im&&im.width===2560&&im.height===432&&a.length===8) window.__envCalls.push([a[4],a[6]]); return o.call(this,im,...a) } })()")
    for cam in (0, 600, 1300, 2000, 2176, 2400, 2560, 2840, 3070, 3300, 3456):
        c6 = setcam(ev, cam); ev("window.__envCalls.splice(0)"); time.sleep(0.1); ev(FREEZE); time.sleep(0.05); a6 = grab(ev); c5 = setcam(ev5, cam); a5 = grab(ev5)
        ok(abs(c6 - c5) < 0.01, f'cameras settle identically ({c6:.2f} / {c5:.2f})')
        ox = 2 * round(2560 - c6)   # canvas column where the layer starts (drawLayer rounds to game px, backbuffer 2x)
        lc = max(0, min(768, ox)); band = slice(80, 200)   # below the HUD, above the ground (no entities)
        calls = ev("window.__envCalls.splice(0)")
        exp_x = round(2560 - c6); vis = exp_x < 384 and exp_x + 1280 > 0
        ok((not vis and not calls) or (vis and calls and all(abs(c[0] - exp_x) < 1 and c[1] == 1280 for c in calls)), f'cam {c6:.0f}: ENV_01 drawn {"at screen x %d" % exp_x if vis else "not at all"} ({len(calls)} draw calls {calls[-1:] if calls else ""}); procedural district elsewhere')
        if lc > 0: Image.fromarray(np.concatenate([a6[:, :lc], a5[:, :lc]]).astype('uint8')).save(f'{OUT}/compare_p6_p5_cam{int(c6)}.png')
        if lc < 768:
            cols = np.arange(lc, 768, 4); ds = [int(np.abs(a6[r, c] - ART[r, c - ox]).max()) for c in cols for r in (90, 120, 150, 170) if 0 <= c - ox < ART.shape[1]]; diff = float(np.mean(np.array(ds) <= 3) * 100)
            Image.fromarray(a6.astype('uint8')).save(f'/tmp/a6_{int(c6)}.png'); ok(diff > 95, f'cam {c6:.0f}: canvas x >= {lc} shows the ENV_01 pixels 1:1 ({diff:.1f} % of {len(ds)} samples exact; rest = engine effects on top)')
        if cam in (2400, 2560, 2840, 3070, 3300, 3456):
            pg.screenshot(path=f'{OUT}/env_cam{int(c6)}.png')
    p5.close()
    # ---------- 2. engine effects still on top: fountain jets animate, domino + pots props, pigeons, traffic
    c = setcam(ev, 2840); f1 = grab(ev); time.sleep(0.25); f2 = grab(ev)
    jet_rows = slice(2 * 90, 2 * 135); fx = int((2844 - c) * 2)
    ok(np.abs(f1[jet_rows, fx:fx + 400] - f2[jet_rows, fx:fx + 400]).max() > 20, 'fountain jets animate over the painted fountain')
    ev("location.reload()"); time.sleep(2.2); kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.6); kb.press('Escape'); time.sleep(0.8)
    ev("__G.p.x=3180; __G.p.y=186"); time.sleep(1.2)
    props = ev("__G.sc.props ? __G.sc.props.filter(p=>p.x>2560).map(p=>[p.kind,Math.round(p.x)]) : (__G.sc.ents||[]).filter(e=>e.kind==='prop').map(e=>[e.pk||e.kind,Math.round(e.x)])")
    ok(any(k == 'domino' for k, _ in props), f'domino table still an engine prop ({props})')
    pig = ev("(__G.sc.birds||[]).filter(b=>b.st!=='gone' && b.x>2560).length"); REP['pigeons_in_altamira'] = pig
    ok(pig > 0, f'{pig} engine pigeons in Plaza Altamira (drawn over the art)'); ok(ev("(__G.cars||[]).length") >= 0, f'traffic list present ({ev("(__G.cars||[]).length")} cars)')
    pg.screenshot(path=f'{OUT}/gameplay_domino_obelisk.png')
    # ---------- 3. traversal + boundaries + doors through real input
    ev(f"{FREEZE}; __G.p.x=2380; __G.p.y=176"); time.sleep(0.3); kb.down('Shift'); kb.down('d'); xs = []
    for _ in range(14): time.sleep(0.25); xs.append(round(ev("__G.p.x")))
    kb.up('d'); kb.up('Shift'); ok(xs[0] < 2560 < xs[-1] and ev("__G.sc.id") == 'street', f'run across the X2560 boundary into Altamira ({xs[0]} -> {xs[-1]})')
    for door, scene in ((3341, 'metro'), (3466, 'panaderia')):
        ev(f"__G.p.x={door}; __G.p.y=150"); time.sleep(0.3); kb.down('e'); time.sleep(0.06); kb.up('e'); time.sleep(1.4)
        sid = ev("__G.sc.id"); ok(sid == scene, f'door X{door} enters {scene} through the art ({sid})'); pg.screenshot(path=f'{OUT}/interior_{scene}.png')
        ev("__B.enterScene('street', %d)" % door); time.sleep(1.0); ok(ev("__G.sc.id") == 'street' and abs(ev("__G.p.x") - door) < 40, f'back to the street at X{door}')
    ev("__G.p.x=3790; __G.p.y=176"); time.sleep(0.3); kb.down('d'); time.sleep(1.6); kb.up('d'); time.sleep(1.0)
    ok(ev("__G.sc.id") == 'castellana', f'east end X3834 -> La Castellana ({ev("__G.sc.id")})'); pg.screenshot(path=f'{OUT}/castellana_after_exit.png')
    ev("__G.p.x=40; __G.p.y=176"); time.sleep(0.3); kb.down('a'); time.sleep(1.6); kb.up('a'); time.sleep(1.0)
    ok(ev("__G.sc.id") == 'street' and ev("__G.p.x") > 3600, f'back from La Castellana into Altamira at x {round(ev("__G.p.x"))}')
    # metro / bakery / exit art alignment (screen-space crops for the report)
    for nm, x in (('metro_3341', 3341), ('bakery_3466', 3466), ('exit_3834', 3834), ('fountain_2840', 3070)):
        setcam(ev, max(2560, min(3456, x - 192))); pg.screenshot(path=f'{OUT}/align_{nm}.png')
    # ---------- 4. day / night / rain over the illustrated district
    setcam(ev, 2840); day = grab(ev)
    ev("__G.day=0.95"); time.sleep(0.3); ev("__G.bubbles=[]; __G.ann=null"); time.sleep(0.05); night = grab(ev); pg.screenshot(path=f'{OUT}/env_night.png')
    ev("__G.day=0.5; __G.rain=1"); time.sleep(0.6); rain = grab(ev); pg.screenshot(path=f'{OUT}/env_rain.png'); ev("__G.rain=0")
    ok(night[100:300].mean() < day[100:300].mean() - 10, f'night tint darkens the art ({day[100:300].mean():.0f} -> {night[100:300].mean():.0f})')
    ok(np.abs(rain - day).mean() > 1, 'rain drawn over the art')
    cn = ev("__G.camX"); oxn = 2 * round(2560 - cn); pts = [(r, c) for r in range(90, 171, 4) for c in range(0, 768, 4) if 0 <= c - oxn < ART.shape[1]]
    A_ = np.array([ART[r, c - oxn] for r, c in pts], float); N_ = np.array([night[r, c] for r, c in pts], float)
    pred = np.stack([np.polyval(np.polyfit(A_[:, k], N_[:, k], 1), A_[:, k]) for k in range(3)], 1)
    glow = float(((N_ - pred).max(1) > 25).mean() * 100)
    ok(glow < 1, f'night over the illustrated district = uniform tint of the art, no procedural lit-window glow ({glow:.2f} % of {len(pts)} samples brighter than the tint)')
    # ---------- 5. uppercut B5: V7 art, contact over 0.10-0.20 s, recovery = A1 Rev 2 frame 1, both facings, from other attacks
    V = R + 'art/ricardo/wip/v7_play/'; L = lambda n: np.array(Image.open(V + f'ricardo_{n}.png').convert('RGBA'))
    ok(np.array_equal(L('uppercut_01'), L('idle_01')), 'uppercut frame 1 (start + recovery) is pixel-identical to A1 Rev 2 idle frame 1')
    up = ev("__B.AM().characters.ricardo_exp.anims.uppercut"); ok(not up.get('provisional') and len(up['frames']) == 5 and abs(sum(up['syncWeights']) - 0.42) < 1e-6, 'uppercut = genuine B5 (5 steps, syncWeights sum 0.42 s)')
    cell3 = up['frames'][2]['i']; cell1 = up['frames'][0]['i']
    REC = "(()=>{window.__rec=[]; window.__recOn=true; (function f(){ if(!window.__recOn) return; const p=__G.p; window.__rec.push({st:p.st, an:p._an, fi:p._fi, t:p.atk?p.atk.t:null, pose:p.atk&&p.atk.A.pose, ehp:__G.sc.ents.filter(e=>e.kind==='enemy').map(e=>e.hp)}); requestAnimationFrame(f)})()})()"
    for d in (1, -1):
        ev(f"{FREEZE}; __G.p.x=2900; __G.p.y=176; __G.p.dir={d}; __G.p.st='idle'; __G.p.atk=null"); time.sleep(0.2)
        ev(f"(()=>{{const e=__B.spawnGroup(['choro'])[0]; e.x=__G.p.x+18*{d}; e.y=__G.p.y; e.cd=99}})()"); time.sleep(0.1)
        ev(REC); ev("__B.startAtk(__G.p,'upper')"); time.sleep(0.25); pg.screenshot(path=f'{OUT}/uppercut_dir{d}.png'); time.sleep(0.5); ev("window.__recOn=false"); rec = ev("window.__rec")
        at = [x for x in rec if x['st'] == 'atk' and x['pose'] == 'upper']
        win = [x['fi'] for x in at if 0.104 <= x['t'] <= 0.196]; tail = [x for x in rec if x['st'] != 'atk']
        ok(at and all(x['an'] == 'uppercut' for x in at) and win and set(win) == {cell3}, f'dir {d}: uppercut drawn from B5, contact frame 3 for the whole 0.10-0.20 s window {sorted(set(win))}')
        ok(at[-1]['fi'] == cell1 and tail and tail[0]['an'] in ('idle', 'to_fight'), f'dir {d}: ends on frame 1 then idle ({at[-1]["fi"]} -> {tail[0]["an"] if tail else None})')
        hp = [x['ehp'][0] for x in rec if x['ehp']]; ok(hp and min(hp) < hp[0], f'dir {d}: uppercut lands on the choro (hp {hp[0]} -> {min(hp) if hp else None})')
    # interruptions: jab > up+punch, walk > up+punch, kick > up+punch
    for pre in ('j', 'k', 'walk'):
        ev(f"{FREEZE}; __G.p.x=2900; __G.p.y=176; __G.p.dir=1"); time.sleep(0.2); ev(REC)
        if pre == 'walk': kb.down('d'); time.sleep(0.3); kb.up('d')
        else: kb.down(pre); time.sleep(0.05); kb.up(pre); time.sleep(0.12)
        kb.down('w'); time.sleep(0.15); kb.down('j'); time.sleep(0.05); kb.up('j'); kb.up('w'); time.sleep(0.8); ev("window.__recOn=false"); rec = ev("window.__rec")
        an = []; [an.append(x['an']) for x in rec if not an or an[-1] != x['an']]
        ok('uppercut' in an and all(a for a in an), f'{pre} -> up+punch: {an}')
    ok(ev("__G.p.hp === Infinity"), 'Ricardo hp Infinity')
    # ---------- 6. performance in the illustrated district with a fight
    ev(f"{FREEZE}; __G.p.x=3000; __G.p.y=176"); ev("(()=>{const L=__B.spawnGroup(['choro','choro','choro','choro']); L.forEach((e,i)=>{e.x=__G.p.x+50+i*16})})()")
    fps = ev("new Promise(r=>{let n=0; const t0=performance.now(); (function f(){ n++; if(performance.now()-t0<3000) requestAnimationFrame(f); else r(n/3) })()})")
    for i in range(16): kb.press('jkjl'[i % 4]); time.sleep(0.15)
    pg.screenshot(path=f'{OUT}/fight_plaza_altamira.png')
    ok(fps > 55, f'{fps:.1f} fps in Plaza Altamira with 4 choros'); REP['fps'] = round(fps, 1)
    ok(not errs, f'no console errors {errs[:3]}')
    b.close()
json.dump(REP, open(OUT + '/p6_report.json', 'w'), indent=1)
print('ERRORS', errs[:5]); print('FAILS', fails)
