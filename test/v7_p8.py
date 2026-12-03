"""V7 Arcade Transformation Preview 8 (dist/preview_v7_arcade_p8.html): CIV_F01 La Señora (six states, generic women only),
ENV_04 Panadería La Flor de Altamira + ENV_05 Gimnasio El Tronco room art (interactions, props, camera, exits), mayor / secretary
portraits + V1.1 calves / face reveals. Earlier districts / El Señor / attacks are covered by v7_p7.py and v7_p5.py run on P8."""
import time, os, json
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
from _harness import R, evidence; OUT = evidence('v7_p8_screens')   # generated evidence: ignored run folder, never the archived art/ folders
URL = h_url('dist/preview_v7_arcade_p8.html'); BUILD = h_build('dist/preview_v7_arcade_p8.html')
ROOMS = {'panaderia': R + 'art/environments/env04_panaderia/backgrounds/env04_panaderia_room.png', 'gym': R + 'art/environments/env05_gym/backgrounds/env05_gym_room.png'}
ART = {k: np.array(Image.open(f).convert('RGB')).astype(int) for k, f in ROOMS.items()}
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
GRAB = "(()=>{const c=document.getElementById('cv'); const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data; return Array.from(d.filter((v,i)=>i%4!==3))})()"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1152, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    ev = pg.evaluate; kb = pg.keyboard
    def tap(k, hold=0.05): kb.down(k); time.sleep(hold); kb.up(k)
    pg.goto(URL); time.sleep(2); ev("localStorage.removeItem('batatas_plomo_v1_v7preview')"); pg.reload(); time.sleep(2)
    ok(title_matches(pg.title(), BUILD), f'title names the build under test ({pg.title()})')
    bg = ev("__B.AM().backgrounds"); ok([L['id'] for L in bg.get('panaderia', [])] == ['room'] and [L['id'] for L in bg.get('gym', [])] == ['room'] and len(bg['street']) == 3, f'manifest: panaderia room, gym room, 3 street strips ({ {k: [L["id"] for L in v] for k, v in bg.items()} })')
    # ---------- 1. cinematic portraits + V1.1 reveals
    ev("""(()=>{ window.__draws=[]; const keys=['p_alcalde','p_secretaria','c5_calves','c5_face'].map(k=>'cinema/'+k+'.png'); const ims=keys.map(k=>[k,__B.assetImg(k)]);
      const o=CanvasRenderingContext2D.prototype.drawImage; CanvasRenderingContext2D.prototype.drawImage=function(im,...a){ const h=ims.find(x=>x[1]===im); if(h&&__G.cine) window.__draws.push([__G.cine.shots[__G.cine.si].id, h[0], a.length===8?[a[6],a[7]]:null]); return o.call(this,im,...a) } })()""")
    sizes = ev("['p_alcalde','p_secretaria','c5_calves','c5_face'].map(k=>{const i=__B.assetImg('cinema/'+k+'.png'); return i?[i.width,i.height]:null})")
    ok(sizes == [[96, 96], [96, 96], [768, 432], [768, 432]], f'new portraits 96x96 and V1.1 reveals 768x432 loaded {sizes}')
    tap('Enter'); time.sleep(0.5); tap('Enter'); time.sleep(0.8)
    shots = {}
    for _ in range(80):
        if ev("__G.mode") != 'cine': break
        sid = ev("__G.cine.shots[__G.cine.si].id"); li = ev("__G.cine.li")
        if sid in ('office', 'calves', 'face') and f'{sid}{li}' not in shots:
            time.sleep(0.15 if sid != 'office' else 0.9); pg.screenshot(path=f'{OUT}/intro_{sid}_{li}_start.png')
            if sid in ('calves', 'face'): time.sleep(0.9); pg.screenshot(path=f'{OUT}/intro_{sid}_end.png')
            shots[f'{sid}{li}'] = 1
        time.sleep(0.3)
        if ev("!!(__G.cine && __G.cine.shots[__G.cine.si].lines)"): tap('j'); time.sleep(0.15)
        if ev("__G.mode") == 'cine': tap('j'); time.sleep(0.1)
    d = ev("window.__draws"); used = {(s, k) for s, k, _ in d}
    for s, k in (('office', 'cinema/p_alcalde.png'), ('office', 'cinema/p_secretaria.png'), ('calves', 'cinema/c5_calves.png'), ('face', 'cinema/c5_face.png')):
        ok((s, k) in used, f'intro {s}: draws {k}')
    port = {tuple(x[2]) for x in d if x[1].endswith('p_alcalde.png') and x[2]}; ok(port and all(abs(w - 44) < 1 for w, h in port), f'mayor portrait drawn in the 44x44 dialogue slot {sorted(port)}')
    time.sleep(1.5)
    for _ in range(6):
        if ev("__G.mode") == 'play': break
        tap('Escape'); time.sleep(0.5)
    if ev("__G.mode") != 'play': ev("__G.mode='play'")
    # ---------- 2. La Señora: generic women of role senora only; six states, both facings
    ev("__B.enterScene('street', 900)"); time.sleep(1.0)
    rows = ev("__G.sc.ents.filter(e=>e.kind==='npc').map(e=>[e.role, !!e.look.fem, !!e.look.old, e.npcId||'', __B.sheetKey(e)])")
    sen = [r for r in rows if r[4] == 'civ_senora_v7']; bad = [r for r in sen if r[0] != 'senora' or not r[1] or r[2] or r[3]]
    ok(sen and not bad, f'La Señora on {len(sen)} generic señoras only (bad {bad}); El Señor on {sum(r[4]=="civ_none_v7" for r in rows)}')
    REP['street_civilians'] = {'total': len(rows), 'la_senora': len(sen), 'el_senor': sum(r[4] == 'civ_none_v7' for r in rows)}
    ev("__B.enterScene('arepera', 120)"); time.sleep(0.9)
    carmen = ev("(()=>{const e=__G.sc.ents.find(e=>e.npcId==='carmen'); return e?__B.sheetKey(e):null})()"); ok(carmen == 'civ_senora', f'Carmen (named arepera NPC, señora look) keeps her own identity ({carmen})')
    ev("__B.enterScene('street', 900)"); time.sleep(1.0)
    ev("(()=>{ const e=__G.sc.ents.find(e=>e.kind==='npc' && __B.sheetKey(e)==='civ_senora_v7'); window.__S=e; e.x=__G.p.x+60; e.y=__G.p.y; e.fixed=true; e.st='idle'; })()")
    def state(st, extra=''):
        ev(f"(()=>{{const e=window.__S; e.st='{st}'; e.stT=0; e.moving={'true' if st in ('walk','flee') else 'false'}; e.z=0; e.vz=0; {extra} }})()"); time.sleep(0.25); return ev("window.__S._an")
    for dd in (1, -1):
        got = {}; ev(f"window.__S.dir={dd}; window.__S.faceDir={dd}")
        got['idle'] = state('idle'); ev("window.__S.fixed=false"); got['walk'] = state('walk', f'e.spd=28; e.tx=e.x+{dd}*300;'); ev("window.__S.fixed=true")
        ev("__B.runTalk([[window.__S, '¿Y usted no tiene frío, mijo?|Aren\\'t you cold, dear?']])"); state('idle'); time.sleep(0.2); got['talk'] = ev("window.__S._an")
        if dd == 1: pg.screenshot(path=f'{OUT}/la_senora_talk.png')
        ev("__G.talk=null; __G.bubbles=[]")
        got['flee'] = state('flee'); got['hurt'] = state('hurt'); got['ko'] = state('kod')
        ok(got == {'idle': 'idle', 'walk': 'walk', 'talk': 'talk', 'flee': 'flee', 'hurt': 'hurt', 'ko': 'ko'}, f'La Señora dir {dd}: six states from her V7 sheet {got}')
        ev("window.__S.fixed=false"); state('walk', f'e.spd=28; e.tx=e.x+{dd}*300;'); time.sleep(0.2); pg.screenshot(path=f'{OUT}/la_senora_walk_dir{dd}.png')
    # walk / flee playback follows the real speed (manifest "speed": 28 / 90)
    sp = ev("(()=>{const a=__B.AM().characters.civ_senora_v7.anims; return [a.walk.speed, a.flee.speed]})()"); ok(sp == [28, 90], f'walk / flee drawn for 28 / 90 px/s (engine scales playback to the actual speed) {sp}')
    ev("(()=>{const e=window.__S; e.st='idle'; e.fixed=true; e.x=__G.p.x+16*__G.p.dir; e.y=__G.p.y})()"); sc0 = ev("__G.score"); tap('j'); time.sleep(0.25)
    ok(ev("window.__S._an") in ('hurt', 'flee', 'ko') and ev("__G.score") == sc0, f'punching La Señora: {ev("window.__S._an")}, no score'); pg.screenshot(path=f'{OUT}/la_senora_hit.png')
    ev("window.__S.fixed=false")
    # ---------- 3. bakery: art, door, exit, coffee, display, panadero, props
    def room_check(scene, cams):
        for cam in cams:
            ev(f"__G.p.x={cam}; __G.camX=Math.max(0,{cam}-192); __G.bubbles=[]; __G.ann=null"); time.sleep(1.5); ev("__G.bubbles=[]; __G.ann=null"); time.sleep(0.05); c = ev("__G.camX")
            a = np.array(ev(GRAB), dtype=int).reshape(432, 768, 3); ox = -2 * round(c); im = ART[scene]
            ds = [int(np.abs(a[r, col] - im[r, col - ox]).max() <= 3) for col in range(0, 768, 4) for r in (100, 140, 180) if 0 <= col - ox < im.shape[1]]
            ok(np.mean(ds) > 0.85, f'{scene} cam {c:.0f}: room art drawn 1:1 ({np.mean(ds)*100:.1f} % of {len(ds)} samples; rest = actors / props / HUD on top)')
            pg.screenshot(path=f'{OUT}/{scene}_cam{int(c)}.png')
    ev("__B.enterScene('street', 3466)"); time.sleep(0.8); ev("__G.p.x=3466; __G.p.y=150"); time.sleep(0.3); tap('e', 0.06); time.sleep(1.4)
    ok(ev("__G.sc.id") == 'panaderia', f'street door X3466 -> panadería ({ev("__G.sc.id")})')
    room_check('panaderia', (192,))
    st = ev("[__G.sc.w, __G.sc.ents.filter(e=>e.npcId==='panadero').map(e=>[Math.round(e.x),Math.round(e.y)]), __G.sc.props.map(p=>[p.kind,p.x,p.y]), __G.sc.spots.map(s=>s.x)]")
    ok(st[1] == [[250, 152]] and len(st[2]) == 5 and st[3] == [180, 330], f'bakery geometry unchanged: panadero {st[1]}, 5 table/chair props, spots {st[3]}')
    m0 = ev("__G.meter"); ev("__G.meter=0; __G.p.x=180; __G.p.y=156"); time.sleep(0.3); tap('e', 0.06); time.sleep(0.5); ok(ev("!!__G.talk"), 'coffee spot (x180): marroncito dialogue')
    pg.screenshot(path=f'{OUT}/panaderia_coffee_dialogue.png')
    for _ in range(8):
        if not ev("!!__G.talk"): break
        tap('j'); time.sleep(0.35)
    ok(ev("__G.meter") >= 40, f'coffee reward: batata meter +40 ({ev("__G.meter")})')
    for _ in range(3): ev("__G.p.x=330; __G.p.y=156"); time.sleep(0.2); tap('e', 0.06); time.sleep(0.6); ev("__G.bubbles=[]")
    ok(ev("(__G.cachitoLook||0)") >= 3, f'display spot (x330): secret progress {ev("__G.cachitoLook")}')
    for _ in range(6):
        if not ev("!!__G.talk"): break
        tap('j'); time.sleep(0.35)
    ev("__G.talk=null; __G.bubbles=[]")
    ev("__G.p.x=238; __G.p.y=154"); time.sleep(0.3); tap('e', 0.06); time.sleep(0.6); ok(ev("!!__G.talk || __G.bubbles.length>0"), 'talk to the panadero / customers'); ev("__G.talk=null; __G.bubbles=[]")
    hp0 = ev("__G.sc.props.filter(p=>p.kind==='chair').map(p=>p.hp)"); ev("__G.p.x=46; __G.p.y=180; __G.p.dir=1"); time.sleep(0.2)
    for _ in range(4): tap('j'); time.sleep(0.25)
    ok(ev("__G.sc.props.filter(p=>p.kind==='chair').map(p=>p.hp)") != hp0 or ev("__G.sc.props.filter(p=>p.kind==='chair').length") < len(hp0), 'bakery chair still a destructible engine prop')
    ev("__G.p.x=40; __G.p.y=160"); time.sleep(0.3); tap('e', 0.06); time.sleep(1.4)
    if ev("__G.sc.id") != 'street': kb.down('a'); time.sleep(0.8); kb.up('a'); time.sleep(1.2)
    ok(ev("__G.sc.id") == 'street' and abs(ev("__G.p.x") - 3466) < 40, f'bakery exit (x30) -> street X3466 ({ev("__G.sc.id")}, {round(ev("__G.p.x"))})')
    # ---------- 4. gym: art across the camera range, exit, mirror, reception, scale, barrel -> mandarria, missions
    ev("__G.p.x=1582; __G.p.y=150"); time.sleep(0.3); tap('e', 0.06); time.sleep(1.4); ok(ev("__G.sc.id") == 'gym', f'street door X1582 -> gym ({ev("__G.sc.id")})')
    gw = ev("__G.sc.w"); ok(gw == 480, f'gym width {gw}')
    room_check('gym', (10, 240, 470))
    ev("__G.p.x=250; __G.p.y=156"); time.sleep(0.3); tap('e', 0.06); time.sleep(0.5); ok(ev("!!__G.talk") and ev("__G.p.react") == 'flex', 'mirror (x250): flex + line'); pg.screenshot(path=f'{OUT}/gym_mirror.png')
    for _ in range(4):
        if not ev("!!__G.talk"): break
        tap('j'); time.sleep(0.35)
    ev("__G.talk=null; __G.bubbles=[]")
    rec = ev("(()=>{const e=__G.sc.ents.find(e=>e.npcId==='recepcion'); return e?[Math.round(e.x),Math.round(e.y)]:null})()"); ok(rec == [70, 152], f'reception NPC at {rec}')
    ev("__G.p.x=80; __G.p.y=154"); time.sleep(0.3); tap('e', 0.06); time.sleep(0.6); ok(ev("!!__G.talk || __G.bubbles.length>0 || !!__G.menu"), 'reception dialogue'); pg.screenshot(path=f'{OUT}/gym_reception.png')
    for _ in range(8):
        if not ev("!!__G.talk"): break
        tap('j'); time.sleep(0.35)
    ev("__G.talk=null; __G.bubbles=[]; __G.menu=null")
    props = ev("__G.sc.props.map(p=>[p.kind,p.x,p.y])"); ok(['scale', 120, 160] in props and ['barrel', 420, 170] in props, f'scale and barrel engine props {props}')
    for _ in range(14):
        b_ = ev("__G.sc.props.find(p=>p.kind==='barrel')")
        if not b_: break
        ev("__G.p.x=404; __G.p.y=170; __G.p.dir=1"); tap('k'); time.sleep(0.35)
    drops = ev("__G.sc.picks.map(p=>p.id||p.kind||p.w)"); ok(not ev("__G.sc.props.find(p=>p.kind==='barrel')") and any('mandarria' in str(x) for x in drops), f'barrel destroyed -> mandarria drop {drops}')
    pg.screenshot(path=f'{OUT}/gym_barrel_mandarria.png')
    ev("__B.startMission('legday')"); time.sleep(0.6); ok(ev("!!__B.curStep()"), f'legday mission active in the illustrated gym (step: {ev("JSON.stringify(__B.curStep() && __B.curStep().txt)")}); full run in mission.py'); pg.screenshot(path=f'{OUT}/gym_legday.png')
    ev("__G.talk=null; __G.bubbles=[]"); ev("__G.p.x=470; __G.p.y=156"); time.sleep(0.3); tap('e', 0.06); time.sleep(1.4)
    if ev("__G.sc.id") != 'street': kb.down('d'); time.sleep(0.8); kb.up('d'); time.sleep(1.2)
    ok(ev("__G.sc.id") == 'street' and abs(ev("__G.p.x") - 1582) < 40, f'gym exit (x460) -> street X1582 ({ev("__G.sc.id")}, {round(ev("__G.p.x"))})')
    # every other interior keeps its procedural art; which rooms are illustrated is a per-version fact (_harness.HISTORY)
    ILL = expect('illustrated_rooms', BUILD)
    for sc_ in ('arepera', 'tasca', 'mercado', 'metro'):
        ev(f"__B.enterScene('{sc_}', 100)"); time.sleep(0.6); n = ev(f"(__B.AM().backgrounds['{sc_}']||[]).filter(L=>L.id==='room').length")
        ok(ev("__G.sc.id") == sc_ and (n == 1 if sc_ in ILL else n == 0), f'{sc_}: {"illustrated room (since P11)" if sc_ in ILL else "procedural interior unchanged"} for build {version(BUILD)} (room layers {n})')
    # ---------- 5. save / load, performance, hp
    ev("__B.enterScene('panaderia', 200)"); time.sleep(0.8); ev("__B.saveGame && __B.saveGame()"); keys = ev("Object.keys(localStorage)")
    ok('batatas_plomo_v1_v7preview' in keys and 'batatas_plomo_v1' not in keys, f'save isolated {keys}')
    ev("(()=>{const L=__B.spawnGroup(['choro','choro','choro']); L.forEach((e,i)=>{e.x=__G.p.x+40+i*18})})()")
    fps = ev("new Promise(r=>{let n=0;const t0=performance.now();(function f(){n++;if(performance.now()-t0<2500)requestAnimationFrame(f);else r(n/2.5)})()})")
    for i in range(10): tap('jkjk'[i % 4]); time.sleep(0.15)
    pg.screenshot(path=f'{OUT}/panaderia_fight.png'); ok(fps > 55, f'{fps:.1f} fps fighting in the illustrated bakery'); REP['fps_bakery'] = round(fps, 1)
    ok(ev("__G.p.hp === Infinity"), 'Ricardo hp Infinity'); ok(not errs, f'no console errors {errs[:3]}')
    b.close()
json.dump(REP, open(OUT + '/p8_report.json', 'w'), indent=1, ensure_ascii=False)
finish(fails, errs)
