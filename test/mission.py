import time, json
from playwright.sync_api import sync_playwright
from _harness import url, build, finish, await_mayor_call
out='/home/claude/batatas/test/shots'; errs=[]; fails=[]
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
BUILD = build('dist/index.html')
def skip(pg, n=12):
    for _ in range(n):
        if pg.evaluate("__G.mode") == 'cine': pg.keyboard.press('Escape'); time.sleep(0.5); continue   # mayor calls (v4) after missions
        if not pg.evaluate('!!__G.talk'): break
        pg.keyboard.press('j'); time.sleep(0.3)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1152,'height':648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(url('dist/index.html'), timeout=180000); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000)
    pg.evaluate("try{localStorage.clear()}catch(e){}"); pg.reload(); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000)
    # New game: since v4 it opens with the Operación Batata cinematic + bakery intro; skip to gameplay (the old Enter/Enter/j
    # sequence left the game inside the cinematic, so every step below silently did nothing until P12 housekeeping)
    pg.keyboard.press('Enter'); time.sleep(0.5); pg.keyboard.press('Enter'); time.sleep(1)
    for _ in range(10):
        if pg.evaluate("__G.mode") == 'play' and not pg.evaluate("!!__G.talk"): break
        if pg.evaluate("__G.mode") == 'cine': pg.keyboard.press('Escape')
        else: pg.keyboard.press('j')
        time.sleep(0.6)
    ok(pg.evaluate("__G.mode") == 'play', f'reached gameplay ({pg.evaluate("__G.mode")})')
    # kill intro choros
    pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>{e.dead=true})")
    # Tequeño mission
    pg.evaluate("__B.enterScene('arepera')"); time.sleep(1)
    pg.evaluate("const c=__G.sc.ents.find(e=>e.npcId==='carmen'); __G.p.x=c.x+14; __G.p.y=c.y"); time.sleep(0.3)
    pg.keyboard.press('e'); time.sleep(0.5); pg.screenshot(path=f'{out}/20_carmen.png'); skip(pg)
    ok(pg.evaluate("__G.mission && __G.mission.id") == 'tequeno', f'Carmen starts tequeno ({pg.evaluate("__G.mission && __G.mission.id")})')
    pg.evaluate("__B.enterScene('street', 470)"); time.sleep(1.5)
    ok(pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').length") >= 3, 'tequeno ambush spawns')
    pg.screenshot(path=f'{out}/21_tequeno_fight.png')
    for i in range(500):
        pg.evaluate("const e=__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted&&e.st!=='flee'); if(e){__G.p.x=e.x-(e.x>__G.p.x?20:-20); __G.p.y=e.y; __G.p.dir=e.x>__G.p.x?1:-1}")
        pg.keyboard.press(['j','j','j','k'][i%4]); time.sleep(0.1)
        if pg.evaluate("__B.curStep() && __B.curStep().k")!='defeat': break
    time.sleep(1)
    print('step after fight', pg.evaluate("__B.curStep() && __B.curStep().k"), 'picks', pg.evaluate("__G.sc.picks.filter(p=>p.id.startsWith('m_')).map(p=>[p.id,Math.round(p.x)])"))
    pg.evaluate("const k=__G.sc.picks.find(p=>p.id==='m_caja'); if(k){__G.p.x=k.x; __G.p.y=k.y}"); time.sleep(0.6)
    time.sleep(0.6); ok(pg.evaluate("__B.curStep() && __B.curStep().k") == 'deliver', f'box collected -> deliver ({pg.evaluate("__B.curStep() && __B.curStep().k")})')
    pg.evaluate("__B.enterScene('arepera')"); time.sleep(1)
    pg.evaluate("const c=__G.sc.ents.find(e=>e.npcId==='carmen'); __G.p.x=c.x+14; __G.p.y=c.y"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(0.4); skip(pg)
    time.sleep(1); ms = pg.evaluate("JSON.stringify(__G.sv.missions)"); print('mayor call after tequeno:', await_mayor_call(pg)); ok('tequeno' in ms, f'tequeno completed ({ms}, ach {pg.evaluate("JSON.stringify(__G.sv.ach)")})')
    pg.screenshot(path=f'{out}/22_tequeno_done.png')
    # Jefecito boss
    pg.evaluate("__B.enterScene('street', 3150)"); time.sleep(1.2)
    pg.evaluate("const c=__G.sc.ents.find(e=>e.npcId==='vigilante'); __G.p.x=c.x+14; __G.p.y=c.y"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(0.4); skip(pg)
    pg.evaluate("__G.p.x=3070"); time.sleep(1.2)
    pg.screenshot(path=f'{out}/23_boss_intro.png'); skip(pg)
    ok(pg.evaluate("!!__G.boss"), f'Jefecito boss fight starts ({pg.evaluate("__G.boss && [__G.boss.boss, __G.boss.hp]")})')
    for i in range(240):
        pg.evaluate("const e=__G.boss||__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted); if(e){__G.p.x=e.x-(e.x>__G.p.x?22:-22); __G.p.y=e.y; __G.p.dir=e.x>__G.p.x?1:-1}")
        skip(pg,3)
        pg.keyboard.press(['j','j','j','k','k','l'][i%6]); time.sleep(0.09)
        if i==60: pg.screenshot(path=f'{out}/24_boss_fight.png')
        if not pg.evaluate("!!__G.boss"): break
    time.sleep(3); skip(pg); time.sleep(1); skip(pg); time.sleep(1)
    pg.screenshot(path=f'{out}/25_boss_done.png')
    ms = pg.evaluate("JSON.stringify(__G.sv.missions)"); ok(not pg.evaluate("!!__G.boss") and len(json.loads(ms)) >= 2, f'boss defeated, mission recorded ({ms}, unlocks {pg.evaluate("JSON.stringify(__G.sv.unlock)")})')
    # ultimate
    pg.evaluate("__G.meter=100; __B.spawnGroup(['choro','malandro','pavosaurio'])"); time.sleep(1.5)
    pg.keyboard.down('s'); pg.keyboard.press('l'); pg.keyboard.up('s'); time.sleep(1.0)
    pg.screenshot(path=f'{out}/26_nacional.png'); time.sleep(1.5); pg.screenshot(path=f'{out}/27_nacional2.png')
    # gym + temu
    skip(pg); print('mayor call after the boss:', await_mayor_call(pg)); ok(pg.evaluate("__G.mode") == 'play', f'mayor call after the boss skipped back to play ({pg.evaluate("__G.mode")})')
    pg.evaluate("__B.enterScene('gym')"); time.sleep(1); pg.evaluate("const c=__G.sc.ents.find(e=>e.npcId==='recepcion'); __G.p.x=c.x+14; __G.p.y=c.y"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(0.4); skip(pg); time.sleep(1.2)
    ok(pg.evaluate("__G.mission && __G.mission.id") == 'legday', f'recepcion starts legday ({pg.evaluate("__G.mission && __G.mission.id")})')
    for i in range(400):
        pg.evaluate("const e=__G.boss||__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted&&e.st!=='flee'); if(e){__G.p.x=e.x-(e.x>__G.p.x?22:-22); __G.p.y=e.y; __G.p.dir=e.x>__G.p.x?1:-1}")
        skip(pg,3); pg.keyboard.press(['j','j','j','k','k'][i%5]); time.sleep(0.08)
        if i==200: pg.screenshot(path=f'{out}/28_temu.png')
        if pg.evaluate("!!__G.sv.missions.legday"): break
    skip(pg); time.sleep(2); skip(pg)
    ok(pg.evaluate("!!__G.sv.missions.legday"), f'legday (Temu) completed ({pg.evaluate("JSON.stringify(__G.sv.missions)")})')
    pg.evaluate("__G.meter=100"); pg.keyboard.down('w'); pg.keyboard.press('l'); pg.keyboard.up('w'); time.sleep(0.7); pg.screenshot(path=f'{out}/29_quake.png')
    # weapon pickup + throw
    pg.evaluate("__B.enterScene('street', 140)"); time.sleep(1.2)
    pg.evaluate("const k=__G.sc.picks.find(p=>p.id==='escoba'); if(k){__G.p.x=k.x; __G.p.y=k.y}"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(0.5)
    ok(pg.evaluate("__G.p.weapon") == 'escoba', f'weapon pickup ({pg.evaluate("__G.p.weapon")})'); pg.keyboard.press('j'); time.sleep(0.15); pg.screenshot(path=f'{out}/30_weapon.png'); time.sleep(0.4); pg.keyboard.press('q'); time.sleep(0.5)
    ok(pg.evaluate("__G.p.hp===Infinity"), f'hp Infinity (absorbed {pg.evaluate("__G.stats.absorbed")})')
    b.close()
finish(fails, errs)
