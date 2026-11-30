import time
from playwright.sync_api import sync_playwright
out='/home/claude/batatas/test/shots'; errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1152,'height':648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto('file:///home/claude/batatas/dist/index.html'); time.sleep(1.5)
    pg.keyboard.press('Enter'); time.sleep(0.6); pg.screenshot(path=f'{out}/a1_title.png')
    pg.evaluate("__G.mode='play'; __G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.p.x=3000; __G.p.y=180; __G.camX=2820; __G.bubbles=[]"); time.sleep(0.6)
    pg.screenshot(path=f'{out}/a2_idle_plaza.png')
    pg.keyboard.down('d'); time.sleep(0.5); pg.screenshot(path=f'{out}/a3_walk.png'); pg.keyboard.up('d')
    pg.evaluate("__B.spawnGroup(['choro','malandro'])"); time.sleep(1.5)
    def face(): pg.evaluate("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted&&e.st!=='flee'); if(e){__G.p.x=e.x-26; __G.p.y=e.y; __G.p.dir=1}})()")
    for nm,act in [('punch',lambda: pg.keyboard.press('j')),('kick',lambda: pg.keyboard.press('k')),('lipazo',lambda: (pg.keyboard.down('s'),pg.keyboard.press('k'),pg.keyboard.up('s')))]:
        face(); time.sleep(0.3); act(); time.sleep({'punch':0.09,'kick':0.16,'lipazo':0.24}[nm]); pg.screenshot(path=f'{out}/a4_{nm}.png'); time.sleep(0.8)
    pg.evaluate("__B.enterScene('panaderia')"); time.sleep(1.2); pg.evaluate("__G.p.x=180; __G.p.y=180"); time.sleep(0.5); pg.screenshot(path=f'{out}/a5_store.png')
    b.close()
print('ERRORS', errs)
