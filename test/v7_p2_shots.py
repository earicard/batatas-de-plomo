"""Preview 2 captures: combat feedback on vs off (same combo, real gameplay), and a still at the cross impact."""
import time, os
from playwright.sync_api import sync_playwright
from _harness import evidence; OUT = evidence('v7_arcade_p2_screens'); VID = '/tmp/v7p2shots_vid'; os.makedirs(VID, exist_ok=True)
for f in os.listdir(VID): os.remove(os.path.join(VID, f))
M = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 1152, 'height': 648}, record_video_dir=VID, record_video_size={'width': 1152, 'height': 648}); pg = ctx.new_page()
    T0 = time.time(); pg.goto('file:///home/claude/batatas/dist/preview_v7_arcade_p4.html'); time.sleep(1.8); ev = pg.evaluate; kb = pg.keyboard
    ev("localStorage.removeItem('batatas_plomo_v1_v7preview')"); pg.reload(); time.sleep(1.8)
    pg.screenshot(path=f'{OUT}/title_preview2.png')
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.5); kb.press('Escape'); time.sleep(1.0)
    def setup():
        ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'&&e.kind!=='npc'); __G.bubbles=[]; __G.ann=null; window.__nb=window.__nb||setInterval(()=>{__G.bubbles=[]},30); __G.p.x=2880; __G.p.y=178; __G.p.dir=1; __G.camX=2700")
        ev("__B.spawnGroup(['choro','malandro'])"); time.sleep(0.1)
        ev("__G.sc.ents.filter(e=>e.kind==='enemy').forEach((e,i)=>{e.x=__G.p.x+22+i*6; e.y=__G.p.y+i*2; e.hp=300; e.vx=0})")
    for on in (True, False):
        ev(f"__G.juice={str(on).lower()}"); setup(); time.sleep(0.4); M['on' if on else 'off'] = time.time() - T0
        for rnd in range(2):
            for k in 'jjk':
                kb.press(k); time.sleep(0.17)
            time.sleep(0.45); ev("__G.sc.ents.filter(e=>e.kind==='enemy').forEach((e,i)=>{e.x=__G.p.x+22+i*6; e.y=__G.p.y+i*2; e.vx=0})"); time.sleep(0.2)
        time.sleep(0.4)
    # still at the cross impact (feedback on)
    ev("__G.juice=true"); setup(); time.sleep(0.4); kb.press('j'); time.sleep(0.12); kb.press('j')
    for _ in range(40):
        if ev("__G.parts.some(q=>q.type==='burst')") and ev("__G.p.st==='atk' && __G.p.atk.A.pose==='punch2'"): break
        time.sleep(0.01)
    pg.screenshot(path=f'{OUT}/feedback_cross_impact_on.png')
    ctx.close(); b.close()
print('MARKS', {k: round(v, 2) for k, v in M.items()}); print('VIDEO', [os.path.join(VID, f) for f in os.listdir(VID)])
