"""Preview 11 "Caracas Viva Integration" (HQ Sync V5.4 P0): B1 Jab Rev2 + B2 Cross Rev2 (art only), ENV_06 Arepera room
(V1.0 base validation build + V1.1 active), ENV_04 bakery door V1.1.

usage: python3 test/v7_p11.py [build ...]   (default: frozen P11 compat + native; the eval build
       dist/preview_v7_arcade_p11_arepera_v10_eval.html runs the room / mission part only)
Reference build for the mechanics differential: frozen P10.1 (B1/B2 v1)."""
import time, os, sys, json, glob
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
from _harness import R, evidence; OUT = evidence('v7_p11_screens')   # generated evidence: ignored run folder, never the archived art/ folders
BUILDS = sys.argv[1:] or ([os.environ['BDP_BUILD']] if os.environ.get('BDP_BUILD') else None) or ['releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_11.html', 'releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_11_Native_Parallax.html']
REF = 'releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_10_1.html'
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
DATAURL = "(()=>{__B.renderPlay(); return __B.backbuffer().toDataURL('image/png')})()"
def save_bb(ev, path):
    import base64; d = ev(DATAURL); open(path, 'wb').write(base64.b64decode(d.split(',')[1]))

# ---------------------------------------------------------------- A. offline: delivered cells are used byte-exact
SRC = {'punch': R + 'art/ricardo/sources/b1_jab_rev2/frames_176x168/ricardo_punch_%02d.png', 'cross': R + 'art/ricardo/sources/b2_cross_rev2/frames_176x168/ricardo_cross_%02d.png'}
SEQ = {'punch': [1, 2, 3, 2, 1], 'cross': [1, 2, 3, 4, 1]}
for tag in ('v7_arcade_p11', 'v7_arcade_p11_native'):
    mf = R + f'assets/preview/{tag}/manifest.json'
    if not os.path.exists(mf): continue
    M = json.load(open(mf)); r = M['characters']['ricardo_exp']; sh = np.array(Image.open(R + f'assets/preview/{tag}/' + os.path.basename(r['image'])).convert('RGBA'))
    cols = sh.shape[1] // 176
    def cell(i): return sh[(i // cols) * 168:(i // cols + 1) * 168, (i % cols) * 176:(i % cols + 1) * 176]
    for an in ('punch', 'cross'):
        fr = [f['i'] for f in r['anims'][an]['frames']]
        same = all((cell(i) == np.array(Image.open(SRC[an] % s).convert('RGBA'))).all() for i, s in zip(fr, SEQ[an]))
        ok(same and r['anims'][an]['contact'] == [2, 2] and len(fr) == 5, f'{tag}: {an} = Rev2 cells byte-exact in sequence {SEQ[an]}, contact [2,2]')
        c = cell(fr[2])[..., 3] > 0; ys, xs = np.nonzero(c[:150]); tipx = xs.max(); tipy = ys[xs >= tipx - 3]
        REP.setdefault('contact_tip', {})[an] = {'reach_px': round((tipx + 1 - 80) / 2, 1), 'height_above_ground': [round((160 - tipy.max()) / 2, 1), round((160 - tipy.min()) / 2, 1)]}
    w = r['anims']['weapon']; ok(w.get('aliasOf') == 'crossv1' and len(w['frames']) == 5, f'{tag}: provisional weapon swing still uses the archived B2 v1 cross cells with their measured grips')
    BG = M['backgrounds']; ok(BG['arepera'][0]['image'].endswith('env06_arepera_room_v1_1.png') and BG['panaderia'][0]['image'].endswith('env04_panaderia_room_v1_1.png'), f'{tag}: active rooms = ENV_06 V1.1, ENV_04 V1.1')
    emb = [os.path.basename(x) for x in glob.glob(R + f'assets/preview/{tag}/backgrounds/*.png')]
    ok('env06_arepera_room.png' not in emb and 'env04_panaderia_room.png' not in emb, f'{tag}: V1.0 room images archived, not embedded ({len(emb)} background PNGs)')
print('contact tips (logical px):', REP.get('contact_tip'))

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    def boot(path):
        pg = b.new_page(viewport={'width': 1152, 'height': 648}); pg.on('pageerror', lambda e: errs.append(path + ': ' + str(e))); pg.on('console', lambda m: errs.append(path + ': ' + m.text) if m.type == 'error' else None)
        pg.goto('file://' + R + path, timeout=180000); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000)
        pg.evaluate("localStorage.removeItem('batatas_plomo_v1_v7preview')"); kb = pg.keyboard
        kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.0)
        for _ in range(8):
            if pg.evaluate("__G.mode") == 'play': break
            if pg.evaluate("__G.mode") == 'cine': kb.press('Escape')
            kb.press('Enter'); time.sleep(0.6)
        if pg.evaluate("__G.mode") != 'play': pg.evaluate("__G.mode='play'")
        pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>{e.dead=true})"); return pg
    PIN = """(dx)=>{ const L=__B.spawnGroup(['choro']); const e=L[0]; e.x=__G.p.x+dx; e.y=__G.p.y; e.cd=99; e.hp=999; e.maxhp=999; const X=e.x, Y=e.y;
        clearInterval(window.__pin); window.__pin=setInterval(()=>{ e.x=X; e.y=Y; e.vx=0; e.vz=0; e.z=0; e.cd=99; if(['hurt','fall','down','ko','kod','getup','dizzy'].includes(e.st)){ e.st='idle'; e.stT=0 } }, 16); return 1 }"""
    CLEAR = "(d)=>{ clearInterval(window.__pin); __G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.bubbles=[]; __G.ann=null; const p=__G.p; p.x=2900; p.y=176; p.z=0; p.vz=0; p.vx=0; p.dir=d; p.st='idle'; p.atk=null; p.weapon=null; __G.camX=2900-190; __G.freeze=0 }"
    REC = """(()=>{window.__rec=[]; window.__recOn=true; (function f(){ if(!window.__recOn) return; const p=__G.p;
        window.__rec.push({st:p.st, an:p._an, fi:p._fi, t:p.atk?+p.atk.t.toFixed(4):null, k:p.atk&&p.atk.k, fz:+(__G.freeze||0).toFixed(3), ehp:__G.sc.ents.filter(e=>e.kind==='enemy').map(e=>e.hp)}); requestAnimationFrame(f); })(); })()"""
    FRAMES = "(n)=>new Promise(r=>{ let k=0; (function f(){ if(++k>n) r(1); else requestAnimationFrame(f); })(); })"
    def mech(pg, ref=False):
        """attack mechanics trace: hit / miss at distances, damage, chain + interruption timelines (compared P11 vs P10.1)"""
        ev = pg.evaluate; out = {}
        for atk in ('jab', 'cross'):
            for d in (1, -1):
                for dx in (2, 10, 20, 24, 26, 27, 28, 30, 34):
                    # waits on game state, not wall-clock sleeps: the loop caps dt at 50 ms, so under CPU load game time runs slower than real time
                    ev(CLEAR, d); ev(PIN, dx * d); ev(FRAMES, 3); ev(f"__B.startAtk(__G.p,'{atk}')")
                    pg.wait_for_function("!__G.p.atk && __G.p.st!=='atk'", timeout=15000); ev(FRAMES, 2)
                    out[f'{atk}/{d}/{dx}'] = ev("999 - (__G.sc.ents.find(e=>e.kind==='enemy')||{hp:999}).hp") > 0
        ev(CLEAR, 1); ev("clearInterval(window.__pin)")
        return out
    def chain_trace(pg, keys, d=1):
        ev = pg.evaluate; kb = pg.keyboard; ev(CLEAR, d); ev(PIN, 20 * d); time.sleep(0.15); ev("window.__recOn=false"); ev(REC)
        for k, w in keys: kb.press(k); time.sleep(w)
        time.sleep(0.8); ev("window.__recOn=false"); rec = ev("window.__rec"); ev("clearInterval(window.__pin)")
        seq = []
        for x in rec:
            if x['st'] == 'atk' and (not seq or seq[-1][0] != x['an']): seq.append([x['an'], x['ehp']])
        return [s[0] for s in seq], rec

    ref = None
    for path in BUILDS:
        tag = 'eval' if 'eval' in path else 'native' if 'native' in path else 'compat'; rep = REP.setdefault(tag, {})
        pg = boot(path); ev = pg.evaluate; kb = pg.keyboard
        ok(title_matches(pg.title(), path), f'{tag}: title names the build under test ({pg.title()})')
        if tag != 'eval':
            # ------------------------------------------------ B. jab / cross runtime
            sheet = ev("__B.AM().characters.ricardo_exp.anims")
            for atk, an, A in (('jab', 'punch', None), ('cross', 'cross', None)):
                A = ev(f"__B.ATK.{atk}"); fr = [f['i'] for f in sheet[an]['frames']]
                for d in (1, -1):
                    ev(CLEAR, d); ev(PIN, (A['r'][1] - 2) * d); time.sleep(0.15); ev("window.__recOn=false"); ev(REC); ev(f"__B.startAtk(__G.p,'{atk}')"); time.sleep(0.9); ev("window.__recOn=false")
                    rec = [x for x in ev("window.__rec") if x['st'] == 'atk']
                    inwin = [x for x in rec if x['t'] is not None and A['a'][0] + 0.004 <= x['t'] <= A['a'][1] - 0.004]
                    pre = [x for x in rec if x['t'] is not None and x['t'] < A['a'][0] - 0.004]; post = [x for x in rec if x['t'] is not None and x['t'] > A['a'][1] + 0.004]
                    ok(rec and all(x['an'] == an for x in rec), f'{tag} {atk} dir {d}: drawn from the V7 {an} animation ({len(rec)} frames)')
                    ok(inwin and all(x['fi'] == fr[2] for x in inwin), f'{tag} {atk} dir {d}: contact cell {fr[2]} on screen for the whole damage window {A["a"]} ({len(inwin)} frames, cells {sorted(set(x["fi"] for x in inwin))})')
                    ok(all(x['fi'] in fr[:2] for x in pre) and all(x['fi'] in fr[3:] or x['fi'] == fr[2] for x in post), f'{tag} {atk} dir {d}: wind-up cells before, recovery cells after (pre {sorted(set(x["fi"] for x in pre))}, post {sorted(set(x["fi"] for x in post))})')
                    fz = [x for x in rec if x['fz'] > 0]
                    ok(fz and all(x['fi'] == fr[2] for x in fz), f'{tag} {atk} dir {d}: hitstop holds the contact cell ({len(fz)} frozen frames)')
                    hit = rec[-1]['ehp'] and rec[-1]['ehp'][0] < 999
                    ok(hit, f'{tag} {atk} dir {d}: connects at {A["r"][1] - 2} px (damage {999 - (rec[-1]["ehp"] or [999])[0]})')
                    ok(ev("__G.p.st") == 'idle' and ev("__G.p._an") in ('idle', 'relaxed'), f'{tag} {atk} dir {d}: recovers to idle ({ev("__G.p._an")})')
                    # actual-size contact capture at the middle of the damage window (attack clock frozen with the hitstop timer,
                    # so the engine's own frame loop draws it) + hit flash (no dummy, Ricardo only)
                    sfx = "R" if d > 0 else "L"
                    ev(CLEAR, d); ev(PIN, (A['r'][1] - 2) * d); time.sleep(0.25); ev("clearInterval(window.__pin)")
                    ev(f"(()=>{{ __G.ann=null; __B.startAtk(__G.p,'{atk}'); __G.p.atk.t={(A['a'][0] + A['a'][1]) / 2}; __G.freeze=9 }})()"); time.sleep(0.2)
                    shown = ev("__G.p._fi"); save_bb(ev, f'{OUT}/{tag}_{atk}_contact_dir{sfx}.png')
                    ok(shown == fr[2], f'{tag} {atk} dir {d}: contact capture shows the contact cell ({shown})')
                    ev(CLEAR, d); time.sleep(0.1); ev(f"(()=>{{ __G.ann=null; __B.startAtk(__G.p,'{atk}'); __G.p.atk.t={(A['a'][0] + A['a'][1]) / 2}; __G.freeze=9; __G.p.flash=0.5 }})()"); time.sleep(0.2)
                    save_bb(ev, f'{OUT}/{tag}_{atk}_flash_dir{sfx}.png'); ev("__G.freeze=0; __G.p.flash=0; __G.p.atk=null; __G.p.st='idle'")
                    im = np.array(Image.open(f'{OUT}/{tag}_{atk}_flash_dir{sfx}.png').convert('RGB')).astype(int)
                    sx = int(ev("Math.round((__G.p.x-__G.camX)*2)")); wpx = int(((im[150:350, max(0, sx - 120):sx + 120] == 255).all(2)).sum())
                    ok(wpx > 1500, f'{tag} {atk} dir {d}: hit flash draws the Rev2 contact cell as a white silhouette ({wpx} px around Ricardo)')
            # chain J J J (real input) + interruption, compared with P10.1 (v1 art, same engine)
            if ref is None:
                rp = boot(REF); ref = {'mech': mech(rp)}
                for d in (1, -1):
                    ref[f'jjj{d}'] = chain_trace(rp, [('j', 0.12), ('j', 0.12), ('j', 0.12)], d)[0]
                    ref[f'jk{d}'] = chain_trace(rp, [('j', 0.15), ('k', 0.1)], d)[0]
                    ref[f'jwalk{d}'] = chain_trace(rp, [('j', 0.06), ('d' if d > 0 else 'a', 0.3)], d)[0]
                rp.close()
            m = mech(pg); diff = [k for k in m if m[k] != ref['mech'][k]]
            ok(not diff, f'{tag}: hit / miss at 2–34 px for jab and cross, both facings, identical to P10.1 ({sum(m.values())} hits of {len(m)}; diffs {diff})')
            rep['reach'] = {k: v for k, v in m.items()}
            for d in (1, -1):
                s, rec = chain_trace(pg, [('j', 0.12), ('j', 0.12), ('j', 0.12)], d)
                ok(s == ref[f'jjj{d}'] and s[:3] == ['punch', 'cross', 'slap'], f'{tag} J J J dir {d}: {s} (P10.1 {ref[f"jjj{d}"]})')
                s2 = chain_trace(pg, [('j', 0.15), ('k', 0.1)], d)[0]; ok(s2 == ref[f'jk{d}'], f'{tag} jab then K (interruption into kick) dir {d}: {s2} (P10.1 {ref[f"jk{d}"]})')
                s3 = chain_trace(pg, [('j', 0.06), ('d' if d > 0 else 'a', 0.3)], d)[0]; ok(s3 == ref[f'jwalk{d}'], f'{tag} jab then walk input dir {d}: {s3} (P10.1 {ref[f"jwalk{d}"]})')
            ok(ev("__G.p.hp===Infinity"), f'{tag}: hp Infinity after combat')
        # ------------------------------------------------ C. bakery door V1.1 (camera 0, exit X30 / Y152)
        if tag != 'eval':
            ev("__B.enterScene('street', 3466)"); time.sleep(0.8); ev("__G.p.x=3466; __G.p.y=__G.sc.top+8"); time.sleep(0.2); kb.press('e'); time.sleep(1.0)
            ok(ev("__G.sc.id") == 'panaderia', f'{tag}: walk-in entrance to the bakery (street X3466)')
            rep['bakery'] = ev("[__G.sc.w, __G.sc.exitX, Math.round(__G.camX), __G.sc.ents.filter(e=>e.npcId==='panadero').length]")
            ok(rep['bakery'][1] == 30 and rep['bakery'][2] == 0, f'{tag}: bakery exit X30, camera 0 ({rep["bakery"]})')
            ev("__G.p.x=60; __G.p.y=176"); time.sleep(0.3); pg.screenshot(path=f'{OUT}/{tag}_bakery_cam0.png')
            ev("__G.p.x=30; __G.p.y=152"); time.sleep(0.3); pg.screenshot(path=f'{OUT}/{tag}_bakery_threshold.png')
            lab = ev("(()=>{ const p=__G.p; const L=__B.interactables().filter(o=>Math.abs(o.x-p.x)<20 && Math.abs(o.y-p.y)<(o.ry||14)); return L.map(o=>o.label) })()")
            ok(any('SALIR' in l.upper() or 'EXIT' in l.upper() or 'CALLE' in l.upper() for l in lab), f'{tag}: bakery exit interaction at X30/Y152 ({lab})')
            kb.press('e'); time.sleep(1.0); ok(ev("__G.sc.id") == 'street' and abs(ev("__G.p.x") - 3466) < 2, f'{tag}: bakery exit returns to the street at X3466 ({ev("__G.sc.id")} {ev("__G.p.x|0")})')
        # ------------------------------------------------ D. Arepera (V1.0 eval build = base validation; P11 = V1.1)
        ev("__B.enterScene('street', 779)"); pg.wait_for_function("__G.sc.id==='street' && __G.mode==='play'", timeout=20000); time.sleep(0.3); ev("__G.p.x=779; __G.p.y=__G.sc.top+8"); time.sleep(0.2); kb.press('e')
        try: pg.wait_for_function("__G.sc.id==='arepera' && __G.mode==='play' && __G.sc.ents.some(e=>e.npcId==='carmen')", timeout=20000)   # scene fade completes (slow under CPU load)
        except Exception: pass
        time.sleep(0.3)
        ok(ev("__G.sc.id") == 'arepera', f'{tag}: walk-in entrance to the Arepera (street X779)')
        img = ev("__B.AM().backgrounds.arepera[0].image"); ok(ev(f"!!__B.assetImg('{img}')"), f'{tag}: arepera room image resolves in the embedded data ({img})')
        geo = ev("[__G.sc.w, __G.sc.exitX, __G.sc.top, __G.sc.bot, __G.sc.ents.filter(e=>e.npcId==='carmen').map(e=>e.x|0), __G.sc.ents.filter(e=>e.kind==='npc'&&e.role==='staff'&&e.npcId!=='carmen').map(e=>e.x|0), __G.sc.props.length, __G.sc.props.filter(p=>p.kind==='chair').length, __G.sc.props.filter(p=>p.drop==='sarten').length]")
        rep['arepera_geo'] = geo
        ok(geo[0] == 420 and geo[1] == 400 and geo[4] == [130] and 70 in geo[5] and geo[6] == 10 and geo[7] == 6 and geo[8] == 1, f'{tag}: room 420 wide, exit X400, Carmen X130, staff X70, 10 props, 6 chairs, sarten box ({geo})')
        # camera 0 -> 36 -> 0, walking
        cams = []; ev("__G.p.x=20; __G.p.y=176; __G.p.dir=1"); time.sleep(1.6); kb.down('d'); t0 = time.time()
        while ev("__G.p.x") < 405 and time.time() - t0 < 10: cams.append(ev("Math.round(__G.camX)")); time.sleep(0.05)
        kb.up('d'); cams_r = cams[:]; cams = []; kb.down('a'); t0 = time.time()
        while ev("__G.p.x") > 20 and time.time() - t0 < 10: cams.append(ev("Math.round(__G.camX)")); time.sleep(0.05)
        kb.up('a')
        ok(cams_r[0] <= 4 and max(cams_r) == 36 and cams_r == sorted(cams_r) and max(cams) == 36 and min(cams) == 0 and cams == sorted(cams, reverse=True), f'{tag}: camera scrolls 0 -> 36 -> 0 monotonically while walking (right {cams_r}, left {cams})')
        for cx, px in ((0, 60), (18, 186), (36, 400)):   # camera target = x - 192 + 24 (facing right)
            ev(f"__G.p.x={px}; __G.p.y=176; __G.p.dir=1"); time.sleep(1.4); cam = ev("Math.round(__G.camX)")
            ok(cam == cx, f'{tag}: camera X{cx} snapshot (camX {cam})'); pg.screenshot(path=f'{OUT}/{tag}_arepera_cam{cx:02d}.png')
        # chairs: each of the six can be picked up
        got = []; chairs = ev("__G.sc.props.filter(p=>p.kind==='chair').map(c=>[c.x, c.y])")
        for cx_, cy_ in chairs:
            ev(f"__G.p.x={cx_}; __G.p.y={cy_}; __G.p.weapon=null"); time.sleep(0.25); kb.press('e'); time.sleep(0.35)
            got.append([[int(cx_), int(cy_)], ev("__G.p.weapon")]); ev("__G.p.weapon=null")
        ok(len(got) == 6, f'{tag}: six chairs found')
        ok(all(w for _, w in got), f'{tag}: all six chairs can be picked up ({got})')
        # sarten box: break it -> sarten drop
        ev("(()=>{ const bx=__G.sc.props.find(p=>p.drop==='sarten'); __G.p.x=bx.x-16; __G.p.y=bx.y; __G.p.dir=1 })()")
        for _ in range(8): kb.press('j'); time.sleep(0.25)
        ok(ev("__G.sc.picks.some(p=>p.id==='sarten')"), f'{tag}: breaking the box drops the sartén')
        # Operación Tequeño end to end
        ev("__G.sc.picks=__G.sc.picks.filter(p=>p.id!=='sarten')")
        ev("(()=>{const c=__G.sc.ents.find(e=>e.npcId==='carmen'); __G.p.x=c.x+14; __G.p.y=c.y})()"); time.sleep(0.3); kb.press('e'); time.sleep(0.6); pg.screenshot(path=f'{OUT}/{tag}_arepera_carmen.png')
        for _ in range(14):
            if not ev("!!__G.talk"): break
            kb.press('j'); time.sleep(0.3)
        ok(ev("__G.mission && __G.mission.id") == 'tequeno', f'{tag}: Carmen starts Operación Tequeño ({ev("__G.mission && __G.mission.id")})')
        ev("__B.enterScene('street', 470)"); time.sleep(1.5)
        ok(ev("__G.sc.ents.filter(e=>e.kind==='enemy').length") >= 3, f'{tag}: Plaza Bolívar X470 encounter spawns')
        for i in range(500):
            ev("const e=__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted&&e.st!=='flee'); if(e){__G.p.x=e.x-(e.x>__G.p.x?20:-20); __G.p.y=e.y; __G.p.dir=e.x>__G.p.x?1:-1}")
            kb.press(['j', 'j', 'j', 'k'][i % 4]); time.sleep(0.1)
            if ev("__B.curStep() && __B.curStep().k") != 'defeat': break
        rep.setdefault('tequeno', {})['after_fight'] = ev("__B.curStep() && __B.curStep().k"); time.sleep(1); ev("const k=__G.sc.picks.find(p=>p.id==='m_caja'); if(k){__G.p.x=k.x; __G.p.y=k.y}"); time.sleep(1.2)
        ok(ev("__B.curStep() && __B.curStep().k") == 'deliver', f'{tag}: box of tequeños collected -> deliver step')
        # walk back in through the street door
        ev("__B.enterScene('street', 779)"); pg.wait_for_function("__G.sc.id==='street' && __G.mode==='play'", timeout=20000); time.sleep(0.3); ev("__G.p.x=779; __G.p.y=__G.sc.top+8"); time.sleep(0.2); kb.press('e')
        try: pg.wait_for_function("__G.sc.id==='arepera' && __G.mode==='play' && __G.sc.ents.some(e=>e.npcId==='carmen')", timeout=20000)   # scene fade completes (slow under CPU load)
        except Exception: pass
        time.sleep(0.3)
        ev("(()=>{const c=__G.sc.ents.find(e=>e.npcId==='carmen'); __G.p.x=c.x+14; __G.p.y=c.y})()"); time.sleep(0.3); kb.press('e'); time.sleep(0.5)
        for _ in range(14):
            if not ev("!!__G.talk"): break
            kb.press('j'); time.sleep(0.3)
        time.sleep(1.0); sv = ev("[JSON.stringify(__G.sv.missions), (__G.sv.ach||[]).includes ? __G.sv.ach.includes('tequeno') : JSON.stringify(__G.sv.ach).includes('tequeno')]")
        ok('tequeno' in sv[0] and sv[1], f'{tag}: delivery to Carmen completes the mission and grants the reward ({sv})'); pg.screenshot(path=f'{OUT}/{tag}_arepera_done.png')
        # exit X400 / Y152 -> street X779
        ev("__G.mode='play'; __G.talk=null; __G.p.x=400; __G.p.y=152"); time.sleep(0.4); pg.screenshot(path=f'{OUT}/{tag}_arepera_threshold.png'); kb.press('e'); time.sleep(1.0)
        ok(ev("__G.sc.id") == 'street' and abs(ev("__G.p.x") - 779) < 2, f'{tag}: Arepera exit X400/Y152 returns to the street at X779 ({ev("__G.sc.id")} {ev("__G.p.x|0")})')
        # save in the Arepera, reload, continue
        ev("__G.p.x=779; __G.p.y=__G.sc.top+8"); kb.press('e'); time.sleep(1.0); ev("__B.saveWorld(); __B.saveGame()")
        pg.reload(); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000); kb.press('Enter'); time.sleep(0.4); ev("__G.sel=1"); kb.press('Enter'); time.sleep(1.2)
        ok(ev("__G.mode") == 'play' and ev("__G.sc.id") == 'arepera' and ev("(__G.sv.missions||[]).includes ? __G.sv.missions.includes('tequeno') : JSON.stringify(__G.sv.missions).includes('tequeno')"), f'{tag}: save in the Arepera -> continue restores the room and the completed mission ({ev("__G.sc.id")})')
        pg.screenshot(path=f'{OUT}/{tag}_arepera_after_continue.png')
        if tag != 'eval':
            ev("__B.enterScene('panaderia')"); time.sleep(0.8)
            c = ev("(()=>{const e=__G.sc.ents.find(e=>e.npcId==='panadero'); __G.p.x=e.x+14; __G.p.y=e.y; return e.x})()"); time.sleep(0.3); kb.press('e'); time.sleep(0.6)
            ok(ev("!!(__G.talk || __G.offer)"), f'{tag}: panadero (marroncito giver) still talks')
            for _ in range(12):
                if not ev("!!__G.talk"): break
                kb.press('j'); time.sleep(0.3)
            ev("__G.offer=null; __G.talk=null; __G.mission=null; __G.mode='play'")
        ok(ev("__G.p.hp===Infinity"), f'{tag}: hp Infinity')
        pg.close()
    b.close()
print('ERRORS', errs); print('FAILS', fails)
json.dump({'report': REP, 'errors': errs, 'fails': fails}, open(OUT + '/report' + ('_eval' if any('eval' in x for x in BUILDS) else '') + '.json', 'w'), indent=1)
finish(fails, errs)
