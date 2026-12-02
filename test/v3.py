import time, sys
from playwright.sync_api import sync_playwright
from _harness import url, build, finish
fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
URL=url('dist/index.html')
out='/home/claude/batatas/test/shots'; errs=[]
def no_call(pg):   # dismiss a mayor phone call cutscene (v4) so scripted steps are not swallowed by it
    if pg.evaluate("__G.mode==='cine'"): pg.evaluate("__B.endCinema(true)"); time.sleep(0.2)
def skip(pg, n=16):
    no_call(pg)
    for _ in range(n):
        if not pg.evaluate('!!__G.talk'): break
        pg.keyboard.press('e'); time.sleep(0.22)
def talk(pg, npc):
    no_call(pg); pg.evaluate(f"(()=>{{const e=__G.sc.ents.find(e=>e.npcId==='{npc}'); __G.p.x=e.x+14; __G.p.y=e.y; __G.p.dir=-1}})()"); time.sleep(0.25); pg.keyboard.press('e'); time.sleep(0.3); skip(pg)
def go(pg, sc, x=None): no_call(pg); pg.evaluate(f"__B.enterScene('{sc}'{', '+str(x) if x is not None else ''})"); time.sleep(1.0)
def brawl(pg, until, n=500, keys='jjjkkl', shot=None):
    for i in range(n):
        pg.evaluate("(()=>{const e=__G.boss||__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted&&e.st!=='flee'); if(e){__G.p.x=e.x-(e.x>__G.p.x?22:-22); __G.p.y=e.y; __G.p.dir=e.x>__G.p.x?1:-1}})()")
        skip(pg,2); pg.keyboard.press(keys[i%len(keys)]); time.sleep(0.07)
        if shot and i==shot[0]: pg.screenshot(path=f'{out}/{shot[1]}.png')
        if pg.evaluate(until): return i
    return -1
step = lambda pg: pg.evaluate("__B.curStep()&&__B.curStep().k")
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1152,'height':648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(URL); time.sleep(1); pg.keyboard.press('Enter'); time.sleep(0.3); pg.keyboard.press('Enter'); time.sleep(0.5); pg.keyboard.press('Escape'); time.sleep(1); pg.keyboard.press('j'); time.sleep(1)
    pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>e.dead=true); __G.meter=100")
    # walk to Castellana through the edge
    pg.evaluate("__G.p.x=3800; __G.p.y=170"); pg.keyboard.down('d'); time.sleep(1.2); pg.keyboard.up('d'); time.sleep(1.2)
    print('walked into', pg.evaluate("__G.sc.id"), round(pg.evaluate("__G.p.x"))); pg.screenshot(path=f'{out}/80_castellana.png')
    pg.evaluate("__G.p.x=900"); time.sleep(0.8); pg.screenshot(path=f'{out}/80_castellana_plaza.png')
    for d in [306,1210]:
        pg.evaluate(f"__G.p.x={d}; __G.p.y=__G.sc.top+2"); time.sleep(0.2); pg.keyboard.press('e'); time.sleep(1.1); sid=pg.evaluate("__G.sc.id"); pg.screenshot(path=f'{out}/81_{sid}.png')
        pg.evaluate("__G.p.x=__G.sc.exitX; __G.p.y=__G.sc.top+2"); time.sleep(0.2); pg.keyboard.press('e'); time.sleep(1.1); print('door', d, sid, '->', pg.evaluate("__G.sc.id"))
    pg.keyboard.down('a'); pg.evaluate("__G.p.x=20"); time.sleep(1.4); pg.keyboard.up('a'); time.sleep(0.8); print('back to', pg.evaluate("__G.sc.id"), round(pg.evaluate("__G.p.x")))
    for d,nm in [(2002,'sanignacio'),(3341,'metro')]:
        go(pg,'street',d); pg.evaluate(f"__G.p.x={d}; __G.p.y=__G.sc.top+2"); time.sleep(0.2); pg.keyboard.press('e'); time.sleep(1.1); print('door', d, '->', pg.evaluate("__G.sc.id")); pg.screenshot(path=f'{out}/82_{nm}.png')
    # Metro Malandro (protect)
    talk(pg,'operador'); print('metro mission', step(pg))
    pg.evaluate("__G.p.x=540"); time.sleep(1.5)
    r=brawl(pg, "!__G.mission || !!__G.sv.missions.metromalandro", 700, shot=(40,'83_metro_fight')); skip(pg); time.sleep(1); skip(pg)
    ok(pg.evaluate("!!__G.sv.missions.metromalandro"), 'metromalandro done'); print('metromalandro done', pg.evaluate("!!__G.sv.missions.metromalandro"), 'iters', r)
    # train travel
    pg.evaluate("__G.sc.trainT=4; __G.p.x=520; __G.p.y=__G.sc.top+2"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(1.3); print('train ->', pg.evaluate("__G.sc.id"), round(pg.evaluate("__G.p.x")))
    # Mototaxi (timed boss) in Castellana
    go(pg,'castellana',880); talk(pg,'mototaxista'); print('mototaxi step', step(pg)); pg.evaluate("__G.p.x=900"); time.sleep(1.2); skip(pg)
    pg.screenshot(path=f'{out}/84_mototaxi.png')
    # save mid-boss, quit, continue -> boss hp restored
    brawl(pg, "__G.boss && __G.boss.hp < 200", 200)
    hp1=pg.evaluate("__G.boss&&__G.boss.hp"); pg.evaluate("__G.mode='play'"); 
    pg.keyboard.press('Escape'); time.sleep(0.3)
    for i in range(8): pg.keyboard.press('ArrowDown'); time.sleep(0.04)
    pg.keyboard.press('Enter'); time.sleep(0.6); pg.evaluate("__G.sel=1"); pg.keyboard.press('Enter'); time.sleep(1.5)
    print('continue scene', pg.evaluate("__G.sc.id"), 'mission', pg.evaluate("__G.mission&&__G.mission.id"), 'saved bossHp', hp1, pg.evaluate("__G.mission&&__G.mission.d.bossHp"))
    pg.evaluate("__G.p.x=900"); time.sleep(1.2); skip(pg); rb = pg.evaluate("__G.boss&&__G.boss.hp"); print('respawned boss hp', rb); ok(rb == hp1, f'continue restores the mototaxi boss hp ({rb} vs {hp1})')
    brawl(pg, "!!__G.sv.missions.mototaxi || !__G.mission", 600); time.sleep(3); skip(pg); time.sleep(1); skip(pg)
    ok(pg.evaluate("!!__G.sv.missions.mototaxi"), 'mototaxi done'); print('mototaxi done', pg.evaluate("!!__G.sv.missions.mototaxi"))
    # Tráfico
    go(pg,'street',1900); talk(pg,'fiscal'); time.sleep(1.2); skip(pg); pg.screenshot(path=f'{out}/85_trafico.png')
    brawl(pg, "!!__G.sv.missions.trafico || !__G.mission", 900, shot=(120,'85_trafico_fight')); time.sleep(3); skip(pg); time.sleep(1); skip(pg)
    ok(pg.evaluate("!!__G.sv.missions.trafico"), 'trafico done'); print('trafico done', pg.evaluate("!!__G.sv.missions.trafico"))
    # Pago móvil: clues then Don Dólar
    go(pg,'sanignacio'); talk(pg,'cajero'); print('pago step', step(pg))
    go(pg,'arturos'); talk(pg,'w_arturos'); go(pg,'tasca'); talk(pg,'w_tasca'); go(pg,'castellana',1210); go(pg,'migas'); talk(pg,'w_migas'); time.sleep(0.5)
    print('pago step after clues', step(pg))
    go(pg,'sanignacio'); time.sleep(1); skip(pg); pg.screenshot(path=f'{out}/86_dolar.png')
    brawl(pg, "!!__G.sv.missions.pagomovil || !__G.mission", 900); time.sleep(3); skip(pg); time.sleep(1); skip(pg)
    ok(pg.evaluate("!!__G.sv.missions.pagomovil"), 'pagomovil done'); print('pagomovil done', pg.evaluate("!!__G.sv.missions.pagomovil"))
    # Reto combo
    go(pg,'gym'); talk(pg,'entrenador'); time.sleep(0.5)
    brawl(pg, "!!__G.sv.missions.reto || !__G.mission", 300, keys='jjjkk'); time.sleep(1); skip(pg)
    ok(pg.evaluate("!!__G.sv.missions.reto"), 'reto done'); print('reto done', pg.evaluate("!!__G.sv.missions.reto"), 'mission', pg.evaluate("__G.mission&&__G.mission.id"))
    # Pause paging + jukebox windowing
    pg.keyboard.press('Escape'); time.sleep(0.3); pg.keyboard.press('ArrowDown'); pg.keyboard.press('ArrowDown'); pg.keyboard.press('ArrowDown'); pg.keyboard.press('Enter'); time.sleep(0.3)
    pg.keyboard.press('ArrowDown'); time.sleep(0.2); pg.screenshot(path=f'{out}/87_pause_ach_paged.png'); pg.keyboard.press('k'); time.sleep(0.2)
    for i in range(2): pg.keyboard.press('ArrowDown'); time.sleep(0.05)
    pg.keyboard.press('Enter'); time.sleep(0.2)
    for i in range(10): pg.keyboard.press('ArrowDown'); time.sleep(0.04)
    pg.screenshot(path=f'{out}/88_jukebox.png')
    print('FINAL hp', pg.evaluate("__G.p.hp"), 'missions', pg.evaluate("Object.keys(__G.sv.missions).join(',')")); pg_hp_inf = pg.evaluate("__G.p.hp===Infinity")
    b.close()
ok(pg_hp_inf, 'hp Infinity'); finish(fails, errs)
