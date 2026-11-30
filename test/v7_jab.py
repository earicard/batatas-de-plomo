"""V7 B1 quick jab + B2 cross in real gameplay (preview_v7_play: V7 fighting idle + matched-8 walk + jab + cross, everything else live V4).
Per display frame it records which jab cell the renderer draws against the engine's own attack clock and damage window,
so the contact frame can be checked against the real hit (ATK.jab is NOT modified). Also: idle->jab, walk->jab, jab->walk,
repeated jabs, jab->cross chain, other sheets (lab alternatives), invincibility, fps. Records a video."""
import time, os, json
from playwright.sync_api import sync_playwright
errs, fails = [], []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
VID = '/tmp/v7jab_vid'; os.makedirs(VID, exist_ok=True)
for f in os.listdir(VID): os.remove(os.path.join(VID, f))
REPORT = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file:///home/claude/batatas/dist/preview_v7_play.html'); time.sleep(2); ev = pg.evaluate; kb = pg.keyboard
    def play(key):
        ev(f"__G.lab.view=['all','ricardo'].concat(__B.expKeys()).indexOf('{key}')"); ev("__B.labAct('play')"); time.sleep(0.8)
    play('ricardo_exp')
    ok(ev("__G.artKey") == 'ricardo_exp', 'gameplay with the V7 playable baseline sheet')
    STATE = "(()=>{const p=__G.p, d=__B.sheetForRaw(__G.artKey); const [w,s]=__B.ricardoAnimFor(p); const n=__B.resolveAnimFor(d,w); const a=d.anims[n]; return [p.st, w, n, a&&a.aliasOf||null, Math.round(p.x)]})()"
    state = lambda: ev(STATE)
    def reset(x=2900):
        ev(f"__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.p.x={x}; __G.p.y=178; __G.p.dir=1; __G.camX={x}-180; __G.p.calmT=0; __G.bubbles=[]; __G.ann=null; __G.distT=0")
    # recorder: every rAF -> attack clock, sequence position k, sheet cell, in damage window, enemy hp, feet x
    REC = """(()=>{window.__rec=[]; window.__recOn=true; const d=__B.sheetForRaw(__G.artKey); const base={}; for(const nm of ['punch','cross']){const pc=d.anims[nm]; if(pc&&pc.cells) base[nm]=Math.max(...pc.frames.map(f=>f.i))-pc.cells+1;}
      (function f(){ if(!window.__recOn) return; const p=__G.p; let r={st:p.st};
        if(p.st==='atk'){ const A=p.atk.A, [w,s]=__B.ricardoAnimFor(p), n=__B.resolveAnimFor(d,w), fr=__B.animFrame(d,n,0,s);
          r={st:'atk', atk:A.pose, t:+p.atk.t.toFixed(4), win:p.atk.t>=A.a[0]&&p.atk.t<=A.a[1], anim:n, k:fr.k, cell:base[n]!=null?fr.i-base[n]+1:null, dir:p.dir}; }
        const e=__G.sc.ents.find(e=>e.kind==='enemy'); if(e) r.ehp=e.hp; r.x=+p.x.toFixed(2); window.__rec.push(r); requestAnimationFrame(f); })(); })()"""
    def record(fn, secs):
        ev(REC); fn(); time.sleep(secs); ev("window.__recOn=false"); return ev("window.__rec")
    def enemy_at(dx):
        ev(f"(()=>{{let e=__G.sc.ents.find(e=>e.kind==='enemy'); if(!e){{__B.spawnGroup(['choro']); e=__G.sc.ents.find(e=>e.kind==='enemy')}} e.x=__G.p.x+{dx}; e.y=__G.p.y; e.vx=0; e.hp=Math.max(e.hp,60); __G.p.dir=1}})()")

    # ---- idle -> jab with an enemy at mid range: which cell is on screen when the damage happens
    reset(); time.sleep(0.6); ok(state()[1] == 'idle', f'fighting idle before the jab {state()}')
    ev("__B.spawnGroup(['choro'])"); time.sleep(0.2); enemy_at(20)
    rec = record(lambda: kb.press('j'), 0.45)
    atk = [r for r in rec if r['st'] == 'atk' and r['atk'] == 'punch']
    cells = [r['cell'] for r in atk]; win = [r['cell'] for r in atk if r['win']]
    ok(atk and all(r['anim'] == 'punch' for r in atk), 'idle -> jab draws the V7 punch animation (no V4 cell inside it)')
    ok(win and set(win) == {4}, f'contact cell 4 is on screen for every display frame of the damage window {win}')
    hpdrop = next((i for i in range(1, len(rec)) if rec[i].get('ehp') is not None and rec[i - 1].get('ehp') is not None and rec[i]['ehp'] < rec[i - 1]['ehp']), None)
    ok(hpdrop is not None and rec[hpdrop].get('cell') == 4, f'enemy loses hp on a frame showing the contact cell (cell {hpdrop is not None and rec[hpdrop].get("cell")})')
    feet = {r['x'] for r in atk}; ok(len(feet) == 1, f'no root motion during the jab (x {sorted(feet)})')
    order = [c for i, c in enumerate(cells) if i == 0 or c != cells[i - 1]]
    ok(order == [2, 3, 4, 5, 6], f'cell order on screen {order}; display frames per cell { {c: cells.count(c) for c in order} }')
    REPORT['default_idle_jab'] = {'cells_per_display_frame': cells, 'window_cells': win, 'hp_drop_cell': hpdrop is not None and rec[hpdrop].get('cell')}
    time.sleep(0.3); ok(state()[1] in ('idle', 'walk'), f'jab -> fighting idle {state()}')

    # ---- reach: the engine's own hitBox() against ATK.jab (unchanged) vs the art's fist reach
    rng = ev("(()=>{const p=__G.p, r=[]; for(let dx=-12; dx<=40; dx+=0.5){ if(__B.hitBox(p, __B.ATK.jab, {x:p.x+dx*p.dir, y:p.y, z:0, w:7})) r.push(dx) } return [Math.min(...r), Math.max(...r), JSON.stringify(__B.ATK.jab)]})()")
    ok(rng[2] == '{"d":0.2,"a":[0.04,0.11],"r":[2,26],"dmg":10,"kb":50,"stun":0.3,"sfx":"punch","pose":"punch","chain":"cross","ch":0.1}', f'ATK.jab unchanged {rng[2]}')
    REPORT['hit_range_px'] = rng[:2]; print(f'  jab hits a 7-px-wide enemy whose centre is {rng[0]}..{rng[1]} game px ahead')
    ok(26 <= 31.5 <= rng[1] + 14, f'contact-cell fist reach 31.5 game px inside the visual window [26, {rng[1] + 14}] (hit range + 14)')
    # ---- repeated jabs (spaced so the combo does not chain to the cross)
    reset(); ev("__B.spawnGroup(['choro'])"); time.sleep(0.15); enemy_at(22)
    def five():
        for _ in range(5): kb.press('j'); time.sleep(0.34); enemy_at(22)
    rec = record(five, 0.4)
    atk = [r for r in rec if r['st'] == 'atk']; poses = {r['atk'] for r in atk}
    starts = sum(1 for i in range(1, len(rec)) if rec[i]['st'] == 'atk' and rec[i - 1]['st'] != 'atk')
    ok(starts == 5 and poses == {'punch'}, f'5 separate jabs, all V7 punch (starts {starts}, poses {poses})')
    wc = {r['cell'] for r in atk if r['win']}; ok(wc == {4}, f'repeated jabs: damage window always shows cell 4 {wc}')
    ok(len({r['x'] for r in atk}) == 1, 'repeated jabs: no drift of the feet/root')

    # ---- rapid jab -> chain: the 2nd press inside the attack becomes the cross (V4 art: cross not delivered yet)
    reset(); time.sleep(0.2)
    rec = record(lambda: (kb.press('j'), time.sleep(0.1), kb.press('j')), 0.6)
    ch = [r['atk'] for r in rec if r['st'] == 'atk']; ch = [c for i, c in enumerate(ch) if i == 0 or c != ch[i - 1]]
    ok(ch[:2] == ['punch', 'punch2'], f'jab -> cross chain unchanged {ch}')
    cross = [r for r in rec if r['st'] == 'atk' and r['atk'] == 'punch2']
    ok(cross and all(r['anim'] == 'cross' and r['cell'] is not None for r in cross), 'cross draws the V7 cross animation (no V4 cell inside it)')

    # ---- B2 cross: idle -> jab -> cross -> idle with an enemy in range; contact cell vs the cross damage window
    def chain_rec(keys_gaps, dx=20, secs=0.8):
        reset(); ev("__B.spawnGroup(['choro'])"); time.sleep(0.15); enemy_at(dx)
        def go():
            for k, g in keys_gaps: kb.press(k); time.sleep(g)
        return record(go, secs)
    def segs(rec):  # per attack: pose, cells on screen per display frame, cells in the damage window, cell when enemy hp dropped
        out, cur = [], None
        for i, r in enumerate(rec):
            if r['st'] != 'atk': cur = None; continue
            if cur is None or cur['pose'] != r['atk']: cur = {'pose': r['atk'], 'anim': r['anim'], 'cells': [], 'win': [], 'hit': []}; out.append(cur)
            cur['cells'].append(r['cell']); cur['win'] += [r['cell']] if r['win'] else []
            if i and r.get('ehp') is not None and rec[i - 1].get('ehp') is not None and r['ehp'] < rec[i - 1]['ehp']: cur['hit'].append(r['cell'])
        return out
    sg = segs(chain_rec([('j', 0.12), ('j', 0.6)], secs=0.9))
    print('  idle>jab>cross:', [(x['pose'], x['cells'], x['win'], x['hit']) for x in sg])
    cr = [x for x in sg if x['pose'] == 'punch2']
    ok([x['pose'] for x in sg][:2] == ['punch', 'punch2'], 'idle -> jab -> cross chains (input buffering unchanged)')
    ok(cr and set(cr[0]['win']) == {4} and cr[0]['hit'] and set(cr[0]['hit']) == {4}, f'cross: damage window and hp drop on contact cell 4 {cr and (cr[0]["win"], cr[0]["hit"])}')
    order = [c for i, c in enumerate(cr[0]['cells']) if i == 0 or c != cr[0]['cells'][i - 1]] if cr else []
    ok(order == [2, 3, 4, 5, 6], f'cross cell order on screen {order}; display frames per cell { {c: cr[0]["cells"].count(c) for c in order} if cr else None}')
    REPORT['idle_jab_cross'] = sg
    time.sleep(0.2); ok(state()[0] == 'idle' and state()[2] != 'cross', f'cross -> idle state (idle or an idle-family reaction) {state()}')
    rng = ev("(()=>{const p=__G.p, r=[]; for(let dx=-12; dx<=40; dx+=0.5){ if(__B.hitBox(p, __B.ATK.cross, {x:p.x+dx*p.dir, y:p.y, z:0, w:7})) r.push(dx) } return [Math.min(...r), Math.max(...r), JSON.stringify(__B.ATK.cross)]})()")
    ok(rng[2] == '{"d":0.24,"a":[0.05,0.13],"r":[2,28],"dmg":12,"kb":70,"stun":0.35,"sfx":"punch","pose":"punch2","chain":"slap","ch":0.12}', f'ATK.cross unchanged {rng[2]}')
    REPORT['cross_hit_range_px'] = rng[:2]; ok(28 <= 33.5 <= rng[1] + 14, f'cross contact reach 33.5 game px inside [28, {rng[1] + 14}] (hit range {rng[0]}..{rng[1]})')
    # jab -> cross -> slap (slap: live V4 animation, whole)
    sg = segs(chain_rec([('j', 0.12), ('j', 0.15), ('j', 0.7)], secs=0.9)); ps = [x['pose'] for x in sg]
    ok(ps[:3] == ['punch', 'punch2', 'slap'] and sg[2]['anim'] == 'slap' and all(c is None for c in sg[2]['cells']), f'jab -> cross -> slap (slap whole live animation) {ps}')
    # cross -> kick (kick after the cross)
    sg = segs(chain_rec([('j', 0.12), ('j', 0.30), ('k', 0.6)], secs=0.8)); ps = [x['pose'] for x in sg]
    ok(ps[:3] == ['punch', 'punch2', 'kick'], f'jab -> cross -> kick {ps}')
    # cross -> walk
    reset(); time.sleep(0.2)
    def cw():
        kb.press('j'); time.sleep(0.12); kb.press('j'); time.sleep(0.2); kb.down('d'); time.sleep(0.6); kb.up('d')
    rec = record(cw, 0.2); seq = [(r['st'], r.get('atk')) for r in rec]; seq = [x for i, x in enumerate(seq) if i == 0 or x != seq[i - 1]]
    ok(('atk', 'punch2') in seq and ('walk', None) in seq[seq.index(('atk', 'punch2')):], f'cross -> walk {seq}')
    # repeated basic attacks (mashing punch/kick), feet never drift during jab/cross
    reset(); ev("__B.spawnGroup(['choro','malandro'])"); time.sleep(0.15); enemy_at(22)
    def mash():
        for k in 'jjjkjjk': kb.press(k); time.sleep(0.11)
        time.sleep(0.4); enemy_at(22)
        for k in 'jjjjjj': kb.press(k); time.sleep(0.13)
    rec = record(mash, 0.6); sg = segs(rec); ps = [x['pose'] for x in sg]
    print('  mash:', ps)
    ok(all(x['anim'] == {'punch': 'punch', 'punch2': 'cross'}.get(x['pose'], x['anim']) for x in sg) and all((c is not None) == (x['pose'] in ('punch', 'punch2')) for x in sg for c in x['cells']), 'mashing: jab/cross always V7 cells, other attacks always whole live animations')
    ok(all(set(x['win']) <= {4} for x in sg if x['pose'] in ('punch', 'punch2')), 'mashing: jab/cross damage windows always on contact cell 4')
    # direction reversal during combat
    reset(); ev("__B.spawnGroup(['choro'])"); time.sleep(0.15); enemy_at(-22)
    def rev():
        kb.press('j'); time.sleep(0.3); kb.down('a'); time.sleep(0.08); kb.up('a'); ev("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'); e.x=__G.p.x-20; e.y=__G.p.y; e.vx=0})()"); kb.press('j'); time.sleep(0.12); kb.press('j'); time.sleep(0.5)
    rec = record(rev, 0.2); sg = segs(rec)
    dirs = [r['dir'] for r in rec if r['st'] == 'atk']
    ok(len(sg) >= 3 and dirs[0] == 1 and dirs[-1] == -1 and any(x['hit'] for x in sg[1:]), f'direction reversal: jab right, then jab -> cross left hits the enemy behind {[(x["pose"], x["hit"]) for x in sg]}')

    # ---- walk -> jab -> walk
    reset(); ev("__B.spawnGroup(['choro'])"); time.sleep(0.15); enemy_at(90)
    def wj():
        kb.down('d'); time.sleep(0.5); enemy_at(22); kb.press('j'); time.sleep(0.5); kb.up('d')
    rec = record(wj, 0.3)
    seq = [r['st'] for r in rec]; seq = [s for i, s in enumerate(seq) if i == 0 or s != seq[i - 1]]
    ok('atk' in seq and seq.index('atk') > 0 and 'walk' in seq[:seq.index('atk')] and 'walk' in seq[seq.index('atk'):], f'walk -> jab -> walk {seq}')
    wc = [r['cell'] for r in rec if r.get('win')]; ok(set(wc) == {4}, f'walk -> jab: contact cell during the damage window {wc} {[ (r["st"],r.get("atk"),r.get("cell"),r.get("t")) for r in rec if r["st"]=="atk"]}')
    s = state(); ok(s[0] == 'idle' and s[2] not in ('punch', 'cross'), f'back to idle state (fighting idle or an idle-family reaction) {s}')

    # ---- other sheets (lab alternatives): same engine clock, different art timing
    for key in ('ricardo_exp3', 'ricardo_exp4'):
        ev(f"__G.artKey='{key}'"); reset(); ev("__B.spawnGroup(['choro'])"); time.sleep(0.15); enemy_at(20)
        rec = record(lambda: kb.press('j'), 0.4)
        atk = [r for r in rec if r['st'] == 'atk']; win = [r['cell'] for r in atk if r['win']]; cells = [r['cell'] for r in atk]
        lab = ev(f"__B.sheetForRaw('{key}').label")
        sg = segs(chain_rec([('j', 0.12), ('j', 0.6)], secs=0.9)); cr = [x for x in sg if x['pose'] == 'punch2']
        REPORT[lab] = {'cells_per_display_frame': cells, 'window_cells': win, 'cross': cr}
        print(f'  {lab}: jab cells {cells}  window {win} | cross {cr and (cr[0]["cells"], cr[0]["win"])}')
    ok(set(REPORT['V7_JAB6']['window_cells']) == {4}, 'V7_JAB6 (all 6 cells): contact cell in the window too')
    ok(set(REPORT['V7_ART_TIMING']['window_cells']) != {4}, f'V7_ART_TIMING jab (art timing 40/40/40/50/40/40 squeezed into 0.2 s) misses the window: {REPORT["V7_ART_TIMING"]["window_cells"]}')
    cc = REPORT['V7_ART_TIMING']['cross'][0]['cells']; REPORT['art_cross_skipped'] = [c for c in range(1, 7) if c not in cc]
    print(f'  V7_ART_TIMING cross (15/20/15/80/45/65 ms) cells shown {sorted(set(cc))}, skipped {REPORT["art_cross_skipped"]}')
    ev("__G.artKey='ricardo_exp'")

    # ---- invincibility: enemies swing at an idle Ricardo
    reset(); ev("__B.spawnGroup(['choro','malandro','choro'])"); time.sleep(0.2)
    ev("__G.sc.ents.filter(e=>e.kind==='enemy').forEach((e,i)=>{e.x=__G.p.x+(i%2?-22:22); e.y=__G.p.y})")
    sts = set()
    for _ in range(60): sts.add(ev("__G.p.st")); time.sleep(0.05)
    ok(ev("__G.p.hp === Infinity") and not ({'ko', 'down', 'dead'} & sts), f'hp Infinity after enemy attacks, states {sorted(sts)} (RICARDO NO RECIBE DAÑO)')
    fps = ev("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<1000) requestAnimationFrame(f); else r(n)} requestAnimationFrame(f)})"); ok(fps >= 50, f'{fps} fps')

    # ---- showcase for the video: idle, walk in, jab x3, walk away
    reset(2860); ev("__B.spawnGroup(['choro'])"); time.sleep(0.2); enemy_at(150); time.sleep(0.8)
    REPORT['showcase_start'] = time.time()
    kb.down('d'); time.sleep(1.1); kb.up('d'); enemy_at(22); time.sleep(0.4)
    for _ in range(2): kb.press('j'); time.sleep(0.12); kb.press('j'); time.sleep(0.55); enemy_at(22)
    time.sleep(0.4); kb.down('a'); time.sleep(1.2); kb.up('a'); time.sleep(0.8)
    ctx.close(); b.close()
    print('VIDEO', [os.path.join(VID, f) for f in os.listdir(VID)])
json.dump(REPORT, open('/tmp/v7jab_report.json', 'w'), indent=1)
print('ERRORS', errs); print('FAILS', fails)
