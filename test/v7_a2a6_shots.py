"""Lab captures for A2 relaxed + A6 jump/land (dist/preview_v7_arcade_p4.html#lab): every cell, V4 vs V7, lab sequences."""
import time, os
from playwright.sync_api import sync_playwright
from _harness import evidence; OUT = evidence('v7_a2a6_screens'); VID = '/tmp/v7a2a6_lab_vid'; os.makedirs(OUT, exist_ok=True); os.makedirs(VID, exist_ok=True)
for f in os.listdir(VID): os.remove(os.path.join(VID, f))
M = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    T0 = time.time(); pg.goto('file:///home/claude/batatas/dist/preview_v7_arcade_p4.html#lab'); pg.reload(); time.sleep(2); ev = pg.evaluate
    views = ev("['all','ricardo'].concat(__B.expKeys())")
    def anim(n): ev(f"__G.lab.i=__B.labAnims().indexOf('{n}'); __G.lab.t=0; __G.lab.k=0")
    ev(f"__G.lab.view={views.index('ricardo_exp')}; __G.lab.zoom=2; __G.lab.dummy=false; __G.lab.tread=false; __G.lab.guides=true")
    for nm, n in (('relaxed', 6), ('jump', 4), ('land', 2)):
        anim(nm); ev("__G.lab.pause=true")
        for k in range(n): ev(f"__G.lab.k={k}"); time.sleep(0.2); pg.screenshot(path=f'{OUT}/lab_{nm}_step{k + 1}_x2.png')
        ev("__G.lab.pause=false")
    for nm in ('relaxed', 'jump', 'land'):
        anim(nm); ev("__G.lab.view=0; __G.lab.zoom=1"); time.sleep(0.6); pg.screenshot(path=f'{OUT}/lab_{nm}_V4_vs_V7_all_sheets.png')
    ev(f"__G.lab.view={views.index('ricardo_exp')}; __G.lab.zoom=1"); anim('idle')
    for idx, want in ((5, 'idle > jump > land > idle'), (6, 'relaxed > idle > walk > relaxed'), (8, 'idle > relaxed > pat > relaxed > idle')):   # LAB_SEQ order in 07d_lab.js
        ev(f"__G.lab.seq={idx}; __G.lab.t=0; __G.lab.pause=false"); M[want] = time.time() - T0; time.sleep(5.6 if 'relaxed' in want else 3.4)
    ctx.close(); b.close()
print('MARKS', {k: round(v, 2) for k, v in M.items()}); print('VIDEO', [os.path.join(VID, f) for f in os.listdir(VID)])
