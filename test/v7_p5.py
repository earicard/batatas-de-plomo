"""V7 Arcade Transformation Preview 5 "Caracas Viva" (dist/preview_v7_arcade_p5.html): visual animation continuity.
Every reachable Ricardo attack is drawn from the V7 sheet (genuine V7 art or a documented PROVISIONAL V7 substitute), never from
V4 cells; the contact pose covers the real damage window; ATK timing/damage/reach identical to production; both facings; combos
through real input; weapons; movement interruptions; HP stays Infinity. Writes the coverage matrix + screenshots."""
import time, os, json
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
from _harness import R, evidence; OUT = (R + os.environ['P_OUT']) if os.environ.get('P_OUT') else evidence('v7_p5_screens'); os.makedirs(OUT, exist_ok=True)
URL = h_url('dist/preview_v7_arcade_p5.html'); NUM = os.environ.get('P_NUM', '5'); PROD = 'file://' + R + 'dist/index.html'
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
REC = """(()=>{window.__rec=[]; window.__recOn=true;
  (function f(){ if(!window.__recOn) return; const p=__G.p;
    window.__rec.push({st:p.st, an:p._an, fi:p._fi, t:p.atk?+p.atk.t.toFixed(4):null, pose:p.atk&&p.atk.A.pose, a0:p.atk&&p.atk.A.a[0], a1:p.atk&&p.atk.A.a[1], d:p.atk&&p.atk.A.d,
      dir:p.dir, hand:p._hand, key:__G.artKey, hp:p.hp, ehp:__G.sc.ents.filter(e=>e.kind==='enemy').map(e=>e.hp)});
    requestAnimationFrame(f); })(); })()"""
ATTACKS = ['jab', 'cross', 'slap', 'kick', 'round', 'upper', 'mandarria', 'jkick', 'charge', 'batatazo', 'terremoto', 'lipazo', 'barrigazo', 'slam', 'volumen', 'nacional']
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    # production ATK table (mechanics reference)
    pp = b.new_page(); pp.goto(PROD); time.sleep(1.5); prodATK = pp.evaluate("JSON.stringify(__B.ATK)"); prodW = pp.evaluate("JSON.stringify(['escoba','bate','chancleta','mandarria','pollo'].map(w=>__B.weaponAtk(w)))"); pp.close()
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}); pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    ev = pg.evaluate; kb = pg.keyboard
    pg.goto(URL); time.sleep(1.8); ev("localStorage.removeItem('batatas_plomo_v1_v7preview')"); pg.reload(); time.sleep(1.8)
    ok(title_matches(pg.title(), h_build('dist/preview_v7_arcade_p5.html')) if version(h_build('dist/preview_v7_arcade_p5.html')) != '5' else ('PREVIEW 5' in pg.title() or 'ARCADE 5' in pg.title()), f'title names the build under test ({pg.title()})')
    pg.screenshot(path=OUT + '/title.png')
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.6); kb.press('Escape'); time.sleep(0.8)
    ok(ev("__G.mode") == 'play' and ev("__G.artKey") == 'ricardo_exp', 'gameplay boots with V7 Ricardo')
    ok(ev("JSON.stringify(__B.ATK)") == prodATK and ev("JSON.stringify(['escoba','bate','chancleta','mandarria','pollo'].map(w=>__B.weaponAtk(w)))") == prodW, 'ATK + weapon tables identical to production (timing, damage, reach, knockback)')
    # ---------- 1. sheet audit: every V7 sheet holds only V7 cells; classify every animation
    aud = ev("""(()=>{const C=__B.AM().characters, live=C.ricardo.anims, out={};
      for (const k of Object.keys(C).filter(k=>k.startsWith('ricardo_exp'))) { const r=C[k], o={cells:0, anims:{}};
        for (const [n,a] of Object.entries(r.anims)) { o.anims[n] = a.provisional ? 'provisional' : a.aliasOf ? 'alias:'+a.aliasOf : 'v7'; o.cells=Math.max(o.cells, ...a.frames.map(f=>typeof f==='number'?f:f.i)) }
        o.missing = Object.keys(live).filter(n=>!r.anims[n]); out[k]=o } return out})()""")
    import glob; BATCH = expect('ricardo_batch', h_build('dist/preview_v7_arcade_p5.html')) or 'v7_play'; NCELLS = len([f for f in glob.glob(R + f'art/ricardo/wip/{BATCH}/ricardo_*_[0-9][0-9].png')])   # cells delivered in the build's own batch (version-aware)
    for k, o in aud.items():
        ok(o['cells'] < NCELLS and not o['missing'], f'{k}: all {len(o["anims"])} animations present, only the {NCELLS} delivered V7 cells referenced (max index {o["cells"]}), missing {o["missing"]}')
    REP['classification'] = aud['ricardo_exp']['anims']
    clear = lambda x=2900, d=1: ev(f"clearInterval(window.__pin); __G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.bubbles=[]; __G.ann=null; __G.p.x={x}; __G.p.y=176; __G.p.z=0; __G.p.vz=0; __G.p.dir={d}; __G.camX={x}-190; __G.p.calmT=0; __G.p.st='idle'; __G.p.atk=null; __G.meter=100; __G.sv.unlock.terremoto=1; __G.sv.unlock.nacional=1")
    def dummy(dx):   # a choro standing still in reach (AI frozen)
        ev(f"(()=>{{const L=__B.spawnGroup(['choro']); const e=L[0]; e.x=__G.p.x+{dx}; e.y=__G.p.y; e.cd=99; e.hp=999; e.maxhp=999; const X=e.x; clearInterval(window.__pin); window.__pin=setInterval(()=>{{e.x=X; e.vx=0; e.vz=0; e.z=0; if(['hurt','fall','down','getup','ko','kod'].includes(e.st)) {{e.st='idle'}}}}, 4)}})()")
    def run_atk(name, d=1, weapon=None):
        clear(2900, d); dummy(18 * d); time.sleep(0.15)
        if name == 'jkick' or name == 'slam': ev("__G.p.z=30; __G.p.vz=60")
        ev("window.__recOn=false"); ev(REC)
        if weapon: ev(f"__G.p.weapon='{weapon}'; __G.p.wdur=99; __B.startAtk(__G.p,'weapon',__B.weaponAtk('{weapon}'))")
        else: ev(f"__B.startAtk(__G.p,'{name}')")
        time.sleep(2.6 if name == 'nacional' else 1.4); ev("window.__recOn=false"); rec = ev("window.__rec"); ev("__G.p.weapon=null")
        return [x for x in rec if x['st'] == 'atk']
    MAT = {}
    sheet = ev("__B.AM().characters.ricardo_exp.anims")
    for name in ATTACKS + ['weapon:escoba', 'weapon:bate', 'weapon:chancleta', 'weapon:mandarria']:
        for d in (1, -1):
            w = name.split(':')[1] if name.startswith('weapon:') else None
            fr = run_atk(name, d, w)
            if not fr: ok(False, f'{name} dir {d}: attack never drawn'); continue
            an = fr[0]['an']; A = sheet[an]
            seqi = [f if isinstance(f, int) else f['i'] for f in A['frames']]
            if A.get('contact'): cc = set(seqi[A['contact'][0]:A['contact'][1] + 1])
            elif an == 'jumpkick': cc = set(seqi)   # B7: every cell is an active-extension contact pose (package contact_frames 1-3)
            else:   # delivered V7 attack: contact = cell drawn at the middle of the window via syncWeights (cell 4)
                wts = A['syncWeights']; tot = sum(wts); mid = (fr[0]['a0'] + fr[0]['a1']) / 2 / fr[0]['d'] * tot; acc = 0; k = 0
                while k < len(wts) - 1 and mid >= acc + wts[k]: acc += wts[k]; k += 1
                cc = {seqi[k]}
            inwin = [x for x in fr if x['a0'] + 0.004 <= x['t'] <= x['a1'] - 0.004 and x['a0'] < x['d']]
            bad = [x['fi'] for x in inwin if x['fi'] not in cc]
            keys = {x['key'] for x in fr}; anims = {x['an'] for x in fr}
            ok(keys == {'ricardo_exp'} and len(anims) == 1, f'{name} dir {d}: whole attack from the V7 sheet as "{an}" ({"PROVISIONAL" if A.get("provisional") else "V7 art"})')
            if inwin: ok(not bad, f'{name} dir {d}: contact pose on screen for the whole damage window ({len(inwin)} frames, off {bad[:4]})')
            if w: ok(all(x['hand'] for x in fr), f'{name} dir {d}: weapon grip from the V7 cell every frame')
            if d == 1: MAT[name] = {'anim': an, 'status': 'PROVISIONAL' if A.get('provisional') else 'V7', 'frames_seen': sorted({x['fi'] for x in fr}), 'note': A.get('note', '')}
    REP['attacks'] = MAT
    ok(ev("__G.p.hp === Infinity"), 'Ricardo hp Infinity after every attack')
    # ---------- 2. real-input combos: jab > cross > slap, kick > roundhouse, both facings; damage = production values
    for d in (1, -1):
        clear(2900, d); dummy(18 * d); time.sleep(0.1); ev(REC)
        for _ in range(3): kb.press('j'); time.sleep(0.16)
        time.sleep(0.6); ev("window.__recOn=false"); rec = ev("window.__rec")
        seq = []; [seq.append(x['an']) for x in rec if x['st'] == 'atk' and (not seq or seq[-1] != x['an'])]
        if not seq: print('  DIAG', ev("JSON.stringify([__G.mode, !!__G.talk, __G.inputLock, __G.p.st, __G.p.weapon, !!__G.cine, __G.p.z])"), sorted({str(x['st']) for x in rec}))
        hp = [x['ehp'][0] for x in rec if x['ehp']]; drops = [hp[i - 1] - hp[i] for i in range(1, len(hp)) if hp[i] < hp[i - 1]]
        ok(seq == ['punch', 'cross', 'slap'] and all(x['key'] == 'ricardo_exp' for x in rec), f'J J J dir {d}: jab > cross > slap all V7 sheet {seq}')
        ok(len(drops) >= 3 and 9 <= drops[0] <= 11 and 11 <= drops[1] <= 13 and 20 <= drops[2] <= 25, f'J J J dir {d}: damage {drops[:3]} (production dmg 10/12/22 x 0.9-1.12)')
        if d == 1: pg.screenshot(path=OUT + '/combo_slap_finisher.png')
        clear(2900, d); dummy(18 * d); time.sleep(0.1); ev(REC)
        for _ in range(2): kb.press('k'); time.sleep(0.2)
        time.sleep(0.6); ev("window.__recOn=false"); rec = ev("window.__rec")
        seq = []; [seq.append(x['an']) for x in rec if x['st'] == 'atk' and (not seq or seq[-1] != x['an'])]
        ok(seq == ['kick', 'roundhouse'], f'K K dir {d}: kick > roundhouse {seq}')
    # ---------- 3. movement interruptions: walk/run/jump/relaxed into attacks and back, never a V4 frame
    allrec, reached = [], set()
    def seg(name, fn, want):
        for _ in range(3):
            clear(); time.sleep(0.25); ev(REC); fn(); time.sleep(0.9); ev("window.__recOn=false"); rec = ev("window.__rec"); allrec.extend(rec)
            an = {x['an'] for x in rec}
            if want in an: break
        reached.add(want if want in an else None); print('  ', name, sorted(a for a in an if a))
    def tap(k): kb.down(k); time.sleep(0.05); kb.up(k)
    def walkp(): kb.down('d'); time.sleep(0.4); tap('j'); time.sleep(0.2); kb.up('d')
    def runp(): kb.down('Shift'); kb.down('d'); time.sleep(0.5); tap('j'); time.sleep(0.3); kb.up('d'); kb.up('Shift')
    def runk(): kb.down('Shift'); kb.down('d'); time.sleep(0.5); tap('k'); time.sleep(0.3); kb.up('d'); kb.up('Shift')
    def jumpk(): kb.down('d'); tap('Space'); time.sleep(0.15); tap('k'); time.sleep(0.6); kb.up('d')
    def jumpp(): tap('Space'); time.sleep(0.15); tap('j'); time.sleep(0.6)
    def upp(): kb.down('w'); time.sleep(0.15); tap('j'); kb.up('w')
    def downp(): kb.down('s'); time.sleep(0.15); tap('j'); kb.up('s')
    def upk(): kb.down('w'); time.sleep(0.15); kb.down('k'); time.sleep(0.05); kb.up('k'); kb.up('w')
    def downk(): kb.down('s'); time.sleep(0.15); tap('k'); kb.up('s')
    def slamk(): tap('Space'); time.sleep(0.15); kb.down('s'); tap('k'); time.sleep(0.6); kb.up('s')
    for nm, fn, want in (('walk>jab', walkp, 'punch'), ('run>punch', runp, 'pechazo'), ('run>kick', runk, 'barrigazo'), ('jump>kick', jumpk, 'jumpkick'), ('jump>punch', jumpp, 'jumpkick'),
                         ('up+punch', upp, 'uppercut'), ('down+punch', downp, 'mandarria'), ('up+kick', upk, 'roundhouse'), ('down+kick', downk, 'lipazo'), ('jump>down+kick', slamk, 'bellyslam')):
        seg(nm, fn, want)
    ok(all(x['key'] == 'ricardo_exp' for x in allrec) and all(x['an'] for x in allrec), f'movement -> attack interruptions: all {len(allrec)} frames from the V7 sheet')
    ok(None not in reached, f'every input-reachable attack reached through real input {sorted(r for r in reached if r)}')
    # relaxed -> attack
    clear()
    for _ in range(26):
        ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.boss=null"); time.sleep(0.5)
        if ev("__G.p.relaxed"): break
    ok(ev("__G.p.relaxed") is True, 'relaxed after calm'); 
    for _ in range(3):
        ev("__G.talk=null"); ev(REC); kb.down('j'); time.sleep(0.05); kb.up('j'); time.sleep(0.5); ev("window.__recOn=false"); rec = ev("window.__rec")
        if any(x['an'] == 'punch' for x in rec): break
        print('  relaxed retry', sorted({str(x['an']) for x in rec}), ev("[__G.mode, !!__G.talk, __G.p.st]"))
    ok(any(x['an'] == 'punch' for x in rec) and all(x['key'] == 'ricardo_exp' for x in rec), 'relaxed -> jab, V7 throughout')
    # ---------- A1 Rev 2 + A3: fighting <-> relaxed transitions, endpoints pixel-continuous
    from PIL import Image; import numpy as np
    V = R + 'art/ricardo/wip/v7_play/'; L = lambda n: np.array(Image.open(V + f'ricardo_{n}.png').convert('RGBA'))
    ok(all(np.array_equal(L('idle_01'), L(x)) for x in ('to_relaxed_01', 'slap_03')), 'A1 Rev 2 idle frame 1 == A3 to_relaxed frame 1 == slap recovery frame 3 (pixel-identical: A3 endpoint jump fixed)')
    idle = ev("__B.AM().characters.ricardo_exp.anims.idle"); ok(len(idle['frames']) == 7 and abs(sum(idle['durations']) - 2.4) < 1e-6 and len({f['i'] for f in idle['frames']}) == 4, 'idle = 4 distinct Rev 2 cells, sequence 1-2-3-4-3-2-1, 2.4 s')
    clear()
    for _ in range(13): ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.boss=null"); time.sleep(0.5)
    ev(REC); ev("(()=>{const L=__B.spawnGroup(['choro']); L[0].x=__G.p.x+120; L[0].cd=99})()"); time.sleep(1.2); ev("window.__recOn=false"); rec = ev("window.__rec")
    an = []; [an.append((x['an'], x['fi'])) for x in rec if not an or an[-1] != (x['an'], x['fi'])]
    names = [a for i, (a, _) in enumerate(an) if i == 0 or a != an[i - 1][0]]
    print('  relaxed -> fight', names, an[:12])
    tf = [f for a, f in an if a == 'to_fight']; idl = [f for a, f in an if a == 'idle']
    first_idle_cell = idle['frames'][0]['i']
    T = ev("__B.AM().characters.ricardo_exp.anims.to_fight.frames")
    ok(names[:3] == ['relaxed', 'to_fight', 'idle'] and tf and tf[-1] == T[-1]['i'] and idl and idl[0] == first_idle_cell, f'relaxed -> to_fight (ends on to_relaxed_01 = canonical pose) -> idle starting on idle_01 ({tf[-1:]} -> {idl[:1]})')
    ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy')")
    # ---------- 4. screenshots of each provisional attack at its contact frame
    for name, f in (('slap', 0.16), ('upper', 0.15), ('round', 0.18), ('mandarria', 0.26), ('batatazo', 0.3), ('terremoto', 0.6), ('lipazo', 0.2), ('charge', 0.2)):
        clear(); dummy(22); time.sleep(0.15); ev(f"__B.startAtk(__G.p,'{name}')"); time.sleep(f); pg.screenshot(path=f'{OUT}/attack_{name}.png')
        time.sleep(1.4)
    clear(); ev("__G.p.weapon='bate'; __G.p.wdur=99"); dummy(22); time.sleep(0.2); ev("__B.startAtk(__G.p,'weapon',__B.weaponAtk('bate'))"); time.sleep(0.2); pg.screenshot(path=OUT + '/attack_weapon_bate.png'); time.sleep(0.6); ev("__G.p.weapon=null")
    ok(ev("__G.p.hp === Infinity"), 'Ricardo hp Infinity (RICARDO NO RECIBE DAÑO)')
    # ---------- 5. fight with V7 choros, civilians, interiors, save, F2 still cycles
    ev("clearInterval(window.__pin)"); clear(); ev("(()=>{const L=__B.spawnGroup(['choro','choro','choro']); L.forEach((e,i)=>{e.x=__G.p.x+60+i*20})})()"); time.sleep(0.3)
    for i in range(24): kb.press('jkjl'[i % 4]); time.sleep(0.18)
    time.sleep(1.0); pg.screenshot(path=OUT + '/fight_v7_choros.png')
    ok(ev("(()=>{const L=__G.sc.ents.filter(e=>e.kind==='enemy' && e.etype==='choro'); return L.length>0 && L.every(e=>__B.sheetKey(e)==='choro_v7')})()"), 'choros drawn from CHORO_01 V7 (C1 preserved)')
    ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __B.enterScene('panaderia', 120)"); time.sleep(1.0); ok(ev("__G.sc.id") == 'panaderia', 'enter interior (panadería)'); pg.screenshot(path=OUT + '/interior_panaderia.png')
    ev("__B.enterScene('street', 3466)"); time.sleep(1.0); ok(ev("__G.sc.id") == 'street', 'back to the street')
    ev("__G.camX=2840-120; __G.p.x=2900"); time.sleep(0.6); pg.screenshot(path=OUT + '/plaza_altamira.png')
    ev("__B.saveGame && __B.saveGame()"); keys = ev("Object.keys(localStorage)"); ok('batatas_plomo_v1_v7preview' in keys and 'batatas_plomo_v1' not in keys, f'save isolated to the preview key {keys}')
    kb.press('F2'); time.sleep(0.3); k2 = ev("__G.artKey"); kb.press('F2'); kb.press('F2'); kb.press('F2'); time.sleep(0.3)
    ok(k2 != 'ricardo_exp', f'F2 still cycles sheets ({k2})')
    ok(not errs, f'no console errors {errs[:3]}')
    b.close()
json.dump(REP, open(OUT + '/p5_report.json', 'w'), indent=1, ensure_ascii=False)
finish(fails, errs)
