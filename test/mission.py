import time
from playwright.sync_api import sync_playwright
out='/home/claude/batatas/test/shots'; errs=[]
def skip(pg, n=12):
    for _ in range(n):
        if not pg.evaluate('!!__G.talk'): break
        pg.keyboard.press('j'); time.sleep(0.3)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1152,'height':648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto('file:///home/claude/batatas/dist/index.html'); time.sleep(1)
    pg.keyboard.press('Enter'); time.sleep(0.4); pg.keyboard.press('Enter'); time.sleep(1); pg.keyboard.press('j'); time.sleep(1)
    # kill intro choros
    pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>{e.dead=true})")
    # Tequeño mission
    pg.evaluate("__B.enterScene('arepera')"); time.sleep(1)
    pg.evaluate("const c=__G.sc.ents.find(e=>e.npcId==='carmen'); __G.p.x=c.x+14; __G.p.y=c.y"); time.sleep(0.3)
    pg.keyboard.press('e'); time.sleep(0.5); pg.screenshot(path=f'{out}/20_carmen.png'); skip(pg)
    print('mission', pg.evaluate("__G.mission && __G.mission.id"), pg.evaluate("__B.curStep() && __B.curStep().k"))
    pg.evaluate("__B.enterScene('street', 470)"); time.sleep(1.5)
    print('enemies', pg.evaluate("__G.sc.ents.filter(e=>e.kind==='enemy').length"))
    pg.screenshot(path=f'{out}/21_tequeno_fight.png')
    for i in range(140):
        pg.evaluate("const e=__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted&&e.st!=='flee'); if(e){__G.p.x=e.x-(e.x>__G.p.x?20:-20); __G.p.y=e.y; __G.p.dir=e.x>__G.p.x?1:-1}")
        pg.keyboard.press(['j','j','j','k'][i%4]); time.sleep(0.1)
        if pg.evaluate("__B.curStep() && __B.curStep().k")!='defeat': break
    time.sleep(1)
    print('step after fight', pg.evaluate("__B.curStep() && __B.curStep().k"), 'picks', pg.evaluate("__G.sc.picks.filter(p=>p.id.startsWith('m_')).map(p=>[p.id,Math.round(p.x)])"))
    pg.evaluate("const k=__G.sc.picks.find(p=>p.id==='m_caja'); if(k){__G.p.x=k.x; __G.p.y=k.y}"); time.sleep(0.6)
    print('step', pg.evaluate("__B.curStep() && __B.curStep().k"))
    pg.evaluate("__B.enterScene('arepera')"); time.sleep(1)
    pg.evaluate("const c=__G.sc.ents.find(e=>e.npcId==='carmen'); __G.p.x=c.x+14; __G.p.y=c.y"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(0.4); skip(pg)
    time.sleep(1); print('done missions', pg.evaluate("JSON.stringify(__G.sv.missions)"), pg.evaluate("JSON.stringify(__G.sv.ach)"))
    pg.screenshot(path=f'{out}/22_tequeno_done.png')
    # Jefecito boss
    pg.evaluate("__B.enterScene('street', 3150)"); time.sleep(1.2)
    pg.evaluate("const c=__G.sc.ents.find(e=>e.npcId==='vigilante'); __G.p.x=c.x+14; __G.p.y=c.y"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(0.4); skip(pg)
    pg.evaluate("__G.p.x=3070"); time.sleep(1.2)
    pg.screenshot(path=f'{out}/23_boss_intro.png'); skip(pg)
    print('boss', pg.evaluate("__G.boss && [__G.boss.boss, __G.boss.hp]"))
    for i in range(240):
        pg.evaluate("const e=__G.boss||__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted); if(e){__G.p.x=e.x-(e.x>__G.p.x?22:-22); __G.p.y=e.y; __G.p.dir=e.x>__G.p.x?1:-1}")
        skip(pg,3)
        pg.keyboard.press(['j','j','j','k','k','l'][i%6]); time.sleep(0.09)
        if i==60: pg.screenshot(path=f'{out}/24_boss_fight.png')
        if not pg.evaluate("!!__G.boss"): break
    time.sleep(3); skip(pg); time.sleep(1); skip(pg); time.sleep(1)
    pg.screenshot(path=f'{out}/25_boss_done.png')
    print('after boss', pg.evaluate("JSON.stringify(__G.sv.missions)"), pg.evaluate("JSON.stringify(__G.sv.unlock)"), 'hp', pg.evaluate("__G.p.hp"))
    # ultimate
    pg.evaluate("__G.meter=100; __B.spawnGroup(['choro','malandro','pavosaurio'])"); time.sleep(1.5)
    pg.keyboard.down('s'); pg.keyboard.press('l'); pg.keyboard.up('s'); time.sleep(1.0)
    pg.screenshot(path=f'{out}/26_nacional.png'); time.sleep(1.5); pg.screenshot(path=f'{out}/27_nacional2.png')
    # gym + temu
    pg.evaluate("__B.enterScene('gym')"); time.sleep(1); pg.evaluate("const c=__G.sc.ents.find(e=>e.npcId==='recepcion'); __G.p.x=c.x+14; __G.p.y=c.y"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(0.4); skip(pg); time.sleep(1.2)
    for i in range(400):
        pg.evaluate("const e=__G.boss||__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted&&e.st!=='flee'); if(e){__G.p.x=e.x-(e.x>__G.p.x?22:-22); __G.p.y=e.y; __G.p.dir=e.x>__G.p.x?1:-1}")
        skip(pg,3); pg.keyboard.press(['j','j','j','k','k'][i%5]); time.sleep(0.08)
        if i==200: pg.screenshot(path=f'{out}/28_temu.png')
        if pg.evaluate("!!__G.sv.missions.legday"): break
    skip(pg); time.sleep(2); skip(pg)
    print('legday', pg.evaluate("JSON.stringify(__G.sv.missions)"), pg.evaluate("__G.boss&&__G.boss.boss"), pg.evaluate("__B.curStep()&&__B.curStep().k"))
    pg.evaluate("__G.meter=100"); pg.keyboard.down('w'); pg.keyboard.press('l'); pg.keyboard.up('w'); time.sleep(0.7); pg.screenshot(path=f'{out}/29_quake.png')
    # weapon pickup + throw
    pg.evaluate("__B.enterScene('street', 140)"); time.sleep(1.2)
    pg.evaluate("const k=__G.sc.picks.find(p=>p.id==='escoba'); if(k){__G.p.x=k.x; __G.p.y=k.y}"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(0.5)
    print('weapon', pg.evaluate("__G.p.weapon")); pg.keyboard.press('j'); time.sleep(0.15); pg.screenshot(path=f'{out}/30_weapon.png'); time.sleep(0.4); pg.keyboard.press('q'); time.sleep(0.5)
    print('FINAL hp', pg.evaluate("__G.p.hp"), 'absorbed', pg.evaluate("__G.stats.absorbed"))
    b.close()
print('ERRORS', len(errs)); [print(e) for e in errs[:15]]
