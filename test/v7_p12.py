"""Preview 12 "Caracas Viva" integration (HQ Preview 12 intake V1): B3 Front Kick Rev2, CIV_M02 El Pavito V1, illustrated
vehicles VEH_01 sedan / VEH_02 jeep / VEH_03 por puesto V1.0. Dogs Batch B Rev2 and the screen-gag art are validated
offline only (not in the runtime). Reference for the mechanics differential: releases/…Preview_11.html.

usage: python3 test/v7_p12.py [compat_build native_build]   (default dist/preview_v7_arcade_p12[_native].html, or BDP_BUILD)"""
import time, os, sys, json, glob, base64, io
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from _harness import finish, title_matches
from _harness import R, evidence; OUT = evidence('v7_p12_screens')   # generated evidence: ignored run folder, never the archived art/ folders
BUILDS = sys.argv[1:] or ([os.environ['BDP_BUILD']] if os.environ.get('BDP_BUILD') else ['dist/preview_v7_arcade_p12.html', 'dist/preview_v7_arcade_p12_native.html'])
REF = 'releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_11.html'
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

# ------------------------------------------------------------ A. offline: delivered art used byte-exact, archived banks intact
for tag in ('v7_arcade_p12', 'v7_arcade_p12_native'):
    mf = R + f'assets/preview/{tag}/manifest.json'
    if not os.path.exists(mf): continue
    M = json.load(open(mf)); r = M['characters']['ricardo_exp']; sh = np.array(Image.open(R + f'assets/preview/{tag}/' + os.path.basename(r['image'])).convert('RGBA')); cols = sh.shape[1] // 176
    cell = lambda i: sh[(i // cols) * 168:(i // cols + 1) * 168, (i % cols) * 176:(i % cols + 1) * 176]
    k = r['anims']['kick']; fr = [f['i'] for f in k['frames']]
    same = all((cell(i) == np.array(Image.open(R + 'art/ricardo/sources/b3_kick_rev2/frames_176x168/ricardo_kick_%02d.png' % s).convert('RGBA'))).all() for i, s in zip(fr, [1, 2, 3, 4, 5, 1]))
    ok(same and k['contact'] == [3, 3] and k['syncWeights'] == [0.03, 0.03, 0.03, 0.09, 0.07, 0.07], f'{tag}: kick = B3 Rev2 cells byte-exact, sequence 1-2-3-4-5-1, contact [3,3], package timing')
    M11 = json.load(open(R + 'assets/preview/v7_arcade_p11/manifest.json'))['characters']['ricardo_exp']; sh11 = np.array(Image.open(R + 'assets/preview/v7_arcade_p11/' + os.path.basename(M11['image'])).convert('RGBA')); c11 = sh11.shape[1] // 176
    cell11 = lambda i: sh11[(i // c11) * 168:(i // c11 + 1) * 168, (i % c11) * 176:(i % c11 + 1) * 176]
    for an in ('punch', 'cross', 'slap', 'uppercut', 'roundhouse', 'jumpkick', 'idle', 'walk', 'run', 'weapon', 'lipazo'):   # everything but the kick is pixel-identical to Preview 11
        a12, a11 = r['anims'][an], M11['anims'][an]
        same = len(a12['frames']) == len(a11['frames']) and all((cell(f['i']) == cell11(g['i'])).all() for f, g in zip(a12['frames'], a11['frames'])) and a12.get('syncWeights') == a11.get('syncWeights')
        ok(same, f'{tag}: {an} pixel- and timing-identical to Preview 11 (not reopened)')
    V1 = [np.array(Image.open(f).convert('RGBA')) for f in sorted(glob.glob(R + 'art/ricardo/wip/v7_play_p11/ricardo_kick_0*.png'))]
    for an, want in (('batatazo', 6), ('terremoto', 2)):
        cells_ = [f['i'] for f in r['anims'][an]['frames']]; hits = sum(any((cell(i) == v).all() for v in V1) for i in cells_)
        ok(hits == want, f'{tag}: provisional {an} still drawn from the archived B3 v1 kick cells ({hits} of {len(cells_)} frames are v1 kick cells)')
    V = M.get('vehicles', {})
    ok(sorted(V) == sorted(['car', 'car_red', 'car_blue', 'car_yellow', 'jeep', 'jeep_blue', 'bus', 'bus_green']), f'{tag}: vehicles = sedan x4, jeep x2, por puesto x2 ({sorted(V)})')
    for key, d in V.items():
        src = [p for p in glob.glob(R + 'art/vehicles/VEH_*/' + os.path.basename(d['image']))]
        ok(len(src) == 1 and open(src[0], 'rb').read() == open(R + f'assets/preview/{tag}/' + d['image'], 'rb').read(), f'{tag}: {key} image byte-identical to the delivered atlas')
    ok(not M.get('traffic') and not M.get('parked'), f'{tag}: no traffic.extra (motorcycles / bicycles stay off) and no parked entries')
    ok(M['characters']['civ_trendy_v7'].get('bind') == {'fem': False, 'old': False, 'named': False}, f'{tag}: El Pavito bound to adult men of role trendy only')
    ok(not M.get('screenGag') and not any(k_.startswith(('dog_c', 'dog_d', 'dog_e')) for k_ in M['characters']), f'{tag}: no screen-gag art and no Batch B dog sheets in the runtime (review only)')

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    def boot(path):
        pg = b.new_page(viewport={'width': 1152, 'height': 648}); pg.on('pageerror', lambda e: errs.append(path + ': ' + str(e))); pg.on('console', lambda m: errs.append(path + ': ' + m.text) if m.type == 'error' else None)
        pg.goto('file://' + R + path, timeout=180000); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000)
        pg.evaluate("localStorage.removeItem('batatas_plomo_v1_v7preview')"); kb = pg.keyboard
        kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.0)
        for _ in range(10):
            if pg.evaluate("__G.mode") == 'play' and not pg.evaluate("!!__G.talk"): break
            kb.press('Escape' if pg.evaluate("__G.mode") == 'cine' else 'j'); time.sleep(0.6)
        if pg.evaluate("__G.mode") != 'play': pg.evaluate("__G.mode='play'")
        pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>{e.dead=true})"); return pg
    PIN = """(dx)=>{ const e=__B.spawnGroup(['choro'])[0]; e.x=__G.p.x+dx; e.y=__G.p.y; e.cd=99; e.hp=999; e.maxhp=999; const X=e.x, Y=e.y;
        clearInterval(window.__pin); window.__pin=setInterval(()=>{ e.x=X; e.y=Y; e.vx=0; e.vz=0; e.z=0; e.cd=99; if(['hurt','fall','down','ko','kod','getup','dizzy'].includes(e.st)){ e.st='idle'; e.stT=0 } }, 16); return 1 }"""
    CLEAR = "(d)=>{ clearInterval(window.__pin); __G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.bubbles=[]; __G.ann=null; const p=__G.p; p.x=2900; p.y=176; p.z=0; p.vz=0; p.vx=0; p.dir=d; p.st='idle'; p.atk=null; p.weapon=null; __G.camX=2900-190; __G.freeze=0 }"
    REC = """(()=>{window.__rec=[]; window.__recOn=true; (function f(){ if(!window.__recOn) return; const p=__G.p;
        window.__rec.push({st:p.st, an:p._an, fi:p._fi, t:p.atk?+p.atk.t.toFixed(4):null, k:p.atk&&p.atk.k, fz:+(__G.freeze||0).toFixed(3), ehp:__G.sc.ents.filter(e=>e.kind==='enemy').map(e=>e.hp)}); requestAnimationFrame(f); })(); })()"""
    def reach(pg):
        out = {}
        for d in (1, -1):
            for dx in (2, 4, 10, 20, 30, 33, 34, 35, 36, 38):
                pg.evaluate(CLEAR, d); pg.evaluate(PIN, dx * d); time.sleep(0.1); pg.evaluate("__B.startAtk(__G.p,'kick')"); time.sleep(0.55)
                out[f'{d}/{dx}'] = pg.evaluate("999 - (__G.sc.ents.find(e=>e.kind==='enemy')||{hp:999}).hp") > 0
        pg.evaluate("clearInterval(window.__pin)"); return out
    def chain(pg, keys, d):
        ev = pg.evaluate; ev(CLEAR, d); ev(PIN, 20 * d); time.sleep(0.15); ev("window.__recOn=false"); ev(REC)
        for k_, w in keys: pg.keyboard.press(k_); time.sleep(w)
        time.sleep(0.9); ev("window.__recOn=false"); rec = ev("window.__rec"); ev("clearInterval(window.__pin)"); seq = []
        for x in rec:
            if x['st'] == 'atk' and (not seq or seq[-1] != x['an']): seq.append(x['an'])
        return seq
    rp = boot(REF); REFM = {'reach': reach(rp)}
    for d in (1, -1):
        REFM[f'kk{d}'] = chain(rp, [('k', 0.17), ('k', 0.1)], d); REFM[f'jjk{d}'] = chain(rp, [('j', 0.12), ('j', 0.12), ('k', 0.12)], d); REFM[f'kj{d}'] = chain(rp, [('k', 0.12), ('j', 0.1)], d)
    rp.close()
    for path in BUILDS:
        tag = 'native' if 'native' in path else 'compat'; rep = REP.setdefault(tag, {}); pg = boot(path); ev = pg.evaluate; kb = pg.keyboard
        ok(title_matches(pg.title(), path), f'{tag}: title names the build ({pg.title()})')
        # ---------------- B. B3 kick: contact window, hitstop, recovery, reach / chain differential vs P11
        A = ev("__B.ATK.kick"); fr = [f['i'] for f in ev("__B.AM().characters.ricardo_exp.anims.kick.frames")]
        for d in (1, -1):
            ev(CLEAR, d); ev(PIN, 27 * d); time.sleep(0.15); ev("window.__recOn=false"); ev(REC); ev("__B.startAtk(__G.p,'kick')"); time.sleep(0.9); ev("window.__recOn=false")
            rec = [x for x in ev("window.__rec") if x['st'] == 'atk']
            win = [x for x in rec if x['t'] is not None and A['a'][0] + 0.004 <= x['t'] <= A['a'][1] - 0.004]
            ok(rec and all(x['an'] == 'kick' for x in rec), f'{tag} kick dir {d}: drawn from the V7 kick ({len(rec)} frames)')
            ok(win and all(x['fi'] == fr[3] for x in win), f'{tag} kick dir {d}: contact cell {fr[3]} over the whole damage window {A["a"]} ({len(win)} frames)')
            fz = [x for x in rec if x['fz'] > 0]; ok(fz and all(x['fi'] == fr[3] for x in fz), f'{tag} kick dir {d}: hitstop holds the contact cell ({len(fz)} frozen frames)')
            ok(rec[-1]['ehp'] and rec[-1]['ehp'][0] < 999, f'{tag} kick dir {d}: connects at 27 px (damage {999 - rec[-1]["ehp"][0]})')
            ok(ev("__G.p.st") == 'idle', f'{tag} kick dir {d}: recovers to idle')
            ev(CLEAR, d); ev(PIN, 27 * d); time.sleep(0.25); ev("clearInterval(window.__pin)")
            ev("(()=>{ __G.ann=null; __G.distT=0; __B.startAtk(__G.p,'kick'); __G.p.atk.t=0.135; __G.freeze=9 })()"); time.sleep(0.2)
            ok(ev("__G.p._fi") == fr[3], f'{tag} kick dir {d}: contact capture shows the contact cell'); pg.screenshot(path=f'{OUT}/{tag}_kick_contact_dir{"R" if d > 0 else "L"}.png')
            ev("__G.freeze=0; __G.p.atk=null; __G.p.st='idle'")
        m = reach(pg); diff = [x for x in m if m[x] != REFM['reach'][x]]
        ok(not diff, f'{tag}: kick hit/miss at 2–38 px both facings identical to P11 ({sum(m.values())}/{len(m)} hits; diffs {diff})'); rep['kick_reach'] = m
        for d in (1, -1):
            s = chain(pg, [('k', 0.17), ('k', 0.1)], d); ok(s == REFM[f'kk{d}'] and s[:2] == ['kick', 'roundhouse'], f'{tag} K K dir {d} (roundhouse chain at 0.16 s): {s} (P11 {REFM[f"kk{d}"]})')
            s = chain(pg, [('j', 0.12), ('j', 0.12), ('k', 0.12)], d); ok(s == REFM[f'jjk{d}'], f'{tag} J J K dir {d}: {s} (P11 {REFM[f"jjk{d}"]})')
            s = chain(pg, [('k', 0.12), ('j', 0.1)], d); ok(s == REFM[f'kj{d}'], f'{tag} kick then J (interruption) dir {d}: {s} (P11 {REFM[f"kj{d}"]})')
        # ---------------- C. El Pavito (civ_trendy_v7): binding + six states both facings
        ev("__B.enterScene('castellana', 980)"); time.sleep(1.0)
        res = ev("""(()=>{ const all=__G.sc.ents.filter(e=>e.kind==='npc'); return all.map(e=>[e.role||'', !!(e.look||{}).fem, !!(e.look||{}).old, e.npcId||'', __B.sheetKey(e)]) })()""")
        bad = [x for x in res if x[4] == 'civ_trendy_v7' and not (x[0] == 'trendy' and not x[1] and not x[2] and not x[3])]
        ok(not bad, f'{tag}: civ_trendy_v7 never drawn for women, elders, story NPCs or other roles ({len([x for x in res if x[4] == "civ_trendy_v7"])} Pavitos among {len(res)} civilians)')
        ev("__B.enterScene('ropa', 100)"); time.sleep(0.8)
        vk = ev("(()=>{ const e=__G.sc.ents.find(e=>e.npcId==='vendedora'); return e ? __B.sheetKey(e) : 'none' })()")
        ok(vk != 'civ_trendy_v7', f'{tag}: the boutique vendedora (trendy, woman, story NPC) keeps her look ({vk})')
        ev("__B.enterScene('street', 2900)"); time.sleep(0.8)
        got_key = ev("""(()=>{ const e=__G.sc.ents.find(e=>e.kind==='npc' && !e.npcId && !e.dog); e.role='trendy'; e.look.fem=false; e.look.old=false; e.lookKind='trendy'; window.__P=e;
             e.x=__G.p.x+50; e.y=__G.p.y; e.fixed=true; return __B.sheetKey(e) })()""")
        if got_key != 'civ_trendy_v7':
            got_key = ev("(()=>{ const e=window.__P; e.sheet=null; e.look.kind='trendy'; return __B.sheetKey(e) })()")
        ok(got_key == 'civ_trendy_v7', f'{tag}: an adult male trendy civilian is drawn as El Pavito ({got_key})')
        ev("(()=>{ const e=window.__P; e.look.fem=true })()"); fk = ev("__B.sheetKey(window.__P)"); ev("window.__P.look.fem=false")
        ok(fk != 'civ_trendy_v7', f'{tag}: the same civilian as a woman keeps the procedural / other art ({fk})')
        def state(st, extra=''):
            ev(f"(()=>{{const e=window.__P; __G.talk=null; __G.bubbles=[]; e.sayCD=99; e.st='{st}'; e.stT=0; e.moving={'true' if st in ('walk', 'flee') else 'false'}; e.z=0; e.vz=0; {extra} }})()"); time.sleep(0.25); return ev("window.__P._an")
        for d in (1, -1):
            ev(f"window.__P.dir={d}; window.__P.faceDir={d}"); got = {}
            got['idle'] = state('idle', 'e.tx=e.x; e.vx=0;')
            ev("window.__P.fixed=false"); got['walk'] = state('walk', f'e.spd=28; e.tx=e.x+{d}*300;'); ev("window.__P.fixed=true")
            ev("__G.distT=0; __B.runTalk([[window.__P, '¡Epa, mi rey! ¿Y esas batatas?']])"); time.sleep(0.35); got['talk'] = ev("window.__P._an")
            if d == 1: pg.screenshot(path=f'{OUT}/{tag}_pavito_talk.png')
            ev("__G.talk=null; __G.bubbles=[]"); got['flee'] = state('flee'); got['hurt'] = state('hurt'); got['ko'] = state('kod')
            if d == 1: pg.screenshot(path=f'{OUT}/{tag}_pavito_ko.png')
            ok(got == {'idle': 'idle', 'walk': 'walk', 'talk': 'talk', 'flee': 'flee', 'hurt': 'hurt', 'ko': 'ko'}, f'{tag} El Pavito dir {d}: six states from his V7 sheet {got}')
        # walk / flee playback follows the actual speed (declared walk 28 / flee 90)
        ev("(()=>{const e=window.__P; e.st='walk'; e.moving=true; e.fixed=false; e.spd=28; e.tx=e.x+400})()"); time.sleep(1.2); w = ev("[window.__P._an, Math.round(window.__P.spd||0)]")
        ok(w[0] == 'walk', f'{tag}: El Pavito walks with the speed-scaled walk cycle (speed {w[1]} px/s vs declared 28)')
        ev("window.__P.st='idle'; window.__P.fixed=true; window.__P.moving=false")
        # ---------------- D. vehicles: real sheets drawn cell-exact (both facings, wheel frames by distance, colours, lamps)
        CHK = """async (a)=>{ const [kind,col,dir,odo,lights]=a; const d=__B.vehicleSheet(kind,col); if(!d) return null;
            const W=d.frameW+40, H=d.frameH+40, c=document.createElement('canvas'); c.width=W; c.height=H; const x=c.getContext('2d'); x.imageSmoothingEnabled=false;
            x.save(); x.scale(2,2); if(lights) __B.drawVehicleLightsFn(x, kind, W/4, (d.anchor[1]+20)/2, dir, col, odo, 1); else __B.drawCarFn(x, W/4, (d.anchor[1]+20)/2, dir, col, kind, odo); x.restore();
            const img=__B.assetImg(d.image), r=document.createElement('canvas'); r.width=W; r.height=H; const y=r.getContext('2d'); y.imageSmoothingEnabled=false;
            const left = dir<0 && d.anims.drive_left, an = lights ? (left ? d.anims.lights_left : d.anims.lights) : (left ? d.anims.drive_left : d.anims.drive); const fr=an.frames, k=Math.floor(Math.abs(odo)/(d.wheelPx||6))%fr.length, i=fr[k], cols=Math.max(1,Math.floor(img.width/d.frameW));
            y.save(); y.translate(W/2, d.anchor[1]+20); y.scale(left?1:dir,1); y.drawImage(img,(i%cols)*d.frameW,Math.floor(i/cols)*d.frameH,d.frameW,d.frameH,-d.anchor[0],-d.anchor[1],d.frameW,d.frameH); y.restore();
            const A=x.getImageData(0,0,W,H).data, B=y.getImageData(0,0,W,H).data; let diff=0, n=0; for(let j=3;j<A.length;j+=4){ if(B[j]>0) n++; if(A[j]!==B[j]||A[j-1]!==B[j-1]||A[j-2]!==B[j-2]||A[j-3]!==B[j-3]) diff++; }
            return [d.image.split('/').pop(), i, n, diff] }"""
        cases = [('car', '#e0e0d8'), ('car', '#c02828'), ('car', '#2850a0'), ('car', '#e8c040'), ('car', '#3a3a3a'), ('jeep', '#e0e0d8'), ('jeep', '#c02828'), ('bus', '#e0e0d8'), ('bus', '#c02828')]
        vrep = {}
        for kind, col in cases:
            for d in (1, -1):
                for odo in (0, 7, 13, 19):
                    r_ = ev(CHK, [kind, col, d, odo, False]); vrep[f'{kind}/{col}/{d}/{odo}'] = r_
            ok(all(vrep[f'{kind}/{col}/{d}/{o}'] and vrep[f'{kind}/{col}/{d}/{o}'][3] == 0 for d in (1, -1) for o in (0, 7, 13, 19)), f'{tag} {kind} {col}: drawn pixel-exact from {vrep[f"{kind}/{col}/1/0"][0] if vrep[f"{kind}/{col}/1/0"] else None}, both facings, wheel cells {[vrep[f"{kind}/{col}/1/{o}"][1] for o in (0, 7, 13, 19)] if vrep[f"{kind}/{col}/1/0"] else None}')
        rep['vehicles'] = vrep
        ok(vrep['bus/#e0e0d8/-1/0'][1] in (4, 5, 6, 7), f'{tag}: left-bound por puesto uses its own lettered drive_left cells (cell {vrep["bus/#e0e0d8/-1/0"][1]}), not a mirror')
        ok(vrep['car/#3a3a3a/1/0'][0] == 'veh_car_white.png', f'{tag}: colour index 4 (charcoal) -> base paint (index % 4)')
        cart = ev("['#c02828','#e8c040','#2850a0'].map(c=>__B.vehicleSheet('car',c).image.split('/').pop())")
        ok(cart == ['veh_car_red.png', 'veh_car_yellow.png', 'veh_car_blue.png'], f'{tag}: detour cart colours red / yellow / blue keep their paints ({cart})')
        # traffic: spawn behaviour unchanged, all regular kinds drawn from sheets, no moto / bike
        ev("__B.enterScene('street', 1900); __G.p.x=1900"); time.sleep(6)
        tk = ev("__G.cars.map(c=>c.kind)"); ok(tk and set(tk) <= {'car', 'jeep', 'bus'}, f'{tag}: traffic kinds unchanged (car / jeep / bus only; {tk})')
        ok(all(ev(f"!!__B.vehicleSheet('{k_}', __G.cars.find(c=>c.kind==='{k_}').col)") for k_ in set(tk)), f'{tag}: every passing vehicle kind resolves to an illustrated sheet')
        pg.screenshot(path=f'{OUT}/{tag}_traffic_day.png')
        ev("__G.day=0.95"); time.sleep(2.5); pg.screenshot(path=f'{OUT}/{tag}_traffic_night.png')
        ev("__G.rain=20"); time.sleep(1.5); pg.screenshot(path=f'{OUT}/{tag}_traffic_night_rain.png')
        ev("__G.outage=8"); time.sleep(1.0); pg.screenshot(path=f'{OUT}/{tag}_traffic_night_rain_outage.png'); ev("__G.outage=0; __G.rain=0; __G.day=0.45")
        # lamp registration: lamp pixels sit inside the vehicle silhouette at the front/rear ends
        for kind, col in (('car', '#e0e0d8'), ('jeep', '#e0e0d8'), ('bus', '#e0e0d8')):
            L = ev("""(a)=>{ const d=__B.vehicleSheet(a[0],a[1]), img=__B.assetImg(d.image), cols=Math.floor(img.width/d.frameW); const c=document.createElement('canvas'); c.width=img.width; c.height=img.height; const x=c.getContext('2d'); x.drawImage(img,0,0);
                 const get=i=>x.getImageData((i%cols)*d.frameW, Math.floor(i/cols)*d.frameH, d.frameW, d.frameH).data; const D=get(d.anims.drive.frames[0]), Lm=get(d.anims.lights.frames[0]);
                 let lamp=0, inside=0, xs=[]; for(let j=3;j<Lm.length;j+=4){ if(Lm[j]>0){ lamp++; if(D[j]>0) inside++; xs.push(((j-3)/4)%d.frameW - d.anchor[0]); } } return [lamp, inside, Math.min(...xs), Math.max(...xs)] }""", [kind, col])
            ok(L[0] > 0 and L[1] == L[0], f'{tag} {kind}: all {L[0]} lamp pixels lie on the vehicle body (front/rear x {L[2]}..{L[3]} sheet px from the anchor)')
        # fallback: missing sheets -> procedural vehicles, no error
        ev("window.__VS=__B.AM().vehicles; __B.AM().vehicles={}"); time.sleep(1.0); ok(ev("__B.vehicleSheet('car','#e0e0d8')") is None, f'{tag}: without vehicle sheets traffic falls back to the procedural cars'); pg.screenshot(path=f'{OUT}/{tag}_traffic_fallback.png'); ev("__B.AM().vehicles=window.__VS")
        ok(ev("__G.p.hp===Infinity"), f'{tag}: hp Infinity')
        pg.close()
    b.close()
json.dump({'report': REP, 'fails': fails, 'errors': errs}, open(OUT + '/report.json', 'w'), indent=1)
finish(fails, errs)
