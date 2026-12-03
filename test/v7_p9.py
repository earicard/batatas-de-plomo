"""V7 Arcade Transformation Preview 9 "Arcade Polish": cinema asset paths (every shot / line background and speaker portrait,
intro + mayor calls) in P8 / P9 / P9-native; compact location tag for illustrated interiors (large banner elsewhere); npcSheets
hook; native-parallax build: region layers drawn only inside their district span, every district stack drawn, other
districts untouched. argv: none."""
import time, os, json
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
# Frozen P11 artifacts are committed; ignored dist previews are not available in a clean checkout.
COMPAT = h_build('releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_11.html'); NATIVE = os.environ.get('BDP_BUILD_NATIVE') or (COMPAT.replace('.html', '_Native_Parallax.html') if 'releases/' in COMPAT else COMPAT.replace('.html', '_native.html'))
from _harness import R, evidence; OUT = evidence('v7_p9_screens')   # generated evidence: ignored run folder, never the archived art/ folders
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
CINE_KEYS = """(()=>{ const keys=new Set();
  // every background named by the intro data and every speaker portrait (resolved from the running build's own tables)
  const C=__B.cineData(); for (const S of C.shots) { if (S.bg && S.bg[0]!=='@') keys.add(S.bg); for (const L of (S.lines||[])) if (L.bg) keys.add(L.bg); }
  for (const sp of Object.values(C.speakers)) if (sp.img) keys.add(sp.img);
  return [...keys].map(k=>[k, !!__B.assetImg(k)]) })()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    def boot(path, size=(1152, 648)):
        pg = b.new_page(viewport={'width': size[0], 'height': size[1]}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.goto('file://' + R + path); pg.wait_for_function("window.__G && __G.mode==='title'"); pg.evaluate("localStorage.removeItem('batatas_plomo_v1_v7preview')"); return pg
    # ---------- 1. cinema asset paths: P8 (baseline), P9, P9 native
    for path in (COMPAT, NATIVE):
        pg = boot(path); ev = pg.evaluate
        res = ev(CINE_KEYS); miss = [k for k, okk in res if not okk]
        ok(len(res) >= 13 and not miss, f'{os.path.basename(path)}: all {len(res)} intro backgrounds / line backgrounds / speaker portraits resolve under the engine keys (missing {miss})')
        if path.endswith('p9.html'): REP['cinema_keys'] = res
        # mayor call (post-mission phone call over the game) draws the mayor portrait asset
        ev("""(()=>{ window.__pd=0; const im=__B.assetImg('cinema/p_alcalde.png'), im2=__B.assetImg('cinema/p_secretaria.png'); const o=CanvasRenderingContext2D.prototype.drawImage;
          CanvasRenderingContext2D.prototype.drawImage=function(x,...a){ if((x===im||x===im2) && __G.cine) window.__pd++; return o.call(this,x,...a) } })()""")
        kb = pg.keyboard; kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.2)
        for _ in range(6):
            if ev("__G.mode") == 'play': break
            kb.press('Escape'); time.sleep(0.5)
        ev("__B.mayorCall()"); time.sleep(0.4)
        for _ in range(12):
            if ev("__G.mode") != 'cine': break
            kb.down('j'); time.sleep(0.05); kb.up('j'); time.sleep(0.5)
            if path.endswith('p9.html') and not os.path.exists(OUT + '/mayor_call.png') and ev("__G.mode") == 'cine': pg.screenshot(path=OUT + '/mayor_call.png')
        ok(ev("window.__pd") > 0, f'{os.path.basename(path)}: mayor / secretary portrait assets drawn in a mayor call ({ev("window.__pd")} draws)')
        pg.close()
    pg = boot('releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_8.html'); res = pg.evaluate(CINE_KEYS) if pg.evaluate("!!__B.cineData") else None
    REP['p8_note'] = 'P8 lacks the cineData hook; its keys were verified by test/v7_p8.py (portraits + V1.1 reveals drawn) and v7_p7.py (all intro beats)'; pg.close()
    # ---------- 2. location banners + npcSheets on P9
    pg = boot(COMPAT); ev = pg.evaluate; kb = pg.keyboard
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.2)
    for _ in range(6):
        if ev("__G.mode") == 'play': break
        kb.press('Escape'); time.sleep(0.5)
    def banner(scene, x):
        ev(f"__B.enterScene('{scene}', {x})"); time.sleep(0.15); ev("__G.ann=null"); time.sleep(0.35); pg.screenshot(path=f'{OUT}/banner_{scene}.png')
        return ev("[__G.distName, __G.distT>0, (__B.AM().backgrounds['%s']||[]).some(L=>L.id==='room'&&L.signage)]" % scene)
    for scene, signed in (('panaderia', True), ('gym', True), ('tasca', False), ('arepera', 'arepera' in expect('signed_rooms', COMPAT)), ('metro', False)):   # per-version fact (_harness.HISTORY): Arepera signed since P11
        n, on, sg = banner(scene, 100); ok(on and n and sg == signed, f'{scene}: location notification "{n}" shown, {"compact tag (painted sign)" if signed else "large banner"}')
        hud = ev("__G.sc.name"); ok(bool(hud), f'  {scene}: HUD keeps the location name ({hud})')
    ev("__B.enterScene('street', 1300)"); time.sleep(0.4); ev("__G.p.x=1300; __G.curDist=null"); time.sleep(0.4); pg.screenshot(path=f'{OUT}/banner_street_district.png')
    ok(ev("__G.distT>0 && !!__G.distName"), f'street district banner unchanged ({ev("__G.distName")})')
    ev("__B.enterScene('panaderia', 100)"); time.sleep(0.4)
    k0 = ev("__B.sheetKey(__G.sc.ents.find(e=>e.npcId==='panadero'))"); ns0 = ev("__B.AM().npcSheets || null"); ev("__B.AM().npcSheets={panadero:'choro'}"); k1 = ev("__B.sheetKey(__G.sc.ents.find(e=>e.npcId==='panadero'))"); ev("(o)=>{ if (o) __B.AM().npcSheets=o; else delete __B.AM().npcSheets }", ns0)
    ok(k0 in ('civ_staff', 'civ_panadero_v7') and k1 == 'choro_v7', f'npcSheets: a named NPC takes a mapped sheet as data ({k0} -> {k1} with a test mapping), removed afterwards')
    ok(ev("__G.p.hp === Infinity"), 'Ricardo hp Infinity'); pg.close()
    # ---------- 3. native build: region stacks inside their spans only
    pg = boot(NATIVE); ev = pg.evaluate; kb = pg.keyboard
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.2)
    for _ in range(6):
        if ev("__G.mode") == 'play': break
        kb.press('Escape'); time.sleep(0.5)
    ev("""(()=>{ window.__rl=[]; const L=__B.AM().backgrounds.street; const ims=L.map(x=>[x.id,__B.assetImg(x.image),x.region]); const o=CanvasRenderingContext2D.prototype.drawImage;
      CanvasRenderingContext2D.prototype.drawImage=function(im,...a){ if (a.length===8) { const c=ims.filter(x=>x[1]===im); if (c.length) { const x0=a[4], x1=a[4]+a[6];
        // identical images are embedded once (ENV_01 / ENV_03 share sky + Avila): the blit belongs to the candidate whose span contains it
        const own=c.find(([id,i2,reg])=>x0>=Math.round(reg[0]-__G.camX)-0.5 && x1<=Math.round(reg[1]-__G.camX)+0.5) || c[0];
        window.__rl.push([own[0],x0,x1,Math.round(own[2][0]-__G.camX),Math.round(own[2][1]-__G.camX)]); } } return o.call(this,im,...a) } })()""")
    for cam in (0, 1100, 1180, 2400, 2480, 3456):
        ev(f"__G.p.x={cam}+192; __G.camX={cam}"); time.sleep(1.0); ev("window.__rl=[]"); time.sleep(0.2); rl = ev("window.__rl.splice(0)")
        outside = [r for r in rl if r[1] < max(0, r[3]) - 0.5 or r[2] > min(384, r[4]) + 0.5]
        dists = sorted({r[0].split('_')[0] for r in rl}); c = ev("__G.camX")
        exp = sorted({p for p, x0 in (('env02', 0), ('env03', 1280), ('env01', 2560)) if x0 - c < 384 and x0 + 1280 - c > 0})
        ok(rl and not outside and dists == exp, f'native cam {c:.0f}: {len(rl)} layer blits, districts {dists} (expected {exp}), none outside its span {outside[:2]}')
        ids = {r[0] for r in rl}; ok(all(f'{d}_{l}' in ids for d in exp for l in ('sky', 'clouds', 'avila', 'skyline', 'street')), f'  every visible district draws its 5-layer stack')
        if cam in (1180, 2480): pg.screenshot(path=f'{OUT}/native_boundary_cam{cam}.png')
    ev("__G.day=0.95"); time.sleep(0.4); pg.screenshot(path=f'{OUT}/native_night.png'); ev("__G.day=0.5")
    ok(ev("__G.p.hp === Infinity"), 'native: Ricardo hp Infinity'); pg.close()
    ok(not errs, f'no console errors {errs[:3]}')
    b.close()
json.dump(REP, open(OUT + '/p9_report.json', 'w'), indent=1, ensure_ascii=False)
finish(fails, errs)
