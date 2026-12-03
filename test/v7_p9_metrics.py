"""Preview 9 native-parallax evaluation: native (district-aware region layers) vs compatibility strips, same build otherwise.
Measures HTML size, embedded background PNG bytes, decoded bitmap memory, startup time, JS heap, desktop + mobile-emulated FPS
(4x CPU throttle) at camera positions across all three districts. Writes art/ricardo/wip/v7_p9_screens/p9_metrics.json."""
import time, os, json, base64, re, struct
from playwright.sync_api import sync_playwright
from _harness import R, evidence; OUT = evidence('v7_p9_screens')   # generated evidence: ignored run folder, never the archived art/ folders
BUILDS = {'native': 'dist/preview_v7_arcade_p9_native.html', 'compat': 'dist/preview_v7_arcade_p9.html'}
def assets(path):
    html = open(R + path, encoding='utf-8').read(); i = html.index('const ASSET_DATA = ') + len('const ASSET_DATA = '); j = html.index(';\n', i)
    data = json.loads(html[i:j]); bg = {}; tot = {'png_bytes': 0, 'decoded_bytes': 0}
    for k, v in data.items():
        raw = base64.b64decode(v.split(',', 1)[1]); w, h = struct.unpack('>II', raw[16:24])
        tot['png_bytes'] += len(raw); tot['decoded_bytes'] += w * h * 4
        if 'backgrounds/' in k: bg[k] = (len(raw), w * h * 4)
    return {'html_bytes': os.path.getsize(R + path), 'all_png_bytes': tot['png_bytes'], 'all_decoded_bytes': tot['decoded_bytes'],
            'street_bg_png_bytes': sum(v[0] for k, v in bg.items() if 'env0' in k and 'room' not in k), 'street_bg_decoded_bytes': sum(v[1] for k, v in bg.items() if 'env0' in k and 'room' not in k),
            'street_bg_images': len([k for k in bg if 'room' not in k])}
res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--enable-precise-memory-info'])
    for name, path in BUILDS.items():
        r = assets(path); errs = []
        # startup: navigation -> engine ready (title) , averaged over 3 cold loads
        st = []
        for _ in range(3):
            ctx = b.new_context(viewport={'width': 1152, 'height': 648}); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            t0 = time.time(); pg.goto('file://' + R + path, wait_until='load'); tl = time.time() - t0
            pg.wait_for_function("window.__G && __G.mode==='title'", timeout=30000); st.append((tl, time.time() - t0)); 
            heap = pg.evaluate("performance.memory ? performance.memory.usedJSHeapSize : 0"); ctx.close()
        r['load_event_s'] = round(sum(x[0] for x in st) / 3, 3); r['title_ready_s'] = round(sum(x[1] for x in st) / 3, 3); r['js_heap_mb'] = round(heap / 1e6, 1)
        def fps_run(pg, label):
            ev = pg.evaluate; kb = pg.keyboard
            kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.6); kb.press('Escape'); time.sleep(0.8)
            out = {}
            for cam in (300, 1180, 1700, 2480, 3200):
                ev(f"__G.p.x={cam}+192; __G.camX={cam}"); time.sleep(0.8)
                out[cam] = round(ev("new Promise(r=>{let n=0;const t0=performance.now();(function f(){n++;if(performance.now()-t0<2000)requestAnimationFrame(f);else r(n/2)})()})"), 1)
            # sweep while running across the whole street
            ev("__G.p.x=60; __G.p.y=176"); time.sleep(0.4); kb.down('Shift'); kb.down('d')
            sweep = ev("new Promise(r=>{let n=0,worst=0,last=performance.now();const t0=last;(function f(){const t=performance.now();worst=Math.max(worst,t-last);last=t;n++;if(t-t0<6000)requestAnimationFrame(f);else r([n/6,worst])})()})")
            kb.up('d'); kb.up('Shift'); out['run_sweep_fps'] = round(sweep[0], 1); out['run_sweep_worst_frame_ms'] = round(sweep[1], 1)
            pg.screenshot(path=f'{OUT}/metrics_{name}_{label}.png'); return out
        ctx = b.new_context(viewport={'width': 1152, 'height': 648}); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + R + path); pg.wait_for_function("window.__G && __G.mode==='title'"); r['fps_desktop'] = fps_run(pg, 'desktop'); ctx.close()
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=3, is_mobile=True, has_touch=True); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        cdp = ctx.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        t0 = time.time(); pg.goto('file://' + R + path); pg.wait_for_function("window.__G && __G.mode==='title'", timeout=60000); r['mobile_4x_title_ready_s'] = round(time.time() - t0, 2)
        r['fps_mobile_4x_throttle'] = fps_run(pg, 'mobile'); ctx.close()
        r['errors'] = errs[:3]; res[name] = r; print(name, json.dumps(r))
    b.close()
json.dump(res, open(OUT + '/p9_metrics.json', 'w'), indent=1)
