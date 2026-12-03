"""Plumbing test for V7 supporting-art manifest fields (no new art: existing images re-mapped only, test build
dist/preview_supporttest.html from assets/preview/v7_arcade_p2/manifest_supporttest.json): experimental Ricardo's own HUD
portrait set, speaker portraits for cinema lines, enemy sheet + manifest height (bubbles/effects). Production unaffected."""
import time
from playwright.sync_api import sync_playwright
errs, fails = [], []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1152, 'height': 648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file:///home/claude/batatas/dist/preview_supporttest.html'); time.sleep(2); ev = pg.evaluate; kb = pg.keyboard
    ok(ev("__B.portraitKey('ricardo')") == 'ricardo_v7test', 'V7 sheet active -> its own HUD portrait set (portraits.ricardo_v7test)')
    ev("__G.artKey=null"); ok(ev("__B.portraitKey('ricardo')") == 'ricardo', 'live art -> live portrait'); ev("__G.artKey='ricardo_exp'")
    ok(ev("__B.portraitKey('alcalde')") == 'alcalde', 'speaker portraits by id (portraits.alcalde)')
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.5); kb.press('Escape'); time.sleep(0.6)
    ev("__B.mayorCall()"); time.sleep(3.5)
    from _harness import evidence; pg.screenshot(path=evidence('v7_scale_screens') + '/support_plumbing_mayor_portrait.png')
    ok(ev("__G.mode") in ('cine', 'play'), f'mayor call with a manifest portrait renders ({ev("__G.mode")})')
    for _ in range(12):
        if ev("__G.mode") == 'cine': kb.press('Escape'); time.sleep(0.5)
    ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __B.spawnGroup(['choro']); const e=__G.sc.ents.filter(e=>e.kind==='enemy').pop(); e.x=__G.p.x+60; e.y=__G.p.y; window.__E=e")
    time.sleep(0.4)
    ok(ev("__B.sheetHeight(__E)") == 67, 'enemy drawn from characters.choro with manifest height (bubbles / effects follow the art)')
    ok(ev("__E.w") == 7, 'enemy hitbox unchanged by the sheet (w 7)')
    pg.screenshot(path='/tmp/support_enemy.png')
    b.close()
print('ERRORS', errs); print('FAILS', fails)
