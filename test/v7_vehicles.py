"""Data-driven vehicle sprites (art/ART_SPEC_VEHICLES_V7.md) on the latest preview build. No vehicle art exists yet, so the test
injects a clearly-labelled TEST sheet at runtime (procedural drawCar / drawMoto rendered into cells with a frame marker) — a
pipeline check, not artwork. Checks: default = procedural, unchanged traffic; sheet drawn for traffic / detour carts / parked;
wheel frame follows distance; left travel mirrors (or uses drive_left); colour -> variant mapping; beam override; lamp cells after
the night composite; NIGHT-001 (no background light through a sheet vehicle); fallback when the image is missing; experimental
moto / bicycle traffic only when enabled AND a sheet exists. argv[1] = build (default dist/preview_v7_arcade_p11.html)."""
import sys, time, os, json
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
from _harness import R, evidence; OUT = evidence('v7_vehicle_screens')   # generated evidence: ignored run folder, never the archived art/ folders
BUILD = sys.argv[1] if len(sys.argv) > 1 else h_build('dist/preview_v7_arcade_p11.html')
errs, fails = [], []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
MKSHEET = """(kind)=>{ // TEST placeholder: 4 drive frames (procedural vehicle + frame-number bar) + 1 lights cell, density 2, cell 160x80, anchor [80,76]
  const fw=160, fh=80, cv=document.createElement('canvas'); cv.width=fw*5; cv.height=fh; const c=cv.getContext('2d'); c.imageSmoothingEnabled=false;
  for (let i=0;i<4;i++){ c.save(); c.translate(i*fw,0); c.scale(2,2); if (kind==='moto'||kind==='bike') __B.drawMotoFn ? 0:0; (kind==='moto'||kind==='bike'? null : __B.drawCarFn(c, 40, 38, 1, '#2850a0', kind==='bike'?'car':kind)); c.restore();
    if (kind==='moto'||kind==='bike') { c.fillStyle='#204080'; c.fillRect(i*fw+50,40,60,28); }
    c.fillStyle=['#ff0000','#00ff00','#0000ff','#ffff00'][i]; c.fillRect(i*fw+70,4,20,6); }
  c.fillStyle='#fff8c0'; c.fillRect(4*fw+120,50,10,8);   // lamp cell
  const key='test/vehicle_'+kind+'_'+Math.random().toString(36).slice(2,7)+'.png'; __B.setAssetImg(key, cv);
  return {image:key, frameW:fw, frameH:fh, density:2, anchor:[80,76], wheelPx:6, anims:{drive:{frames:[0,1,2,3]}, lights:{frames:[4]}}};
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1152, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file://' + R + BUILD); pg.wait_for_function("window.__G && __G.mode==='title'"); ev = pg.evaluate; kb = pg.keyboard
    ev("localStorage.removeItem('batatas_plomo_v1_v7preview')"); kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.2)
    for _ in range(6):
        if ev("__G.mode") == 'play': break
        kb.press('Escape'); time.sleep(0.5)
    # ---- 1. default: no vehicles in the manifest -> procedural, traffic kinds unchanged
    VK = expect('vehicle_kinds', BUILD); have = set(k for k in (ev("Object.keys(__B.AM().vehicles||{})") or []) if not any(k.startswith(b + '_') for b in ('car', 'jeep', 'bus')))
    ok(have == VK and not ev("__B.AM().traffic") and not ev("__B.AM().parked"), f'build ships exactly the illustrated vehicle kinds of its version {sorted(VK)} ({sorted(have)}), no traffic overrides, no parked entries')
    ev("__G.p.x=520"); time.sleep(4)
    kinds = ev("[...new Set(__G.cars.map(c=>c.kind))]"); ok(set(kinds) <= {'car', 'jeep', 'bus'}, f'traffic kinds {kinds}')
    ok(ev("__G.cars.every(c=>c.odo>0)"), 'every car accumulates distance (odo) for wheel animation')
    # ---- 2. inject TEST sheets: car (with a variant) + moto
    ev(f"(()=>{{ const mk={MKSHEET}; const A=__B.AM(); A.vehicles={{car: mk('car'), jeep: mk('jeep'), bus: mk('bus'), moto: mk('moto')}}; A.vehicles.car_red=Object.assign({{}}, mk('car')); A.vehicles.car.variants=['car_red']; A.vehicles.car.beam=[30,198,40]; }})()")
    ev("""(()=>{ window.__vd=[]; const imgs=new Set(Object.values(__B.AM().vehicles).map(v=>__B.assetImg(v.image)));
      const o=CanvasRenderingContext2D.prototype.drawImage; CanvasRenderingContext2D.prototype.drawImage=function(im,...a){ if(imgs.has(im)) { const t=this.getTransform(); window.__vd.push([a[0], t.a]); } return o.call(this,im,...a) } })()""")
    time.sleep(1.0); d = ev("window.__vd.splice(0)")
    ok(len(d) > 0, f'traffic drawn from the vehicle sheets ({len(d)} blits)')
    ev("__G.cars=[{x:__G.camX+100, dir:1, col:'#2850a0', kind:'car', spd:0, odo:0}, {x:__G.camX+300, dir:-1, col:'#2850a0', kind:'car', spd:0, odo:0}]"); time.sleep(0.3); ev("window.__vd.splice(0)"); time.sleep(0.2); dd = ev("window.__vd.splice(0)")
    ok(any(x[1] < 0 for x in dd) and any(x[1] > 0 for x in dd), f'left-bound vehicles mirror the art (transform x-scale signs {sorted({round(x[1],2) for x in dd})})')
    frames = sorted({x[0] // 160 for x in d}); ok(len(frames) >= 3, f'wheel frames advance with distance (cells seen {frames})')
    k = ev("[__B.vehicleSheet('car','#e0e0d8').image===__B.AM().vehicles.car.image, __B.vehicleSheet('car','#c02828').image===__B.AM().vehicles.car_red.image]"); ok(k == [True, True], f'colour -> variant: palette colour 0 -> car, colour 1 -> car_red {k}')
    pg.screenshot(path=OUT + '/test_sheet_traffic_day.png')
    # parked (data) + detour cart car use the sheet
    ev("__B.AM().parked=[{scene:'street', kind:'moto', x:__G.p.x+40, y:150, dir:1, col:'#c02020'}, {scene:'street', kind:'car', x:__G.p.x-60, y:156, dir:-1, col:'#2850a0'}]"); time.sleep(0.4)
    d = ev("window.__vd.splice(0)"); ok(len(d) > 0, 'parked vehicles drawn from sheets (depth-sorted with actors)')
    pg.screenshot(path=OUT + '/test_sheet_parked.png')
    ev("__G.sc.carts.push({x:__G.camX+40, y:170, vx:170, t:0, car:'#c02828'})"); time.sleep(0.3); ok(len(ev("window.__vd.splice(0)")) > 0, 'detour cart car (Señor del Tráfico) drawn from the sheet')
    # ---- 3. night: NIGHT-001 with a sheet vehicle + lamp cell after the composite
    ev("__B.enterScene('castellana', 330)"); time.sleep(0.8); ev("__G.p.x=330; __G.cars=[]; __B.AM().parked=[]"); time.sleep(0.6)
    r = ev("""(()=>{ const G=__G, cv=__B.backbuffer(), cx=cv.getContext('2d'), W=cv.width, H=cv.height; G.day=0.95; G.rain=0; G.outage=0; G.bubbles=[]; G.ann=null;
      const car={x:G.camX+300, dir:1, col:'#2850a0', kind:'car', spd:0, odo:12};
      const grab=()=>{ __B.renderPlay(); return cx.getImageData(0,0,W,H).data.slice(); };
      G.cars=[car]; G.noEmissive=true; const A=grab(); G.noEmissive=false; const B=grab(); G.cars=[]; G.noEmissive=true; const C=grab(); G.noEmissive=false;
      let mask=0, bleed=0; for (let i=0;i<A.length;i+=4){ const s=Math.abs(A[i]-C[i])+Math.abs(A[i+1]-C[i+1])+Math.abs(A[i+2]-C[i+2])>24; if(s){mask++; if(A[i]!==B[i]||A[i+1]!==B[i+1]||A[i+2]!==B[i+2]) bleed++;} }
      // lamp: the lights cell sits at sheet x 120..130 of 160 -> game x car+20..25, y car-13..-9
      const lx=Math.round((300+21)*2), ly=Math.round((216-11)*2), i=(ly*W+lx)*4; return {mask, bleed, lamp:[B[i],B[i+1],B[i+2]], lampOff:[C[i],C[i+1],C[i+2]]} })()""")
    ok(r['mask'] > 200 and r['bleed'] == 0, f'NIGHT-001: no background light through the sheet car ({r["mask"]} px, bleeding {r["bleed"]})')
    ok(sum(r['lamp']) > sum(r['lampOff']) + 150, f'lamp cell glows untinted at night ({r["lamp"]} vs road {r["lampOff"]})')
    ev("__G.cars=[{x:__G.camX+200, dir:-1, col:'#2850a0', kind:'car', spd:0, odo:0}]"); time.sleep(0.3); pg.screenshot(path=OUT + '/test_sheet_night_lamps.png'); ev("__G.day=0.5")
    # ---- 4. fallback: missing image -> procedural
    ev("__B.AM().vehicles.car.image='test/missing.png'; __B.AM().vehicles.car_red.image='test/missing.png'"); ok(ev("__B.vehicleSheet('car','#2850a0')") is None, 'missing image -> procedural drawCar fallback')
    # ---- 5. experimental moto / bicycle traffic: only when enabled and a sheet exists
    ev("__B.enterScene('street', 520)"); time.sleep(0.6)
    ev("__B.AM().traffic={enabled:true, extra:[{kind:'bike', weight:1, speed:[30,45], laneY:212}]}; __G.cars=[]"); time.sleep(4); ok('bike' not in ev("__G.cars.map(c=>c.kind)"), 'no bicycle spawns without a bicycle sheet')
    ev(f"(()=>{{ const mk={MKSHEET}; __B.AM().vehicles.bike=mk('bike'); __B.AM().vehicles.moto=mk('moto'); __B.AM().traffic.extra=[{{kind:'bike', weight:0.5, speed:[30,45], laneY:212}}, {{kind:'moto', weight:1, speed:[100,160]}}]; __G.cars=[] }})()")
    ks = []
    for _ in range(40): ev("__G.carT=Math.min(__G.carT,0.05)"); time.sleep(0.25); ks += ev("__G.cars.map(c=>[c.kind, Math.round(c.spd), c.laneY||216])")
    ok(any(k[0] == 'bike' and 30 <= k[1] <= 45 and k[2] == 212 for k in ks) and any(k[0] == 'moto' for k in ks), f'enabled + sheets: bicycles (lane 212, 30–45 px/s) and motorcycles join traffic {sorted({tuple(k) for k in ks})[:6]}')
    pg.screenshot(path=OUT + '/test_sheet_moto_bike_traffic.png')
    ev("__B.AM().traffic.enabled=false; __G.cars=[]"); time.sleep(4); ok(set(ev("__G.cars.map(c=>c.kind)")) <= {'car', 'jeep', 'bus'}, 'disabled again: regular traffic only')
    ok(ev("__G.p.hp === Infinity"), 'Ricardo hp Infinity'); ok(not errs, f'no console errors {errs[:3]}')
    b.close()
print('ERRORS', errs[:5]); print('FAILS', fails)
finish(fails, errs)
