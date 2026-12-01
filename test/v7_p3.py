"""V7 Arcade Transformation Preview 3: V7 HUD / dialogue portraits (7 expressions, contextual selection, desktop + mobile
layouts), CHORO_01 approved-concept references in the lab (contact readings for jab / cross / kick), NPC sheet fallback
chain (a choro sheet never drops to procedural art), A3 transition timing defaults. Production unchanged.
RICARDO NO RECIBE DAÑO."""
import time, os, json
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = '/home/claude/batatas/art/ricardo/wip/v7_p3_screens'; os.makedirs(OUT, exist_ok=True)
URL = 'file:///home/claude/batatas/dist/preview_v7_arcade_p3.html'
errs, fails, REP = [], [], {}
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
# expression -> game state that selects it (portraitEx in src/07a_v2.js)
EX = {'smirk': "", 'serious': "__G.p.st='atk'; __G.p.atk={A:__B.ATK.jab,t:0.02,hit:new Set()}", 'laugh': "__G.combo=6", 'sad': "__G.p.jigT=5",
      'hungry': "__G.foodBuff=9", 'yawn': "__G.p.react='yawn'; __G.p.reactT=9", 'shout': "__G.p.st='atk'; __G.p.atk={A:__B.ATK.batatazo,t:0.05,hit:new Set()}"}
RESET = "__G.boss=null; __G.combo=0; __G.p.jigT=0; __G.foodBuff=0; __G.p.react=null; __G.p.st='idle'; __G.p.atk=null"
def start(pg):
    ev = pg.evaluate; kb = pg.keyboard
    pg.goto(URL); time.sleep(1.8); ev("localStorage.removeItem('batatas_plomo_v1_v7preview')"); pg.reload(); time.sleep(1.8)
    kb.press('Enter'); time.sleep(0.5); kb.press('Enter'); time.sleep(1.6); kb.press('Escape'); time.sleep(0.8)
    if ev("__G.mode") != 'play':
        kb.press('Escape'); time.sleep(0.8)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    # ---------------- desktop
    pg = b.new_page(viewport={'width': 1152, 'height': 648}); ev = pg.evaluate; kb = pg.keyboard
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(URL); time.sleep(1.8)
    ok(ev("__G.mode") == 'title' and ev("__G.artKey") == 'ricardo_exp', 'Preview 3 boots to the title with V7 Ricardo')
    ok('PREVIEW 3' in pg.title() or 'ARCADE 3' in pg.title(), f'title: {pg.title()}')
    ok(ev("__B.portraitKey('ricardo')") == 'ricardo_v7', 'V7 sheet active -> V7 portrait set')
    frames = ev("__B.AM().portraits.ricardo_v7.frames"); ok(all(k in frames for k in EX), f'all 7 game expressions mapped {sorted(frames)}')
    start(pg); ok(ev("__G.mode") == 'play', 'gameplay')
    ev("window.__nb=setInterval(()=>{__G.bubbles=[]; __G.ann=null},30); __G.sc.ents=__G.sc.ents.filter(e=>e.kind!=='enemy')")
    tiles = []
    for ex, setup in EX.items():
        ev(RESET); ev(setup) if setup else None; time.sleep(0.15)
        got = ev("__B.portraitEx()")
        ok(got == ex, f'contextual expression {ex} (portraitEx -> {got})')
        pg.screenshot(path=f'{OUT}/hud_{ex}_desktop.png', clip={'x': 0, 'y': 0, 'width': 480, 'height': 130})
        tiles.append((ex, Image.open(f'{OUT}/hud_{ex}_desktop.png')))
    ev(RESET)
    # live art keeps the live portrait (F2), back to V7
    for _ in range(6):
        if ev("__G.artKey") is None: break
        kb.press('F2'); time.sleep(0.25)
    ok(ev("__G.artKey") is None and ev("__B.portraitKey('ricardo')") == 'ricardo', 'F2 -> live art -> live portrait'); pg.screenshot(path=f'{OUT}/hud_live_V4_desktop.png', clip={'x': 0, 'y': 0, 'width': 480, 'height': 130})
    while ev("__G.artKey") != 'ricardo_exp': kb.press('F2'); time.sleep(0.2)
    # dialogue box with a Ricardo line (Operación Batata via the jukebox/intro path: play the cinema and step to a Ricardo line)
    ev("clearInterval(window.__nb)"); ev("__B.startCinema('operacion')"); time.sleep(0.8)
    shot = None
    for _ in range(60):
        who = ev("(()=>{const C=__G.cine; if(!C) return null; const S=C.shots[C.si]; const L=S&&S.lines&&S.lines[C.li]; return L?L.who:null})()")
        if who == 'ricardo':
            time.sleep(0.9); shot = f'{OUT}/dialogue_ricardo_V7_desktop.png'; pg.screenshot(path=shot); break
        kb.press('j'); time.sleep(0.35)
    ok(shot is not None, 'dialogue box shows a Ricardo line with the V7 portrait')
    kb.press('Escape'); time.sleep(0.8)
    # ---------------- CHORO_01 concept references in the lab: contact readings
    pg.goto(URL + '#lab'); pg.reload(); time.sleep(2)
    views = ev("['all','ricardo'].concat(__B.expKeys())"); refs = ev("Object.keys(__B.AM().labRefs||{})")
    ok(refs == ['choro_01_fight', 'choro_01_stand'], f'lab references {refs}')
    ev(f"__G.lab.view={views.index('ricardo_exp')}; __G.lab.pause=true; __G.lab.dummy=true; __G.lab.guides=true; __G.lab.zoom=2")
    for anim, tag, k in (('punch', 'jab', 2), ('cross', 'cross', 2), ('kick', 'kick', 3)):
        ev(f"__G.lab.i=__B.labAnims().indexOf('{anim}'); __G.lab.k={k}")
        for ri, ref in enumerate(refs):
            ev(f"__G.lab.scaleI={7 + ri}; __G.lab._contact=null"); time.sleep(0.25)
            c = ev("__G.lab._contact"); REP.setdefault(tag, {})[ref] = c
            pg.screenshot(path=f'{OUT}/lab_{tag}_vs_{ref}.png')
    print(json.dumps(REP, indent=0))
    ok(all(REP[t][r] and REP[t][r]['ref'] == r for t in REP for r in refs), 'contact measured against both CHORO_01 references')
    hp = ev("__G.lab._dummy && __G.lab._dummy.w"); ok(hp == 7, f'dummy hitbox unchanged (w {hp})')
    # ---------------- NPC sheet fallback chain (choro sheet with only the required set never drops to procedural)
    chain = ev("""(()=>{const d={anims:{idle:{frames:[0]},walk:{frames:[1]},hurt:{frames:[2]},ko:{frames:[3]}}}; const out={};
        for (const st of ['approach','windup','strike','recover','hurt','ouch','fall','down','getup','ko','kod','dizzy','surrender','flee','stagger','flex','dismount','ride','rideaway','nego','slam','charge']) {
          const e={st, moving: st==='approach'}; const [w]=__B.npcAnim(e); out[st]=__B.resolveNPCAnim(d,w); } return out})()""")
    REP['npc_fallback'] = chain; print('  npc fallback', chain)
    ok(all(v in ('idle', 'walk', 'hurt', 'ko') for v in chain.values()), 'every enemy state resolves to a sheet animation (no procedural fallback mid-fight)')
    full = ev("""(()=>{const names=['idle','walk','windup','strike','recover','hurt','ouch','fall','down','getup','ko','kod','dizzy','surrender','flee']; const d={anims:{}}; names.forEach((n,i)=>d.anims[n]={frames:[i]}); const out={};
        for (const st of ['approach','windup','strike','recover','hurt','ouch','fall','down','getup','ko','kod','dizzy','surrender','flee']) { const [w]=__B.npcAnim({st, moving: st==='approach'}); out[st]=__B.resolveNPCAnim(d,w); } return out})()""")
    ok(all(full[s] == (s if s != 'approach' else 'walk') for s in full), f'full choro library: every state plays its own animation {full}')
    b.close()
    # ---------------- mobile layouts (touch)
    for name, vp in (('mobile_portrait', {'width': 390, 'height': 844}), ('mobile_landscape', {'width': 844, 'height': 390})):
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport=vp, has_touch=True, is_mobile=True, device_scale_factor=2); pg = ctx.new_page(); ev = pg.evaluate
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL); time.sleep(1.8); ev("__G.started=1; __G.sel=0"); pg.keyboard.press('Enter'); time.sleep(1.5); pg.keyboard.press('Escape'); time.sleep(0.8)
        ev("__G.bubbles=[]; __G.ann=null; __G.combo=6"); time.sleep(0.2)
        ok(ev("__G.mode") == 'play' and ev("__B.portraitKey('ricardo')") == 'ricardo_v7', f'{name}: gameplay with the V7 portrait')
        pg.screenshot(path=f'{OUT}/hud_{name}.png'); b.close()
# contact sheet of the HUD crops
W = max(t.width for _, t in tiles); sheet = Image.new('RGB', (W, sum(t.height for _, t in tiles)), (20, 20, 20)); y = 0
for _, t in tiles: sheet.paste(t, (0, y)); y += t.height
sheet.save(f'{OUT}/hud_all_expressions_desktop.png')
json.dump(REP, open(f'{OUT}/p3_report.json', 'w'), indent=1)
print('ERRORS', errs); print('FAILS', fails)
