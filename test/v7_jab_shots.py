"""Captures for V7 jab / cross / front kick (default: dist/preview_v7_arcade_p1.html#lab; argv[1] = other preview): lab contact-frame screenshots with the hit dummy,
every sequence position, V4 vs V7 at contact, side-by-side sheets, and a lab video (GIFs are cut from it)."""
import time, os, sys
from playwright.sync_api import sync_playwright
NAME = sys.argv[1] if len(sys.argv) > 1 else 'v7_arcade_p1'
from _harness import evidence; OUT = evidence(f'{NAME}_screens'); VID = '/tmp/v7jab_lab_vid'
os.makedirs(OUT, exist_ok=True); os.makedirs(VID, exist_ok=True)
for f in os.listdir(VID): os.remove(os.path.join(VID, f))
MARKS = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    T0 = time.time(); pg.goto(f'file:///home/claude/batatas/dist/preview_{NAME}.html#lab'); pg.reload(); time.sleep(2); ev = pg.evaluate
    views = ev("['all','ricardo'].concat(__B.expKeys())")
    def view(k): ev(f"__G.lab.view={views.index(k)}")
    def anim(n): ev(f"__G.lab.i=__B.labAnims().indexOf('{n}'); __G.lab.t=0; __G.lab.k=0")
    for nm, contact_k, v4k in (('punch', 2, 1), ('cross', 2, 1), ('kick', 3, 1)):
        tag = {'punch': 'jab'}.get(nm, nm); nseq = ev(f"__B.sheetForRaw('ricardo_exp').anims['{nm}'].frames.length"); first = 7 - nseq
        anim(nm); view('ricardo_exp'); ev(f"__G.lab.pause=true; __G.lab.k={contact_k}; __G.lab.dummy=true; __G.lab.guides=true; __G.lab.onion=false; __G.lab.zoom=1"); time.sleep(0.3)
        pg.screenshot(path=f'{OUT}/lab_{tag}_contact_V7_x1.png')
        ev("__G.lab.zoom=3"); time.sleep(0.3); pg.screenshot(path=f'{OUT}/lab_{tag}_contact_V7_x3.png')
        for k in range(nseq):
            ev(f"__G.lab.k={k}; __G.lab.zoom=2"); time.sleep(0.2); pg.screenshot(path=f'{OUT}/lab_{tag}_seq{k + 1}_cell{k + first}_x2.png')
        ev(f"__G.lab.onion=true; __G.lab.k={contact_k}"); time.sleep(0.2); pg.screenshot(path=f'{OUT}/lab_{tag}_contact_onion_x2.png'); ev("__G.lab.onion=false")
        view('ricardo'); ev(f"__G.lab.k={v4k}; __G.lab.zoom=2"); time.sleep(0.3); pg.screenshot(path=f'{OUT}/lab_{tag}_contact_V4_live_x2.png')
        view('all'); ev("__G.lab.zoom=1; __G.lab.pause=false; __G.lab.t=0"); time.sleep(1.2); pg.screenshot(path=f'{OUT}/lab_{tag}_all_sheets.png')
    # video: real time and 0.25x of the V7 jab and cross loops, then lab sequences
    for nm in ('punch', 'cross', 'kick'):
        anim(nm); view('ricardo_exp'); ev("__G.lab.zoom=2; __G.lab.pause=false; __G.lab.speed=1; __G.lab.t=0")
        MARKS[nm + '_1x'] = time.time() - T0; time.sleep(2.5)
        ev("__G.lab.speed=0.25; __G.lab.t=0"); MARKS[nm + '_025x'] = time.time() - T0; time.sleep(4.5); ev("__G.lab.speed=1")
    anim('idle'); view('ricardo_exp'); ev("__G.lab.zoom=1; __G.lab.seq=0")
    for s in range(1, 8):
        ev("__B.labAct('seq')"); n = ev("__G.lab.seq")
        if n in (2, 3, 4): MARKS[f'seq{n}'] = time.time() - T0; time.sleep(5.0)
    ctx.close(); b.close()
print('MARKS', MARKS)
print('VIDEO', [os.path.join(VID, f) for f in os.listdir(VID)])
