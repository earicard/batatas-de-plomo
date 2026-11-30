"""Animation lab + experimental-art switch: live build (no V6 sheet) and a preview build (refsheet_idle)."""
import time, os
from playwright.sync_api import sync_playwright
errs, fails = [], []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
R = '/home/claude/batatas/dist/'
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1152, 'height': 648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    ev = pg.evaluate
    # live build: normal boot, no experimental sheet, lab only via #lab
    pg.goto('file://' + R + 'index.html'); time.sleep(1.5)
    ok(ev("__G.mode") == 'title', 'live build boots to title (no lab)')
    ok(ev("!__B.sheetForRaw('ricardo_exp')"), 'live build has no experimental sheet')
    pg.keyboard.press('F2'); time.sleep(0.2); ok(not ev("!!__G.artKey"), 'F2 does nothing without experimental art')
    pg.goto('file://' + R + 'index.html#lab'); pg.reload(); time.sleep(1.5)
    ok(ev("__G.mode") == 'lab', '#lab opens the lab')
    n = ev("Object.keys(__B.sheetForRaw('ricardo').anims).length")
    for _ in range(n + 2): pg.keyboard.press('ArrowRight'); time.sleep(0.05)
    for k in ['Space', 'Period', 'Comma', 'KeyO', 'KeyG', 'KeyZ', 'KeyZ', 'KeyZ', 'KeyB', 'KeyB', 'KeyB', 'KeyB', 'ArrowUp', 'ArrowDown', 'KeyC']: pg.keyboard.press(k); time.sleep(0.05)
    ok(ev("__G.mode") == 'lab', f'cycled all {n} animations + controls without leaving the lab')
    fps = ev("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<1000) requestAnimationFrame(f); else r(n)} requestAnimationFrame(f)})"); ok(fps >= 50, f'lab {fps} fps')
    pg.keyboard.press('Escape'); time.sleep(0.4); ok(ev("__G.mode") == 'title', 'ESC -> title')
    # preview build: lab opens automatically, V4|V6 side by side, F2 switch in gameplay
    pg.goto('file://' + R + 'preview_v7_a1.html'); time.sleep(2)
    ok(ev("__G.mode") == 'lab' and ev("__G.lab.view") == 0, 'preview opens the lab with all sheets side by side')
    ok(ev("__B.expKeys().length") == 4, '4 experimental sheets (V6, V7 x3)')
    ok(ev("__B.sheetForRaw('ricardo_exp4').anims.idle.frames.length") == 6 and ev("__B.sheetForRaw('ricardo').anims.idle.frames.length") == 2, 'V7 idle 6 frames, live idle untouched (2)')
    ok(ev("__B.sheetForRaw('ricardo_exp4').anims.idle.fps") == 7, 'V7 idle at 7 fps')
    ev("__G.lab.view=5"); ev("__B.labAct('play')"); time.sleep(1.5); ok(ev("__G.mode") == 'play' and ev("__G.artKey") == 'ricardo_exp4', 'JUGAR -> gameplay with V7 art')
    ev("__B.spawnGroup(['choro','malandro'])"); time.sleep(1.2)
    for k in 'jjkkjk': pg.keyboard.press(k); time.sleep(0.25)
    time.sleep(3); ok(ev("__G.p.hp === Infinity"), 'hp stays Infinity')
    seen = []
    for _ in range(5): pg.keyboard.press('F2'); time.sleep(0.15); seen.append(ev("__G.artKey"))
    ok(seen == [None, 'ricardo_exp', 'ricardo_exp2', 'ricardo_exp3', 'ricardo_exp4'], 'F2 cycles V4 > V6 > V7 variants')
    b.close()
print('ERRORS', errs); print('FAILS', fails)
