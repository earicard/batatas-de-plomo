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
    pg.goto('file:///home/claude/batatas/dist/preview_v7_current.html'); time.sleep(2); ev = pg.evaluate
    # sample the engine's frame choice every 10 ms over two cycles and rebuild the per-step durations
    # approved defaults: fighting idle 2.4 s, relaxed 3.0 s; alternative: 2.8 s sequence with holds
    for key, anim, want_seq, want_dur in (('ricardo_exp2', 'idle', [1, 2, 3, 4, 5, 6], [0.45, 0.35, 0.35, 0.55, 0.35, 0.35]),
                                          ('ricardo_exp2', 'relaxed', [1, 2, 3, 4, 5, 6], [0.55, 0.40, 0.40, 0.70, 0.45, 0.50]),
                                          ('ricardo_exp3', 'idle', [1, 2, 3, 4, 4, 5, 6, 6], [0.40, 0.30, 0.30, 0.45, 0.35, 0.30, 0.40, 0.30])):
        key_label = key + ':' + anim
        samples = ev(f"(()=>{{const d=__B.sheetForRaw('{key}'); const o=[]; for(let t=0;t<6;t+=0.01){{const f=__B.animFrame(d,'{anim}',t,null); o.push([f.k,f.i])}} return o}})()")
        runs = []
        for k, i in samples:
            if runs and runs[-1][0] == k: runs[-1][2] += 0.01
            else: runs.append([k, i, 0.01])
        cyc = len(want_seq); body = runs[1:1 + cyc]   # first full cycle after the start
        got_dur = [round(r[2], 2) for r in runs[:cyc]]; base = min(r[1] for r in runs)
        got_cells = [r[1] - base + 1 for r in runs[:cyc]]
        ok(got_cells == want_seq, f'{key_label}: cell order {got_cells}')
        ok(all(abs(g - w) <= 0.011 for g, w in zip(got_dur, want_dur)), f'{key_label}: durations {got_dur} ~ {[round(x, 2) for x in want_dur]} (cycle {sum(want_dur):.1f} s)')
    # repeated cell keeps its own sequence position and grip point
    reps = ev("(()=>{const d=__B.sheetForRaw('ricardo_exp3'); const a=d.anims.idle; return a.frames.map((f,k)=>[k,f.i,JSON.stringify(f.hand)])})()")
    ok(reps[3][1] == reps[4][1] and reps[3][0] != reps[4][0], 'cell 4 repeated at sequence positions 4 and 5 (stored once)')
    ok(ev("__B.sheetForRaw('ricardo_exp3')._im.height") == ev("__B.sheetForRaw('ricardo_exp2')._im.height"), 'no duplicate images in the sheet')
    # lab: frame stepping walks sequence positions (including repeats)
    ev("__G.lab.view=['all','ricardo'].concat(__B.expKeys()).indexOf('ricardo_exp3'); __G.lab.pause=true")
    ks = []
    for k in range(8): ev(f"__G.lab.k={k}"); time.sleep(0.05); ks.append(ev("__G.lab.k"))
    ok(ks == list(range(8)), 'lab steps 8 sequence positions')
    # gameplay with the 3-second breathing, then combat, invincibility
    ev("__G.lab.view=['all','ricardo'].concat(__B.expKeys()).indexOf('ricardo_exp2')"); ev("__B.labAct('play')"); time.sleep(1.2)
    ok(ev("__G.artKey") == 'ricardo_exp2', 'gameplay with V7 (2.4 s fighting / 3.0 s relaxed)')
    ev("__G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy'); __G.p.calmT=0"); time.sleep(6.0)
    ok(ev("__G.p.relaxed") is True, 'relaxed after ~5 s calm (3.0 s breathing)')
    ev("__B.spawnGroup(['choro'])"); time.sleep(0.3)
    for _ in range(3):   # enemies approach and drift: re-place one in front of Ricardo before each round
        ev("(()=>{const e=__G.sc.ents.find(e=>e.kind==='enemy'&&!e.counted); if(e){e.x=__G.p.x+28; e.y=__G.p.y; __G.p.dir=1}})()")
        for k in 'jjk': pg.keyboard.press(k); time.sleep(0.22)
        if ev("__G.score") > 0: break
    time.sleep(1); ok(ev("__G.p.hp === Infinity"), 'hp Infinity'); ok(ev("__G.score") > 0, 'combat registers hits')
    fps = ev("new Promise(r=>{let n=0,t0=performance.now();function f(){n++; if(performance.now()-t0<1000) requestAnimationFrame(f); else r(n)} requestAnimationFrame(f)})"); ok(fps >= 50, f'{fps} fps')
    b.close()
print('ERRORS', errs); print('FAILS', fails)
