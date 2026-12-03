"""Preview 10.1: ambient resting dogs (manifest "dogs", art/dogs/dog_batch_a_v1/ambient_resting_dogs_v1.json) on
dist/preview_v7_arcade_p10_1.html [+ _native]. Checks each of the 5 placements: drawn from the approved coat with `rest`,
inside the walk band, clear of doors / props / interaction spots, not in the interaction list, does not block Ricardo,
depth-sorted against Ricardo, night-tinted, walk-in entrances next to the dogs still work, owner-follow dog unchanged,
fallback (no sheet / V4 art) draws nothing, motorcycle / bicycle traffic still off. NIGHT-001: test/v7_night.py."""
import time, os, sys, json
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
from _harness import R, evidence; OUT = evidence('v7_p10_1_screens')   # generated evidence: ignored run folder, never the archived art/ folders
BUILDS = sys.argv[1:] or ([os.environ['BDP_BUILD']] if os.environ.get('BDP_BUILD') else None) or ['dist/preview_v7_arcade_p10_1.html', 'dist/preview_v7_arcade_p10_1_native.html']
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    for path in BUILDS:
        tag = 'native' if 'native' in path else 'compat'; rep = REP.setdefault(tag, {})
        pg = b.new_page(viewport={'width': 1152, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        ev = pg.evaluate; kb = pg.keyboard
        pg.goto('file://' + R + path, timeout=180000); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=180000)
        ev("localStorage.removeItem('batatas_plomo_v1_v7preview')")
        ok(title_matches(pg.title(), path), f'{tag}: title names the build under test ({pg.title()})')
        D = ev("__B.AM().dogs"); ok(len(D) == 5, f'{tag}: 5 resting-dog placements in the manifest')
        ok(not (ev("__B.AM().traffic") or {}).get('enabled'), f'{tag}: motorcycle / bicycle traffic still disabled')
        kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.0)
        for _ in range(8):
            if ev("__G.mode") == 'play': break
            if ev("__G.mode") == 'cine': kb.press('Escape')
            kb.press('Enter'); time.sleep(0.6)
        if ev("__G.mode") != 'play': ev("__G.mode='play'")
        for i, d in enumerate(D):
            ev(f"__B.enterScene('{d['scene']}', {d['x'] - 70})"); time.sleep(0.9)
            ev(f"__G.p.x={d['x'] - 70}; __G.p.y={d['y'] + 25}"); time.sleep(0.4)
            v = ev(f"(()=>{{ const v=__B.restDogList(__G.sc).find(v=>v.x==={d['x']}); return v ? [v.key, v._an, __G.t - (v._drawn||-9)] : null }})()")
            ok(v and v[0] == d['key'] and v[1] == 'rest' and v[2] < 0.2, f'{tag} dog{i + 1} {d["note"]}: drawn from {d["key"]} with rest ({v})')
            band = ev("[__G.sc.top, __G.sc.bot]"); ok(band[0] <= d['y'] <= band[1], f'{tag} dog{i + 1}: inside the walk band {band} (y {d["y"]})')
            cl = ev(f"""(()=>{{ const sc=__G.sc, x={d['x']}; const dd=(sc.doors||[]).map(o=>Math.abs(o.x-x)), dp=sc.props.map(o=>Math.abs(o.x-x)), ds=sc.spots.map(o=>Math.abs(o.x-x)), de=(sc.exits||[]).map(o=>Math.abs(o.x-x));
                 return [Math.min(999,...dd), Math.min(999,...dp), Math.min(999,...ds), Math.min(999,...de)] }})()""")
            ok(cl[0] >= 40 and cl[1] >= 25 and cl[2] >= 40 and cl[3] >= 60, f'{tag} dog{i + 1}: clearance door {cl[0]} / prop {cl[1]} / spot {cl[2]} / exit {cl[3]} px')
            n0 = ev(f"__B.interactables().filter(o=>Math.abs(o.x-{d['x']})<40).map(o=>o.label)")
            ev("window.__DS=__B.AM().dogs; __B.AM().dogs=[]"); n1 = ev(f"__B.interactables().filter(o=>Math.abs(o.x-{d['x']})<40).map(o=>o.label)"); ev("__B.AM().dogs=window.__DS")
            ok(n0 == n1, f'{tag} dog{i + 1}: interactions nearby unchanged by the dog ({n0})')
            # Ricardo walks straight through the dog's spot (no blocking), behind it and in front of it
            ev(f"__G.p.y={d['y']}"); kb.down('ArrowRight'); t0 = time.time()
            while ev("__G.p.x") < d['x'] + 40 and time.time() - t0 < 6: time.sleep(0.05)
            kb.up('ArrowRight'); ok(ev("__G.p.x") >= d['x'] + 40, f'{tag} dog{i + 1}: Ricardo walks past the dog unblocked (x {ev("__G.p.x|0")})')
            # depth key (dog y between Ricardo behind / in front)
            order = {}
            for lab, dy in (('behind', -6), ('front', 8)):
                ev(f"__G.p.x={d['x'] + 4}; __G.p.y={d['y'] + dy}"); time.sleep(0.15)
                ev("window.__REC=[]; window.__RY=[]"); time.sleep(0.12)
                order[lab] = ev(f"(()=>{{ const v=__B.restDogList(__G.sc).find(v=>v.x==={d['x']}); return [v.y, __G.p.y] }})()")
            ok(order['behind'][1] < order['behind'][0] < order['front'][1], f'{tag} dog{i + 1}: depth key between Ricardo behind / in front ({order})')
            if i in (0, 3, 4): ev(f"__G.p.x={d['x'] - 40}; __G.p.y={d['y'] + 20}"); time.sleep(0.3); pg.screenshot(path=f'{OUT}/{tag}_dog{i + 1}_{d["scene"]}.png')
        # draw order by pixels: Ricardo in front of dog 3 covers it, behind does not
        d = D[2]; ev(f"__B.enterScene('street', {d['x']})"); time.sleep(0.8)
        BB = """(r)=>{__B.renderPlay(); const c=__B.backbuffer(); return Array.from(c.getContext('2d').getImageData(r[0],r[1],r[2],r[3]).data)}"""
        def dogpix(): sx = ev(f"Math.round({d['x']} - __G.camX)"); return ev(BB, [(sx - 10) * 2, (d['y'] - 12) * 2, 40, 20])
        RW = ev("(()=>{const c=__B.AM().characters[__G.artKey]; return __B.assetImg(c.image).width})()")
        ev(f"""(()=>{{ const o=CanvasRenderingContext2D.prototype.drawImage; if(!window.__HK2){{ window.__HK2=1; CanvasRenderingContext2D.prototype.drawImage=function(x,...a){{ if(window.__REC) window.__REC.push(x.width); return o.call(this,x,...a) }} }} }})()""")
        ev("for (const e of __G.sc.ents) e.x=-9999; __G.cars=[]")   # only Ricardo + the dog on screen (civilian sheets share Ricardo's sheet width)
        def order(dy):
            ev(f"__G.p.x={d['x'] + 2}; __G.p.y={d['y'] + dy}"); time.sleep(0.2); ev("window.__REC=[]; __B.renderPlay(); window.__R2=window.__REC; window.__REC=null")
            seq = ev("window.__R2"); rep.setdefault('draw_seq', []).append(seq); return (seq.index(448) if 448 in seq else -1, seq.index(RW) if RW in seq else -1)
        fr, bh = order(8), order(-4); pg.screenshot(path=f'{OUT}/{tag}_depth_behind.png')
        ok(fr[0] >= 0 and fr[1] > fr[0] and bh[1] >= 0 and bh[0] > bh[1], f'{tag}: draw order — Ricardo in front is drawn after the dog {fr}, Ricardo behind before it {bh}')
        # night tint
        ev(f"__G.p.x={d['x'] - 70}; __G.p.y={d['y'] + 30}"); time.sleep(0.3); ev("window.__D0=__G.day; __G.day=0.45"); time.sleep(0.3); day = dogpix(); ev("__G.day=0.95"); time.sleep(0.3); nig = dogpix()
        lum = lambda a: sum(a[k] + a[k + 1] + a[k + 2] for k in range(0, len(a), 4)) / (len(a) / 4)
        ok(lum(nig) < 0.8 * lum(day), f'{tag}: resting dog night-tinted ({lum(day):.0f} -> {lum(nig):.0f})'); pg.screenshot(path=f'{OUT}/{tag}_dog3_night.png')
        ev("__G.day=window.__D0")
        # entrances next to the dogs: bakery (dog 4) and Miga's/Alazán (Castellana dog) by walking
        def walk_in(to, scene_x):
            x = ev(f"(__G.sc.doors||[]).find(d=>d.to==='{to}').x"); ev(f"__G.p.x={x}; __G.p.y=__G.sc.top+8"); time.sleep(0.3)
            kb.press('KeyE'); time.sleep(1.2); return ev("__G.sc.id")
        ev("__B.enterScene('street', 3540)"); time.sleep(0.8); r1 = walk_in('panaderia', 3466)
        ok(r1 == 'panaderia', f'{tag}: bakery entrance next to dog 4 still works ({r1})'); ev("__B.enterScene('castellana', 900)"); time.sleep(0.8)
        r2 = walk_in('alazan', 306); ok(r2 == 'alazan', f'{tag}: El Alazán entrance in La Castellana still works ({r2})')
        # owner-follow dog unchanged
        ev("__B.enterScene('street', 1960)"); time.sleep(0.8); ok(ev("__G.sc.ents.filter(e=>e.dog).length") == 1, f'{tag}: owner-follow dog unchanged (one señora with dog)')
        ok(ev("__G.sc.ents.every(e=>e.kind!=='dog')"), f'{tag}: resting dogs are not entities')
        # fallback: V4 art (F2 / artKey off) or no sheet -> nothing drawn, no error
        ev("window.__AK=__G.artKey; __G.artKey=null"); ok(ev("__B.restDogList(__G.sc).length") == 0, f'{tag}: V4 art -> no resting dogs'); ev("__G.artKey=window.__AK")
        ev("window.__C=__B.AM().characters.dog_v7; delete __B.AM().characters.dog_v7"); ev("__B.enterScene('street', 3050)"); time.sleep(0.5)
        want = ev("(__B.AM().dogs||[]).filter(v=>v.scene==='street' && v.key!=='dog_v7').map(v=>v.key)")   # the build's own placements minus the removed sheet (P10.1-P12: 2 x dog_b_v7; P13 Rev3 mapping: dog_b / dog_e / dog_d)
        ok(ev("__B.restDogList(__G.sc).map(v=>v.key)") == want and 'dog_v7' not in want, f'{tag}: missing sheet -> those placements skipped ({want})')
        ev("__B.AM().characters.dog_v7=window.__C")
        ok(ev("__G.p.hp===Infinity"), f'{tag}: hp Infinity')
        pg.close()
    b.close()
print('ERRORS', errs); print('FAILS', fails)
json.dump({'errors': errs, 'fails': fails, 'report': REP}, open(OUT + '/report.json', 'w'), indent=1)
finish(fails, errs)
