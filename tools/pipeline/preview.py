#!/usr/bin/env python3
"""Isolated preview of experimental Ricardo cells — never touches assets/sprites/, assets/manifest.json or dist/index.html.

  python3 tools/pipeline/preview.py --batch <batch> [--name <name>]

Reads art/ricardo/wip/<batch>/ricardo_<anim>_NN.png (+ optional timing.json, hands.json) and:
1. assembles them as characters.ricardo_exp over the live sheet (other frames keep live art; longer
   animations allowed) -> assets/preview/<name>/  (+ validation.json)
2. builds dist/preview_<name>.html — the real game; opens in the ANIMATION LAB (Plaza Altamira,
   live V4 | V6 side by side); F2 switches art during gameplay
3. renders art/ricardo/wip/<batch>/preview_<name>.png: delivered cells (1x, 4x, live V4 frame) + lab and gameplay shots.
"""
import argparse, glob, json, os, subprocess, sys, time
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from contract import *

ap = argparse.ArgumentParser(); ap.add_argument('--batch', required=True); ap.add_argument('--name'); a = ap.parse_args()
name = a.name or a.batch; cells_dir = os.path.join(ROOT, 'art', 'ricardo', 'wip', a.batch)
pdir = os.path.join(ROOT, 'assets', 'preview', name); os.makedirs(pdir, exist_ok=True)
py = sys.executable; P = os.path.dirname(__file__)
cmd = [py, os.path.join(P, 'sheet.py'), 'assemble', '--cells', cells_dir, '--out', os.path.join(pdir, 'ricardo_exp.png'),
       '--manifest-out', os.path.join(pdir, 'manifest.json'), '--fill-live', '--as-exp', '--allow-extend']
for opt, f in (('--timing', 'timing.json'), ('--hands', 'hands.json')):
    if os.path.exists(os.path.join(cells_dir, f)): cmd += [opt, os.path.join(cells_dir, f)]
subprocess.run(cmd, check=True)
v = subprocess.run([py, os.path.join(P, 'sheet.py'), 'validate', '--manifest', os.path.join(pdir, 'manifest.json'), '--key', 'ricardo_exp',
                    '--allow-extend', '--report', os.path.join(pdir, 'validation.json')], capture_output=True, text=True)
print(v.stdout[-1500:])
out_html = f'dist/preview_{name}.html'
subprocess.run([py, os.path.join(ROOT, 'build.py'), '--manifest', os.path.relpath(os.path.join(pdir, 'manifest.json'), ROOT), '--out', out_html], check=True, cwd=ROOT)
delivered = json.load(open(os.path.join(pdir, 'manifest.json')))['characters']['ricardo_exp']['delivered']

from playwright.sync_api import sync_playwright
shots, errs = [], []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1152, 'height': 648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file://' + os.path.join(ROOT, out_html)); time.sleep(2)
    if pg.evaluate("__G.mode") != 'lab': errs.append('preview did not open the lab')
    first = delivered[0] if delivered else 'idle'
    for _ in range(60):   # step the lab to the first delivered animation
        if pg.evaluate("(()=>{const L=__G.lab; return L ? L.i : -1})()") < 0: break
        if pg.evaluate("document.title") is None: break
        cur = pg.evaluate("(()=>{const r=Object.keys(__B.sheetForRaw('ricardo').anims), x=Object.keys((__B.sheetForRaw('ricardo_exp')||{anims:{}}).anims); const all=r.concat(x.filter(k=>!r.includes(k))); const f=['idle','stance','walk','run','punch','kick']; const A=f.filter(k=>all.includes(k)).concat(all.filter(k=>!f.includes(k))); return A[__G.lab.i % A.length]})()")
        if cur == first: break
        pg.evaluate("__B.labAct('next')")
    for label, acts in (('lab_side_plaza', []), ('lab_v6_zoom2_plaza', ['view', 'view', 'zoom']), ('lab_v4_zoom2_plaza', ['view', 'view']), ('lab_side_chacao', ['view', 'zoom', 'zoom', 'bg']), ('lab_v6_flat_onion', ['view', 'view', 'bg', 'bg', 'onion'])):
        for x in acts: pg.evaluate(f"__B.labAct('{x}')")
        time.sleep(1.2); f = os.path.join(pdir, f'game_{label}.png'); pg.screenshot(path=f); shots.append((label, f))
    pg.evaluate("__B.labAct('onion')"); pg.evaluate("__B.labAct('play')"); time.sleep(1.5)
    pg.evaluate("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.bubbles=[]; __G.ann=null; __G.distT=0"); time.sleep(1.5)
    f = os.path.join(pdir, 'game_play_v6.png'); pg.screenshot(path=f); shots.append(('play_v6 (F2 toggles)', f))
    pg.keyboard.press('F2'); time.sleep(0.4); pg.evaluate("__G.ann=null"); time.sleep(0.3)
    f = os.path.join(pdir, 'game_play_v4.png'); pg.screenshot(path=f); shots.append(('play_v4', f))
    b.close()
if errs: print('PAGE ERRORS', errs)

cells = sorted(c for c in glob.glob(os.path.join(cells_dir, 'ricardo_*_*.png')) if not c.endswith('_x4.png'))
live = Image.open(os.path.join(ROOT, 'assets', 'sprites', 'ricardo.png')).convert('RGBA')
idx = {cell_name(an, k): i for i, an, k, *_ in frame_table()}
def cut(i): c = live.width // CELL_W; return live.crop(((i % c) * CELL_W, (i // c) * CELL_H, (i % c + 1) * CELL_W, (i // c + 1) * CELL_H))
def on_bg(c):
    bg = Image.new('RGBA', (CELL_W, CELL_H), (90, 90, 102, 255)); d = ImageDraw.Draw(bg)
    d.line([0, ANCHOR[1] + 1, CELL_W, ANCHOR[1] + 1], fill=(200, 60, 60, 255)); d.line([ANCHOR[0], 0, ANCHOR[0], CELL_H], fill=(60, 110, 200, 255))
    bg.alpha_composite(c); return bg.convert('RGB')
cw = CELL_W * 2 + 8; rows = (len(cells) + 5) // 6; gw, gh = 576, 324
S = Image.new('RGB', (max(6 * cw, 2 * gw) + 20, 30 + rows * (CELL_H * 2 + 24) + ((len(shots) + 1) // 2) * (gh + 20) + 10), (36, 36, 44)); d = ImageDraw.Draw(S)
d.text((10, 8), f'PREVIEW {name} — delivered: {", ".join(delivered)} — cells at 2x (red = ground, blue = anchor x) — NOT LIVE', fill='white')
for n, f in enumerate(cells):
    x, y = 10 + (n % 6) * cw, 30 + (n // 6) * (CELL_H * 2 + 24)
    S.paste(on_bg(Image.open(f).convert('RGBA')).resize((CELL_W * 2, CELL_H * 2), Image.NEAREST), (x, y)); d.text((x, y + CELL_H * 2 + 4), os.path.basename(f), fill='#ddd')
y0 = 30 + rows * (CELL_H * 2 + 24) + 10
for k, (label, f) in enumerate(shots):
    x, y = 10 + (k % 2) * (gw + 10), y0 + (k // 2) * (gh + 20)
    S.paste(Image.open(f).convert('RGB').resize((gw, gh), Image.LANCZOS), (x, y + 14)); d.text((x, y), label, fill='white')
outp = os.path.join(cells_dir, f'preview_{name}.png'); S.save(outp); print('preview ->', outp, '| build ->', out_html)
