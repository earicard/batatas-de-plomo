import sys, time, json
from playwright.sync_api import sync_playwright
from _harness import url, build, finish
fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
url = url('dist/index.html')
out = '/home/claude/batatas/test/shots'
import os; os.makedirs(out, exist_ok=True)
errs = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1152, 'height': 648})
    pg.on('console', lambda m: errs.append(m.text) if m.type in ('error',) else None)
    pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
    pg.goto(url); time.sleep(1.2)
    pg.screenshot(path=f'{out}/01_title_press.png')
    pg.keyboard.press('Enter'); time.sleep(0.6)
    pg.screenshot(path=f'{out}/02_title_menu.png')
    pg.keyboard.press('Enter'); time.sleep(5)
    pg.screenshot(path=f'{out}/03_intro.png')
    time.sleep(11)
    pg.screenshot(path=f'{out}/04_intro_zoom.png')
    time.sleep(5.5)
    pg.screenshot(path=f'{out}/05_intro_title.png')
    for _ in range(10):   # since v4 New Game plays the full Operación Batata cinematic + bakery intro before gameplay
        if pg.evaluate("__G.mode") == 'play' and not pg.evaluate("!!__G.talk"): break
        pg.keyboard.press('Escape' if pg.evaluate("__G.mode") == 'cine' else 'j'); time.sleep(0.8)
    ok(pg.evaluate("__G.mode") == 'play', f'new game reaches gameplay after the intro ({pg.evaluate("__G.mode")})')
    pg.screenshot(path=f'{out}/06_play.png')
    # fight
    for i in range(30):
        pg.keyboard.press(['j','j','j','k','k','l'][i % 6]); time.sleep(0.12)
    pg.screenshot(path=f'{out}/07_fight.png')
    time.sleep(3)
    st = pg.evaluate("({hp: __G.p.hp, mode: __G.mode, score: __G.score, absorbed: __G.stats.absorbed, ents: __G.sc.ents.filter(e=>e.kind==='enemy').map(e=>e.st)})")
    print('STATE', st); ok(st['mode'] == 'play' and st['hp'] is not None, 'fight round in play mode')
    # walk left a while
    pg.keyboard.down('ArrowLeft'); time.sleep(2.5); pg.keyboard.up('ArrowLeft')
    pg.screenshot(path=f'{out}/08_walk.png')
    # teleport to doors and enter
    for x, name in [(3466, 'panaderia'), (779, 'arepera'), (1582, 'gym')]:
        pg.evaluate(f"__G.sc.picks=__G.sc.picks.filter(k=>Math.abs(k.x-{x})>30); __G.p.x={x}; __G.p.y=146; __G.camX=Math.max(0,{x}-192);")   # a loose pickup next to a door wins the E key (priority 3 > door 2): see READABILITY/UX notes
        time.sleep(0.4); pg.keyboard.press('e'); time.sleep(1.2)
        pg.screenshot(path=f'{out}/09_{name}.png')
        sid = pg.evaluate('__G.sc.id'); ok(sid == name, f'door X{x} -> {name} ({sid})')
        pg.evaluate("__G.sc.picks=__G.sc.picks.filter(k=>Math.abs(k.x-__G.sc.exitX)>30)")
        pg.evaluate("__G.p.x=__G.sc.exitX; __G.p.y=__G.sc.top+2"); time.sleep(0.3); pg.keyboard.press('e'); time.sleep(1.2)
    # chacao + miranda views
    for x in [450, 1900, 3070]:
        pg.evaluate(f"__G.p.x={x}; __G.camX={x}-192;"); time.sleep(0.8)
        pg.screenshot(path=f'{out}/10_street_{x}.png')
    pg.evaluate("__G.day=0.9"); time.sleep(0.5); pg.screenshot(path=f'{out}/11_night.png')
    pg.evaluate("__G.day=0.4; __G.rain=20"); time.sleep(0.5); pg.screenshot(path=f'{out}/12_rain.png')
    pg.keyboard.press('Escape'); time.sleep(0.6); pg.screenshot(path=f'{out}/13_pause.png')
    pg.keyboard.press('Escape'); time.sleep(0.3)
    pg.keyboard.press('m'); time.sleep(0.5); pg.screenshot(path=f'{out}/14_map.png')
    fin = pg.evaluate("({hp: __G.p.hp, mode: __G.mode})"); print('FINAL', fin); ok(fin['mode'] == 'map' and pg.evaluate("__G.p.hp===Infinity"), f'map opens, hp Infinity ({fin})')   # read while the map is open
    pg.keyboard.press('m'); time.sleep(0.4); back = pg.evaluate('__G.mode'); ok(back == 'play', f'map closes back to play ({back})')
    b.close()
finish(fails, errs)
