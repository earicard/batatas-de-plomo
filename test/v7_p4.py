"""V7 Arcade Transformation Preview 4 — first fully illustrated fight: V7 Ricardo vs V7 CHORO_01 (C1 first fight set) in real
gameplay; A3 stance transitions; Ricardo contact vs the real choro sprite (lab). Experimental only; AI / mechanics unchanged.
Records a video for the GIFs. RICARDO NO RECIBE DAÑO."""
import time, os, json
from playwright.sync_api import sync_playwright
OUT = '/home/claude/batatas/art/ricardo/wip/v7_p4_screens'; os.makedirs(OUT, exist_ok=True)
URL = 'file:///home/claude/batatas/dist/preview_v7_arcade_p4.html'
VID = '/tmp/v7p4_vid'; os.makedirs(VID, exist_ok=True)
for f in os.listdir(VID): os.remove(os.path.join(VID, f))
errs, fails, REP, MARK = [], [], {}, {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
# per rAF: every choro's state, drawn sheet + animation + cell (renderer's own values: e._an / e._fi), facing; Ricardo state/anim
REC = """(()=>{window.__rec=[]; window.__recOn=true; const T0=performance.now();
  (function f(){ if(!window.__recOn) return; const p=__G.p, d=__B.sheetForRaw(__G.artKey||'ricardo'); const [w,s]=__B.ricardoAnimFor(p);
    window.__rec.push({t:+(performance.now()-T0).toFixed(1), pst:p.st, pan:__B.resolveAnimFor(d,w), patk:p.atk&&p.atk.A.pose, php:p.hp, relaxed:!!p.relaxed,
      es:__G.sc.ents.filter(e=>e.kind==='enemy').map(e=>({id:e.id, st:e.st, stT:+e.stT.toFixed(3), key:__B.sheetKey(e), an:e._an, fi:e._fi, dir:e.dir, x:Math.round(e.x), z:+e.z.toFixed(1), hp:e.hp}))});
    requestAnimationFrame(f); })(); })()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    ev = pg.evaluate; kb = pg.keyboard; T0 = time.time(); mark = lambda k: MARK.__setitem__(k, round(time.time() - T0, 2))
    pg.goto(URL); time.sleep(1.8); ev("localStorage.removeItem('batatas_plomo_v1_v7preview')"); pg.reload(); time.sleep(1.8)
    ok('PREVIEW 4' in pg.title() or 'ARCADE 4' in pg.title(), f'title {pg.title()}')
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.6); kb.press('Escape'); time.sleep(0.8)
    ok(ev("__G.mode") == 'play' and ev("__G.artKey") == 'ricardo_exp', 'gameplay with V7 Ricardo')
    record = lambda fn, tail=0.2: (ev(REC), fn(), time.sleep(tail), ev("window.__recOn=false"), ev("window.__rec"))[-1]
    clear = lambda x=2900: ev(f"__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.bubbles=[]; __G.ann=null; __G.p.x={x}; __G.p.y=176; __G.p.dir=1; __G.camX={x}-180; __G.p.calmT=0")
    def spawn(n=1, dx=60):
        ev(f"(()=>{{const L=__B.spawnGroup(Array({n}).fill('choro')); L.forEach((e,i)=>{{e.x=__G.p.x+(i%2?-1:1)*({dx}+i*8); e.y=__G.p.y+(i-1)*4; e.cd=99}})}})()")
    # ---------- 1. the choro is the V7 sheet in V7 mode, every state drawn from it
    clear(); spawn(1, 70); time.sleep(0.5)
    k = ev("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'); return [__B.sheetKey(e), e._an]})()")
    ok(k[0] == 'choro_v7' and k[1] in ('idle', 'walk'), f'choro drawn from the V7 sheet in V7 mode {k}')
    # ---------- 2. enemy attack cycle against Ricardo (AI unchanged): windup 0.38, strike 0.25 (hit test at 0.06), recover 0.4 / ouch / bounce
    mark('attack')
    for attempt in range(5):   # 35 % of landed punches bounce off the belly into a fall instead of "ouch": retry until an ouch is seen
        clear(); spawn(1, 40)
        ev("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'); e.cd=0})()")
        rec = record(lambda: time.sleep(2.2))
        if any(x['es'] and x['es'][0]['st'] == 'ouch' for x in rec): break
    st = [(x['es'][0]['st'], x['es'][0]['an']) for x in rec if x['es']]; seq = [s for i, s in enumerate(st) if i == 0 or s != st[i - 1]]
    print('  attack cycle', seq)
    ok(any(s == ('windup', 'windup') for s in seq) and any(s == ('strike', 'strike') for s in seq), 'windup and strike play their own V7 animations')
    strike = [x['es'][0] for x in rec if x['es'] and x['es'][0]['st'] == 'strike']
    held = [x['es'][0]['fi'] for x in rec if x['es'] and x['es'][0]['st'] == 'ouch' and x['es'][0]['stT'] < 0.1]
    at_hit = ([e['fi'] for e in strike if e['stT'] >= 0.05] + held)[:1]
    sheet_strike = ev("__B.sheetForRaw('ricardo_exp') && 0") ; s_frames = ev("__B.AM().characters.choro_v7.anims.strike.frames")
    contact_cell = s_frames[1] if isinstance(s_frames[1], int) else s_frames[1]['i']
    ok(at_hit and at_hit[0] == contact_cell and held and set(held) == {contact_cell}, f'strike contact cell (atlas {contact_cell}) on screen at the hit and held {len(held)} frames into the ouch (drawn {at_hit}, held {held})')
    after = [s for s in seq if s[0] in ('recover', 'ouch', 'fall', 'down', 'getup')]
    ok(after and all(a[1] in ('recover', 'hurt', 'ko', 'idle', 'strike') for a in after), f'after the strike: recover / ouch / belly-bounce drawn from V7 cells {after}')
    ok(all(x['php'] is None or x['php'] > 1e300 for x in rec) and ev("__G.p.hp === Infinity"), 'Ricardo hp Infinity (RICARDO NO RECIBE DAÑO)')
    REP['attack_cycle'] = seq
    # ---------- 3. Ricardo hits: hurt, then KO -> lying -> dizzy -> flee
    clear(); spawn(1, 60); time.sleep(0.2); mark('hurt')
    rec = record(lambda: (ev("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'); e.x=__G.p.x+22; e.y=__G.p.y; e.vx=0})()"), kb.press('j'), time.sleep(0.5)))
    hs = {(x['es'][0]['st'], x['es'][0]['an']) for x in rec if x['es']}; ok(('hurt', 'hurt') in hs, f'jab -> V7 hurt {sorted(hs)}')
    ev("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'); e.hp=1; e.x=__G.p.x+24; e.y=__G.p.y; e.st='approach'; e.cd=99})()"); mark('ko')
    rec = record(lambda: (kb.press('k'), time.sleep(5.2)))
    ko = [(x['es'][0]['st'], x['es'][0]['an']) for x in rec if x['es']]; kseq = [s for i, s in enumerate(ko) if i == 0 or s != ko[i - 1]]
    print('  KO sequence', kseq)
    ok(('ko', 'ko') in kseq and ('kod', 'ko') in kseq, 'KO: launched and lying unconscious with the V7 KO cells')
    ok(all(a is not None for _, a in kseq), 'every KO / recovery state drawn from the sheet (no procedural fallback)')
    REP['ko_sequence'] = kseq
    # ---------- 4. multiple enemies, both facings, layering
    clear(); spawn(4, 50); time.sleep(0.6); mark('group')
    rec = record(lambda: time.sleep(1.2))
    keys = {e['key'] for x in rec for e in x['es']}; dirs = {e['dir'] for x in rec for e in x['es']}; drawn = all(e['an'] for x in rec[3:] for e in x['es'])
    ok(keys == {'choro_v7'} and dirs == {1, -1} and drawn, f'4 choros: all V7, facing both ways, all drawn from the sheet {keys} {dirs}')
    pg.screenshot(path=f'{OUT}/gameplay_four_choros_V7.png')
    # ---------- 5. F2 to live art: the choro returns to the live/procedural look (no mixing)
    for _ in range(6):
        if ev("__G.artKey") is None: break
        kb.press('F2'); time.sleep(0.25)
    time.sleep(0.2); live = ev("__G.sc.ents.filter(e=>e.kind==='enemy').map(e=>[__B.sheetKey(e), e._an])")
    ok(ev("__G.artKey") is None and all(k == 'choro' and a is None for k, a in live), f'F2 live art: choros procedural again {live[:2]}')
    pg.screenshot(path=f'{OUT}/gameplay_four_choros_live_V4.png')
    while ev("__G.artKey") != 'ricardo_exp': kb.press('F2'); time.sleep(0.2)
    # ---------- 6. A3 transitions (interruptible, no input delay)
    clear(); time.sleep(0.2); mark('relax')
    rec = record(lambda: time.sleep(6.0))
    pa = [x['pan'] for x in rec]; ps = [a for i, a in enumerate(pa) if i == 0 or a != pa[i - 1]]
    tr_ms = (lambda L: (L[-1]['t'] - L[0]['t']) if L else 0)([x for x in rec if x['pan'] == 'to_relaxed'])
    ok('to_relaxed' in ps and ps[ps.index('to_relaxed') + 1] == 'relaxed', f'fighting -> to_relaxed -> relaxed {ps}')
    ok(500 <= tr_ms <= 620, f'to_relaxed plays ~570 ms (measured {tr_ms:.0f} ms)')
    clear(); time.sleep(0.1); ev("__G.p.calmT=9"); time.sleep(1.0)
    rec = record(lambda: (spawn(1, 90), time.sleep(0.6)))
    pa = [x['pan'] for x in rec]; ps = [a for i, a in enumerate(pa) if i == 0 or a != pa[i - 1]]
    tf_ms = (lambda L: (L[-1]['t'] - L[0]['t']) if L else 0)([x for x in rec if x['pan'] == 'to_fight'])
    ok('to_fight' in ps and 'idle' in ps[ps.index('to_fight'):], f'enemy approaches: relaxed -> to_fight -> fighting idle {ps}')
    ok(200 <= tf_ms <= 300, f'to_fight plays ~260 ms (measured {tf_ms:.0f} ms)')
    # interrupt: jab during to_relaxed starts immediately
    clear(); time.sleep(0.1)
    for _ in range(80):
        if ev("(()=>{const [w]=__B.ricardoAnimFor(__G.p); return w})()") == 'to_relaxed': break
        time.sleep(0.1)
    t0 = time.time(); kb.press('j'); lat = None
    for _ in range(30):
        if ev("__G.p.st") == 'atk': lat = (time.time() - t0) * 1000; break
        time.sleep(0.01)
    ok(lat is not None and lat < 80, f'jab during to_relaxed starts at once ({lat and round(lat)} ms incl. test overhead)')
    time.sleep(0.4); ev("__G.p.calmT=0"); time.sleep(0.2)
    for _ in range(80):
        if ev("(()=>{const [w]=__B.ricardoAnimFor(__G.p); return w})()") == 'to_relaxed': break
        time.sleep(0.1)
    kb.down('d'); time.sleep(0.08); w = ev("(()=>{const [w]=__B.ricardoAnimFor(__G.p); return w})()"); kb.up('d')
    ok(w == 'walk', f'walking interrupts a transition ({w})')
    # ---------- 7. showcase: V7 Ricardo vs V7 choros in Plaza Altamira (for the GIF)
    clear(2820); time.sleep(0.4); mark('showcase')
    ev("(()=>{const L=__B.spawnGroup(['choro','choro','choro']); L.forEach((e,i)=>{e.x=__G.p.x+150+i*30; e.y=__G.p.y+(i-1)*6; e.hp=45})})()")
    kb.down('d'); time.sleep(1.0); kb.up('d')
    for rnd in range(5):
        for k2 in 'jjk': kb.press(k2); time.sleep(0.2)
        time.sleep(0.5)
        if rnd == 2: kb.down('a'); time.sleep(0.15); kb.up('a')
    time.sleep(2.0); mark('showcase_end')
    pg.screenshot(path=f'{OUT}/gameplay_after_fight.png')
    fps = ev("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<1000) requestAnimationFrame(f); else r(n)} requestAnimationFrame(f)})"); ok(fps >= 50, f'{fps} fps')
    ok(ev("__G.p.hp === Infinity"), 'hp Infinity at the end')
    # ---------- 8. contact vs the real CHORO_01 sprite (lab, V7 view, choro_v7 drawn at the max hit distance)
    pg.goto(URL + '#lab'); pg.reload(); time.sleep(2)
    views = ev("['all','ricardo'].concat(__B.expKeys())")
    ev(f"__G.lab.view={views.index('ricardo_exp')}; __G.lab.pause=true; __G.lab.dummy=true; __G.lab.guides=true; __G.lab.zoom=2; __G.lab.scaleI=0")
    for anim, tag, kk in (('punch', 'jab', 2), ('cross', 'cross', 2), ('kick', 'kick', 3)):
        ev(f"__G.lab.i=__B.labAnims().indexOf('{anim}'); __G.lab.k={kk}; __G.lab._contact=null"); time.sleep(0.3)
        c = ev("__G.lab._contact"); REP.setdefault('contact', {})[tag] = c; pg.screenshot(path=f'{OUT}/lab_{tag}_vs_CHORO_01_V7.png')
        ev("__G.lab.zoom=1"); time.sleep(0.2); pg.screenshot(path=f'{OUT}/lab_{tag}_vs_CHORO_01_V7_x1.png'); ev("__G.lab.zoom=2")
    print(json.dumps(REP['contact'], indent=0))
    ok(all(REP['contact'][t] and REP['contact'][t]['ref'] == 'choro_v7' for t in REP['contact']), 'contact measured against the real V7 choro sprite')
    ctx.close(); b.close()
    print('VIDEO', [os.path.join(VID, f) for f in os.listdir(VID)])
REP['marks'] = MARK; json.dump(REP, open(f'{OUT}/p4_report.json', 'w'), indent=1)
print('MARKS', MARK); print('ERRORS', errs); print('FAILS', fails)
