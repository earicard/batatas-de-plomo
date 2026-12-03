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

ap = argparse.ArgumentParser(); ap.add_argument('--batch', required=True, action='append', help='wip batch, optionally batch:LABEL; repeat to compare several sheets')
ap.add_argument('--name'); ap.add_argument('--cinema', help='directory of cinema/*.png replacements (768x432); every cinema image is embedded under the engine key cinema/<file>'); ap.add_argument('--bg', action='append', default=[], help='background package manifest (e.g. ENV_01 manifest_preview_compat.json): its backgrounds entries are merged (images copied next to the preview manifest); one alternative per package'); ap.add_argument('--provisional', help='provisional V7 substitutes json (file name inside the first batch dir)'); ap.add_argument('--timing-defaults', default=os.path.join(ROOT, 'art', 'ricardo', 'timing', 'v7_defaults.json')); ap.add_argument('--anim', default='idle', help='animation the lab opens on'); ap.add_argument('--milestone', help='playable milestone build: "es title|en title" — boots to the title screen with the first experimental sheet as Ricardo (lab via #lab, F2 still cycles)'); ap.add_argument('--juice', action='store_true', help='milestone builds: optional combat feedback on (F3 toggles in game)'); ap.add_argument('--portraits', help='V7 Ricardo portrait sheet + portraits.json (art package layout) -> portraits.ricardo_v7, used by every experimental sheet'); ap.add_argument('--lab-ref', action='append', default=[], help='concept reference JSON from concept_ref.py (lab contact tests only)'); ap.add_argument('--npc', action='append', default=[], help='KEY=path/to/animation_manifest.json (art package): experimental V7 sheet characters.<KEY>_v7, used only while V7 art is active'); ap.add_argument('--vehicles', action='append', default=[], help='vehicle manifest_fragment.json (vehicles entries merged, images staged under sprites/v7/)'); ap.add_argument('--ambient', action='append', default=[], help='ambient data json (top-level "dogs" / "parked" / "traffic"): merged into the preview manifest as data only'); ap.add_argument('--props', action='append', default=[], help='prop / weapon manifest fragment (ART_SPEC_PROPS_WEAPONS_V7): "props" / "weapons" entries merged after prop_check.py passes'); ap.add_argument('--no-fill', action='store_true', help='frames not delivered fall back to the live art in other animations (never inside one animation)'); a = ap.parse_args()
# batch spec: dir[:LABEL[:timing_override.json]] — the same cells can be previewed with different timing (no duplicate images)
batches = [(b.split(':')[0], b.split(':')[1] if b.count(':') >= 1 else b.split(':')[0].upper(), b.split(':')[2] if b.count(':') >= 2 else None) for b in a.batch]
name = a.name or batches[0][0]; cells_dir = os.path.join(ROOT, 'art', 'ricardo', 'wip', batches[0][0])
pdir = os.path.join(ROOT, 'assets', 'preview', name); os.makedirs(pdir, exist_ok=True)
py = sys.executable; P = os.path.dirname(__file__); man = os.path.join(pdir, 'manifest.json')
for n, (b, label, tover) in enumerate(batches):
    key = 'ricardo_exp' + ('' if n == 0 else str(n + 1)); cd = os.path.join(ROOT, 'art', 'ricardo', 'wip', b)
    cmd = [py, os.path.join(P, 'sheet.py'), 'assemble', '--cells', cd, '--out', os.path.join(pdir, f'{key}.png'), '--manifest-out', man,
           '--fill-live', '--as-exp', '--allow-extend', '--key', key, '--label', label, '--idle-alias'] + (['--timing-defaults', a.timing_defaults] if a.timing_defaults and b.startswith('v7') else []) + (['--base-manifest', man] if n else [])
    if tover and not os.path.exists(os.path.join(cd, tover)): sys.exit(f'ERROR timing override {tover} not found in {cd} (give a file name inside the batch dir)')
    for opt, f in (('--timing', tover or 'timing.json'), ('--hands', 'hands.json')) + ((('--provisional', a.provisional),) if a.provisional else ()):
        if os.path.exists(os.path.join(cd, f)): cmd += [opt, os.path.join(cd, f)]
    subprocess.run(cmd, check=True)
    v = subprocess.run([py, os.path.join(P, 'sheet.py'), 'validate', '--manifest', man, '--key', key, '--allow-extend', '--report', os.path.join(pdir, f'validation_{key}.json')], capture_output=True, text=True)
    print(f'--- {label} ({key})'); print(v.stdout[-1200:])
out_html = f'dist/preview_{name}.html'
# V7 HUD / dialogue portraits: game expression names (portraitEx / cinema lines) mapped onto the package's names
GAME_EX = {'smirk': 'grin', 'grin': 'grin', 'serious': 'serious', 'laugh': 'laughing', 'laughing': 'laughing', 'sad': 'disappointed', 'disappointed': 'disappointed',
           'hungry': 'hungry', 'yawn': 'yawning', 'yawning': 'yawning', 'shout': 'shouting', 'shouting': 'shouting', 'neutral': 'serious'}
if True:
    import shutil
    mm = json.load(open(man, encoding='utf-8'))
    if a.portraits:
        sheet, pj = a.portraits.split(':'); pmeta = json.load(open(pj, encoding='utf-8'))
        shutil.copy(sheet, os.path.join(pdir, 'ricardo_v7_portraits.png')); cw, ch = pmeta['cell_size']
        idx = {k: v['index'] for k, v in pmeta['portraits'].items()}
        mm.setdefault('portraits', {})['ricardo_v7'] = {'image': 'ricardo_v7_portraits.png', 'frameW': cw, 'frameH': ch, 'frames': {g: idx[k] for g, k in GAME_EX.items() if k in idx}}
        for k, c in mm['characters'].items():
            if k.startswith('ricardo_exp'): c['portrait'] = 'ricardo_v7'
    for spec in a.npc:
        key, mpath = spec.split('='); pm = json.load(open(mpath, encoding='utf-8')); ent = dict(pm[key]); src_img = os.path.join(os.path.dirname(mpath), os.path.basename(ent['image']))
        out_img = f'{key}_v7.png'; shutil.copy(src_img, os.path.join(pdir, out_img)); ent['image'] = out_img; ent['label'] = f'{key.upper()} V7 (experimental)'
        eng = os.path.join(os.path.dirname(mpath), 'engine.json')
        if os.path.exists(eng): ent.update({k: v for k, v in json.load(open(eng, encoding='utf-8')).get(key, {}).items() if k != 'note'})
        mm.setdefault('characters', {})[key + '_v7'] = ent
        for nid in ent.pop('npcIds', []): mm.setdefault('npcSheets', {})[nid] = key   # named NPCs drawn from this sheet (e.g. panadero -> civ_panadero)
    for bgm in a.bg:   # illustrated background layers: merged per scene, unrelated entries kept, no duplicate ids
        bm = json.load(open(bgm, encoding='utf-8'))
        for sid, layers in bm.get('backgrounds', {}).items():
            cur = mm.setdefault('backgrounds', {}).setdefault(sid, [])
            for L in layers:
                if any(x.get('id') == L['id'] for x in cur): sys.exit(f'ERROR background {sid}/{L["id"]} already present')
                os.makedirs(os.path.join(pdir, os.path.dirname(L['image'])), exist_ok=True); shutil.copy(os.path.join(os.path.dirname(bgm), L['image']), os.path.join(pdir, L['image']))
                cur.append(dict(L))
    for vm in a.vehicles:   # illustrated vehicle sheets (ART_SPEC_VEHICLES_V7): merge only "vehicles" entries; images staged under sprites/v7/
        vf = json.load(open(vm, encoding='utf-8'))
        for key, d in vf.get('vehicles', {}).items():
            if key in mm.setdefault('vehicles', {}): sys.exit(f'ERROR vehicle {key} already present')
            d = dict(d); src = os.path.join(os.path.dirname(vm), d['image']); dst = 'sprites/v7/' + os.path.basename(d['image'])
            os.makedirs(os.path.join(pdir, 'sprites/v7'), exist_ok=True); shutil.copy(src, os.path.join(pdir, dst)); d['image'] = dst; mm['vehicles'][key] = d
    for pm in a.props:   # illustrated props / weapons (ART_SPEC_PROPS_WEAPONS_V7): fragment must pass tools/pipeline/prop_check.py; images under sprites/v7/
        chk = subprocess.run([py, os.path.join(P, 'prop_check.py'), pm], capture_output=True, text=True); print(chk.stdout[-1500:])
        if chk.returncode: sys.exit(f'ERROR {pm} fails the prop/weapon contract (see above)')
        pf = json.load(open(pm, encoding='utf-8'))
        for grp in ('props', 'weapons'):
            for key, d in pf.get(grp, {}).items():
                if key in mm.setdefault(grp, {}): sys.exit(f'ERROR {grp} {key} already present')
                d = {k: v for k, v in d.items() if k != 'note'}; src = os.path.join(os.path.dirname(pm), d['image']); dst = 'sprites/v7/' + os.path.basename(d['image'])
                os.makedirs(os.path.join(pdir, 'sprites/v7'), exist_ok=True); shutil.copy(src, os.path.join(pdir, dst)); d['image'] = dst; mm[grp][key] = d
    for amb in a.ambient:   # ambient data only (resting dogs, parked vehicles, experimental traffic); lists are appended, objects replaced
        am = json.load(open(amb, encoding='utf-8'))
        for k in ('dogs', 'parked'):
            if k in am: mm.setdefault(k, []).extend(am[k])
        if 'traffic' in am: mm['traffic'] = am['traffic']
        if 'procScale' in am: mm['procScale'] = am['procScale']   # render-only scale evaluation (procedural NPCs / props)
    # cinema: the engine looks images up as "cinema/<file>" — keep that key in preview builds (copy next to the preview manifest);
    # --cinema replaces / adds files (e.g. the V7 intro panels), the rest stay the production panels
    cin = mm.setdefault('cinema', {}); os.makedirs(os.path.join(pdir, 'cinema'), exist_ok=True)
    for k, v in list(cin.items()):
        src = os.path.normpath(os.path.join(pdir, v['image'])); fn = os.path.basename(src)
        if os.path.exists(src): shutil.copy(src, os.path.join(pdir, 'cinema', fn)); cin[k] = dict(v, image='cinema/' + fn)
    if a.cinema:
        for fn in sorted(os.listdir(a.cinema)):
            if fn.endswith('.png'): shutil.copy(os.path.join(a.cinema, fn), os.path.join(pdir, 'cinema', fn)); cin[fn[:-4]] = {'image': 'cinema/' + fn}
    for ref in a.lab_ref:
        meta = json.load(open(ref, encoding='utf-8')); rname = os.path.splitext(os.path.basename(ref))[0]
        shutil.copy(os.path.join(os.path.dirname(ref), meta['image']), os.path.join(pdir, meta['image']))
        mm.setdefault('labRefs', {})[rname] = dict(meta, label=rname.upper())
    json.dump(mm, open(man, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if a.milestone:
    mm = json.load(open(man, encoding='utf-8')); mm['milestone'] = {'title': a.milestone, 'artKey': 'ricardo_exp', **({'juice': True} if a.juice else {})}
    json.dump(mm, open(man, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
subprocess.run([py, os.path.join(ROOT, 'build.py'), '--manifest', os.path.relpath(os.path.join(pdir, 'manifest.json'), ROOT), '--out', out_html], check=True, cwd=ROOT)
delivered = json.load(open(man))['characters']['ricardo_exp']['delivered']

from playwright.sync_api import sync_playwright
shots, errs = [], []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1152, 'height': 648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file://' + os.path.join(ROOT, out_html)); time.sleep(2)
    if a.milestone: pg.goto('file://' + os.path.join(ROOT, out_html) + '#lab'); pg.reload(); time.sleep(2)
    if pg.evaluate("__G.mode") != 'lab': errs.append('preview did not open the lab')
    first = a.anim
    for _ in range(60):   # step the lab to the first delivered animation
        if pg.evaluate("(()=>{const L=__G.lab; return L ? L.i : -1})()") < 0: break
        if pg.evaluate("document.title") is None: break
        cur = pg.evaluate("(()=>{const r=Object.keys(__B.sheetForRaw('ricardo').anims), x=Object.keys((__B.sheetForRaw('ricardo_exp')||{anims:{}}).anims); const all=r.concat(x.filter(k=>!r.includes(k))); const f=['idle','stance','walk','run','punch','kick']; const A=f.filter(k=>all.includes(k)).concat(all.filter(k=>!f.includes(k))); return A[__G.lab.i % A.length]})()")
        if cur == first: break
        pg.evaluate("__B.labAct('next')")
    nviews = pg.evaluate("['all','ricardo'].concat(__B.expKeys()).length")
    keys = pg.evaluate("['all','ricardo'].concat(__B.expKeys())")
    pg.evaluate("__G.lab.view=0; __G.lab.bg=0; __G.lab.zoom=1"); time.sleep(1.2)
    f = os.path.join(pdir, 'game_lab_all_plaza.png'); pg.screenshot(path=f); shots.append(('lab: all sheets, Plaza Altamira', f))
    for vi in range(1, nviews):
        pg.evaluate(f"__G.lab.view={vi}; __G.lab.zoom=2"); time.sleep(1.0)
        f = os.path.join(pdir, f'game_lab_{keys[vi]}_zoom2.png'); pg.screenshot(path=f); shots.append((f'lab: {keys[vi]} zoom 2', f))
    pg.evaluate(f"__G.lab.view={nviews - 1}; __G.lab.zoom=1"); pg.evaluate("__B.labAct('play')"); time.sleep(1.5)
    pg.evaluate("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.bubbles=[]; __G.ann=null; __G.distT=0"); time.sleep(1.5)
    f = os.path.join(pdir, 'game_play_exp.png'); pg.screenshot(path=f); shots.append(('play: ' + keys[nviews - 1] + ' (F2 cycles)', f))
    pg.evaluate("__G.artKey=null; __G.ann=null"); time.sleep(0.5)
    f = os.path.join(pdir, 'game_play_v4.png'); pg.screenshot(path=f); shots.append(('play: V4 live', f))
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
