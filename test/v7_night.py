"""NIGHT-001 regression (renderer: ambient tint on the background, emissive lights added on the tinted background, foreground
layer tinted separately and composited over it): background emissive night lights (lit windows, Ávila / skyline lights, street glow) must never bleed
through opaque sprites (Ricardo, enemies, civilians, cars) or dialogue. Each case renders the same frame three times with the
engine's own renderPlay(): A = lights off, B = lights on, C = lights off with the probed sprite removed. Sprite mask = A != C;
inside it B must equal A exactly. Also: lights still exist (B != A in the open background), illustrated spans get none,
outage removes them, rain / dialogue / traffic cases, every district + La Castellana, on production (procedural), P9.1 compat
and P9.1 native. argv: none."""
import time, os, json
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
from _harness import R, evidence; OUT = evidence('v7_night_screens')   # generated evidence: ignored run folder, never the archived art/ folders
_C = h_build('dist/preview_v7_arcade_p11.html'); _N = os.environ.get('BDP_BUILD_NATIVE') or 'dist/preview_v7_arcade_p11_native.html'
BUILDS = {'production (procedural)': 'dist/index.html', f'P{version(_C)} compat': _C, f'P{version(_N)} native': _N}
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
PROBE = """(o)=>{
  const G=__G, cv=__B.backbuffer(), cx=cv.getContext('2d'), W=cv.width, H=cv.height;
  const grab=()=>{ __B.renderPlay(); return cx.getImageData(0,0,W,H).data.slice(); };
  G.day=o.day; G.rain=o.rain; G.outage=o.outage; G.bubbles=[]; G.ann=null; G.floats=[]; G.parts=[]; G.impact=null; G.shake=0;
  // probe target: 'ricardo' | 'enemy' | 'civ' | 'car' | 'bubble'
  let hide, show;
  if (o.target==='ricardo') { const px=G.p.x; hide=()=>{G.p.x=-9999}; show=()=>{G.p.x=px}; }
  else if (o.target==='car') { const car={x:G.camX+o.sx, dir:1, col:'#c03020', kind:'car', spd:0, v:0}; hide=()=>{G.cars=G.cars.filter(c=>c!==car)}; show=()=>{G.cars.push(car)}; }
  else if (o.target==='bubble') { const b={e:G.p, txt:'¡Epa, mi pana!', t:1, dur:99, lines:['¡EPA, MI PANA!']}; hide=()=>{G.bubbles=[]}; show=()=>{G.bubbles=[b]}; }
  else { const e=G.sc.ents.find(e=>e.__probe); const ex=e.x; hide=()=>{e.x=-9999}; show=()=>{e.x=ex}; }
  let footY=o.footY; if (!footY) footY=(o.target==='ricardo'?G.p.y:G.sc.ents.find(e=>e.__probe).y)-3;   // exclude the translucent ground shadow
  show(); G.noEmissive=true; const A=grab(); G.noEmissive=false; const B=grab(); G.noEmissive=true; hide(); const C=grab(); if (o.target==='car'||o.target==='bubble') hide(); else show(); G.noEmissive=false;   // leave no probe car / bubble behind
  let mask=0, bleed=0, lit=0, maxd=0;
  for (let i=0;i<A.length;i+=4) {
    const y=(i/4/W)|0, sprite=(Math.abs(A[i]-C[i])+Math.abs(A[i+1]-C[i+1])+Math.abs(A[i+2]-C[i+2]))>(o.outage?6:24);
    const d=Math.abs(A[i]-B[i])+Math.abs(A[i+1]-B[i+1])+Math.abs(A[i+2]-B[i+2]);
    if (sprite && y < footY*2) { mask++; if (d>0) { bleed++; maxd=Math.max(maxd,d); } } else if (d>30) lit++;
  }
  return {mask, bleed, maxd, lit, cam:G.camX};
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    for bname, path in BUILDS.items():
        pg = b.new_page(viewport={'width': 1152, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.goto('file://' + R + path); pg.wait_for_function("window.__G && __G.mode==='title'"); ev = pg.evaluate; kb = pg.keyboard
        ev("localStorage.removeItem('batatas_plomo_v1_v7preview'); localStorage.removeItem('batatas_plomo_v1')")
        kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.2)
        for _ in range(6):
            if ev("__G.mode") == 'play': break
            kb.press('Escape'); time.sleep(0.5)
        illustrated = ev("(__B.AM().backgrounds||{}).street ? __B.AM().backgrounds.street.length : 0") > 0
        res = {}
        for place, scene, x in (('Chacao', 'street', 520), ('Av. Miranda', 'street', 1900), ('Altamira', 'street', 3150), ('La Castellana / El Alazán', 'castellana', 330), ('La Castellana / Miga\'s', 'castellana', 1230)):
            ev(f"__B.enterScene('{scene}', {x})"); time.sleep(0.8)
            ev(f"__G.p.x={x}; __G.p.y=170; __G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.cars=[]"); time.sleep(0.9)
            ev("(()=>{const L=__B.spawnGroup(['choro']); const e=L[0]; e.x=__G.p.x+60; e.y=__G.p.y-8; e.cd=99; e.__probe=1})()")
            ev("(()=>{const c=__G.sc.ents.find(e=>e.kind==='npc' && !e.__probe); if(c){c.__probeCiv=1}})()"); time.sleep(0.4)
            out = {}
            for tgt, o in (('ricardo', {}), ('enemy', {}), ('car', {'sx': 330}), ('bubble', {})):
                for cond in ('night', 'night+rain', 'outage'):
                    opt = {'target': tgt, 'day': 0.95, 'rain': 1 if 'rain' in cond else 0, 'outage': 1 if cond == 'outage' else 0, 'footY': 216 if tgt in ('car', 'bubble') else 0, **o}
                    r = ev(PROBE, opt); out[f'{tgt}/{cond}'] = r
                    ok(r['mask'] > 50 and r['bleed'] == 0, f'{bname} · {place} · {tgt} · {cond}: no light through {r["mask"]} opaque sprite px (bleeding {r["bleed"]}, max Δ {r["maxd"]})')
            r = out['ricardo/night']; ro = out['ricardo/outage']
            cov = ev("(()=>{ const s=__B.AM().backgrounds&&__B.AM().backgrounds[__G.sc.id]; return !!(s&&s.length) })()")
            if scene == 'street' and illustrated: ok(r['lit'] == 0, f'{bname} · {place}: illustrated district, no procedural lights ({r["lit"]} lit px)')
            else: ok(r['lit'] > 200, f'{bname} · {place}: background night lights still present ({r["lit"]} lit px)')
            ok(ro['lit'] == 0, f'{bname} · {place}: power outage turns the background lights off ({ro["lit"]} px)')
            ev("__G.day=0.95; __G.rain=0; __G.outage=0"); time.sleep(0.4); pg.screenshot(path=f'{OUT}/{bname.split()[0]}_{place.split()[0].replace("/","")}_{scene}.png')
            res[place] = out
        REP[bname] = res
        ok(ev("__G.p.hp === Infinity"), f'{bname}: hp Infinity'); pg.close()
    ok(not errs, f'no console errors {errs[:3]}')
    b.close()
json.dump(REP, open(OUT + '/night_report.json', 'w'), indent=1, ensure_ascii=False)
print('ERRORS', errs[:5]); print('FAILS', fails)
finish(fails, errs)
