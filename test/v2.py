import time
from playwright.sync_api import sync_playwright
from _harness import url, build, finish, await_mayor_call
fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
out='/home/claude/batatas/test/shots'; errs=[]
def skip(pg, n=14):
    for _ in range(n):
        if not pg.evaluate('!!__G.talk'): break
        pg.keyboard.press('e'); time.sleep(0.25)
def near(pg, sel): pg.evaluate(f"(()=>{{const e={sel}; if(e){{__G.p.x=e.x+14; __G.p.y=e.y; __G.p.dir=-1}}}})()"); time.sleep(0.3)
def combo(pg, keys, hold=None):
    if hold: pg.keyboard.down(hold)
    pg.keyboard.press(keys)
    if hold: pg.keyboard.up(hold)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1152,'height':648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(url('dist/index.html'), timeout=180000); time.sleep(1)
    pg.keyboard.press('Enter'); time.sleep(0.4); pg.screenshot(path=f'{out}/60_title.png'); pg.keyboard.press('Enter'); time.sleep(0.5); pg.keyboard.press('Escape'); time.sleep(16.5); pg.screenshot(path=f'{out}/61_intro_zoom.png'); pg.keyboard.press('j'); time.sleep(1.2)
    pg.screenshot(path=f'{out}/62_play.png')
    # --- prop bug: plain punches break a trash can
    pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>e.dead=true)")
    pg.evaluate("(()=>{const t=__G.sc.props.find(p=>p.kind==='trash'&&p.x>3300); __G.p.x=t.x-16; __G.p.y=t.y; __G.p.dir=1; window.__t=t})()"); time.sleep(0.3)
    for i in range(8): pg.keyboard.press('j'); time.sleep(0.25)
    ok(pg.evaluate("window.__t.dead===true"), 'trash broken by punches')
    # --- new belly attacks vs enemies
    for name,(k,hold) in {'lipazo':('k','s'),'barrigazo':('k','Shift'),'volumen':('l','Shift')}.items():
        pg.evaluate("__G.meter=100; __B.spawnGroup(['choro','choro'])"); time.sleep(1.4)
        pg.evaluate("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted); __G.p.x=e.x-24; __G.p.y=e.y; __G.p.dir=1})()"); time.sleep(0.1)
        if hold=='Shift' and name=='barrigazo':
            pg.keyboard.down('Shift'); pg.keyboard.down('d'); time.sleep(0.15); pg.keyboard.press('k'); time.sleep(0.25); pg.screenshot(path=f'{out}/63_{name}.png'); pg.keyboard.up('d'); pg.keyboard.up('Shift')
        else:
            combo(pg,k,hold); time.sleep(0.2 if name=='lipazo' else 0.65); pg.screenshot(path=f'{out}/63_{name}.png')
        time.sleep(1); print(name, 'atk ok, enemy states', pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').map(e=>e.st).join(',')"))
    # slam from air
    pg.evaluate("__B.spawnGroup(['malandro'])"); time.sleep(1.2)
    pg.evaluate("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted); __G.p.x=e.x-20; __G.p.y=e.y})()")
    pg.keyboard.press('Space'); time.sleep(0.2); combo(pg,'k','s'); time.sleep(0.15); pg.screenshot(path=f'{out}/64_slam_air.png'); time.sleep(0.8); pg.screenshot(path=f'{out}/64_slam_land.png')
    # trinidad: charge -> lipazo -> batatazo
    pg.evaluate("__G.meter=100; __G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>e.dead=true); __B.spawnGroup(['gymbro','gymbro'])"); time.sleep(1.4)
    def face(): pg.evaluate("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted&&e.st!=='flee'); if(e){__G.p.x=e.x-22; __G.p.y=e.y; __G.p.dir=1}})()")
    face(); pg.keyboard.down('Shift'); pg.keyboard.down('d'); time.sleep(0.1); pg.keyboard.press('j'); time.sleep(0.5); pg.keyboard.up('d'); pg.keyboard.up('Shift'); time.sleep(0.1)
    face(); combo(pg,'k','s'); time.sleep(0.55); face(); pg.keyboard.press('l'); time.sleep(0.3); pg.screenshot(path=f'{out}/65_trinidad.png')
    time.sleep(1); print('trinidad ach', pg.evaluate("!!__G.sv.ach.trinidad"), 'lipa', pg.evaluate("!!__G.sv.ach.lipa"), 'barriga', pg.evaluate("!!__G.sv.ach.barriga"), 'volumen', pg.evaluate("!!__G.sv.ach.volumen"))
    # rebote: enemies punch Ricardo
    pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>e.dead=true); __B.spawnGroup(['choro','malandro','choro'])"); time.sleep(6)
    pg.screenshot(path=f'{out}/66_rebote.png'); print('absorbed', pg.evaluate("__G.stats.absorbed"), 'hp', pg.evaluate("__G.p.hp"))
    # --- Susy mission
    pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>e.dead=true); __B.enterScene('arturos')"); time.sleep(1)
    near(pg, "__G.sc.ents.find(e=>e.npcId==='cliente')"); pg.keyboard.press('e'); time.sleep(0.3); skip(pg)
    print('susy step', pg.evaluate("__B.curStep()&&__B.curStep().k"))
    pg.evaluate("__B.enterScene('street', 1950)"); time.sleep(1.2)
    pg.evaluate("(()=>{const t=__G.mission.d.target; __G.p.x=t.x-16; __G.p.y=t.y; __G.p.dir=1})()"); time.sleep(0.2)
    for i in range(10): pg.keyboard.press('j'); time.sleep(0.25)
    time.sleep(0.8); pg.evaluate("(()=>{const k=__G.sc.picks.find(p=>p.id==='m_susy'); if(k){__G.p.x=k.x; __G.p.y=k.y}})()"); time.sleep(0.6)
    print('susy step after find', pg.evaluate("__B.curStep()&&__B.curStep().k"))
    pg.evaluate("__B.enterScene('arturos')"); time.sleep(1); near(pg, "__G.sc.ents.find(e=>e.npcId==='cliente')"); pg.keyboard.press('e'); time.sleep(0.3); skip(pg); time.sleep(1)
    ok(pg.evaluate("!!__G.sv.missions.susy"), 'susy mission completed'); print('mayor call after susy:', await_mayor_call(pg, 14))
    pg.screenshot(path=f'{out}/67_arturos.png')
    # --- new tasca + all doors
    for d in [151,779,1084,1582,1813,2181,3466]:
        pg.evaluate(f"__B.enterScene('street',{d})"); time.sleep(1)
        pg.evaluate(f"__G.sc.picks=__G.sc.picks.filter(k=>Math.abs(k.x-{d})>30); __G.p.x={d}; __G.p.y=__G.sc.top+2"); time.sleep(0.2); pg.keyboard.press('e'); time.sleep(1)   # loose pickups beside a door take the E key first (UX note)
        sid=pg.evaluate("__G.sc.id"); near = pg.evaluate("(()=>{const p=__G.p; return __B.interactables ? __B.interactables().filter(o=>Math.abs(o.x-p.x)<22).map(o=>[o.label,o.x|0,o.y|0,o.pri]) : null})()") if sid == 'street' else None
        ok(sid != 'street', f'door X{d} enters ({sid}; near {near}; mode {pg.evaluate("__G.mode")}, talk {pg.evaluate("!!__G.talk")})')
        if d==1084: pg.screenshot(path=f'{out}/68_tasca.png')
        if d==1582: pg.screenshot(path=f'{out}/68_gym.png')
        if d==3466: pg.screenshot(path=f'{out}/68_panaderia.png')
        pg.evaluate("__G.p.x=__G.sc.exitX; __G.p.y=__G.sc.top+2"); time.sleep(0.2); pg.keyboard.press('e'); time.sleep(1)
        ok(pg.evaluate("__G.sc.id") == 'street', f'door X{d}: exit returns to the street'); print('door', d, '->', sid, '-> back', pg.evaluate("__G.sc.id"))
    # metro travel
    pg.evaluate("__G.sv.metroGag=1; __G.p.x=993; __G.p.y=__G.sc.top+2"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(1.2)
    print('metro to', round(pg.evaluate("__G.p.x")))
    pg.screenshot(path=f'{out}/69_altamira.png')
    # save + continue
    pg.evaluate("__B.startMission('legday')"); time.sleep(0.5); skip(pg)
    pg.evaluate("__B.enterScene('panaderia')"); time.sleep(1.2); pg.evaluate("__G.p.x=200; __G.p.weapon='bate'; __G.p.wdur=7"); time.sleep(0.2)
    pg.keyboard.press('Escape'); time.sleep(0.3)
    for i in range(8): pg.keyboard.press('ArrowDown'); time.sleep(0.05)
    pg.keyboard.press('Enter'); time.sleep(0.8)
    ok(pg.evaluate("__G.mode") == 'title', 'quit to title')
    pg.keyboard.press('ArrowDown'); pg.keyboard.press('Enter'); time.sleep(1.5)
    cs = pg.evaluate("[__G.sc.id, Math.round(__G.p.x), __G.p.weapon, __G.p.wdur, __G.mission&&__G.mission.id]"); print('continue ->', cs); ok(cs[0] and cs[2] and cs[4], f'continue restores scene, weapon and active mission ({cs})')
    # language switch
    pg.evaluate("__G.mode='title'"); time.sleep(0.3)
    pg.evaluate("__G.sel=6")
    pg.keyboard.press('Enter'); time.sleep(0.5); pg.screenshot(path=f'{out}/70_title_en.png'); ok(pg.evaluate("__G.sv.lang") == 'en', 'language switch persists')
    b.close()
finish(fails, errs)
