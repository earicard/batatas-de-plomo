"""Character-scale test (lab, experimental): V7 jab / cross / front kick contact frames against target dummies of
37, 44, 48, 52, 56 and 60 game px. Reads the lab's measured contact point (tip of the pose, from the sheet pixels),
dummy height, body zone and damage edge; saves screenshots and a comparison grid. Hitboxes are not changed."""
import time, os, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
OUT = '/home/claude/batatas/art/ricardo/wip/v7_scale_screens'; os.makedirs(OUT, exist_ok=True)
H = [37, 44, 48, 52, 56, 60]; ATTACKS = (('punch', 'jab', 2), ('cross', 'cross', 2), ('kick', 'kick', 3))
errs, fails, res = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1152, 'height': 648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file:///home/claude/batatas/dist/preview_v7_arcade_p4.html#lab'); pg.reload(); time.sleep(2); ev = pg.evaluate
    ok(ev("__G.mode") == 'lab', 'lab opens (#lab)')
    views = ev("['all','ricardo'].concat(__B.expKeys())")
    ev(f"__G.lab.view={views.index('ricardo_exp')}; __G.lab.pause=true; __G.lab.dummy=true; __G.lab.guides=true; __G.lab.zoom=2; __G.lab.bg=0")
    base = None
    for anim, tag, k in ATTACKS:
        ev(f"__G.lab.i=__B.labAnims().indexOf('{anim}'); __G.lab.k={k}")
        for i, h in enumerate(H):
            ev(f"__G.lab.scaleI={i + 1}; __G.lab._contact=null"); time.sleep(0.25)
            c = ev("__G.lab._contact"); res.setdefault(tag, {})[h] = c
            pg.screenshot(path=f'{OUT}/scale_{tag}_{h}px.png')
        ev("__G.lab.scaleI=0")
    hitbox = ev("__G.lab._dummy && __G.lab._dummy.w")
    b.close()
ok(all(res[t][h] and res[t][h]['dummyH'] in (h - 1, h, h + 1) for t in res for h in H), 'dummy drawn at every target height (±1 px rounding)')
ok(hitbox == 7, f'dummy hitbox unchanged (w {hitbox})')
print('\ncontact point (game px above ground) vs target height -> % of height, zone')
print('%-6s' % '' + ''.join('%14s' % f'{h}px' for h in H))
for t in res:
    print('%-6s' % t + ''.join('%14s' % f"{round(res[t][h]['frac'] * 100)}% {res[t][h]['zone'][:6]}" for h in H))
    c = res[t][H[0]]; print(f"        tip {c['tipAhead']} ahead, centre {c['tipH']} (span {c['tipBot']}–{c['tipTop']}), damage edge {c['dmgEdge']}")
json.dump(res, open(f'{OUT}/scale_contacts.json', 'w'), indent=1)
# grid: rows = attacks, cols = heights (crop around the contact)
cells = []
for anim, tag, k in ATTACKS:
    row = []
    for h in H:
        im = Image.open(f'{OUT}/scale_{tag}_{h}px.png').crop((440, 120, 1000, 560)).resize((280, 220), Image.NEAREST)
        d = ImageDraw.Draw(im); d.rectangle((0, 0, 279, 14), fill=(0, 0, 0)); c = res[tag][h]
        d.text((4, 2), f"{tag} vs {h}px: {round(c['frac'] * 100)}% {c['zone']}", fill=(255, 230, 90) if c['frac'] <= 1.01 else (255, 110, 110))
        row.append(im)
    cells.append(row)
grid = Image.new('RGB', (280 * len(H) + 4 * (len(H) - 1), 220 * 3 + 8), (25, 25, 25))
for r, row in enumerate(cells):
    for c, im in enumerate(row): grid.paste(im, (c * 284, r * 224))
grid.save(f'{OUT}/scale_grid_jab_cross_kick_37-60px.png')
print('ERRORS', errs); print('FAILS', fails)
