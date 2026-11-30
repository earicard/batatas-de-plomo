"""V7 Arcade Transformation Preview 1 (dist/preview_v7_arcade_p2.html) — extended real gameplay with the consolidated V7
Ricardo (idle, walk, jab, cross, front kick; everything else whole live V4 animations). The milestone build boots to the
title screen with V7 active. Checks every drawn frame: which animation, V7 or live, never both inside one animation.
Records a video for the GIFs. ATK / hitboxes / damage untouched. RICARDO NO RECIBE DAÑO."""
import time, os, json
from playwright.sync_api import sync_playwright
errs, fails = [], []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
VID = '/tmp/v7arcade_vid'; os.makedirs(VID, exist_ok=True)
for f in os.listdir(VID): os.remove(os.path.join(VID, f))
REPORT, MARKS = {}, {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    T0 = time.time(); pg.goto('file:///home/claude/batatas/dist/preview_v7_arcade_p2.html'); time.sleep(2); ev = pg.evaluate; kb = pg.keyboard
    mark = lambda k: MARKS.__setitem__(k, round(time.time() - T0, 2))
    # ---- milestone boot
    ok(ev("__G.mode") == 'title' and ev("__G.artKey") == 'ricardo_exp', f'milestone build boots to the title with V7 Ricardo ({ev("__G.mode")}, {ev("__G.artKey")})')
    ok('V7 ARCADE TRANSFORMATION PREVIEW' in pg.title() or 'VISTA PREVIA V7' in pg.title(), f'page title: {pg.title()}')
    pg.screenshot(path='/tmp/arcade_title.png')
    kb.press('Enter'); time.sleep(0.6); kb.press('Enter'); time.sleep(2.5)
    for _ in range(3):
        if ev("__G.mode") != 'play': kb.press('Escape'); time.sleep(1.2)
    if ev("__G.mode") != 'play': kb.press('j'); time.sleep(1.2)
    ok(ev("__G.mode") == 'play' and ev("__G.artKey") == 'ricardo_exp', f'new game -> gameplay with V7 ({ev("__G.mode")})')
    # every rAF: state, attack, resolved animation, V7 (delivered or alias of delivered) or live, cell, damage window, enemy hp sum
    REC = """(()=>{window.__rec=[]; window.__recOn=true;
      (function f(){ if(!window.__recOn) return; const p=__G.p, key=__G.artKey, d=__B.sheetForRaw(key||'ricardo'); const [w,s]=__B.ricardoAnimFor(p); const n=__B.resolveAnimFor(d,w);
        const a=n&&d.anims[n], dl=(d.delivered||[]), v7=!!(key&&a&&(dl.includes(n)||(a.aliasOf&&dl.includes(a.aliasOf)))); let r={st:p.st, w, n, v7, x:+p.x.toFixed(1), y:+p.y.toFixed(1), dir:p.dir, sc:__G.sc.id};
        if(p.st==='atk'){ const A=p.atk.A, fr=__B.animFrame(d,n,0,s); const base=a&&a.cells?Math.max(...a.frames.map(f=>f.i))-a.cells+1:null; Object.assign(r,{atk:A.pose, t:+p.atk.t.toFixed(3), win:p.atk.t>=A.a[0]&&p.atk.t<=A.a[1], cell:base!=null?fr.i-base+1:null}); }
        r.ehp=__G.sc.ents.filter(e=>e.kind==='enemy').reduce((t,e)=>t+Math.max(0,e.hp),0); r.php=p.hp; window.__rec.push(r); requestAnimationFrame(f); })(); })()"""
    ALL = []
    def record(fn, tail=0.2):
        ev(REC); fn(); time.sleep(tail); ev("window.__recOn=false"); r = ev("window.__rec"); ALL.extend(r); return r
    def hold(keys, secs):
        for k in keys: kb.down(k)
        time.sleep(secs)
        for k in keys: kb.up(k)
    def clear(): ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.bubbles=[]; __G.ann=null")
    def put(x, y=176): ev(f"__G.p.x={x}; __G.p.y={y}; __G.camX=Math.max(0,{x}-192); __G.p.dir=1; __G.p.vx=0")
    def enemy_at(dx, n=1):
        ev(f"(()=>{{let es=__G.sc.ents.filter(e=>e.kind==='enemy'&&e.hp>0); while(es.length<{n}){{__B.spawnGroup(['choro']); es=__G.sc.ents.filter(e=>e.kind==='enemy'&&e.hp>0)}} es.slice(0,{n}).forEach((e,i)=>{{e.x=__G.p.x+{dx}+i*6; e.y=__G.p.y; e.vx=0; e.hp=Math.max(e.hp,60)}})}})()")
    def segs(rec):
        out, cur = [], None
        for i, r in enumerate(rec):
            if r['st'] != 'atk': cur = None; continue
            if cur is None or cur['pose'] != r['atk']: cur = {'pose': r['atk'], 'anim': r['n'], 'v7': r['v7'], 'cells': [], 'win': [], 'hit': []}; out.append(cur)
            cur['cells'].append(r['cell']); cur['win'] += [r['cell']] if r['win'] else []
            if i and r['ehp'] < rec[i - 1]['ehp']: cur['hit'].append(r['cell'])
        return out

    # ---- walking: Plaza Altamira, Altamira, Av. Miranda, Chacao; reversal, diagonal, run
    clear(); put(2900); time.sleep(0.5); mark('walk_plaza')
    rec = record(lambda: (hold(['d'], 2.5), hold(['a'], 1.5), hold(['d', 'w'], 1.0), hold(['a', 's'], 1.0)))
    walks = {r['n'] for r in rec if r['st'] == 'walk'}; ok(walks == {'walk'} and all(r['v7'] for r in rec if r['st'] == 'walk'), f'Plaza Altamira: walk, reversal and diagonals use the V7 walk {walks}')
    ok(len({r['dir'] for r in rec}) == 2 and max(r['y'] for r in rec) - min(r['y'] for r in rec) > 15, 'direction reversals and diagonal depth movement')
    for x, nm in ((3400, 'Altamira'), (1900, 'Av. Miranda'), (500, 'Chacao')):
        clear(); put(x); time.sleep(0.3); x0 = ev("__G.p.x"); mark('walk_' + nm)
        rec = record(lambda: (hold(['d'], 2.0), hold(['a', 'Shift'], 1.5), time.sleep(0.4)))
        ok(all(r['v7'] for r in rec if r['st'] in ('walk', 'idle') and r['n'] in ('walk', 'idle')) and any(r['st'] == 'walk' for r in rec), f'{nm}: walk / run / idle drawn with V7 frames')
    # ---- idle -> walk -> jab -> cross -> kick -> walk, contact cells against damage
    clear(); put(2900); time.sleep(0.4); enemy_at(110); mark('combo')
    def combo():
        kb.down('d'); time.sleep(0.6); kb.up('d'); enemy_at(22); kb.press('j'); time.sleep(0.12); kb.press('j'); time.sleep(0.3); enemy_at(24); kb.press('k'); time.sleep(0.5); hold(['d'], 0.8)
    rec = record(combo); sg = segs(rec); print('  combo:', [(x['pose'], x['anim'], x['win'], x['hit']) for x in sg])
    ok([x['pose'] for x in sg][:3] == ['punch', 'punch2', 'kick'], f'walk -> jab -> cross -> kick {[x["pose"] for x in sg]}')
    for x in sg[:3]: ok(x['v7'] and set(x['win']) == {4} and (not x['hit'] or set(x['hit']) == {4}), f'{x["anim"]}: V7, damage window on contact cell 4, hp drop on cell 4 (win {x["win"]}, hit {x["hit"]})')
    st = [r['st'] for r in rec]; ok('walk' in st[max(i for i, s in enumerate(st) if s == 'atk'):], 'kick -> walk')
    REPORT['combo'] = sg
    rng = ev("(()=>{const p=__G.p, r=[]; for(let dx=-12; dx<=45; dx+=0.5){ if(__B.hitBox(p, __B.ATK.kick, {x:p.x+dx*p.dir, y:p.y, z:0, w:7})) r.push(dx) } return [Math.min(...r), Math.max(...r), JSON.stringify(__B.ATK.kick)]})()")
    ok(rng[2].startswith('{"d":0.32,"a":[0.09,0.18],"r":[4,34],"dmg":18'), f'ATK.kick unchanged {rng[2]}'); REPORT['kick_hit_range'] = rng[:2]
    ok(34 <= 33.5 + 0.5 <= rng[1] + 14, f'kick contact reach 33.5 game px vs hit edge {rng[1]}')
    # ---- repeated basic attacks + multiple enemies
    clear(); put(2950); ev("__B.spawnGroup(['choro','malandro','choro','malandro'])"); time.sleep(0.3); s0 = ev("__G.score"); mark('brawl')
    def brawl():
        for i in range(36):
            if i % 9 == 0: ev("(()=>{const es=__G.sc.ents.filter(e=>e.kind==='enemy'&&e.hp>0); es.forEach((e,j)=>{e.x=__G.p.x+(j%2?-24:24); e.y=__G.p.y+(j-1.5)*3})})()")
            if i == 18: kb.down('a'); time.sleep(0.1); kb.up('a')
            kb.press('jjkjjk'[i % 6]); time.sleep(0.16)
    rec = record(brawl, 1.0); sg = segs(rec)
    poses = sorted({x['pose'] for x in sg}); print('  brawl poses', poses)
    ok(all(x['v7'] == (x['anim'] in ('punch', 'cross', 'kick')) for x in sg), 'brawl: jab/cross/kick are V7, every other attack a whole live animation')
    ok(all(set(x['win']) <= {4} for x in sg if x['anim'] in ('punch', 'cross', 'kick')), 'brawl: every V7 damage window on contact cell 4')
    ok(ev("__G.score") > s0, f'multiple enemies: hits score ({ev("__G.score") - s0} pts)')
    # ---- destructible objects
    clear(); prop = ev("(()=>{const ps=__G.sc.props.filter(p=>!p.dead&&p.hp>0&&p.kind!=='scale'); const q=ps.sort((a,b)=>Math.abs(a.x-2900)-Math.abs(b.x-2900))[0]; return q&&[q.id,q.kind,q.x,q.y,q.hp]})()")
    if prop:
        put(prop[2] - 22, prop[3]); time.sleep(0.3); mark('prop')
        def smash():
            for k in 'jjkjjkjjk': kb.press(k); time.sleep(0.2)
        record(smash, 0.5); after = ev(f"(()=>{{const q=__G.sc.props.find(p=>p.id==={prop[0]}); return q?[q.dead,q.hp]:['removed after breaking', 0]}})()")
        ok(after[0] or after[1] < prop[4], f'destructible {prop[1]}: damaged/broken by V7 jab/cross/kick {prop[4]} -> {after}')
    else: ok(False, 'no destructible prop found near Plaza Altamira')
    # ---- enter / exit establishments
    for x, nm in ((3466, 'panaderia'), (779, 'arepera')):
        clear(); ev(f"__G.p.x={x}; __G.p.y=146; __G.camX=Math.max(0,{x}-192)"); time.sleep(0.4); kb.press('e'); time.sleep(1.3)
        inside = ev("__G.sc.id"); rec = record(lambda: hold(['d'], 1.0))
        ok(inside == nm and all(r['v7'] for r in rec if r['n'] in ('walk', 'idle')), f'enter {nm}: V7 walks inside ({inside})')
        ev("__G.p.x=__G.sc.exitX; __G.p.y=__G.sc.top+2"); time.sleep(0.3); kb.press('e'); time.sleep(1.3)
        ok(ev("__G.sc.id") != nm, f'exit {nm} -> {ev("__G.sc.id")}')
    # ---- weapon-equipped movement and attack (weapon anim: live, whole)
    clear(); put(2900); ev("__G.p.weapon='bate'; __G.p.wdur=9"); time.sleep(0.2); enemy_at(90); mark('weapon')
    rec = record(lambda: (hold(['d'], 1.0), enemy_at(20), kb.press('j'), time.sleep(0.6)))
    hands = {json.dumps(ev("__G.p._hand"))}; wsg = segs(rec)
    ok(any(r['st'] == 'walk' and r['v7'] for r in rec) and wsg and wsg[0]['anim'] == 'weapon' and not wsg[0]['v7'], f'weapon: V7 walk with the bat, weapon swing = whole live animation {[(x["anim"], x["v7"]) for x in wsg]}')
    ev("__G.p.weapon=null")
    # ---- special-move fallbacks (whole live animations)
    clear(); put(2900); ev("__G.meter=100; __G.sv.unlock.terremoto=1"); enemy_at(24, 2); mark('specials')
    def specials():
        for keys in (['w', 'j'], ['s', 'j'], ['s', 'k'], ['w', 'k'], ['l'], ['w', 'l']):
            for k in keys[:-1]: kb.down(k)
            time.sleep(0.15); kb.press(keys[-1]); time.sleep(0.12)
            for k in keys[:-1]: kb.up(k)
            time.sleep(1.3); enemy_at(24, 2); ev("__G.meter=100")
    rec = record(specials, 0.5); sg = segs(rec); print('  specials', [(x['pose'], x['anim'], x['v7']) for x in sg])
    ok(len({x['anim'] for x in sg} - {'punch', 'kick', 'cross'}) >= 4 and all(not x['v7'] for x in sg if x['anim'] not in ('punch', 'kick', 'cross')), 'uppercut / mandarria / lipazo / roundhouse / batatazo / terremoto: whole live animations (fallbacks)')
    # ---- invincibility + mixing across the whole run
    clear(); put(2900); ev("__B.spawnGroup(['choro','malandro','choro'])"); time.sleep(0.2)
    ev("__G.sc.ents.filter(e=>e.kind==='enemy').forEach((e,i)=>{e.x=__G.p.x+(i%2?-20:20); e.y=__G.p.y})")
    rec = record(lambda: time.sleep(4.0))
    ok(all(r['php'] is None or r['php'] > 1e300 for r in ALL) and ev("__G.p.hp === Infinity") and not any(r['st'] in ('ko', 'down', 'dead') for r in ALL), 'hp = Infinity for the whole run, never KO (RICARDO NO RECIBE DAÑO)')
    used = {}
    for r in ALL: used.setdefault(r['n'], set()).add(r['v7'])
    ok(all(len(v) == 1 for v in used.values()), f'no animation drawn with both V7 and live art: { {k: sorted(v) for k, v in used.items()} }')
    REPORT['anims'] = {k: ('V7' if True in v else 'live V4') for k, v in used.items()}
    fps = ev("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<1000) requestAnimationFrame(f); else r(n)} requestAnimationFrame(f)})"); ok(fps >= 50, f'{fps} fps')
    # ---- showcase for the GIF: sustained walk + combat in Plaza Altamira
    clear(); put(2820); time.sleep(0.5); mark('showcase'); enemy_at(170, 2); time.sleep(0.3)
    hold(['d'], 1.4); enemy_at(22, 2)
    for k in 'jjk': kb.press(k); time.sleep(0.16)
    time.sleep(0.5); enemy_at(22, 2)
    for k in 'jjk': kb.press(k); time.sleep(0.16)
    time.sleep(0.4); hold(['a'], 1.2); hold(['d', 'w'], 0.8); time.sleep(0.8); mark('showcase_end')
    ctx.close(); b.close()
    print('VIDEO', [os.path.join(VID, f) for f in os.listdir(VID)])
REPORT['marks'] = MARKS
json.dump(REPORT, open('/tmp/v7arcade_report.json', 'w'), indent=1, default=str)
print('MARKS', MARKS); print('ERRORS', errs); print('FAILS', fails)
