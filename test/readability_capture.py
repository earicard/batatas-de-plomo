"""Readability evidence capture (HQ Sync V5.5 item 5): dialogue bubbles, achievement toasts, location overlays and
interaction prompts over the illustrated art, desktop (1152x648) and mobile landscape (844x390). Evidence only (no assertions);
findings are recorded in art/ricardo/wip/READABILITY_REVIEW_P11.md. BDP_BUILD selects the build."""
import time, os
from playwright.sync_api import sync_playwright
from _harness import url, finish
from _harness import R, evidence; OUT = evidence('readability_p11'); errs = []   # generated evidence: ignored run folder
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for vp, tag in (({'width': 1152, 'height': 648}, 'desktop'), ({'width': 844, 'height': 390}, 'mobile')):
        ctx = b.new_context(viewport=vp, is_mobile=(tag == 'mobile'), has_touch=(tag == 'mobile'), device_scale_factor=(3 if tag == 'mobile' else 1)); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e))); ev = pg.evaluate; kb = pg.keyboard
        pg.goto(url('dist/preview_v7_arcade_p12_prep.html'), timeout=180000); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000)
        ev("__G.mode='play'; __G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>{e.dead=true})")
        def shot(n): time.sleep(0.25); pg.screenshot(path=f'{OUT}/{tag}_{n}.png')
        # location overlays: illustrated rooms (compact tag), procedural room (large banner), street district
        for sc in ('panaderia', 'arepera', 'gym', 'tasca'):
            ev(f"__B.enterScene('{sc}', 100)"); time.sleep(0.35); shot(f'location_{sc}_enter'); time.sleep(1.6); shot(f'location_{sc}_settled')
        # interaction prompt over the chalkboard / exit
        ev("__B.enterScene('arepera', 380); __G.p.x=400; __G.p.y=154"); time.sleep(0.8); shot('prompt_arepera_exit')
        # dialogue: two-line exchange in the street, centre and right edge, plus Ricardo reply
        ev("__B.enterScene('street', 2900)"); time.sleep(1.0)
        ev("(()=>{ const e=__G.sc.ents.find(e=>e.kind==='npc'&&!e.npcId); e.x=__G.p.x+40; e.y=__G.p.y; window.__N=e; __B.runTalk([[e,'¿Tú viste el Caracas ayer? Perdimos otra vez en el último minuto, chamo.'],[__G.p,'Yo no veo fútbol. Yo SOY el fútbol.']]) })()"); time.sleep(0.6); shot('dialogue_centre')
        kb.press('j'); time.sleep(0.5); shot('dialogue_ricardo_reply'); ev("__G.talk=null; __G.bubbles=[]")
        ev("(()=>{ const e=window.__N; e.x=__G.camX+378; __B.runTalk([[e,'¡Se fue la luz otra vez en mi edificio y el ascensor tiene tres días parado!']]) })()"); time.sleep(0.6); shot('dialogue_right_edge'); ev("__G.talk=null; __G.bubbles=[]")
        # achievement toast over the illustrated street (+ during a dialogue)
        ev("__G.sv.ach={}; __B.unlockAch('tequeno')"); time.sleep(0.5); shot('achievement_toast')
        ev("__G.sv.ach={}; __B.unlockAch('patrimonio'); __B.runTalk([[window.__N,'¡Epa, mi pana! ¿Me firmas la batata?']])"); time.sleep(0.6); shot('achievement_plus_dialogue'); ev("__G.talk=null; __G.bubbles=[]")
        # night + rain over a bubble
        ev("__G.day=0.95; __G.rain=20; __B.runTalk([[window.__N,'Con esta lluvia no sale ni el pavo.']])"); time.sleep(0.6); shot('dialogue_night_rain'); ev("__G.talk=null; __G.day=0.45; __G.rain=0")
        ctx.close()
    b.close()
finish([], errs)
