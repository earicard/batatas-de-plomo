"""Lab captures for the V7 A5 run (dist/preview_v7_run_fps.html): treadmill at the real run speed, all timing variants
side by side vs V4, matched timing at 1x / 0.25x, every cell, landing cells 2 vs 5 at game size. Video -> GIFs."""
import time, os
from playwright.sync_api import sync_playwright
from _harness import evidence; OUT = evidence('v7_a5_screens'); VID = '/tmp/v7run_lab_vid'
os.makedirs(OUT, exist_ok=True); os.makedirs(VID, exist_ok=True)
for f in os.listdir(VID): os.remove(os.path.join(VID, f))
M = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    T0 = time.time(); pg.goto('file:///home/claude/batatas/dist/preview_v7_run_fps.html'); time.sleep(2); ev = pg.evaluate
    views = ev("['all','ricardo'].concat(__B.expKeys())")
    ev("__G.lab.i=__B.labAnims().indexOf('run'); __G.lab.tread=true; __G.lab.dummy=false; __G.lab.guides=true; __G.lab.zoom=1; __G.lab.view=0; __G.lab.t=0")
    time.sleep(0.8); pg.screenshot(path=f'{OUT}/lab_run_all_variants_treadmill.png'); M['all'] = time.time() - T0; time.sleep(4.2)
    ev(f"__G.lab.view={views.index('ricardo_exp')}; __G.lab.zoom=2; __G.lab.t=0"); M['matched_1x'] = time.time() - T0; time.sleep(3.0)
    ev("__G.lab.speed=0.25; __G.lab.t=0"); M['matched_025x'] = time.time() - T0; time.sleep(5.2); ev("__G.lab.speed=1")
    ev(f"__G.lab.view={views.index('ricardo_exp2')}; __G.lab.t=0"); M['70ms_1x'] = time.time() - T0; time.sleep(3.0)
    ev("__G.lab.pause=true")
    for k in range(6): ev(f"__G.lab.k={k}"); time.sleep(0.2); pg.screenshot(path=f'{OUT}/lab_run_cell{k + 1}_x2.png')
    ev("__G.lab.zoom=1; __G.lab.onion=true; __G.lab.k=1"); time.sleep(0.2); pg.screenshot(path=f'{OUT}/lab_run_landing_cell2_onion_x1.png')
    ev("__G.lab.k=4"); time.sleep(0.2); pg.screenshot(path=f'{OUT}/lab_run_landing_cell5_onion_x1.png')
    ev(f"__G.lab.onion=false; __G.lab.pause=false; __G.lab.view={views.index('ricardo')}; __G.lab.zoom=2; __G.lab.t=0"); M['v4_1x'] = time.time() - T0; time.sleep(3.0)
    ctx.close(); b.close()
print('MARKS', {k: round(v, 2) for k, v in M.items()}); print('VIDEO', [os.path.join(VID, f) for f in os.listdir(VID)])
