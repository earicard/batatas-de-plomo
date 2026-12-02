import time
from playwright.sync_api import sync_playwright
from _harness import url, build, finish
fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
out='/home/claude/batatas/test/shots'; errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    for name,vp in [('land',{'width':844,'height':390}),('port',{'width':390,'height':844})]:
        ctx=b.new_context(viewport=vp, has_touch=True, is_mobile=True, device_scale_factor=2)
        pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url('dist/index.html')); time.sleep(1)
        pg.tap('#cv'); time.sleep(0.5); pg.tap('#cv', position={'x':10,'y':10}); time.sleep(0.3)
        pg.evaluate("__G.mode='play'; __G.sc=__B.scene('street')"); time.sleep(0.8)
        # tap punch button
        pg.tap('button[data-a=punch]'); time.sleep(0.3)
        pg.screenshot(path=f'{out}/40_mobile_{name}.png')
        ctx.close()
    # fps check desktop
    pg=b.new_page(viewport={'width':1280,'height':720}); pg.goto(url('dist/index.html')); time.sleep(1)
    pg.evaluate("__G.mode='play'"); time.sleep(0.5)
    fps=pg.evaluate("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<2000) requestAnimationFrame(f); else r(n/2)} requestAnimationFrame(f)})")
    print('FPS', fps); ok(fps >= 50, f'desktop frame rate {fps} >= 50 fps')
    b.close()
finish(fails, errs)
