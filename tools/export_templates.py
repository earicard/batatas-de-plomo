#!/usr/bin/env python3
"""Export paint-over templates from the running game (needs Playwright + Chrome).

  python3 tools/export_templates.py

Writes:
  assets/templates/ricardo_template.png   every Ricardo animation frame, laid out on a grid (2x density)
  assets/templates/ricardo_template.json  matching manifest entry (frame size, anchor, animations)
  assets/templates/backgrounds/*.png       the procedural background layers at 1x (scale up 2x to paint)
Copy the PNG to assets/sprites/ricardo.png, paint over it keeping frame cells and the foot anchor,
then add the JSON block under "characters.ricardo" in assets/manifest.json and rebuild.
"""
import base64, json, os, time
from playwright.sync_api import sync_playwright
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(root, 'assets', 'templates')
os.makedirs(os.path.join(out, 'backgrounds'), exist_ok=True)
def save(data_url, path): open(path, 'wb').write(base64.b64decode(data_url.split(',', 1)[1]))
with sync_playwright() as pw:
    exe = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
    b = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
    pg = b.new_page(); pg.goto('file://' + os.path.join(root, 'dist', 'index.html')); time.sleep(1.5)
    t = pg.evaluate('__B.exportRicardoTemplate()')
    save(t['png'], os.path.join(out, 'ricardo_template.png'))
    json.dump(t['manifest'], open(os.path.join(out, 'ricardo_template.json'), 'w'), indent=1)
    for k, v in pg.evaluate('__B.exportBackgroundTemplates()').items(): save(v, os.path.join(out, 'backgrounds', k + '.png'))
    b.close()
print('templates written to', out)
