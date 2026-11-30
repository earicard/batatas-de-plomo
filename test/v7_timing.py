"""Variable frame durations + repeated frames (sequence) + lab/gameplay on the V7 timing preview."""
import time
from playwright.sync_api import sync_playwright
errs, fails = [], []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1152, 'height': 648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file:///home/claude/batatas/dist/preview_v7_a1_timing.html'); time.sleep(2); ev = pg.evaluate
    # sample the engine's frame choice every 10 ms over two cycles and rebuild the per-step durations
    for key, want_seq, want_dur in (('ricardo_exp', [1, 2, 3, 4, 5, 6], [1 / 7] * 6), ('ricardo_exp2', [1, 2, 3, 4, 5, 6], [0.45, 0.35, 0.35, 0.55, 0.35, 0.35]),
                                    ('ricardo_exp3', [1, 2, 3, 4, 5, 6], [0.55, 0.40, 0.40, 0.70, 0.45, 0.50]), ('ricardo_exp4', [1, 2, 3, 4, 4, 5, 6, 6], [0.40, 0.30, 0.30, 0.45, 0.35, 0.30, 0.40, 0.30])):
        samples = ev(f"(()=>{{const d=__B.sheetForRaw('{key}'); const o=[]; for(let t=0;t<6;t+=0.01){{const f=__B.animFrame(d,'idle',t,null); o.push([f.k,f.i])}} return o}})()")
        runs = []
        for k, i in samples:
            if runs and runs[-1][0] == k: runs[-1][2] += 0.01
            else: runs.append([k, i, 0.01])
        cyc = len(want_seq); body = runs[1:1 + cyc]   # first full cycle after the start
        got_dur = [round(r[2], 2) for r in runs[:cyc]]; base = min(r[1] for r in runs)
        got_cells = [r[1] - base + 1 for r in runs[:cyc]]
        ok(got_cells == want_seq, f'{key}: cell order {got_cells}')
        ok(all(abs(g - w) <= 0.011 for g, w in zip(got_dur, want_dur)), f'{key}: durations {got_dur} ~ {[round(x, 2) for x in want_dur]}')
    # repeated cell keeps its own sequence position and grip point
    reps = ev("(()=>{const d=__B.sheetForRaw('ricardo_exp4'); const a=d.anims.idle; return a.frames.map((f,k)=>[k,f.i,JSON.stringify(f.hand)])})()")
    ok(reps[3][1] == reps[4][1] and reps[3][0] != reps[4][0], 'cell 4 repeated at sequence positions 4 and 5 (stored once)')
    ok(ev("__B.sheetForRaw('ricardo_exp4')._im.height") == ev("__B.sheetForRaw('ricardo_exp')._im.height"), 'no duplicate images in the sheet')
    # lab: frame stepping walks sequence positions (including repeats)
    ev("__G.lab.view=['all','ricardo'].concat(__B.expKeys()).indexOf('ricardo_exp4'); __G.lab.pause=true")
    ks = []
    for k in range(8): ev(f"__G.lab.k={k}"); time.sleep(0.05); ks.append(ev("__G.lab.k"))
    ok(ks == list(range(8)), 'lab steps 8 sequence positions')
    # gameplay with the 3-second breathing, then combat, invincibility
    ev("__G.lab.view=['all','ricardo'].concat(__B.expKeys()).indexOf('ricardo_exp3')"); ev("__B.labAct('play')"); time.sleep(1.2)
    ok(ev("__G.artKey") == 'ricardo_exp3', 'gameplay with V7 3.0 s breathing')
    ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.p.calmT=0"); time.sleep(3.2)
    ev("__B.spawnGroup(['choro']); __G.sc.ents.filter(e=>e.kind==='enemy').forEach(e=>{e.x=__G.p.x+30; e.y=__G.p.y})"); time.sleep(0.3)
    for k in 'jjkjk': pg.keyboard.press(k); time.sleep(0.25)
    time.sleep(1); ok(ev("__G.p.hp === Infinity"), 'hp Infinity'); ok(ev("__G.score") > 0, 'combat registers hits')
    fps = ev("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<1000) requestAnimationFrame(f); else r(n)} requestAnimationFrame(f)})"); ok(fps >= 50, f'{fps} fps')
    b.close()
print('ERRORS', errs); print('FAILS', fails)
