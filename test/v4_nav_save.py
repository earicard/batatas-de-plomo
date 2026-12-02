"""Walk-only navigation (keyboard only, no teleports) + timed-mission save/continue."""
import time
from playwright.sync_api import sync_playwright
from _harness import url as h_url, build as h_build, finish, title_matches, expect, version
errs = []; fails = []
def ok(c, msg):
    print(('PASS ' if c else 'FAIL ') + msg)
    if not c: fails.append(msg)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1152, 'height': 648})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(h_url('dist/index.html')); time.sleep(1.5)
    ev = pg.evaluate; kb = pg.keyboard
    def calm(): ev("(()=>{const s=__G.sc; s.ents=s.ents.filter(e=>e.kind!=='enemy'); __G.talk=null; __G.bubbles=[]; __G.events&&(__G.events.length=0)})()")
    def sc(): return ev("__G.sc.id")
    def px(): return ev("__G.p.x")
    def walk_to(x, tmo=60, stop_on_scene=True):
        s0 = sc(); t0 = time.time(); kb.down('Shift')
        while time.time() - t0 < tmo:
            calm(); d = x - px()
            if abs(d) < 8: break
            k = 'd' if d > 0 else 'a'; kb.down(k); time.sleep(0.12); kb.up(k)
            if stop_on_scene and sc() != s0: break
        kb.up('Shift')
    def walk_off(direction, tmo=60):
        s0 = sc(); t0 = time.time(); kb.down('Shift'); k = 'd' if direction > 0 else 'a'; kb.down(k)
        while time.time() - t0 < tmo and sc() == s0: calm(); time.sleep(0.1)
        kb.up(k); kb.up('Shift'); time.sleep(0.5)
    def enter_door(to, tmo=60):
        x = ev("(__G.sc.doors||[]).find(d=>d.to==='%s').x" % to); walk_to(x, tmo)
        for _ in range(12): kb.down('w'); time.sleep(0.1); kb.up('w')
        kb.press('e'); time.sleep(0.9)
    def leave_interior():
        x = ev("__G.sc.exitX"); walk_to(x)
        for _ in range(10): kb.down('w'); time.sleep(0.1); kb.up('w')
        kb.press('e'); time.sleep(0.9)
    ev("localStorage.clear()"); pg.reload(); time.sleep(1.2); kb.press('Enter'); time.sleep(0.4)
    ev("__G.sv.played=1"); kb.press('Enter'); time.sleep(0.4); kb.press('Escape'); time.sleep(0.4)   # new game -> skip cinematic
    for _ in range(4): kb.press('j'); time.sleep(0.3)
    ev("__G.mode==='intro' && 0"); t0 = time.time()
    while ev("__G.mode") != 'play' and time.time() - t0 < 30: kb.press('k'); time.sleep(0.5)
    ok(ev("__G.mode") == 'play', 'intro -> play')
    # Altamira -> metro door (walk)
    enter_door('metro'); ok(sc() == 'metro', 'walk into Metro Altamira'); leave_interior(); ok(sc() == 'street', 'Metro -> back to street')
    # Altamira -> La Castellana by walking east off the map
    walk_off(+1); ok(sc() == 'castellana', 'walk east: Altamira -> La Castellana')
    enter_door('alazan'); ok(sc() == 'alazan', 'walk into El Alazán'); leave_interior(); ok(sc() == 'castellana', 'Alazán exits to parent Castellana')
    enter_door('migas'); ok(sc() == 'migas', "walk into Miga's"); leave_interior(); ok(sc() == 'castellana', "Miga's exits to parent Castellana")
    walk_off(-1); ok(sc() == 'street' and px() > 3600, 'walk west: Castellana -> Altamira (east edge)')
    time.sleep(1.5); ok(sc() == 'street', 'no exit ping-pong after arriving')
    enter_door('sanignacio', 90); ok(sc() == 'sanignacio', 'walk into San Ignacio'); leave_interior(); ok(sc() == 'street', 'San Ignacio exits to street')
    # metro travel: Altamira station -> Chacao
    enter_door('metro'); ev("__G.sc.trainHere=1"); ok(sc() == 'metro', 'back in metro')
    walk_to(520); ev("__G.sc.trainHere=1")
    for _ in range(10): kb.down('w'); time.sleep(0.1); kb.up('w')
    kb.press('e'); time.sleep(1.2); ok(sc() == 'street' and abs(px() - 993) < 40, 'metro ride arrives in Chacao (x=%d)' % px())

    # ---- timed boss save/continue ----
    ev("__B.startMission('mototaxi')"); time.sleep(0.5)
    ev("__B.enterScene('castellana', 860)"); time.sleep(1.5); calm()
    t0 = time.time()
    while not ev("!!__G.boss") and time.time() - t0 < 8: time.sleep(0.3)
    ok(ev("!!__G.boss"), 'mototaxi boss spawned')
    time.sleep(6); tm = ev("__G.mission.d.timer"); ok(tm is not None and tm < 86, 'boss timer running (%.1f)' % (tm or -1))
    ev("__G.mode='pause'"); time.sleep(0.2); kb.press('Escape'); time.sleep(0.3)
    ev("(()=>{__G.mode='pause'})()"); ev("__G.sel=8"); kb.press('Enter'); time.sleep(0.6)   # Save & quit to title
    ok(ev("__G.mode") == 'title', 'save & quit to title')
    saved = ev("__G.sv.world && __G.sv.world.mission && __G.sv.world.mission.d.timer")
    ok(saved is not None and abs(saved - tm) < 3, 'timer stored in save (%s)' % saved)
    pg.reload(); time.sleep(1.2); kb.press('Enter'); time.sleep(0.4); ev("__G.sel=1"); kb.press('Enter'); time.sleep(1.0)
    ok(ev("__G.mode") == 'play' and ev("__G.mission && __G.mission.id") == 'mototaxi', 'continue restores mission')
    t0 = time.time()
    while not ev("!!__G.boss") and time.time() - t0 < 8: calm(); time.sleep(0.3)
    time.sleep(1); t2 = ev("__G.mission && __G.mission.d.timer")
    ok(t2 is not None and t2 < saved + 0.5 and t2 > saved - 6, 'timer resumes (%.1f after reload, saved %.1f)' % (t2 or -1, saved or -1))
    ok(ev("__G.p.hp === Infinity"), 'hp Infinity')
    # ---- combo challenge timer save ----
    ev("__G.mission=null; __G.boss=null; __G.sv.missions.reto=0"); ev("__B.startMission('reto')"); time.sleep(0.3)
    st = ev("JSON.stringify(__B.curStep())"); print('reto step', st[:120])
    b.close()
finish(fails, errs)
