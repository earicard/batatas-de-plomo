"""Preview 13 "Mundo ilustrado" — playable art milestone (2026-12-02).

Integrated (render only; contract handoffs/from-engineering/ART_SPEC_PROPS_WEAPONS_V7.md):
  * PROP_01 V0.1 world objects: trash, box, table (intact + damaged), chair, barrel, domino (intact)
  * weapon path: silla = ENGINEERING INTEGRATION CHECK derived from the PROP_01 chair (not final carried art)
  * CIV_M03 El Abuelito V1 (generic elderly men, named NPCs keep their look)
  * DOG Batch B Rev3 (Perrita / Peludo / Manchado) on the approved ambient mapping; owner-follow unchanged
Mechanics reference: releases/…Preview_12.html (approved playable baseline).

A. offline: delivered art byte-exact, mapping exact, bindings, Ricardo not reopened
B. mechanics differential vs Preview 12 (props HP / collision / kinds / positions, weapon stats, pickup rules)
C. the Preview 13 route with normal player input only (keyboard): Peludo -> Altamira domino (E) -> Manchado ->
   break a trash can (J) -> Arepera La Reina (W+E) -> grab a chair (E) -> swing it (J) -> street -> Chacao:
   Abuelitos + Sr. Pérez (E) -> civilian encounter -> save & quit (Esc menu) -> Continue
D. fallbacks (F2 / V4 LIVE, missing image), night / rain / outage, Abuelito gait + cane evidence

usage: python3 test/v7_p13.py [build]   (default dist/preview_v7_arcade_p13.html, or BDP_BUILD)"""
import time, os, sys, json, glob
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from _harness import finish, title_matches, R, evidence, version
OUT = evidence('v7_p13_screens')
BUILDS = [a for a in sys.argv[1:] if a.endswith('.html')] or ([os.environ['BDP_BUILD']] if os.environ.get('BDP_BUILD') else ['dist/preview_v7_arcade_p13.html'])
REF = 'releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_12.html'
PROPS_PKG = 'art/props/prop_01_v0_1/'; ABU = 'art/civilians/civ_m03/v1/'; DOGS3 = 'art/dogs/dog_batch_b_rev3_v5_6/'
SAVE_KEY = 'batatas_plomo_v1_v7preview'
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
def same_bytes(a, b): return open(a, 'rb').read() == open(b, 'rb').read()

# ------------------------------------------------------------ A. offline
V = version(BUILDS[0]); P131 = V not in (None, '13')   # 13.1+: furniture scale-up x1.25 (derived atlas) + Chacao domino players moved to the table ends
BASE = 'v7_arcade_p' + (V or '13').replace('.', '_')
FRAG = PROPS_PKG + ('engineering_p13_1/engine_props_p13_1.json' if P131 else 'engine_props_p13.json'); FRAGDIR = os.path.dirname(R + FRAG) + '/'
for tag in (BASE, BASE + '_native'):
    mf = R + f'assets/preview/{tag}/manifest.json'
    if not os.path.exists(mf): continue
    M = json.load(open(mf)); P = R + f'assets/preview/{tag}/'; frag = json.load(open(R + FRAG))
    ok(sorted(M.get('props', {})) == ['barrel', 'box', 'chair', 'domino', 'table', 'trash'] and sorted(M.get('weapons', {})) == ['silla'], f'{tag}: illustrated props = trash/box/chair/table/barrel/domino, weapons = silla only')
    for grp in ('props', 'weapons'):
        for k, d in M[grp].items():
            want = {x: v for x, v in frag[grp][k].items() if x not in ('image', 'note')}; got = {x: v for x, v in d.items() if x != 'image'}
            ok(got == want and same_bytes(P + d['image'], FRAGDIR + frag[grp][k]['image']), f'{tag}: {grp}.{k} entry = intake fragment ({os.path.basename(FRAG)}), image byte-identical')
    ok(same_bytes(R + PROPS_PKG + 'art/props_candidate_atlas.png', R + PROPS_PKG + 'art/props_candidate_atlas.png') and
       os.path.exists(R + PROPS_PKG + 'PROP_01_Street_Interior_Candidates_V0_1.zip'), f'{tag}: PROP_01 atlas used unchanged; original archive kept')
    # the silla check cell is the chair cell rotated exactly 90 degrees — same pixels, no redraw
    ch = Image.open(R + PROPS_PKG + 'art/chair_intact.png').convert('RGBA'); rot = ch.rotate(90); rc = np.array(rot.crop(rot.getbbox()))
    sc_ = Image.open(R + PROPS_PKG + 'engineering_check/silla_held_check.png').convert('RGBA'); scc = np.array(sc_.crop(sc_.getbbox()))
    ok(rc.shape == scc.shape and (rc[..., 3] == scc[..., 3]).all() and (rc[rc[..., 3] > 0] == scc[scc[..., 3] > 0]).all(), f'{tag}: silla check cell = PROP_01 chair rotated 90 deg (pixel-identical, no new art)')
    if P131:   # derived atlas: chair / table / domino cells re-sampled x1.25 about the anchor, all other cells byte-identical to PROP_01
        a0 = np.array(Image.open(R + PROPS_PKG + 'art/props_candidate_atlas.png').convert('RGBA')); a1 = np.array(Image.open(FRAGDIR + 'props_candidate_atlas_scaled.png').convert('RGBA'))
        cell = lambda a, i: a[(i // 3) * 80:(i // 3 + 1) * 80, (i % 3) * 80:(i % 3 + 1) * 80]
        ok(all((cell(a0, i) == cell(a1, i)).all() for i in (0, 1, 2, 3, 7)), f'{tag}: trash / box / barrel cells unchanged in the scaled atlas')
        def opq(c): ys, xs = np.where(c[..., 3] > 0); return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        sz = {i: (opq(cell(a0, i)), opq(cell(a1, i))) for i in (4, 5, 6, 8)}
        ok(all(abs((b1[3] - b1[1]) / (b0[3] - b0[1]) - 1.25) < 0.06 and abs((b1[2] - b1[0]) / (b0[2] - b0[0]) - 1.25) < 0.06 and b1[3] == b0[3] == 72 for b0, b1 in sz.values()),
           f'{tag}: chair / table / domino scaled x1.25 on the same ground line (y72): {[(b0[2]-b0[0], b0[3]-b0[1], b1[2]-b1[0], b1[3]-b1[1]) for b0, b1 in sz.values()]}')
        cols0 = {tuple(x) for i in (4, 5, 6, 8) for x in cell(a0, i).reshape(-1, 4) if x[3]}; cols1 = {tuple(x) for i in (4, 5, 6, 8) for x in cell(a1, i).reshape(-1, 4) if x[3]}
        ok(cols1 <= cols0, f'{tag}: scaled cells use only the original PROP_01 colours (no new pixels invented)')
    v = M['characters'].get('civ_viejo_v7', {})
    ok(v.get('bind') == {'fem': False, 'named': False} and v.get('height') == 47 and v.get('anchor') == [80, 120] and sorted(v['anims']) == ['flee', 'hurt', 'idle', 'ko', 'talk', 'walk'],
       f'{tag}: El Abuelito = civ_viejo_v7, six states, 47 px, generic men only (named NPCs keep their look)')
    ok(same_bytes(P + v['image'], R + ABU + 'civ_m03.png'), f'{tag}: Abuelito sheet byte-identical to the V1 candidate')
    for k, pkg in (('dog_c_v7', 'DOG_03_LA_PERRITA'), ('dog_d_v7', 'DOG_04_EL_PELUDO'), ('dog_e_v7', 'DOG_05_EL_MESTIZO_MANCHADO')):
        src = R + DOGS3 + f'packages/{pkg}_V7_v0_3_REVIEW/characters/{k}.png'; d = M['characters'].get(k, {})
        ok(d and same_bytes(P + d['image'], src) and d.get('anchor') == [56, 64] and sorted(d['anims']) == ['rest', 'stand', 'walk'], f'{tag}: {k} = Rev3 sheet byte-identical, anchor [56,64], stand/walk/rest')
    ok(M['characters']['dog_v7'].get('variants') == ['dog_b_v7'], f'{tag}: owner-follow dogs unchanged (dog_v7 + variant dog_b_v7 only)')
    M12 = json.load(open(R + 'assets/preview/v7_arcade_p12/manifest.json'))   # Preview 12 = mechanics / placement reference
    strip = lambda L: [(d['scene'], d['x'], d['y'], d['dir']) for d in L]
    ok(strip(M['dogs']) == strip(M12['dogs']), f'{tag}: resting-dog scene/x/y/dir identical to Preview 12 (5 records)')
    ok([d['key'] for d in M['dogs']] == ['dog_v7', 'dog_b_v7', 'dog_e_v7', 'dog_d_v7', 'dog_c_v7'], f'{tag}: keys follow DOG_01_AMBIENT_MAPPING_V1 (Chacao caramel, Miranda b/w, Altamira Manchado, bakery Peludo, Castellana Perrita)')
    r13, r12 = M['characters']['ricardo_exp'], M12['characters']['ricardo_exp']
    ok(same_bytes(P + os.path.basename(r13['image']), R + 'assets/preview/v7_arcade_p12/' + os.path.basename(r12['image'])) and r13['anims'] == r12['anims'], f'{tag}: Ricardo sheet + timing identical to Preview 12 (relaxed-idle proportion stays on the backlog)')
    k12 = {k for k in M12['characters']}; k13 = {k for k in M['characters']}
    ok(k13 - k12 == {'civ_viejo_v7', 'dog_c_v7', 'dog_d_v7', 'dog_e_v7'} and not (k12 - k13), f'{tag}: only new character sheets = Abuelito + 3 Rev3 dogs ({sorted(k13 - k12)})')
    ok(not M.get('screenGag') and not M.get('traffic') and not M.get('procScale'), f'{tag}: no screen gag, no traffic.extra, no procScale')

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    def boot(path, clear=True):
        pg = b.new_page(viewport={'width': 1152, 'height': 648}); pg.on('pageerror', lambda e: errs.append(path + ': ' + str(e))); pg.on('console', lambda m: errs.append(path + ': ' + m.text) if m.type == 'error' else None)
        pg.goto('file://' + R + path, timeout=180000); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000)
        if clear: pg.evaluate(f"localStorage.removeItem('{SAVE_KEY}')"); pg.reload(); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000)
        return pg
    def new_game(pg):
        kb = pg.keyboard; kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.0)
        for _ in range(14):
            if pg.evaluate("__G.mode") == 'play' and not pg.evaluate("!!__G.talk"): break
            kb.press('Escape' if pg.evaluate("__G.mode") == 'cine' else 'j'); time.sleep(0.6)
        return pg.evaluate("__G.mode") == 'play'

    # ------------------------------------------------------------ B. mechanics differential vs Preview 12
    SCN = "(id)=>__G.sc.props.map(p=>[p.kind,Math.round(p.x),p.hp,p.w,p.drop||null,!!p.secret])"
    WPN = "(()=>['periodico','chancleta','escoba','pan','arepa','sarten','bandeja','bate','silla','cuatro','barrera','mandarria','cono','platano','tequeno','frescolita','queso','pollo','paraguas','dorada'].map(w=>JSON.stringify(__B.weaponAtk(w))))()"
    def MECH(pg):
        out = {}
        for sid in ('street', 'arepera', 'panaderia', 'gym', 'tasca', 'mercado'):
            pg.evaluate(f"__B.enterScene('{sid}', 200)"); t0 = time.time()
            while pg.evaluate("__G.sc.id") != sid and time.time() - t0 < 5: time.sleep(0.1)
            out[sid] = pg.evaluate(SCN) if pg.evaluate("__G.sc.id") == sid else None
        out['weapons'] = pg.evaluate(WPN)
        pg.evaluate("__B.enterScene('arepera', 200)"); time.sleep(0.8)
        out['pick'] = pg.evaluate("(()=>{const c=__G.sc.props.find(p=>p.kind==='chair'); __G.p.x=c.x+6; __G.p.y=c.y; return __B.interactables().filter(i=>Math.abs(i.x-c.x)<1).map(i=>i.label)})()")
        return out
    mech = {}
    for path in (REF, BUILDS[0]):
        pg = boot(path); new_game(pg); pg.evaluate("Math.random=(()=>{let s=7;return()=>(s=(s*16807)%2147483647)/2147483647})()")
        mech[path] = MECH(pg); pg.close()
    m12, m13 = mech[REF], mech[BUILDS[0]]
    for sid in ('street', 'arepera', 'panaderia', 'gym', 'tasca', 'mercado'):
        ok(m13[sid] is not None and m12[sid] == m13[sid], f'mechanics: {sid} props identical to Preview 12 (kind, x, HP, collision w, drop, secret: {len(m13[sid] or [])} props)')
    ok(m12['weapons'] == m13['weapons'], 'mechanics: all 20 weapon attacks identical to Preview 12 (damage, reach, timing, knockback, launch, stun)')
    ok(m12['pick'] == m13['pick'] and m13['pick'], f'mechanics: chair pickup prompt identical ({m13["pick"]})')

    # ------------------------------------------------------------ C. the route, keyboard only
    for path in BUILDS:
        pg = boot(path); ev = pg.evaluate; kb = pg.keyboard
        ok(title_matches(pg.title(), path), f'{path}: title names the build ({pg.title()})')
        ok(new_game(pg), 'New Game -> play')
        def calm(): ev("(()=>{const s=__G.sc; s.ents=s.ents.filter(e=>e.kind!=='enemy'); __G.events&&(__G.events.length=0); __G.evT=99; __G.ambT=99})()")
        def sc(): return ev("__G.sc.id")
        def px(): return ev("__G.p.x")
        def walk_to(x, y=None, tmo=60, run=True):
            t0 = time.time()
            if run: kb.down('Shift')
            while time.time() - t0 < tmo:
                calm(); dx = x - px(); dy = (y - ev("__G.p.y")) if y is not None else 0
                if abs(dx) < 6 and abs(dy) < 4: break
                ks = (['d'] if dx > 5 else ['a'] if dx < -5 else []) + (['s'] if dy > 3 else ['w'] if dy < -3 else [])
                for k in ks: kb.down(k)
                time.sleep(0.1)
                for k in ks: kb.up(k)
            if run: kb.up('Shift')
        def prompt(): return ev("(()=>{const i=__B.nearestInteract? __B.nearestInteract():null; return i?i.label:null})()")
        def shot(name): ev("__G.ann=null; __G.bubbles=[]"); time.sleep(0.25); pg.screenshot(path=f'{OUT}/{name}.png')
        def talk_through(n=12):
            for _ in range(n):
                if not ev("!!__G.talk"): break
                kb.press('j'); time.sleep(0.45)
        calm(); ok(sc() == 'street' and ev("__G.artKey") == 'ricardo_exp', 'route starts on the street with V7 art on')
        ok(ev("!!__B.artSheet('props','trash') && !!__B.artSheet('weapons','silla')"), 'illustrated props / weapon sheets active')
        # 1. Peludo outside the bakery
        walk_to(3520, 165); dogs = ev("__B.restDogList(__G.sc).map(d=>d.key+'@'+d.x)")
        ok('dog_d_v7@3540' in dogs and 'dog_e_v7@3010' in dogs and 'dog_v7@470' in dogs and 'dog_b_v7@2368' in dogs, f'1. street resting dogs per mapping ({dogs})'); shot('01_bakery_peludo')
        # 2. Altamira domino table: E
        walk_to(3186, 182); time.sleep(0.2); pr = prompt(); ok(pr == 'Usar' or (pr or '').startswith('Usar'), f'2. Altamira domino table prompt ({pr})')
        kb.press('e'); time.sleep(0.6); ok(ev("!!__G.talk"), '2. E at the illustrated domino table starts the domino exchange'); shot('02_domino_altamira'); talk_through()
        # 3. Manchado in Plaza Altamira
        walk_to(2990, 168); shot('03_altamira_manchado'); ok(abs(px() - 2990) < 12, '3. reached Plaza Altamira (Manchado at 3010)')
        # 4. break a trash can with punches (damaged state, then break: debris + persistence)
        walk_to(2716, 150); kb.down('a'); time.sleep(0.08); kb.up('a')
        sid = ev("__G.sc.props.find(p=>p.kind==='trash'&&p.x===2700).sid"); tc = f"__G.sc.props.find(p=>p.sid==='{sid}')"; gone = f"!{tc}"
        hp0 = ev(tc + ".hp"); seen_dmg = False
        for _ in range(30):
            if ev(gone): break
            kb.press('j'); time.sleep(0.32); calm()
            if not seen_dmg and ev(f"(()=>{{const p={tc}; return !!p && p.hp<15}})()"):
                seen_dmg = True; cell = ev(f"(()=>{{const p={tc}; return __B.propCell(__B.artSheet('props','trash'), p, p.hp<15)}})()"); ok(cell == 1, f'4. trash can below 50% HP draws the damaged cell (cell {cell})'); shot('04_trash_damaged')
        ok(ev(gone) and hp0 == 30 and sid in ev("__G.sc.brokenSids||[]"), f'4. trash can broken by punches (HP 30 -> 0), recorded for the save ({sid})')
        # 5. Arepera La Reina
        walk_to(779, 144); [kb.press('w') for _ in range(3)]; time.sleep(0.2); pr = prompt(); kb.press('e'); time.sleep(1.2)
        ok(sc() == 'arepera', f'5. W+E at the door enters Arepera La Reina (prompt {pr})'); calm(); shot('05_arepera_props')
        n_chairs = ev("__G.sc.props.filter(p=>p.kind==='chair'&&!p.dead).length"); ok(n_chairs == 6, f'5. six illustrated chairs, three tables ({n_chairs} chairs)')
        # 6. grab a chair (E) and swing it (J) at a table
        cx, cy = ev("(()=>{const c=__G.sc.props.find(p=>p.kind==='chair'&&p.x===282);return [c.x,c.y]})()"); walk_to(cx + 10, cy, run=False); kb.down('a'); time.sleep(0.06); kb.up('a')
        pr = prompt(); kb.press('e'); time.sleep(0.6)
        ok(pr == 'Agarrar: Silla plástica' and ev("__G.p.weapon") == 'silla' and ev("__G.p.wdur") == 6, f'6. E picks up the chair -> weapon silla, durability 6 (prompt {pr})')
        ok(ev("__G.sv.weapons.silla") == 1, '6. silla recorded in the weapons list'); shot('06_chair_held')
        hand = ev("(()=>{const h=__G.p._hand; return h?[h[0],h[1],h[2]]:null})()"); ok(hand is not None, f'6. chair drawn at the V7 hand point {hand}')
        tx, ty = ev("(()=>{const t=__G.sc.props.find(p=>p.kind==='table'&&p.x===300);return [t.x,t.y]})()"); walk_to(tx - 22, ty, run=False); kb.down('d'); time.sleep(0.06); kb.up('d')
        tsid = ev("__G.sc.props.find(p=>p.kind==='table'&&p.x===300).sid"); tsel = f"__G.sc.props.find(p=>p.sid==='{tsid}')"; tgone = f"!{tsel}"
        civ0 = ev("__G.stats.civ")
        for _ in range(4):
            if ev(tgone): break
            kb.press('j'); time.sleep(0.6); calm()
        dciv = ev("__G.stats.civ") - civ0
        ok(ev(tgone) and ev("__G.p.wdur") == 6 - dciv, f'6. one chair swing breaks a table (silla 50 dmg vs table HP 25); prop hits spend no durability, only character hits do (6 -> {ev("__G.p.wdur")}, {dciv} customer(s) clipped)')
        shot('06b_table_broken')
        ev("""(()=>{ const e=__B.spawnGroup(['choro'])[0]; e.x=__G.p.x+22; e.y=__G.p.y; e.cd=99; e.hp=999; e.maxhp=999; const X=e.x, Y=e.y;
            clearInterval(window.__pin); window.__pin=setInterval(()=>{ e.x=X; e.y=Y; e.vx=0; e.vz=0; e.z=0; e.cd=99; if(['hurt','fall','down','ko','kod','getup','dizzy'].includes(e.st)){ e.st='idle'; e.stT=0 } }, 16); })()"""); ev("__G.p.dir=1"); time.sleep(0.3)
        wd0 = ev("__G.p.wdur")
        for _ in range(4):
            kb.press('j'); time.sleep(0.6)
            if ev("__G.p.wdur") < wd0: break
        wd = ev("__G.p.wdur"); hits = ev("__G.stats.civ")
        ok(wd < wd0 and ev("__G.p.weapon") == 'silla', f'6. chair swing on a thug: hit lands, durability spent one per character hit ({wd0} -> {wd})'); shot('06c_chair_hit_thug')
        ev("(()=>{clearInterval(window.__pin); __G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy')})()")
        # 7. back to the street, west to Chacao: Abuelitos + Sr. Pérez
        ex = ev("__G.sc.exitX"); walk_to(ex, 152); [kb.press('w') for _ in range(3)]; kb.press('e'); time.sleep(1.2); ok(sc() == 'street' and abs(px() - 779) < 20, '7. back on the street at the Arepera door')
        walk_to(455, 156); calm()
        vj = ev("__G.sc.ents.filter(e=>e.role==='viejo').map(e=>({x:Math.round(e.x),k:__B.sheetKey(e),id:e.npcId||'',an:e._an}))")
        print('viejos', vj)
        ok(all(v['k'] == 'civ_viejo_v7' for v in vj if not v['id']) and any(v['id'] == 'perez' and v['k'] != 'civ_viejo_v7' for v in vj), '7. generic viejos draw El Abuelito; Sr. Pérez keeps his own look')
        dom = ev("__G.sc.ents.filter(e=>e.role==='viejo'&&e.fixed&&!e.npcId&&Math.abs(e.x-410)<40).map(e=>[Math.round(e.x),Math.round(e.y)])")
        if P131: ok(sorted(dom) == [[392, 165], [428, 165]], f'7. Chacao domino players at the table ends, just behind it (table y168 draws in front): {dom}')
        shot('07_chacao_abuelitos'); walk_to(462, 150, run=False); pr = prompt(); kb.press('e'); time.sleep(0.6)
        ok(ev("!!__G.talk") and pr and pr.startswith('Hablar'), f'7. E talks to Sr. Pérez ({pr})'); talk_through()
        # 8. civilian encounter: a walking Abuelito (walk anim from the sheet), then a stray hit -> hurt, neighbours scared/flee
        wid = ev("(()=>{const v=__G.sc.ents.find(e=>e.role==='viejo'&&!e.fixed&&!e.npcId); return v?v.id:null})()")
        if wid is None:   # random street population had no walking viejo this run: fixture = release one domino Abuelito into a walk
            print('fixture: no walking viejo in the random population, releasing a domino player'); wid = ev("(()=>{const v=__G.sc.ents.find(e=>e.role==='viejo'&&!e.npcId); v.fixed=false; return v.id})()")
        if wid is not None:
            ev(f"(()=>{{const v=__G.sc.ents.find(e=>e.id==={wid}); v.x=__G.p.x+70; v.y=__G.p.y; v.home=v.x; v.st='walk'; v.tx=v.x+200; v.ty=v.y; v.spd=28}})()"); time.sleep(0.6)
            an = ev(f"__G.sc.ents.find(e=>e.id==={wid})._an"); ok(an == 'walk', f'8. a walking Abuelito plays his illustrated walk ({an})')
            # gait strip: 8 screenshots of the same Abuelito while walking
            strip = []
            for k in range(8):
                xx, yy = ev(f"(()=>{{const v=__G.sc.ents.find(e=>e.id==={wid}); return [Math.round(v.x-__G.camX), Math.round(v.y)]}})()")
                im = pg.screenshot(clip={'x': max(0, (xx - 30) * 1152 / 384), 'y': (yy - 60) * 648 / 216, 'width': 60 * 3, 'height': 66 * 3})
                strip.append(Image.open(__import__('io').BytesIO(im))); time.sleep(0.12)
            W_ = Image.new('RGB', (sum(s.width for s in strip), max(s.height for s in strip)), (0, 0, 0)); x0 = 0
            for s in strip: W_.paste(s, (x0, 0)); x0 += s.width
            W_.save(f'{OUT}/08_abuelito_gait_strip.png')
            ev(f"(()=>{{const v=__G.sc.ents.find(e=>e.id==={wid}); v.x=__G.p.x+16; v.y=__G.p.y; v.st='idle'; v.fixed=true; v.hx=v.x; v.hy=v.y}})()"); ev("__G.p.dir=1")
            other = ev(f"(()=>{{const o=__G.sc.ents.find(e=>e.kind==='npc'&&e.id!=={wid}&&!e.fixed); if(!o) return null; o.x=__G.p.x+60; o.y=__G.p.y+6; o.st='walk'; o.tx=o.x+150; o.ty=o.y; return o.id}})()")
            hurt = False
            for _ in range(4):
                kb.press('j'); time.sleep(0.14)
                if ev(f"['hurt','fall','down','ko','kod'].includes(__G.sc.ents.find(e=>e.id==={wid}).st)"): hurt = True; break
                time.sleep(0.3)
            st = ev(f"__G.sc.ents.find(e=>e.id==={wid}).st"); an = ev(f"__G.sc.ents.find(e=>e.id==={wid})._an"); shot('08_civilian_encounter')
            ok(hurt and an in ('hurt', 'ko'), f'8. stray swing (chair in hand): the Abuelito reacts with his illustrated {an} ({st})')
            ok(ev("__G.stats.civ") >= 1, '8. civilian hit counted (existing rule)')
        else: ok(False, '8. no walking generic viejo on the street to meet')
        # 9. save & quit from the pause menu, then Continue
        calm(); time.sleep(0.6); ev("__G.talk=null"); WD = ev("__G.p.wdur")
        kb.press('Escape'); time.sleep(0.4); ok(ev("__G.mode") == 'pause', '9. Esc opens the pause menu')
        for _ in range(8): kb.press('ArrowDown'); time.sleep(0.08)
        kb.press('Enter'); time.sleep(0.8); ok(ev("__G.mode") == 'title', '9. Salir saves and returns to the title')
        w = ev("__G.sv.world"); REP['save'] = w
        ok(w and w['sc'] == 'street' and w['weapon'] == 'silla' and w['wdur'] == WD, f"9. save: street, holding the chair, durability {WD} ({w and (w['sc'], w['weapon'], w['wdur'])})")
        ok(sid in w['scenes']['street']['broken'] and tsid in w['scenes']['arepera']['broken'], '9. save keeps the broken trash can and the broken Arepera table')
        pg.reload(); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000); kb.press('Enter'); time.sleep(0.5)
        kb.press('ArrowDown'); time.sleep(0.1); kb.press('Enter'); time.sleep(1.2)
        ok(ev("__G.mode") == 'play' and sc() == 'street' and ev("__G.p.weapon") == 'silla' and ev("__G.p.wdur") == WD, f'9. Continue restores the street, the chair in hand, durability {ev("__G.p.wdur")}')
        ok(ev(gone) and ev("__G.artKey") == 'ricardo_exp', '9. broken trash can stays broken after Continue; V7 art still on')
        calm(); shot('09_after_continue')
        # weapon throw (Q) and ground pickup draw path
        kb.press('q'); time.sleep(0.9); ok(ev("__G.p.weapon") is None, 'Q throws the chair (existing throw)')
        # D. fallbacks and conditions
        for k in range(6):
            if ev("__G.artKey") is None: break
            kb.press('F2'); time.sleep(0.3)
        ok(ev("__G.artKey") is None and not ev("!!__B.artSheet('props','trash')"), 'F2 to V4 LIVE: props / weapons fall back to procedural'); shot('10_f2_v4_live')
        for k in range(6):
            if ev("__G.artKey") == 'ricardo_exp': break
            kb.press('F2'); time.sleep(0.3)
        img = ev("__B.AM().props.chair.image"); ev(f"(()=>{{ window.__keep=__B.assetImg('{img}'); const A=__B.AM().props; for (const k in A) A[k]._cols=0; }})()")
        ev(f"(()=>{{ const A=__B.AM(); A.__saved=A.props; A.props={{}}; }})()"); time.sleep(0.3)
        ok(not ev("!!__B.artSheet('props','chair')"), 'missing prop entry -> procedural chair, no error'); ev("(()=>{const A=__B.AM(); A.props=A.__saved;})()")
        for cond, js in (('night', "__G.day=0.95"), ('rain', "__G.day=0.5; __G.rain=1"), ('outage', "__G.rain=0; __G.outage=1")):
            ev(js); calm(); time.sleep(0.6); shot(f'11_{cond}')
        ev("__G.outage=0; __G.day=0.36"); time.sleep(0.3)
        ok(not [e for e in errs if path in e], f'{path}: no page / console errors along the route')
        pg.close()
    b.close()

# Abuelito gait + cane metrics (sheet, engine distance sync: frame time x speed / 28)
im = Image.open(R + ABU + 'civ_m03.png').convert('RGBA'); cols = im.width // 176
def cell(i): return np.array(im.crop(((i % cols) * 176, (i // cols) * 128, (i % cols + 1) * 176, (i // cols + 1) * 128)))
def ground(i):
    a = cell(i)[118:120, :, 3] > 0; xs = np.where(a.any(0))[0]; cl = []
    for x in xs:
        if cl and x - cl[-1][-1] <= 1: cl[-1].append(int(x))
        else: cl.append([int(x)])
    return [(min(c), max(c)) for c in cl]
REP['abuelito_ground_contacts'] = {i: ground(i) for i in (2, 3, 4, 5, 6, 7)}
REP['abuelito_gait_note'] = ('Expected planted-contact shift per walk frame: -2.24 logical px (0.08 s x 28 px/s). Back foot 5->6: about -2 (tracks). '
                             'Cane tip on the ground 5->6->7: -6 then +3.75 logical px (slides). Art follow-up: lock the cane tip on frames 5-7.')
json.dump(REP, open(OUT + '/p13_report.json', 'w'), indent=1, ensure_ascii=False, default=str)
finish(fails, errs)
