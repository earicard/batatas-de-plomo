#!/usr/bin/env python3
"""Isolated preview of new Ricardo cells — never touches assets/sprites/ or dist/index.html.

  python3 tools/pipeline/preview.py --cells art/ricardo/wip/<set> [--src-dir art/ricardo/sources/<set>] [--name v001]

1. assembles the cells over the live sheet (missing frames keep the live art) -> assets/preview/<name>/
2. builds dist/preview_<name>.html from that manifest
3. renders art/ricardo/wip/<set>/preview_<name>.png: per delivered frame -> source (if given), 1x sheet px,
   4x zoom, the live V4 frame for comparison; plus in-game shots at Plaza Altamira and indoors.
"""
import argparse, glob, os, subprocess, sys, time
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from contract import *

ap = argparse.ArgumentParser(); ap.add_argument('--cells', required=True); ap.add_argument('--src-dir'); ap.add_argument('--name', default='wip')
a = ap.parse_args()
pdir = os.path.join(ROOT, 'assets', 'preview', a.name); os.makedirs(pdir, exist_ok=True)
py = sys.executable; P = os.path.dirname(__file__)
subprocess.run([py, os.path.join(P, 'sheet.py'), 'assemble', '--cells', a.cells, '--out', os.path.join(pdir, 'ricardo.png'), '--manifest-out', os.path.join(pdir, 'manifest.json'), '--fill-live'], check=True)
subprocess.run([py, os.path.join(P, 'sheet.py'), 'validate', '--manifest', os.path.join(pdir, 'manifest.json'), '--report', os.path.join(pdir, 'validation.json')])
out_html = f'dist/preview_{a.name}.html'
subprocess.run([py, os.path.join(ROOT, 'build.py'), '--manifest', os.path.relpath(os.path.join(pdir, 'manifest.json'), ROOT), '--out', out_html], check=True, cwd=ROOT)

# --- in-game shots (real engine, real backgrounds) ---
from playwright.sync_api import sync_playwright
shots = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1152, 'height': 648})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + os.path.join(ROOT, out_html)); time.sleep(1.5); pg.keyboard.press('Enter'); time.sleep(0.3)
    for label, js in (('plaza_altamira', "__G.mode='play'; __G.p.x=3010; __G.p.y=176; __G.camX=2830"),
                      ('chacao_street', "__G.p.x=700; __G.p.y=170; __G.camX=520"),
                      ('interior_panaderia', "__B.enterScene('panaderia')")):
        pg.evaluate(js + "; __G.sc.ents=__G.sc.ents.filter(e=>e.kind==='ricardo'||e.kind==='civ'); __G.bubbles=[]")
        time.sleep(1.4); pg.evaluate("__G.p.x = __G.sc.id==='panaderia' ? 200 : __G.p.x; __G.p.dir=1; __G.bubbles=[]; __G.distT=0; __G.ann=null"); time.sleep(1.6)
        f = os.path.join(pdir, f'game_{label}.png'); pg.screenshot(path=f); shots.append((label, f))
    b.close()
if errs: print('PAGE ERRORS', errs)

# --- contact sheet ---
cells = sorted(glob.glob(os.path.join(a.cells, 'ricardo_*_*.png')))
live = Image.open(os.path.join(ROOT, 'assets', 'sprites', 'ricardo.png')).convert('RGBA')
idx = {cell_name(an, k): i for i, an, k, *_ in frame_table()}
def cut(i): c = live.width // CELL_W; return live.crop(((i % c) * CELL_W, (i // c) * CELL_H, (i % c + 1) * CELL_W, (i // c + 1) * CELL_H))
RW = 4 * CELL_W + CELL_W + 2 * CELL_W + 60; rowh = 4 * CELL_H + 30
gw = 1152 // 2; gh = 648 // 2
sheet = Image.new('RGB', (max(RW, 3 * gw), rowh * len(cells) + gh + 40), (40, 40, 48)); d = ImageDraw.Draw(sheet)
checker = Image.new('RGB', (CELL_W, CELL_H), (120, 120, 128))
for y, f in enumerate(cells):
    n = os.path.basename(f); c = Image.open(f).convert('RGBA'); y0 = y * rowh + 20; x = 10
    d.text((10, y0 - 16), f'{n}   [source | 1x sheet px | 4x zoom | live V4 frame]', fill='white')
    if a.src_dir:
        s = glob.glob(os.path.join(a.src_dir, n.replace('.png', '*')))
        if s: im = Image.open(s[0]).convert('RGB'); im.thumbnail((2 * CELL_W, 4 * CELL_H)); sheet.paste(im, (x, y0)); x += im.width + 10
    bg = checker.copy(); bg.paste(c, (0, 0), c); sheet.paste(bg, (x, y0)); x += CELL_W + 10
    z = bg.resize((CELL_W * 4, CELL_H * 4), Image.NEAREST); sheet.paste(z, (x, y0)); x += CELL_W * 4 + 10
    if n in idx: lv = cut(idx[n]); bg2 = checker.copy(); bg2.paste(lv, (0, 0), lv); sheet.paste(bg2.resize((CELL_W * 2, CELL_H * 2), Image.NEAREST), (x, y0))
y0 = len(cells) * rowh + 30
for k, (label, f) in enumerate(shots):
    im = Image.open(f).convert('RGB').resize((gw, gh), Image.NEAREST); sheet.paste(im, (k * gw, y0)); d.text((k * gw + 6, y0 - 14), 'in game: ' + label, fill='white')
outp = os.path.join(a.cells, f'preview_{a.name}.png'); sheet.save(outp); print('preview ->', outp, '| game build ->', out_html)
