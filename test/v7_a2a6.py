"""V7 A2 relaxed breathing + A6 jump / land in real gameplay (dist/preview_v7_arcade_p4.html).
Relaxed: automatic relax after ~5 s calm, 3.0 s breath, reactions stay on relaxed art, instant return to the fighting
stance when enemies approach, no extra input delay from relaxed. Jump/land: frames driven by the real physics
(vz / landing time), physics unchanged (height, air time, horizontal speed), landing only on ground contact,
airborne attacks, weapons. Records a video. RICARDO NO RECIBE DAÑO."""
import time, os, json
from playwright.sync_api import sync_playwright
errs, fails = [], []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
VID = '/tmp/v7a2a6_vid'; os.makedirs(VID, exist_ok=True)
for f in os.listdir(VID): os.remove(os.path.join(VID, f))
REC = """(()=>{window.__rec=[]; window.__recOn=true;
  (function f(){ if(!window.__recOn) return; const p=__G.p, key=__G.artKey, d=__B.sheetForRaw(key||'ricardo'); const [w,s]=__B.ricardoAnimFor(p); const n=__B.resolveAnimFor(d,w); const a=n&&d.anims[n];
    const dl=d.delivered||[], v7=!!(key&&a&&(dl.includes(n)||(a.aliasOf&&dl.includes(a.aliasOf)))); let cell=null, src=a&&a.aliasOf?d.anims[a.aliasOf]:a;
    if(a&&src&&src.cells){ const fr=__B.animFrame(d,n,p.p_animT||p.t,s); const is=src.frames.map(f=>typeof f==='number'?f:f.i); cell=fr.i-(Math.max(...is)-src.cells+1)+1; }
    window.__rec.push({t:performance.now(), st:p.st, w, n, alias:a&&a.aliasOf||null, v7, cell, z:+(p.z||0).toFixed(2), vz:+(p.vz||0).toFixed(1), x:+p.x.toFixed(2), dir:p.dir, relaxed:!!p.relaxed, landT:+(p.landT||0).toFixed(3), atk:p.st==='atk'?p.atk.A.pose:null, hand:JSON.stringify(p._hand), hp:p.hp}); requestAnimationFrame(f); })(); })()"""
REPORT, MARK = {}, {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    T0 = time.time(); pg.goto('file:///home/claude/batatas/dist/preview_v7_arcade_p4.html'); time.sleep(2); ev = pg.evaluate; kb = pg.keyboard
    ev("localStorage.removeItem('batatas_plomo_v1_v7preview')")
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.5); kb.press('Escape'); time.sleep(0.8)
    ok(ev("__G.mode") == 'play' and ev("__G.artKey") == 'ricardo_exp', 'gameplay with consolidated V7')
    def record(fn, tail=0.1):
        ev(REC); fn(); time.sleep(tail); ev("window.__recOn=false"); return ev("window.__rec")
    def hold(keys, secs):
        for k in keys: kb.down(k)
        time.sleep(secs)
        for k in keys: kb.up(k)
    def calm(x=2900):
        ev(f"__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.bubbles=[]; __G.ann=null; __G.p.x={x}; __G.p.y=178; __G.p.dir=1; __G.camX={x}-180; __G.p.weapon=null")
    # ================= A2 relaxed
    calm(); ev("__G.p.calmT=0"); MARK['relax'] = round(time.time() - T0, 2)
    rec = record(lambda: time.sleep(13.0))
    rl = [r for r in rec if r['relaxed']]
    ok(rl and abs((rl[0]['t'] - rec[0]['t']) / 1000 - 5.0) < 0.4, f'relaxes after ~5 s of calm ({(rl[0]["t"] - rec[0]["t"]) / 1000:.2f} s)' if rl else 'relaxes after ~5 s')
    ok(all(r['v7'] and (r['n'] in ('relaxed', 'to_relaxed') or r['alias'] == 'relaxed') for r in rl), f'while relaxed: always V7 relaxed art (incl. reactions {sorted({r["n"] for r in rl if r["alias"]})})')
    seq = [r['cell'] for r in rl]; ch = [i for i in range(1, len(seq)) if seq[i] != seq[i - 1]]
    steps = [seq[i] for i in ch]
    # breath cycle length: time between two starts of cell 1
    starts = [rl[i]['t'] for i in range(1, len(rl)) if rl[i]['cell'] == 1 and rl[i - 1]['cell'] != 1]   # reactions share the relaxed clock, so they count
    cyc = [(starts[i] - starts[i - 1]) / 1000 for i in range(1, len(starts))]
    REPORT['relaxed_cycles_s'] = cyc; REPORT['relaxed_cell_order'] = steps[:14]
    ok(cyc and all(abs(c - 3.0) < 0.1 for c in cyc), f'breathing cycle ≈ 3.0 s {cyc} (order {steps[:12]})')
    ok(all(r['x'] == rl[0]['x'] for r in rl), 'relaxed: no root drift')
    # fighting stance returns as soon as an enemy is near
    ev("__B.spawnGroup(['choro']); const e=__G.sc.ents.filter(e=>e.kind==='enemy').pop(); e.x=__G.p.x+400; e.y=__G.p.y")
    rec = record(lambda: (time.sleep(0.2), ev("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'); e.x=__G.p.x+150})()"), time.sleep(0.6)))
    i_near = next(i for i, r in enumerate(rec) if i > 0 and ev("true") and r['t'] - rec[0]['t'] > 200)
    flip = next((i for i, r in enumerate(rec) if not r['relaxed']), None)
    ok(flip is not None and (rec[flip]['t'] - rec[0]['t']) / 1000 < 0.35 and rec[flip]['n'] in ('idle', 'to_fight') and rec[flip]['v7'], f'enemy within range -> V7 fighting idle within {((rec[flip]["t"] - rec[0]["t"]) / 1000 - 0.2) * 1000 if flip else -1:.0f} ms of approach')
    # relaxed -> attack: no extra input delay (compare press->attack latency relaxed vs fighting)
    def latency(relaxed):
        calm(); ev(f"__G.p.calmT={'9' if relaxed else '0'}"); time.sleep(0.4)
        ok_rel = ev("__G.p.relaxed"); ev("window.__t1=null; window.__lat=null; (function f(){ if(__G.p.st==='atk'){ window.__lat=performance.now()-window.__t1; return } requestAnimationFrame(f) })()")
        ev("window.__t1=performance.now()"); kb.press('j'); time.sleep(0.4); return ok_rel, ev("window.__lat")
    rr_, lr = latency(True); rf_, lf = latency(False)
    REPORT['attack_latency_ms'] = {'relaxed': lr, 'fighting': lf}
    ok(rr_ and not rf_ and lr is not None and lf is not None and lr <= lf + 20, f'relaxed -> jab with no extra delay ({lr:.0f} ms vs {lf:.0f} ms from fighting stance)')
    for keys, nm in ((['d'], 'walk'), (['d', 'Shift'], 'run')):
        calm(); ev("__G.p.calmT=9"); time.sleep(0.3)
        rec = record(lambda: (hold(keys, 0.5), time.sleep(0.4)))
        sq = [r['n'] for r in rec]; sq = [x for i, x in enumerate(sq) if i == 0 or x != sq[i - 1]]
        ok(sq[0] in ('relaxed', 'to_relaxed') and nm in sq and all(r['v7'] for r in rec), f'relaxed -> {nm} -> back, all V7 {sq}')
    calm(); ev("__G.p.calmT=9; __G.p.weapon='bate'; __G.p.wdur=9"); time.sleep(0.6)
    hs = {r['hand'] for r in record(lambda: time.sleep(1.2)) if r['n'] == 'relaxed'}
    ok(hs and 'null' not in hs, f'relaxed with the bat: grip from the relaxed cells {sorted(hs)[:2]}')
    ev("__G.p.weapon=null")
    # ================= A6 jump / land
    def jump(keys=(), extra=None, tail=0.5):
        def go():
            for k in keys: kb.down(k)
            time.sleep(0.12 if keys else 0); kb.press('Space')
            if extra: extra()
            time.sleep(1.0)
            for k in keys: kb.up(k)
        return record(go, tail)
    ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy')"); calm(); ev("__G.p.calmT=0"); time.sleep(0.3); MARK['jumps'] = round(time.time() - T0, 2)
    jk = ev("(()=>{for(const k of ['Space','KeyW','KeyK','Enter']){} return 1})()")
    rec = jump()
    air = [r for r in rec if r['st'] == 'jump']
    if not air:   # jump key may differ
        print('  no jump with Space; trying L / I')
    ok(air, f'stationary jump ({len(air)} airborne display frames)')
    if air:
        peak = max(r['z'] for r in air); t_air = (air[-1]['t'] - air[0]['t']) / 1000
        REPORT['stationary'] = {'peak_z': peak, 'air_s': round(t_air, 3)}
        ok(abs(peak - 230 ** 2 / 1240) < 2.5, f'jump height unchanged: peak z {peak} (physics 42.7)')
        ok(abs(t_air - 2 * 230 / 620) < 0.06, f'air time unchanged: {t_air:.3f} s (physics 0.742)')
        cells = [(r['cell'], r['vz']) for r in air]
        ok(all(r['v7'] and r['n'] == 'jump' for r in air) and 1 not in {c for c, _ in cells}, f'airborne: V7 jump cells 2-4 only (crouch cell 1 not used without anticipation) {sorted({c for c, _ in cells})}')
        ok(all((c == 2) == (vz > 138) for c, vz in cells if abs(vz - 138) > 8) and all((c == 4) == (vz < -69) for c, vz in cells if abs(vz + 69) > 8),
           'airborne pose follows the real vertical speed: takeoff while vz > 138, tuck over the apex, descent below vz -69')
        land = [r for r in rec if r['st'] != 'jump' and r['landT'] > 0 and r['t'] > air[-1]['t']]
        lc = [r['cell'] for r in land]; first_ground = next(r for r in rec if r['t'] > air[-1]['t'])
        ok(first_ground['z'] == 0 and first_ground['n'] == 'land' and first_ground['cell'] == 1, f'landing starts on the frame Ricardo touches the ground (z {first_ground["z"]}, {first_ground["n"]} cell {first_ground["cell"]})')
        ok(lc and lc[0] == 1 and 2 in lc and all(r['v7'] for r in land), f'land: compression cell 1 then recovery cell 2 over the 0.18 s landing ({lc})')
        after = [r['n'] for r in rec if r['t'] > air[-1]['t'] and r['landT'] <= 0][:5]
        ok(after and all(n == 'idle' for n in after), f'land -> fighting idle {after}')
        REPORT['stationary_cells'] = [r['cell'] for r in air]
    # moving / running jumps: horizontal speed unchanged (70 / 130)
    for keys, vx, nm in ((['d'], 70, 'moving'), (['d', 'Shift'], 130, 'running')):
        calm(); time.sleep(0.2); rec = jump(keys)
        air = [r for r in rec if r['st'] == 'jump']
        if len(air) > 4:
            sp = (air[-1]['x'] - air[0]['x']) / ((air[-1]['t'] - air[0]['t']) / 1000)
            ok(abs(sp - vx) < 8 and all(r['v7'] for r in air), f'{nm} jump: horizontal speed {sp:.0f} px/s (physics {vx}), V7 jump art')
        else: ok(False, f'{nm} jump happened')
    # direction reversal in the air (input as before: whatever the engine does, the art just follows)
    calm(); time.sleep(0.2)
    rec = jump(['d'], extra=lambda: (time.sleep(0.25), kb.up('d'), kb.down('a'), time.sleep(0.3), kb.up('a')))
    air = [r for r in rec if r['st'] == 'jump']; ok(air and all(r['v7'] for r in air), f'reversal in the air: V7 jump throughout (dirs {sorted({r["dir"] for r in air})})')
    # airborne attack (jump kick: live animation, whole) then landing into combat (jab right after touchdown)
    calm(); ev("__B.spawnGroup(['choro']); const e=__G.sc.ents.filter(e=>e.kind==='enemy').pop(); e.x=__G.p.x+30; e.y=__G.p.y"); time.sleep(0.2)
    rec = jump(extra=lambda: (time.sleep(0.2), kb.press('k')), tail=0.3)
    at = [r for r in rec if r['st'] == 'atk']
    ok(at and at[0]['atk'] == 'jkick' and all(not r['v7'] for r in at), f'airborne attack (jump kick) still works, whole live animation {sorted({(r["atk"], r["n"]) for r in at})}')
    calm(); ev("__B.spawnGroup(['choro']); const e=__G.sc.ents.filter(e=>e.kind==='enemy').pop(); e.x=__G.p.x+22; e.y=__G.p.y; e.hp=200"); time.sleep(0.2)
    def land_jab():
        kb.press('Space')
        for _ in range(80):
            if ev("__G.p.st!=='jump' && __G.p.z===0 && __G.p.landT>0"): break
            time.sleep(0.01)
        kb.press('j'); time.sleep(0.5)
    rec = record(land_jab, 0.2); at = [r for r in rec if r['st'] == 'atk']
    ok(at and at[0]['atk'] == 'punch' and at[0]['n'] == 'punch' and at[0]['v7'], 'landing into combat: jab right after touchdown (V7 jab, no wait for the landing pose)')
    # jumping with a weapon: grip follows the jump cells
    calm(); ev("__G.p.weapon='bate'; __G.p.wdur=9"); time.sleep(0.2)
    rec = jump(); hs = {r['hand'] for r in rec if r['st'] == 'jump'}
    ok(len(hs) >= 2 and 'null' not in hs, f'jump with the bat: grip follows the V7 jump cells ({len(hs)} positions)')
    ev("__G.p.weapon=null")
    ok(ev("__G.p.hp === Infinity"), 'hp Infinity (RICARDO NO RECIBE DAÑO)')
    fps = ev("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<1000) requestAnimationFrame(f); else r(n)} requestAnimationFrame(f)})"); ok(fps >= 50, f'{fps} fps')
    # showcase for the GIFs: relaxed -> enemy approaches -> fight; jumps
    calm(2860); ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='npc'); window.__nb=setInterval(()=>{__G.bubbles=[]},30); __G.p.calmT=9"); time.sleep(2.5); MARK['show_relax'] = round(time.time() - T0, 2)
    ev("__B.spawnGroup(['choro']); const e=__G.sc.ents.filter(e=>e.kind==='enemy').pop(); e.x=__G.p.x+190; e.y=__G.p.y"); time.sleep(2.2)
    for k in 'jjk': kb.press(k); time.sleep(0.17)
    time.sleep(0.8); MARK['show_jump'] = round(time.time() - T0, 2)
    calm(2800); time.sleep(0.4); kb.press('Space'); time.sleep(1.1); hold(['d'], 0.15); kb.down('d'); kb.press('Space'); time.sleep(0.9); kb.down('Shift'); time.sleep(0.3); kb.press('Space'); time.sleep(1.0); kb.up('Shift'); kb.up('d'); time.sleep(0.8)
    MARK['end'] = round(time.time() - T0, 2)
    ctx.close(); b.close()
    print('VIDEO', [os.path.join(VID, f) for f in os.listdir(VID)])
REPORT['marks'] = MARK; json.dump(REPORT, open('/tmp/v7a2a6_report.json', 'w'), indent=1)
print('MARKS', MARK); print('ERRORS', errs); print('FAILS', fails)
