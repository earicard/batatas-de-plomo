"""Render-only scale EVALUATION for procedural NPCs / enemies / props in illustrated scenes (HQ Sync V5.5 item 4).
Builds: dist/preview_v7_arcade_p12_prep.html (procScale absent = reference) and
        dist/preview_v7_arcade_p12_scale_eval_{125,135,150}.html (procScale 1.25 / 1.35 / 1.5, scenes "illustrated").
Checks that the evaluation changes ONLY the drawing: interaction lists, entity coordinates, prop boxes and combat hit/miss
are identical to the reference; scale applies only in illustrated scenes; sheet characters / Ricardo never scale.
Writes comparison screenshots + measured on-screen heights to art/ricardo/wip/v12_scale_eval/."""
import time, os, sys, json
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from _harness import finish
from _harness import R, evidence; OUT = evidence('v12_scale_eval')   # generated evidence: ignored run folder, never the archived art/ folders
REF = 'dist/preview_v7_arcade_p12_prep.html'
EVAL = {'125': 1.25, '135': 1.35, '150': 1.5}
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
SCENES = [('panaderia', 120), ('arepera', 200), ('gym', 200), ('street', 700), ('street', 2300), ('tasca', 150), ('castellana', 600)]
STATE = """(()=>{ const sc=__G.sc; return { ia: __B.interactables().map(o=>[o.label, Math.round(o.x), Math.round(o.y), o.pri]).sort(),
   props: sc.props.map(p=>[p.kind, Math.round(p.x), Math.round(p.y), p.w, p.h||0, p.hp]).sort(),
   npcs: sc.ents.filter(e=>e.kind==='npc').map(e=>[e.npcId||e.role||'', Math.round(e.x), Math.round(e.y)]).sort() } })()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    def boot(path):
        pg = b.new_page(viewport={'width': 1152, 'height': 648}); pg.on('pageerror', lambda e: errs.append(path + ': ' + str(e))); pg.on('console', lambda m: errs.append(path + ': ' + m.text) if m.type == 'error' else None)
        pg.goto('file://' + R + path, timeout=180000); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000)
        pg.evaluate("Math.random = (s=>()=>{ s=(s*16807)%2147483647; return (s-1)/2147483646 })(12345)")   # deterministic population for the A/B comparison
        pg.evaluate("__G.mode='play'; __G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>{e.dead=true})"); return pg
    def visit(pg, sc, x):
        pg.evaluate(f"__B.enterScene('{sc}', {x}); __G.p.x={x}; __G.p.y=__G.sc.top+30"); time.sleep(1.2); pg.evaluate("__G.bubbles=[]; __G.ann=null")
    shots = {}
    ref = boot(REF); RS = {}
    ok(ref.evaluate("__B.procScaleKind('npc')") == 1 and not ref.evaluate("!!__B.AM().procScale"), 'reference build: procScale absent -> every drawing at 1x (P11 behaviour)')
    for sc, x in SCENES:
        visit(ref, sc, x); RS[(sc, x)] = ref.evaluate(STATE); p = f'{OUT}/ref_{sc}_{x}.png'; ref.screenshot(path=p); shots.setdefault((sc, x), []).append(('1.0x (P11)', p))
    for key, k in EVAL.items():
        path = f'dist/preview_v7_arcade_p12_scale_eval_{key}.html'; pg = boot(path); ev = pg.evaluate; rep = REP.setdefault(key, {})
        for sc, x in SCENES:
            visit(pg, sc, x); st = ev(STATE)
            ill = ev("((__B.AM().backgrounds||{})[__G.sc.id]||[]).length > 0")
            sk = ev("[__B.procScaleKind('npc'), __B.procScaleKind('props'), __B.procScale(__G.p)]")
            ok(sk[2] == 1 and (sk[:2] == [k, k] if ill else sk[:2] == [1, 1]), f'{key} {sc}@{x}: scale npc/props {sk[:2]} ({"illustrated" if ill else "procedural scene -> 1"}), Ricardo 1')
            sheet_npcs = ev("__G.sc.ents.filter(e=>e.kind==='npc' && __B.sheetKey(e) && __B.AM().characters[__B.sheetKey(e)]).map(e=>__B.procScale(e))")
            ok(all(v == 1 for v in sheet_npcs), f'{key} {sc}@{x}: illustrated (sheet) NPCs never scaled ({len(sheet_npcs)})')
            # same instant, scale on vs off (NPCs wander, so a cross-page comparison would measure the AI, not the scale)
            st_on, st_off = ev(f"(()=>{{ const S=__B.AM().procScale; const a={STATE[:-2]}; __B.AM().procScale=null; const b={STATE[:-2]}; __B.AM().procScale=S; return [a(), b()] }})()".replace('(()=>{ const sc', '(()=>{ const sc'))
            ok(st_on == st_off, f'{key} {sc}@{x}: interactions, props and NPC coordinates identical with the scale on and off ({len(st_on["ia"])} interactions, {len(st_on["props"])} props, {len(st_on["npcs"])} NPCs)')
            ok(sorted(p_[:2] + p_[3:5] for p_ in st['props']) == sorted(p_[:2] + p_[3:5] for p_ in RS[(sc, x)]['props']), f'{key} {sc}@{x}: prop kinds, x positions and boxes identical to the reference build (street prop y is randomised per load by design)')
            hh = ev("__G.sc.ents.filter(e=>e.kind==='npc' && !(__B.sheetKey(e) && __B.AM().characters[__B.sheetKey(e)])).map(e=>{ const L=e.look; return [L.lH+L.tH+L.hH, Math.round((L.lH+L.tH+L.hH)*__B.procScale(e))] })")
            if hh: rep[f'{sc}@{x}'] = {'procedural_heights_1x': sorted(h[0] for h in hh), 'drawn': sorted(h[1] for h in hh)}
            p = f'{OUT}/eval{key}_{sc}_{x}.png'; pg.screenshot(path=p); shots[(sc, x)].append((f'{k}x', p))
        # combat against a procedural enemy in an illustrated scene: hit / miss identical to the reference
        def combat(page):
            page.evaluate("__B.enterScene('gym', 200)"); time.sleep(0.8); out = {}
            for dx in (10, 20, 26, 30, 34):
                page.evaluate(f"""(()=>{{ __G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); const p=__G.p; p.x=200; p.y=180; p.dir=1; p.st='idle'; p.atk=null;
                    const e=__B.spawnGroup(['malandro'])[0]; e.x=p.x+{dx}; e.y=p.y; e.cd=99; e.hp=999; e.maxhp=999; const X=e.x, Y=e.y; clearInterval(window.__pin);
                    window.__pin=setInterval(()=>{{ e.x=X; e.y=Y; e.vx=0; e.cd=99; if(['hurt','fall','down','ko','kod','getup','dizzy'].includes(e.st)){{ e.st='idle' }} }},16) }})()"""); time.sleep(0.15)
                page.evaluate("__B.startAtk(__G.p,'jab')"); time.sleep(0.45); out[dx] = page.evaluate("999 - (__G.sc.ents.find(e=>e.kind==='enemy')||{hp:999}).hp") > 0
            page.evaluate("clearInterval(window.__pin)"); return out
        if key == '125': REF_COMBAT = combat(ref)
        c = combat(pg); ok(c == REF_COMBAT, f'{key}: jab hit/miss vs a procedural enemy identical to the reference {c}')
        hb = ev("(()=>{ const e=__B.spawnGroup(['malandro'])[0]; return [__B.procScale(e), e.w||null, e.h||null] })()"); rep['enemy_scale'] = hb
        ok(ev("__G.p.hp===Infinity"), f'{key}: hp Infinity')
        pg.close()
    ref.close()
    # comparison sheets (crop the play area, 4 columns: 1.0 / 1.25 / 1.35 / 1.5)
    for (sc, x), L in shots.items():
        ims = [Image.open(p).convert('RGB').resize((576, 324)) for _, p in L]; S = Image.new('RGB', (576 * len(ims), 324 + 20), (20, 20, 20))
        from PIL import ImageDraw
        d = ImageDraw.Draw(S)
        for i, (lab, _) in enumerate(L): S.paste(ims[i], (576 * i, 20)); d.text((576 * i + 6, 4), f'{sc}@{x}  {lab}', fill=(255, 255, 255))
        S.save(f'{OUT}/compare_{sc}_{x}.png')
    b.close()
json.dump({'report': REP, 'fails': fails, 'errors': errs}, open(OUT + '/report.json', 'w'), indent=1)
finish(fails, errs)
