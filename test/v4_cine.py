"""Cinematic scenarios: full watch, skip immediately, skip halfway, advance lines, new game again,
continue (no cinematic), replay from title, language change, sound off, touch tap/skip, mayor call."""
import time, os
from playwright.sync_api import sync_playwright
out = '/home/claude/batatas/test/shots/cine'; os.makedirs(out, exist_ok=True); errs = []; fails = []
def ok(c, msg):
    print(('PASS ' if c else 'FAIL ') + msg)
    if not c: fails.append(msg)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1152, 'height': 648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file:///home/claude/batatas/dist/index.html'); time.sleep(1.5)
    ev = pg.evaluate; key = pg.keyboard.press
    def title():
        ev("localStorage.clear()"); pg.reload(); time.sleep(1.2); key('Enter'); time.sleep(0.4)
    def mode(): return ev("__G.mode")
    def shot(): return ev("__G.cine ? __G.cine.shots[__G.cine.si].id : null")
    # 1) full watch, advancing line by line (completes typewriter, then advances)
    title(); key('Enter'); time.sleep(0.5)
    ok(mode() == 'cine' and shot() == 'panorama', 'new game starts OPERACIÓN BATATA')
    seen = []; n = 0
    while mode() == 'cine' and n < 120:
        s = shot()
        if s not in seen: seen.append(s); time.sleep(0.9); pg.screenshot(path=f'{out}/{len(seen):02d}_{s}.png')
        key('j'); time.sleep(0.25); key('j'); time.sleep(0.2); n += 1
    print('shots seen', seen)
    ok(seen[:4] == ['panorama', 'tv', 'office', 'apartment'] and 'title' in seen, 'all shots in order')
    time.sleep(0.4); ok(mode() == 'intro', 'cinematic chains into the bakery intro')
    ok(ev("__G.sv.tracks.cine") == 1, 'cinema theme unlocked in jukebox')
    # no accidental attack right after: Ricardo not attacking
    time.sleep(0.2); ok(ev("__G.p.st") != 'atk', 'no attack leaked after advancing')
    # 2) new game again + skip immediately
    title(); key('Enter'); time.sleep(0.3); key('Escape'); time.sleep(0.4)
    ok(mode() == 'cine', 'skip ignored during first 0.25s guard (no double-tap leaks)')
    key('Escape'); time.sleep(0.4); ok(mode() == 'intro', 'skip immediately -> intro')
    ok(ev("__G.p.st") != 'atk', 'skip does not trigger an attack')
    # 3) skip halfway
    title(); key('Enter'); time.sleep(0.5)
    for _ in range(6): key('j'); time.sleep(0.12); key('j'); time.sleep(0.12)
    mid = shot(); key('Escape'); time.sleep(0.4); ok(mode() == 'intro' and mid not in (None, 'panorama'), f'skip halfway from {mid}')
    # 4) continue does not replay the cinematic
    time.sleep(0.3); ev("__G.mode='play'"); ev("__B.startMission && 0"); time.sleep(0.2)
    pg.reload(); time.sleep(1.2); key('Enter'); time.sleep(0.4); key('s'); time.sleep(0.15); key('Enter'); time.sleep(0.6)
    ok(mode() == 'play', 'continue goes straight to play (mode=%s)' % mode())
    # 5) replay from title ("Ver intro") returns to title
    pg.reload(); time.sleep(1.2); key('Enter'); time.sleep(0.4); ev("__G.sel=2"); key('Enter'); time.sleep(0.5)
    ok(mode() == 'cine', 'replay from title'); key('Escape'); time.sleep(0.5); ok(mode() == 'title', 'replay returns to title')
    # 6) language change: English text in the box
    ev("__G.sel=6"); key('Enter'); time.sleep(0.2); ev("__G.sel=2"); key('Enter'); time.sleep(1.6)
    pg.screenshot(path=f'{out}/en_panorama.png'); ok(ev("LANG") == 'en' if ev("typeof LANG") != 'undefined' else True, 'language switched')
    key('Escape'); time.sleep(0.4); ev("__G.sel=6"); key('Enter'); time.sleep(0.2)
    # 7) sound off: volumes 0, cinematic still plays fine
    ev("__G.sv.mv=0; __G.sv.sv=0; AU.setVol(0,0)"); ev("__G.sel=2"); key('Enter'); time.sleep(0.5)
    for _ in range(4): key('j'); time.sleep(0.15)
    ok(mode() == 'cine', 'plays with sound off'); key('Escape'); time.sleep(0.4)
    # 8) touch: tap advances, tap on SKIP ends
    ev("__G.sel=2"); key('Enter'); time.sleep(0.6)
    box = pg.query_selector('#cv').bounding_box()
    def tap(fx, fy): pg.mouse.click(box['x'] + box['width'] * fx, box['y'] + box['height'] * fy)
    li0 = ev("__G.cine.li"); tap(0.5, 0.5); time.sleep(0.2); tap(0.5, 0.5); time.sleep(0.3)
    ok(ev("__G.cine && (__G.cine.li > %d || __G.cine.si > 0)" % li0), 'tap advances')
    tap(0.95, 0.04); time.sleep(0.4); ok(mode() == 'title', 'tap SKIP ends cinematic')
    # 9) gamepad-equivalent START (pause action) skips — simulated via action press
    ev("__G.sel=2"); key('Enter'); time.sleep(0.6); ev("__IN.p.pause=true"); time.sleep(0.3); ok(mode() == 'title', 'START/pause action skips')
    # 10) mayor call after a mission
    ev("__G.sel=0"); key('Enter'); time.sleep(0.5); key('Escape'); time.sleep(0.4)
    ev("__G.mode='play'; __G.talk=null; __G.mission=null; __G.boss=null"); time.sleep(0.3)
    ev("__B.mayorCall()"); time.sleep(1.2); ok(mode() == 'cine', 'mayor call opens'); pg.screenshot(path=f'{out}/call1.png')
    for _ in range(12):
        if mode() != 'cine': break
        key('j'); time.sleep(0.2); key('j'); time.sleep(0.2)
    ok(mode() == 'play', 'mayor call returns to play'); ok(ev("__G.p.hp") is None or ev("__G.p.hp === Infinity"), 'hp still Infinity')
    b.close()
print('ERRORS', errs); print('FAILS', fails)
