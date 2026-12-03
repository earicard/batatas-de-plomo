// ===== GAME: state, scenes, missions, comedy engine, events, rendering, menus =====
const PROD_SAVE_KEY = 'batatas_plomo_v1';
// experimental/preview builds keep their own progress so they can never overwrite production progress on the same origin
const SAVE_KEY = (typeof ASSET_MANIFEST !== 'undefined' && ASSET_MANIFEST && (ASSET_MANIFEST.milestone || ASSET_MANIFEST.preview)) ? PROD_SAVE_KEY + '_v7preview' : PROD_SAVE_KEY;
// preview builds only: explicit one-way copy of the production save into the preview namespace (production is only read)
function importProdSave() { try { const raw = localStorage.getItem(PROD_SAVE_KEY); if (!raw || SAVE_KEY === PROD_SAVE_KEY) return false; JSON.parse(raw); localStorage.setItem(SAVE_KEY, raw); G.sv = loadSave(); LANG = G.sv.lang || LANG; return true; } catch (e) { return false; } }
function defSave() { return { lang: 'es', mv: 0.55, sv: 0.75, touch: 'auto', missions: {}, ach: {}, weapons: {}, tracks: { title: 1, salsa: 1, chacao: 1 }, unlock: { terremoto: 0, nacional: 0 }, best: 0, score: 0, played: 0 }; }
function loadSave() { try { const s = JSON.parse(localStorage.getItem(SAVE_KEY)); if (s) { const d = defSave(); return Object.assign(d, s, { unlock: Object.assign(d.unlock, s.unlock), tracks: Object.assign(d.tracks, s.tracks) }); } } catch (e) { } return defSave(); }
function saveGame() { try { G.sv.score = Math.max(G.sv.score, G.score); G.sv.best = Math.max(G.sv.best, G.bestCombo); localStorage.setItem(SAVE_KEY, JSON.stringify(G.sv)); } catch (e) { } }

const G = { mode: 'boot', t: 0, sv: defSave(), scenes: {}, sc: null, p: null, camX: 0, freeze: 0, shake: 0, slowT: 0, day: 0.36, rain: 0, outage: 0, score: 0, combo: 0, comboT: 0, bestCombo: 0, meter: 40, bubbles: [], floats: [], parts: [], ann: null, talk: null, mission: null, carry: null, boss: null, evT: 40, ambT: 25, carT: 1, cars: [], clouds: [], seeCD: 0, argueCD: 10, fade: 0, menu: null, sel: 0, click: null, stats: { ko: 0, civ: 0, broken: 0, absorbed: 0, seen: 0, dist: 0 }, achQ: [], distName: null, distT: 0, zoom: 1, flash: 0, slogan: 0 };
const DOORS = [{ x: 151, to: 'mercado' }, { x: 779, to: 'arepera' }, { x: 1084, to: 'tasca' }, { x: 1582, to: 'gym' }, { x: 1813, to: 'ropa' }, { x: 2181, to: 'arturos' }, { x: 3466, to: 'panaderia' }];
const INAMES = { mercado: 'MERCADO MUNICIPAL DE CHACAO', arepera: 'AREPERA LA REINA', gym: 'GIMNASIO EL TRONCO', ropa: "BOUTIQUE PA' LUCIRSE", arturos: "ARTURO'S", panaderia: 'PANADERÍA LA FLOR DE ALTAMIRA', tasca: 'TASCA EL DESPECHO', street: 'CARACAS' };
const IMUSIC = { mercado: 'salsa', arepera: 'salsa', gym: 'gym', ropa: 'jazz', arturos: 'chacao', panaderia: 'jazz', tasca: 'noche' };
const IEXIT = { panaderia: 30, arepera: 400, arturos: 24, mercado: 24, gym: 460, ropa: 364, tasca: 24 };

// ---------- scene construction ----------
function addProp(s, kind, x, y, o) { const p = Object.assign({ id: EID++, sid: s.id + ':' + (s._pc = (s._pc || 0) + 1), kind, x, y, hp: PROPS[kind].hp, w: PROPS[kind].w, flash: 0, shk: 0 }, o); s.props.push(p); return p; }
function newScene(id) {
  if (id === 'street') {
    const s = { id, w: STREET_W, top: 140, bot: 197, ents: [], props: [], picks: [], proj: [], motos: [], birds: [], carts: [], spots: [], outdoor: true, cv: STREET, cvN: STREET_N, doors: DOORS, exits: [{ x: STREET_W - 6, to: 'castellana', label: 'LA CASTELLANA →' }], name: 'CARACAS' };
    for (const x of [90, 300, 640, 900, 1120, 1330, 1460, 1700, 1950, 2050, 2240, 2470, 2700, 3380, 3620, 3800]) addProp(s, 'trash', x, 146, {});
    for (const x of [60, 70, 230, 245]) addProp(s, 'crate', x, rr(150, 160), { fruit: pick(['#e8a020', '#e03030', '#60b030', '#f0d040']) });
    for (const x of [1200, 1640, 2000, 2420, 3600]) addProp(s, 'box', x, rr(150, 175), {});
    for (const x of [1290, 1300, 2410, 2520]) addProp(s, 'cone', x, rr(185, 194), {});
    for (const x of [2830, 2950, 3190, 3310, 360, 540]) addProp(s, 'pot', x, 145, {});
    for (const x of [740, 760, 820]) addProp(s, 'chair', x, rr(150, 158), {});
    addProp(s, 'table', 790, 155, {}); addProp(s, 'kiosk', 2300, 150, {}); addProp(s, 'domino', 410, 168, {}); addProp(s, 'domino', 3180, 176, {});
    addProp(s, 'vending', 1690, 146, {}); addProp(s, 'barrel', 1520, 150, {}); addProp(s, 'barrel', 2650, 152, {}); addProp(s, 'cart', 1050, 170, {});
    // ambient population
    for (let i = 0; i < 22; i++) { const x = rr(40, STREET_W - 40); s.ents.push(mkCiv(x, rr(s.top, s.bot), pick(ROLES))); }
    const sp = (x, y, role, o) => { const e = mkCiv(x, y, role, Object.assign({ fixed: true, st: 'idle' }, o)); s.ents.push(e); return e; };
    sp(470, 150, 'viejo', { npcId: 'perez', name: 'Sr. Pérez', talk: 'perez', faceDir: -1 });
    sp(392, 165, 'viejo', { faceDir: 1, shopCat: 'civAmb' }); sp(428, 165, 'viejo', { faceDir: -1, shopCat: 'civAmb' });   // P13.1: players at the table ends, just behind it (table y168 draws in front; was 398/424 @170, covering it)
    sp(3000, 180, 'tourist', { talk: 'qa', qa: 6 }); sp(3150, 150, 'police', { npcId: 'vigilante', talk: 'giver', giver: 'jefecito' });
    sp(1640, 150, 'gym', { talk: 'qa', qa: 3 }); sp(2880, 186, 'business', { talk: 'qa', qa: qi('Déjame calcular') }); sp(900, 176, 'senora', { talk: 'qa', qa: qi('¿Eso es una barriga') }); sp(1990, 182, 'trendy', { talk: 'qa', qa: qi('¡Marico, senda') }); sp(1200, 156, 'vendor', { talk: 'qa', qa: 5 }); sp(2600, 160, 'trendy', { talk: 'qa', qa: 8 }); sp(2260, 168, 'business', { talk: 'qa', qa: 9 });
    const dw = mkCiv(2000, 170, 'senora'); dw.dog = pick(['#c89050', '#f0f0e8', '#3a3a3a']); s.ents.push(dw);
    for (let i = 0; i < 7; i++) s.birds.push({ x: rr(2880, 3260), y: rr(160, 190), z: 0, vz: 0, vx: 0, st: 'peck', t: rr(0, 9) });
    for (let i = 0; i < 4; i++) s.birds.push({ x: rr(360, 540), y: rr(150, 175), z: 0, vz: 0, vx: 0, st: 'peck', t: rr(0, 9) });
    s.spots.push({ x: 993, label: 'Metro: torniquete / viajar|Metro: turnstile / travel', fn: metroGag }, { x: 3341, label: 'Metro: torniquete / viajar|Metro: turnstile / travel', fn: metroGag },
      { x: 3070, label: 'Mirarse en la fuente|Check reflection', fn: () => { G.p.react = 'flex'; G.p.reactT = 2; AU.sfx('flex'); runTalk([[G.p, tr('Ese tipo en el agua está fino.|That guy in the water looks good.')], [G.p, '...'], [G.p, tr('Soy yo.|It\'s me.')]]); } },
      { x: 2324, label: 'Leer valla|Read billboard', fn: () => runTalk([[G.p, tr('"Hoy sí hay sistema." Optimistas.|"The system works today." Optimists.')]]) },
      { x: 1520, label: 'Flexionar frente al gym|Flex at the gym', fn: () => { G.p.react = 'flex'; G.p.reactT = 2.4; AU.sfx('flex'); G.gymSign = 8; announce(tr('¡EL TRONCO SE RINDE!|EL TRONCO SURRENDERS!'), '#ffe040'); } });
    return s;
  }
  if (id === 'castellana') return newCastellana();
  const bg = INTERIORS[id], s = { id, w: bg.width, top: 152, bot: 206, bg, ents: [], props: [], picks: [], proj: [], motos: [], birds: [], carts: [], spots: [], exitX: IEXIT[id], music: IMUSIC[id], name: INAMES[id], parent: IPARENT[id] || 'street' };
  const staff = (x, role, o) => { const e = mkCiv(x, 152, role, Object.assign({ fixed: true, st: 'idle', role: 'staff', faceDir: 1 }, o)); e.lookKind = o && o.look || 'staff'; e.look = mkPerson(e.lookKind); s.ents.push(e); return e; };
  const cust = n => { for (let i = 0; i < n; i++) s.ents.push(mkCiv(rr(40, s.w - 40), rr(s.top, s.bot), pick(ROLES), { home: s.w / 2 })); };
  if (V3_INTERIORS[id]) { V3_INTERIORS[id](s, staff, cust); return s; }
  if (id === 'panaderia') {
    staff(250, 'staff', { npcId: 'panadero', talk: 'giver', giver: 'marroncito', shopCat: 'panaderia' }); cust(3); s.ents.push(mkCiv(150, 190, 'senora', { fixed: true, st: 'idle', talk: 'qa', qa: qi('¿Te despacho'), faceDir: 1 }));
    addProp(s, 'table', 80, 182, {}); addProp(s, 'chair', 60, 180, {}); addProp(s, 'chair', 100, 184, {}); addProp(s, 'table', 330, 190, {}); addProp(s, 'chair', 310, 188, {});
    s.spots.push({ x: 180, label: 'Pedir un marroncito|Order a coffee', fn: orderCoffee }, { x: 330, y: 152, label: 'Mirar la vitrina|Look at the display', fn: cachitoSecret });
  } else if (id === 'arepera') {
    staff(130, 'senora', { npcId: 'carmen', talk: 'giver', giver: 'tequeno', shopCat: 'arepera', look: 'senora' }); staff(70, 'staff', { shopCat: 'arepera' }); cust(4);
    for (const [x, y] of [[230, 176], [300, 190], [360, 170]]) { addProp(s, 'table', x, y, {}); addProp(s, 'chair', x - 18, y - 2, {}); addProp(s, 'chair', x + 18, y + 2, {}); }
    addProp(s, 'box', 30, 170, { drop: 'sarten' });
  } else if (id === 'arturos') {
    staff(260, 'staff', { shopCat: 'arturos' }); staff(330, 'business', { npcId: 'cliente', talk: 'giver', giver: 'susy', role: 'npc', st: 'idle', look: 'business' }); cust(3);
    for (const [x, y] of [[120, 180], [200, 192], [380, 176]]) { addProp(s, 'table', x, y, {}); addProp(s, 'chair', x - 18, y, {}); }
    addProp(s, 'arcade', 64, 154, {});
  } else if (id === 'mercado') {
    for (const x of [80, 180, 280, 380, 480]) staff(x, 'vendor', { shopCat: 'mercado', look: 'vendor' });
    cust(5);
    for (let i = 0; i < 9; i++) addProp(s, 'crate', 60 + i * 52, rr(164, 196), { fruit: pick(['#e8a020', '#e03030', '#60b030', '#f0d040', '#f07020']) });
    addProp(s, 'crate', 556, 160, { fruit: '#ffd840', drop: 'dorada', secret: 1 }); addProp(s, 'box', 520, 196, { drop: 'c_pause' }); addProp(s, 'box', 500, 180, { drop: 'queso' });
  } else if (id === 'gym') {
    staff(70, 'gym', { npcId: 'recepcion', talk: 'giver', giver: 'legday', shopCat: 'gym', look: 'gym' });
    [[200, 0], [300, qi('¿Y cuándo empiezas')], [360, qi('¿Qué pre-entreno')], [420, qi('¿Me dejas medirte')]].forEach(([x, q]) => s.ents.push(mkCiv(x, rr(165, 195), 'gym', { fixed: true, st: 'idle', talk: 'qa', qa: q, shopCat: 'gym' })));
    addProp(s, 'scale', 120, 160, {}); addProp(s, 'barrel', 420, 170, { drop: 'mandarria' });
    s.spots.push({ x: 250, y: 152, label: 'Mirarse al espejo|Look in the mirror', fn: () => { G.p.react = 'flex'; G.p.reactT = 2.5; AU.sfx('flex'); runTalk([[G.p, tr('El espejo se empañó. De respeto.|The mirror fogged up. Out of respect.')]]); } });
  } else if (id === 'tasca') {
    staff(260, 'viejo', { npcId: 'tasquero', talk: 'qa', qa: qi('¿Otra Polar'), shopCat: 'tasca', look: 'viejo' });
    s.ents.push(mkCiv(320, 186, 'worker', { fixed: true, st: 'idle', talk: 'qa', qa: qi('¿Cuánto tienes de grasa'), shopCat: 'tasca' }));
    cust(3);
    addProp(s, 'domino', 120, 176, {}); addProp(s, 'arcade', 380, 154, {}); for (const [x, y] of [[200, 190], [330, 172]]) { addProp(s, 'table', x, y, {}); addProp(s, 'chair', x - 18, y, {}); addProp(s, 'chair', x + 18, y, {}); }
    addProp(s, 'box', 400, 196, { drop: 'frescolita' });
    s.spots.push({ x: 127, y: 152, label: 'Usar la rocola|Use the jukebox', fn: () => { unlockTrack('noche'); AU.cur = null; AU.play('noche'); runTalk([[G.p, tr('Algo suavecito para la noche caraqueña.|Something smooth for a Caracas night.')]]); } });
  } else if (id === 'ropa') {
    staff(70, 'trendy', { npcId: 'vendedora', talk: 'giver', giver: 'camisa', shopCat: 'ropa', look: 'trendy' }); cust(2);
    for (const x of [150, 220, 290]) addProp(s, 'mannequin', x, 158, {});
    addProp(s, 'box', 340, 190, { drop: 'paraguas' });
  }
  return s;
}
function scene(id) { if (!G.scenes[id]) { G.scenes[id] = newScene(id); v3SceneExtras(G.scenes[id]); } return G.scenes[id]; }
function enterScene(id, x) {
  const from = G.sc ? G.sc.id : null;
  G.fadeTo = () => {
    G.sc = scene(id); const sc = G.sc; G.bubbles = []; G.parts = [];
    if (sc.outdoor) { const d = (sc.doors || []).find(d => d.to === from), ex = (sc.exits || []).find(e => e.to === from); G.p.x = x != null ? x : d ? d.x : ex ? (ex.x < sc.w / 2 ? ex.x + 34 : ex.x - 34) : 3440; G.p.y = d ? sc.top + 4 : clamp(G.p.y, sc.top, sc.bot); G.p.dir = ex && ex.x > sc.w / 2 ? -1 : 1; if (ex || !d) { G.distName = sc.id === 'castellana' ? 'LA CASTELLANA' : null; G.distT = 2.5; G.curDist = null; } }
    else { G.p.x = sc.exitX; G.p.y = sc.top + 6; G.p.dir = sc.exitX > sc.w / 2 ? -1 : 1; G.distName = sc.name; G.distT = 2.5; }
    G.camX = clamp(G.p.x - W / 2, 0, sc.w - W); G.p.st = 'idle'; G.p.atk = null; G.p.z = 0; G.p.vz = 0;
    updateMusic(true); AU.sfx('door');
    if (!sc.outdoor && chance(0.25)) setTimeout(() => say(G.p, 'rDoor', { force: 1 }), 600);
    saveWorld();
    if (id === 'ropa' && chance(0.7)) setTimeout(() => { const v = sc.ents.find(e => e.npcId === 'vendedora'); if (v) say(v, 'ropa', { force: 1 }); }, 800);
    missionTick(0);
  };
}
function updateMusic(force) {
  if (G.mode !== 'play' && G.mode !== 'intro') return; if (G.stingerT > 0) return;
  let m;
  if (G.boss) m = 'boss';
  else if (!G.sc.outdoor) m = G.sc.music;
  else if (G.sc.id === 'castellana' && !G.sc.ents.some(e => e.kind === 'enemy' && !e.counted)) m = nightness(G.day) > 0.6 ? 'noche' : 'lipa';
  else if (G.salsaT > 0) m = 'salsa';
  else if (G.bassT > 0) m = 'pause';
  else { const fight = G.sc.ents.some(e => e.kind === 'enemy' && !e.counted && Math.abs(e.x - G.p.x) < 260); m = fight ? 'combat' : nightness(G.day) > 0.6 ? 'noche' : districtAt(G.p.x).music; }
  AU.play(m);
}

// ---------- comedy engine: bubbles, talk, announcements ----------
const RECENT = {};
function freshLine(cat) {
  const pool = L[cat]; if (!pool) return null; const rec = RECENT[cat] || (RECENT[cat] = []);
  let opts = pool.filter(l => !rec.includes(l)); if (!opts.length) { rec.length = 0; opts = pool; }
  const l = pick(opts); rec.push(l); if (rec.length > Math.floor(pool.length / 2)) rec.shift(); return l;
}
function say(e, cat, o = {}) {
  if (!e) return false;
  if (!o.force && (G.bubbles.length >= 3 || e.sayCD > 0)) return false;
  const txt = o.text != null ? o.text : tr(freshLine(cat)); if (!txt) return false;
  G.bubbles = G.bubbles.filter(b => b.e !== e);
  G.bubbles.push({ e, txt, t: 0, dur: o.dur || clamp(txt.length * 0.055 + 1.2, 1.6, 4.2), lines: wrapText(txt, 132) });
  e.sayCD = o.cd || rr(3, 5); if (e.kind !== 'ricardo' && chance(0.5)) AU.sfx('voice', 0.5);
  return true;
}
function sayLater(e, txt, delay) { setTimeout(() => { if (G.mode === 'play' || G.mode === 'intro') say(e, null, { text: txt, force: 1 }); }, delay * 1000); }
function runTalk(lines, onDone) { if (!lines.length) { onDone && onDone(); return; } G.talk = { lines, i: -1, t: 0, onDone, who: lines.map(l => l[0]) }; nextTalk(); }
function nextTalk() {
  const tk = G.talk; tk.i++; tk.t = 0;
  if (tk.i >= tk.lines.length) { G.talk = null; G.bubbles = []; tk.onDone && tk.onDone(); return; }
  const [e, txt] = tk.lines[tk.i]; tk.dur = txt === '...' ? 1.0 : clamp(txt.length * 0.06 + 1.3, 1.6, 4.5);
  G.bubbles = []; if (e) { G.bubbles.push({ e, txt, t: 0, dur: 99, lines: wrapText(txt, 150), talk: 1 }); if (e.kind !== 'ricardo') AU.sfx('voice', 0.6); }
}
function announce(txt, col = '#fff') { G.ann = { txt, col, t: 0 }; }
function addFloat(x, y, txt, col, big) { G.floats.push({ x, y, txt, col, t: 0, big }); if (G.floats.length > 30) G.floats.shift(); }
function spawnPart(x, y, z, o) { if (G.parts.length > 450) G.parts.shift(); G.parts.push(Object.assign({ x, y, z, vx: 0, vy: 0, vz: 0, life: 0.6, t: 0, col: '#fff', sz: 1, grav: 0 }, o)); }
function spark(x, y, big, col) { const n = big ? 14 : 7; for (let i = 0; i < n; i++) { const a = Math.random() * Math.PI * 2, s = rr(40, big ? 200 : 120); spawnPart(x, y, 0, { vx: Math.cos(a) * s, vz: Math.sin(a) * s, life: rr(0.15, 0.35), col: col || pick(['#fff', '#ffe040', '#ffb040']), sz: big ? 2 : 1, abs: 1 }); } spawnPart(x, y, 0, { type: 'flash', life: 0.08, sz: big ? 12 : 7, abs: 1 }); }
function dust(x, y) { for (let i = 0; i < 6; i++) spawnPart(x + rr(-8, 8), y, 1, { vx: rr(-40, 40), vz: rr(10, 40), life: 0.4, col: '#d8d0c0', sz: 2 }); }
function ring(x, y, r) { spawnPart(x, y, 0, { type: 'ring', life: 0.45, sz: r }); }
function doQuake() {
  G.shake = 12; AU.sfx('boom'); AU.sfx('alarm', 0.7); setTimeout(() => AU.sfx('alarm', 0.5), 500); unlockAch('avila');
  for (const e of G.sc.ents) if (Math.abs(e.x - G.p.x) < 240 && e.st !== 'kod') { if (e.kind === 'enemy') { hitEnt(e, ATK.terremoto, G.p); } else if (e.kind === 'npc') { e.st = 'fall'; e.vz = 160; e.z = 1; e.vx = 0; if (chance(0.3)) say(e, null, { text: tr('¡TERREMOTO!|EARTHQUAKE!'), force: 1 }); } }
  for (const b of G.sc.birds) { b.st = 'fly'; b.vz = 80; b.vx = rr(-60, 60); }
  ring(G.p.x, G.p.y, 140);
}

// ---------- interactions ----------
function itemName(id) { if (WEAPONS[id]) return tr(WEAPONS[id].n); return tr({ m_caja: 'Caja de tequeños|Tequeño box', m_susy: 'Envoltorio de Susy|Susy wrapper', f_cachito: 'Cachito|Cachito', f_empanada: 'Empanada|Empanada', f_malta: 'Malta|Malta' }[id] || id); }
function interactables() {
  const sc = G.sc, out = [];
  for (const pk of sc.picks) if (WEAPONS[pk.id]) out.push({ x: pk.x, y: pk.y, pri: 3, label: T('pick') + ': ' + itemName(pk.id), fn: () => pickWeapon(pk) });
  for (const pr of sc.props) if (!pr.dead && PROPS[pr.kind].weapon && !G.p.weapon) out.push({ x: pr.x, y: pr.y, pri: 1, label: T('pick') + ': ' + tr(WEAPONS[PROPS[pr.kind].weapon].n), fn: () => { pr.dead = true; G.p.weapon = PROPS[pr.kind].weapon; G.p.wdur = WEAPONS[G.p.weapon].dur; AU.sfx('pickup'); discover(G.p.weapon); } });
  for (const pr of sc.props) if (!pr.dead && PROPS[pr.kind].interact) out.push({ x: pr.x, y: pr.y, pri: 2, label: T('use'), fn: () => propInteract(pr) });
  for (const e of sc.ents) if (e.kind === 'npc' && e.talk && !['kod', 'down', 'fall', 'ko', 'getup'].includes(e.st)) out.push({ x: e.x, y: e.y, pri: 3, label: T('talk') + (e.giver && missionAvail(e.giver) ? ' (!)' : ''), fn: () => talkTo(e) });
  for (const s of sc.spots) out.push({ x: s.x, y: s.y || sc.top, pri: s.pri || 1, ry: 16, label: tr(s.label), fn: s.fn });
  if (sc.outdoor) for (const d of sc.doors || []) out.push({ x: d.x, y: sc.top, ry: 14, pri: 2, label: T('enter') + ': ' + INAMES[d.to], fn: () => enterScene(d.to) });
  else out.push({ x: sc.exitX, y: sc.top, ry: 16, pri: 2, label: T('exit'), fn: () => enterScene(sc.parent || 'street') });
  return out;
}
function nearestInteract() {
  const p = G.p; let best = null, bd = 1e9;
  for (const it of interactables()) { const dx = Math.abs(it.x - p.x), dy = Math.abs(it.y - p.y); if (dx < 20 && dy < (it.ry || 14)) { const d = dx + dy - it.pri * 6; if (d < bd) { bd = d; best = it; } } }
  return best;
}
function doInteract() { const it = nearestInteract(); if (it) { it.fn(); IN.p = {}; } }
function discover(id) { if (!G.sv.weapons[id]) { G.sv.weapons[id] = 1; announce(T('newWeapon') + ': ' + tr(WEAPONS[id].n), '#80ff80'); setTimeout(() => say(G.p, null, { text: tr(WEAPONS[id].d), force: 1, dur: 3.8 }), 400); saveGame(); if (id === 'dorada') { unlockAch('chancleta'); AU.sfx('secret'); } } else if (chance(0.5)) say(G.p, 'rWeapon'); }
function pickWeapon(pk) {
  const p = G.p, i = G.sc.picks.indexOf(pk); if (i < 0) return; G.sc.picks.splice(i, 1);
  if (p.weapon) G.sc.picks.push({ id: p.weapon, x: p.x - p.dir * 6, y: p.y, z: 0, vz: 0, t: 0, dur: p.wdur });
  p.weapon = pk.id; p.wdur = pk.dur || WEAPONS[pk.id].dur; AU.sfx('pickup'); discover(pk.id);
}
function autoPickups(p) {
  const sc = G.sc;
  for (let i = sc.picks.length - 1; i >= 0; i--) {
    const pk = sc.picks[i]; if (WEAPONS[pk.id] || pk.z > 2) continue;
    if (Math.abs(pk.x - p.x) < 12 && Math.abs(pk.y - p.y) < 10) {
      sc.picks.splice(i, 1);
      if (pk.id.startsWith('f_')) { G.meter = Math.min(100, G.meter + 25); G.score += 50; G.foodBuff = 10; AU.sfx('eat'); addFloat(p.x, p.y - 62, '+' + itemName(pk.id) + ' · COMBO X2', '#ffe080'); p.react = 'pat'; p.reactT = 1.4; p.idleT = 0; setTimeout(() => AU.sfx('pat'), 300); G.stats.food = (G.stats.food || 0) + 1; if (G.stats.food >= 10) unlockAch('nutri'); if (chance(0.6)) say(p, 'rEat', { force: 1 }); }
      else if (pk.id.startsWith('c_')) unlockTrack(pk.id.slice(2));
      else if (pk.id.startsWith('m_')) { AU.sfx('pickup'); addFloat(p.x, p.y - 58, itemName(pk.id), '#80ffff'); missionEvent('pickup', pk.id); }
    }
  }
}
function unlockTrack(id) { if (G.sv.tracks[id]) return; G.sv.tracks[id] = 1; announce(T('casette') + ': ' + TRACKS[id].name, '#ff80ff'); AU.sfx('secret'); saveGame(); }
function propInteract(pr) {
  const p = G.p;
  if (pr.kind === 'domino') { AU.sfx('brk', 0.3); const v = G.sc.ents.find(e => e.role === 'viejo' && Math.abs(e.x - pr.x) < 40); runTalk([[p, tr('¿Me dejan jugar una mano?|Mind if I play a hand?')], [v || p, tr('Dale, pero sin batatazos.|Sure, but no calf strikes.')], [p, tr('¡CAPICÚA!|CAPICÚA!')], [v || p, tr('Este tipo gana hasta en el dominó...|This guy even wins at dominoes...')]]); G.score += 200; }
  if (pr.kind === 'arcade') { AU.sfx('combo'); runTalk([[p, tr('"RICARDO: BATATAS DE PLOMO". Qué juego tan realista.|"RICARDO: BATATAS DE PLOMO". Such a realistic game.')], [p, tr('Gané. Obvio.|I won. Obviously.')]], () => unlockTrack(G.sc.id === 'tasca' ? 'pause' : 'lipa')); }
  if (pr.kind === 'scale') { if (pr.broken) { say(p, null, { text: tr('La báscula sigue en coma.|The scale is still in a coma.'), force: 1 }); return; } pr.broken = true; AU.sfx('brk'); G.shake = 4; addFloat(pr.x, pr.y - 40, tr('UNO A LA VEZ, POR FAVOR|ONE AT A TIME, PLEASE'), '#ff4040'); unlockAch('proteina'); unlockAch('gimnasio'); runTalk([[p, '...'], [p, tr('Debe ser la calibración.|Must be the calibration.')]]); }
}
function metroGag() {
  if (G.sv.metroGag) { const to = Math.abs(G.p.x - 993) < 60 ? 3341 : 993; AU.sfx('door'); unlockAch('metroviaje'); G.fadeTo = () => { G.p.x = to; G.p.y = G.sc.top + 4; G.camX = clamp(to - W / 2, 0, STREET_W - W); announce(to === 993 ? 'METRO CHACAO' : 'METRO ALTAMIRA', '#ffa040'); say(G.p, null, { text: tr(pick(['Llegué. Con las batatas de lado, pero llegué.|Made it. Calves sideways, but made it.', 'Ese vagón no estaba preparado.|That train car wasn\'t ready.', 'Me cedieron dos puestos. Por la lipa.|They gave me two seats. For the belly.'])), force: 1 }); }; return; }
  G.sv.metroGag = 1; AU.sfx('trombone'); addFloat(G.p.x, G.p.y - 62, tr('ERROR: BATATAS DEMASIADO ANCHAS|ERROR: CALVES TOO WIDE'), '#ff6040'); unlockAch('metro'); setTimeout(() => say(G.p, null, { text: tr('El Metro no estaba preparado.|The Metro wasn\'t ready.'), force: 1 }), 700); }
function orderCoffee() {
  const d = G.sc.ents.find(e => e.npcId === 'panadero'), p = G.p;
  runTalk([[p, tr('Dame un marroncito.|One marroncito, please.')], [d, tr('¿Grande o pequeño?|Large or small?')], [p, tr('Del tamaño de mi batata.|The size of my calf.')], [d, '...'], [d, tr('No tenemos ese vaso.|We don\'t have that cup.')]], () => { G.meter = Math.min(100, G.meter + 40); unlockAch('marroncito'); dropItem('f_cachito', p.x + 10, p.y); });
}
function cachitoSecret() {
  G.cachitoLook = (G.cachitoLook || 0) + 1;
  if (G.cachitoLook < 3) { say(G.p, null, { text: tr(pick(['Hay algo raro detrás de los golfeados...|Something odd behind the golfeados...', 'Ese cachito me está mirando.|That cachito is looking at me.'])), force: 1 }); return; }
  if (G.cachitoFound) { say(G.p, null, { text: tr('Ya me comí el cachito legendario. No hay más.|Already ate the legendary cachito. No more.'), force: 1 }); return; }
  G.cachitoFound = 1; AU.sfx('secret'); announce(T('secret') + ' ' + tr('¡EL CACHITO LEGENDARIO!|THE LEGENDARY CACHITO!'), '#ffe040'); G.meter = 100; G.score += 2000; dropItem('c_jazz', G.p.x + 12, G.p.y);
}

// ---------- missions ----------
const MISSIONS = {
  tequeno: { t: 'Operación Tequeño|Operation Tequeño', d: 'La situación es grave. No quedan pasapalos.|This is serious. We\'re out of party snacks.', giver: 'carmen',
    intro: [['g', '¡Ricardo! ¡Unos choros se robaron los tequeños de la fiesta!|Ricardo! Some thugs stole the party tequeños!'], ['g', 'La situación es grave. No quedan pasapalos.|This is serious. No snacks left.'], ['r', 'Tranquila, Sra. Carmen. Las batatas se encargan.|Relax, Mrs. Carmen. The calves will handle it.']],
    steps: [{ k: 'defeat', txt: 'Recupera los tequeños: los choros están en la Plaza Bolívar de Chacao|Get the tequeños back: the thugs are at Plaza Bolívar de Chacao', at: { sc: 'street', x: 470 }, spawn: ['choro', 'choro', 'malandro'] },
      { k: 'collect', item: 'm_caja', txt: 'Agarra la caja de tequeños|Grab the tequeño box' },
      { k: 'deliver', to: 'carmen', txt: 'Llévale la caja a la Sra. Carmen (Arepera La Reina)|Bring the box to Mrs. Carmen (Arepera La Reina)', at: { sc: 'arepera' } }],
    end: [['g', '¡Ricardo, eres un héroe! Toma: el tequeño legendario.|Ricardo, you\'re a hero! Take the legendary tequeño.'], ['r', '¿Contiene queso?|Does it contain cheese?'], ['g', 'Presuntamente.|Allegedly.']],
    reward: { weapon: 'tequeno', ach: ['tequeno', 'patrimonio'], score: 1500 } },
  marroncito: { t: 'El Marroncito Perdido|The Lost Coffee', d: 'Ricardo no recibe daño. El café sí.|Ricardo takes no damage. The coffee does.', giver: 'panadero',
    intro: [['g', 'Ricardo, el Sr. Pérez quiere su marroncito en la Plaza Bolívar de Chacao.|Ricardo, Mr. Pérez wants his coffee at Plaza Bolívar de Chacao.'], ['g', 'No lo derrames. No corras. No saltes. No pelees.|Don\'t spill it. Don\'t run. Don\'t jump. Don\'t fight.'], ['r', '¿Puedo respirar?|Can I breathe?'], ['g', 'Suavecito.|Gently.']],
    steps: [{ k: 'carry', to: 'perez', txt: 'Lleva el marroncito al Sr. Pérez (Plaza Bolívar de Chacao). ¡No lo derrames!|Bring the coffee to Mr. Pérez (Plaza Bolívar de Chacao). Don\'t spill it!', at: { sc: 'street', x: 470 }, ambush: [{ x: 2500, types: ['choro', 'choro'] }, { x: 1300, types: ['motorizado'] }] }],
    end: [['g', '...'], ['g', 'Está frío.|It\'s cold.'], ['r', 'Caracas es grande, Sr. Pérez.|Caracas is big, Mr. Pérez.'], ['g', 'Bueno, gracias mijo. Toma este casete viejo.|Well, thanks son. Take this old cassette.']],
    reward: { track: 'combat', score: 1200 }, endBy: 'perez' },
  legday: { t: 'Nunca te Saltes Leg Day|Never Skip Leg Day', d: 'Unos gym bros dudan de tus batatas.|Some gym bros doubt your calves.', giver: 'recepcion',
    intro: [['g', 'Bro, unos gym bros dicen que tus batatas son falsas.|Bro, some gym bros say your calves are fake.'], ['g', 'Su líder es El Mister Venezuela de Temu.|Their leader is Mister Venezuela from Temu.'], ['r', 'Que vengan a medirlas.|Let them come measure.']],
    steps: [{ k: 'defeat', txt: 'Derrota a los gym bros|Defeat the gym bros', at: { sc: 'gym' }, spawn: ['gymbro', 'gymbro', 'gymbro'] }, { k: 'boss', boss: 'temu', txt: 'Derrota al Mister Venezuela de Temu|Defeat Mister Venezuela from Temu', at: { sc: 'gym' } }],
    end: [['g', 'Bro... nunca había visto algo así.|Bro... never seen anything like that.'], ['g', 'Desbloqueaste algo: flexiona las dos batatas con ARRIBA + L.|You unlocked something: flex both calves with UP + L.']],
    reward: { unlock: 'terremoto', ach: ['legday'], track: 'gym', score: 3000 } },
  jefecito: { t: 'El Jefecito de Altamira|The Altamira Bossman', d: 'Alguien dice que la plaza es suya.|Someone says he owns the plaza.', giver: 'vigilante',
    intro: [['g', 'Ciudadano, hay un sujeto que dice que la Plaza Francia es suya.|Citizen, there\'s a guy claiming Plaza Francia is his.'], ['g', 'Y no tengo refuerzos. Ni gasolina.|And I have no backup. Or gas.'], ['r', 'Yo me encargo. Vaya a tomarse un café.|I\'ll handle it. Go have a coffee.']],
    steps: [{ k: 'goto', txt: 'Ve al obelisco de la Plaza Francia|Go to the Plaza Francia obelisk', at: { sc: 'street', x: 3070 } }, { k: 'boss', boss: 'jefecito', txt: 'Derrota al Jefecito de Altamira|Defeat the Altamira Bossman', at: { sc: 'street', x: 3070 } }],
    end: [['r', 'La plaza vuelve a ser del pueblo.|The plaza belongs to the people again.'], ['r', 'Y de las palomas.|And the pigeons.'], ['r', '...Siento que aprendí algo. ABAJO + L.|...I feel I learned something. DOWN + L.']],
    reward: { unlock: 'nacional', ach: ['orgullo'], track: 'boss', score: 4000 } },
  camisa: { t: 'Una Camisa para Ricardo|A Shirt for Ricardo', d: 'Una vendedora preocupada quiere vestirte.|A worried clerk wants to dress you.', giver: 'vendedora',
    intro: [['g', '¡Caballero! Usted no puede seguir así. Pruébese esta.|Sir! You can\'t keep going like this. Try this one.']],
    steps: [{ k: 'shirts', txt: 'Pruébate camisas en la Boutique|Try on shirts at the Boutique' }],
    end: [['g', 'Bueno... quédese así. Es mejor para todos.|Fine... stay like that. It\'s better for everyone.']], reward: { ach: ['camisa'], weapon: 'cuatro', score: 800 } },
  susy: { t: '¿Quién se comió mi Susy?|Who Ate My Susy?', d: 'Una investigación completamente desproporcionada.|A completely disproportionate investigation.', giver: 'cliente',
    intro: [['g', '¡Alguien se comió mi Susy! ¡La tenía aquí!|Someone ate my Susy! I had it right here!'], ['r', '¿Una Susy? Esto es grave.|A Susy? This is serious.'], ['g', 'Vi a un tipo sospechoso tirar algo en una papelera de la Miranda.|I saw a shady guy toss something in a trash can on Miranda.']],
    steps: [{ k: 'find', txt: 'Rompe las papeleras de la Av. Miranda buscando pistas|Smash the trash cans on Av. Miranda for clues', at: { sc: 'street', x: 1950 } }, { k: 'collect', item: 'm_susy', txt: 'Agarra la evidencia|Grab the evidence' }, { k: 'deliver', to: 'cliente', txt: 'Lleva la evidencia a Arturo\'s|Bring the evidence to Arturo\'s', at: { sc: 'arturos' } }],
    end: [['g', '¡Un envoltorio de Susy! ¿Quién habrá sido...?|A Susy wrapper! Who could it be...?'], ['g', '...'], ['g', 'Ah, verdad. Me la comí yo. Hace rato.|Oh, right. I ate it. Earlier.'], ['r', '...'], ['r', 'Caso cerrado.|Case closed.']],
    reward: { ach: ['susy'], weapon: 'pollo', track: 'gaita', score: 1000 } },
};
const MORDER = ['tequeno', 'marroncito', 'legday', 'jefecito', 'camisa', 'susy'];
const GIVER_SCENE = { carmen: 'arepera', panadero: 'panaderia', recepcion: 'gym', vigilante: 'street', vendedora: 'ropa', cliente: 'arturos', perez: 'street' };
function missionAvail(id) { return !G.sv.missions[id] && !G.mission; }
function curStep() { return G.mission ? MISSIONS[G.mission.id].steps[G.mission.step] : null; }
function findNPC(npcId) { for (const id in G.scenes) { const e = G.scenes[id].ents.find(x => x.npcId === npcId); if (e) return e; } return null; }
function mapLines(lines, gid) { const g = G.sc.ents.find(x => x.npcId === gid) || G.p; return lines.map(([w, t]) => [w === 'g' ? g : G.p, t === '...' ? '...' : tr(t)]); }
function talkTo(e) {
  const p = G.p; e.dir = p.x > e.x ? 1 : -1;
  if (e.talkFn) { e.talkFn(); return; }
  if (e.talk === 'witness') { witnessTalk(e); return; }
  if (e.talk === 'qa') { const q = QA[e.qa % QA.length]; runTalk([[e, tr(q[0])], [p, '...'], [p, tr(q[1])]]); return; }
  if (e.talk === 'perez' || e.talk === 'giver') {
    const s = curStep();
    if (s && (s.k === 'deliver' || s.k === 'carry') && s.to === e.npcId) { missionEvent('talk', e); return; }
    if (e.talk === 'perez') { runTalk([[e, tr('En mis tiempos los hombres usaban camisa.|In my day men wore shirts.')], [p, tr('En sus tiempos no había estas batatas.|In your day there were no calves like these.')]]); return; }
    const id = e.giver;
    if (G.sv.missions[id]) { say(e, null, { text: tr('¡Gracias otra vez, Ricardo!|Thanks again, Ricardo!'), force: 1 }); return; }
    if (G.mission) { say(e, null, { text: tr(G.mission.id === id ? '¿Y? ¿Cómo va eso?|So? How\'s it going?' : 'Termina lo que estás haciendo primero, mi amor.|Finish what you\'re doing first, dear.'), force: 1 }); return; }
    runTalk(mapLines(MISSIONS[id].intro, MISSIONS[id].giver), () => startMission(id));
  }
}
function startMission(id) { if (G.sv.missions[id]) return; G.mission = { id, step: 0, d: {} }; announce(T('missionNew') + ' ' + tr(MISSIONS[id].t), '#80ffff'); AU.sfx('mission'); beginStep(); }
function beginStep() {
  const s = curStep(); if (!s) return finishMission(); G.mission.d = {};
  if (s.k === 'carry') { G.carry = { coffee: 100 }; }
  if (s.k === 'find') { const cans = scene('street').props.filter(pr => pr.kind === 'trash' && pr.x > 1280 && pr.x < 2560 && !pr.dead); const c = cans[Math.min(2, cans.length - 1)] || cans[0]; if (c) { c.drop = 'm_susy'; G.mission.d.target = c; } else dropItem('m_susy', 1950, 160); }
  if (s.k === 'shirts' && G.sc.id === 'ropa') { G.mission.d.started = 1; shirtSequence(); }
  beginStepV3(s, G.mission.d);
}
function stepTarget() {
  const s = curStep(); if (!s) return null;
  if (s.to) { const sc = GIVER_SCENE[s.to]; const e = findNPC(s.to); return { sc, x: e ? e.x : (s.at && s.at.x) || 200 }; }
  if (s.k === 'collect') { const pk = G.sc.picks.find(p => p.id === s.item); return pk ? { sc: G.sc.id, x: pk.x } : null; }
  if (s.k === 'find' && G.mission.d.target && !G.mission.d.target.dead) return { sc: 'street', x: G.mission.d.target.x };
  if (s.k === 'clues') { const n = s.need.find(w => !(G.mission.d.got || []).includes(w)); if (n) { const e = findNPC(n); return { sc: GIVER_SCENE[n], x: e ? e.x : 200 }; } }
  return s.at ? { sc: s.at.sc, x: s.at.x != null ? s.at.x : null } : null;
}
function missionTick(dt) {
  const s = curStep(); if (!s) return; const d = G.mission.d, p = G.p, sc = G.sc;
  missionTickV3(s, d, dt); if (!G.mission || curStep() !== s) return;
  if (s.k === 'shirts' && !d.started && sc.id === 'ropa' && !G.talk) { d.started = 1; shirtSequence(); }
  if (G.boss && s.k === 'boss') { d.bossHp = G.boss.hp; d.bossPhase = G.boss.phase; }
  if (s.k === 'defeat' && d.list) d.remaining = d.list.filter(e => !e.counted).length;
  const inPlace = s.at && sc.id === s.at.sc && (s.at.x == null || Math.abs(p.x - s.at.x) < 170);
  if (s.k === 'defeat' && !d.spawned && inPlace) {
    d.spawned = 1; d.list = [];
    (d.remaining ? s.spawn.slice(0, d.remaining) : s.spawn).forEach((t, i) => { const side = i % 2 ? 1 : -1; const x = clamp(p.x + side * rr(110, 170), 16, sc.w - 16); const e = mkEnemy(t, x, clamp(p.y + rr(-20, 20), sc.top, sc.bot), 'm'); e.dir = -side; if (t === 'motorizado') e.rv = -side * 150; sc.ents.push(e); d.list.push(e); });
    say(d.list[0], d.list[0].etype === 'gymbro' ? 'gymbro' : 'choroTaunt', { force: 1 });
  }
  if (s.k === 'goto' && inPlace && Math.abs(p.x - s.at.x) < 40) advanceStep();
  if (s.k === 'boss' && !d.spawned && inPlace) {
    d.spawned = 1; const bx = clamp(p.x + 120, 40, sc.w - 30), b = mkBoss(s.boss, bx, clamp(p.y, sc.top, sc.bot)); b.dir = -1; if (d.bossHp) { b.hp = d.bossHp; b.phase = d.bossPhase || 0; } sc.ents.push(b); G.boss = b; AU.play('boss');
    announce(tr(BOSSES[s.boss].name), '#ff6040'); G.shake = 6; AU.sfx('boom');
    runTalk(BOSSES[s.boss].intro.map(([w, t]) => [w === 'b' ? b : G.p, t === '...' ? '...' : tr(t)]));
  }
  if (s.k === 'carry') {
    const c = G.carry; if (!c) return;
    d.amb = d.amb || []; if (s.ambush && sc.id === 'street') s.ambush.forEach((a, i) => { if (!d.amb[i] && Math.abs(p.x - a.x) < 120) { d.amb[i] = 1; spawnGroup(a.types, null); } });
    if (c.coffee <= 0) { G.carry = null; G.mission = null; announce(T('missionFail'), '#ff4040'); AU.sfx('trombone'); runTalk([[p, tr('Se me cayó el café.|I dropped the coffee.')], [p, '...'], [p, tr('Qué tristeza. Vuelvo a la panadería.|So sad. Back to the bakery.')]]); }
  }
}
function missionEvent(type, obj) {
  const s = curStep(); if (!s) return; const d = G.mission.d;
  if (type === 'defeat' && s.k === 'defeat' && d.list) { d.last = obj; if (d.list.every(e => e.counted)) { if (MISSIONS[G.mission.id].steps[G.mission.step + 1] && MISSIONS[G.mission.id].steps[G.mission.step + 1].k === 'collect') dropItem(MISSIONS[G.mission.id].steps[G.mission.step + 1].item, clamp(obj.x, G.camX + 30, G.camX + W - 30), clamp(obj.y, G.sc.top, G.sc.bot)); advanceStep(); } }
  if (type === 'pickup' && s.k === 'collect' && obj === s.item) advanceStep();
  if (type === 'pickup' && s.k === 'find' && obj === 'm_susy') { G.mission.step++; advanceStep(); }
  if (type === 'boss' && s.k === 'boss') advanceStep();
  if (type === 'talk' && (s.k === 'deliver' || s.k === 'carry') && obj.npcId === s.to) { G.carry = null; advanceStep(); }
}
function advanceStep() { G.mission.step++; AU.sfx('combo'); if (curStep()) { beginStep(); announce(tr(curStep().txt).split(':')[0], '#80ffff'); } else finishMission(); }
function finishMission() {
  if (G.sv.missions[G.mission.id]) { G.mission = null; return; }
  const id = G.mission.id, M = MISSIONS[id]; G.mission = null; G.carry = null; G.sv.missions[id] = 1; const endBy = M.endBy || M.giver;
  const rw = M.reward; G.score += rw.score || 0;
  runTalk(mapLines(M.end, endBy), () => {
    announce(T('missionDone'), '#ffe040'); AU.sfx('mission');
    if (rw.weapon) dropItem(rw.weapon, G.p.x + 14, G.p.y);
    if (rw.unlock) { G.sv.unlock[rw.unlock] = 1; setTimeout(() => announce(T('newSpecial') + ': ' + (rw.unlock === 'terremoto' ? tr(ATK.terremoto.name) : tr(ATK.nacional.name)), '#ff80ff'), 1600); }
    if (rw.track) setTimeout(() => unlockTrack(rw.track), 3000);
    (rw.ach || []).forEach(a => unlockAch(a));
    if (G.sv.missions.jefecito && G.sv.missions.legday) unlockAch('terror');
    saveGame(); setTimeout(() => mayorCall(), 5200);
  });
}
function shirtSequence() {
  const v = findNPC('vendedora') || G.p, p = G.p;
  const fx = () => { AU.sfx('brk'); G.shake = 3; for (let i = 0; i < 12; i++) spawnPart(p.x + rr(-10, 10), p.y, rr(20, 40), { col: pick(['#e03030', '#30a0e0', '#f0f0f0']), vx: rr(-80, 80), vz: rr(40, 140), life: 1, grav: 1 }); };
  runTalk([[v, tr('Talla XL. Ajustada a la moda.|Size XL. Fashionably fitted.')], [p, tr('*respira*|*breathes*')]], () => { fx(); p.react = 'flex'; p.reactT = 1.5;
    runTalk([[v, tr('¡SE ROMPIÓ CON LA RESPIRACIÓN!|IT RIPPED FROM BREATHING!')], [v, tr('Esta es elástica, importada de Panamá.|This one\'s stretchy, imported from Panama.')], [p, tr('Me aprieta las batatas.|It squeezes my calves.')], [v, tr('¡¿Cómo una camisa te aprieta las batatas?!|How can a SHIRT squeeze your calves?!')], [p, tr('No sé. Pero lo siento.|I don\'t know. But I feel it.')]], () => { fx();
      runTalk([[v, tr('Última opción: una guayabera.|Last option: a guayabera.')], [p, tr('Muy formal para pelear con choros.|Too formal for fighting thugs.')], [v, '...'], [v, tr('Me rindo.|I give up.')]], () => advanceStep()); }); });
}

// ---------- achievements ----------
const ACH = {
  marroncito: 'Mi Primer Marroncito|My First Marroncito', patrimonio: 'Batatas Patrimonio Nacional|National Heritage Calves', tequeno: 'Maestro del Tequeño|Tequeño Master',
  legday: 'Nunca Me Salté Leg Day|Never Skipped Leg Day', avila: 'El Ávila Tiene Competencia|El Ávila Has Competition', camisa: 'Cero Camisas, Cero Problemas|Zero Shirts, Zero Problems',
  orgullo: 'Orgullo de Altamira|Pride of Altamira', chancleta: 'Chancleta Legendaria|Legendary Flip-Flop', terror: 'El Terror de los Jefecitos|Terror of the Bossmen',
  gym: 'Caracas Is My Gym', nodano: '100% Batata, 0% Daño|100% Calf, 0% Damage', sistema: 'Aquí No Hay Sistema|The System Is Down', metro: 'El Metro No Estaba Preparado|The Metro Wasn\'t Ready',
  marico: 'Marico, Qué Batatas|Dude, Those Calves', demasiada: 'Demasiada Batata Para Este Mundo|Too Much Calf for This World', proteina: 'Proteína Bolivariana|Bolivarian Protein', susy: 'Detective de Susys|Susy Detective',
};
function unlockAch(id) { if (G.sv.ach[id] || !ACH[id]) return; G.sv.ach[id] = 1; G.achQ.push({ txt: tr(ACH[id]), t: 0 }); AU.sfx('combo'); saveGame(); }

// ---------- city events ----------
function nearNPC() { return pick(G.sc.ents.filter(e => e.kind === 'npc' && Math.abs(e.x - G.p.x) < 180 && e.st !== 'kod')); }
const EVENTS = {
  rain() { G.rain = rr(35, 60); const n = nearNPC(); if (n) say(n, 'civRain', { force: 1 }); setTimeout(() => AU.sfx('thunder', 0.6), 1500); },
  outage() { if (G.outage > 0) return; G.outage = 26; AU.sfx('ko'); const a = nearNPC(), b = nearNPC(); if (a) sayLater(a, tr(L.outage1[0]), 1); if (b && b !== a) sayLater(b, tr(L.outage2[0]), 3); else sayLater(G.p, tr(L.outage2[0]), 3); },
  guacas() { G.flock = { x: G.camX - 30, t: 0 }; AU.sfx('bird'); const n = nearNPC(); if (n) say(n, null, { text: tr('¡Na\'guará, mira las guacamayas!|Whoa, look at the macaws!'), force: 1 }); },
  ambush() { if (G.boss) return; const d = districtAt(G.p.x).id; const pool = d === 'chacao' ? ['choro', 'choro', 'malandro'] : d === 'miranda' ? ['motorizado', 'buscapleitos', 'choro'] : ['pavosaurio', 'choro', 'malandro']; const list = spawnGroup(pool.slice(0, ri(2, 3)), null); const bp = list.find(e => e.etype === 'buscapleitos'); if (bp) { sayLater(bp, tr(L.buscaStart[0]), 0.5); sayLater(G.p, tr('Tu camisa. Está fina.|Your shirt. It\'s nice.'), 1.9); sayLater(bp, tr('¡No me cambies el tema!|Don\'t change the subject!'), 3.3); } else say(list[0], ETYPES[list[0].etype].lines, { force: 1 }); },
  cachitos() { announce(tr('¡SALIERON LOS CACHITOS CALIENTES!|HOT CACHITOS JUST CAME OUT!'), '#ffd080'); for (let i = 0; i < 2; i++) dropItem('f_cachito', G.p.x + rr(-40, 40), G.p.y + rr(-10, 10)); },
  vendor() { const e = mkCiv(clamp(G.p.x + 90, 30, STREET_W - 30), G.p.y, 'vendor', { fixed: true, st: 'idle', talk: 'vendor' }); e.look.capC = '#8020a0'; e.look.topT = 'jacket'; e.look.top = '#4a2a6a'; G.sc.ents.push(e); say(e, null, { text: tr('Psst... ¿armas legendarias? Baratísimas.|Psst... legendary weapons? Super cheap.'), force: 1 }); e.talkFn = () => { dropItem(pick(['mandarria', 'barrera', 'frescolita', 'queso', 'cuatro', 'bate']), e.x - 10, e.y); say(e, null, { text: tr('Gratis. Hoy no hay punto.|Free. Card machine\'s down.'), force: 1 }); e.talk = null; setTimeout(() => { e.st = 'scared'; e.fixed = false; }, 2500); }; },
  cart() { G.sc.carts.push({ x: G.camX - 20, y: clamp(G.p.y + rr(-12, 12), 150, 190), vx: 150, t: 0 }); const n = nearNPC(); if (n) say(n, null, { text: tr('¡EL CARRITO! ¡AGARREN EL CARRITO!|THE CART! GRAB THE CART!'), force: 1 }); },
  salsa() { G.salsaT = 22; for (const e of G.sc.ents) if (e.kind === 'npc' && Math.abs(e.x - G.p.x) < 220 && !e.fixed) { e.st = 'dance'; e.stT = 0; e.danceFor = 22; } announce(tr('¡RUMBA EN LA CALLE!|STREET SALSA PARTY!'), '#ff60a0'); },
  police() { const e = mkCiv(clamp(G.p.x - 120, 20, STREET_W - 20), G.p.y, 'police', { st: 'walk', talk: 'qa', qa: 1, chase: 1 }); e.tx = G.p.x - 18; G.sc.ents.push(e); },
  traffic() { G.jam = 20; AU.sfx('horn'); setTimeout(() => AU.sfx('horn'), 400); const n = nearNPC(); if (n) say(n, null, { text: tr('Ese tráfico en la Miranda está imposible.|Miranda traffic is impossible.'), force: 1 }); },
  gymguy() { const e = mkCiv(clamp(G.p.x + 120, 20, STREET_W - 20), G.p.y, 'gym', { st: 'walk', talk: 'qa', qa: 0, chase: 1 }); e.tx = G.p.x + 18; G.sc.ents.push(e); },
  photo() { const e = mkCiv(clamp(G.p.x + 100, 20, STREET_W - 20), G.p.y, 'tourist', { st: 'walk', talk: 'qa', qa: 6, chase: 1 }); e.tx = G.p.x + 20; G.sc.ents.push(e); },
};
function tickEvents(dt) {
  if (!G.sc.outdoor) return;
  G.evT -= dt; if (G.evT <= 0 && !G.talk && !G.boss) { G.evT = rr(30, 55); const k = pick(Object.keys(EVENTS)); EVENTS[k](); }
  G.ambT -= dt; if (G.ambT <= 0) { G.ambT = rr(28, 48); if (!G.boss && !G.sc.ents.some(e => e.kind === 'enemy' && !e.counted) && (!G.mission || (curStep() || {}).k !== 'carry')) EVENTS.ambush(); }
  if (G.rain > 0) { G.rain -= dt; if (chance(dt * 0.05)) AU.sfx('thunder', 0.4); }
  if (G.outage > 0) { G.outage -= dt; if (G.outage <= 0) { unlockAch('sistema'); const n = nearNPC(); if (n) say(n, null, { text: tr('¡LLEGÓ LA LUZ!|POWER\'S BACK!'), force: 1 }); } }
  if (G.salsaT > 0) G.salsaT -= dt; if (G.jam > 0) G.jam -= dt;
  // chasing NPCs (police / gym guy / photographer) start their QA when close
  for (const e of G.sc.ents) if (e.chase && Math.abs(e.x - G.p.x) < 26 && !G.talk) { e.chase = 0; e.st = 'idle'; e.fixed = true; talkTo(e); }
  // traffic
  G.carT -= dt; if (G.carT <= 0) { G.carT = G.jam > 0 ? rr(0.6, 1) : rr(1.4, 4); const dir = chance(0.5) ? 1 : -1; G.cars.push({ x: dir > 0 ? G.camX - 60 : G.camX + W + 60, dir, spd: G.jam > 0 ? 18 : rr(80, 150), col: pick(['#e0e0d8', '#c02828', '#2850a0', '#e8c040', '#3a3a3a', '#2a8a4a', '#8a5a3a']), kind: pick(['car', 'car', 'jeep', 'bus', 'car']) }); trafficExtra(G.cars[G.cars.length - 1]); }
  for (const c of G.cars) { c.x += c.dir * c.spd * dt; c.odo = (c.odo || 0) + c.spd * dt; if (!c.quiet && chance(dt * 0.05)) AU.sfx('horn', 0.4); }
  G.cars = G.cars.filter(c => c.x > G.camX - 120 && c.x < G.camX + W + 120);
  // runaway carts
  for (const ct of G.sc.carts) { ct.x += ct.vx * dt; ct.t += dt; for (const e of G.sc.ents) if (Math.abs(e.x - ct.x) < 10 && Math.abs(e.y - ct.y) < 10 && !['kod', 'fall', 'ko', 'down'].includes(e.st)) { if (e.kind === 'enemy') hitEnt(e, { dmg: 20, kb: 160, launch: 120, big: 1 }, { x: ct.x - 10, dir: 1 }); else { e.st = 'fall'; e.vz = 120; e.z = 1; e.vx = 120; say(e, 'civHit', { force: 1 }); } AU.sfx('brk', 0.6); } if (Math.abs(G.p.x - ct.x) < 10 && Math.abs(G.p.y - ct.y) < 10) { ct.vx = 0; ct.stop = 1; AU.sfx('clang'); say(G.p, null, { text: tr('Carrito detenido. Por las batatas.|Cart stopped. By the calves.'), force: 1 }); } }
  G.sc.carts = G.sc.carts.filter(c => !c.stop && c.t < 20);
  if (G.sc.id === 'castellana') unlockAch('castellana');
  // pigeons
  for (const b of G.sc.birds) {
    b.t += dt;
    if (b.st === 'peck') { if (Math.abs(b.x - G.p.x) < 30 && Math.abs(b.y - G.p.y) < 20) { if (!G.braveDone && chance(0.4) && G.p.st === 'idle') { G.braveDone = 1; b.st = 'brave'; b.t = 0; } else { b.st = 'fly'; b.vz = rr(60, 110); b.vx = (b.x > G.p.x ? 1 : -1) * rr(60, 120); AU.sfx('bird', 0.4); } } }
    else if (b.st === 'brave') { if (b.t > 1.6) { b.st = 'fly'; b.vz = 120; b.vx = 140; AU.sfx('squeak', 0.5); } }
    else if (b.st === 'fly') { b.x += b.vx * dt; b.z += b.vz * dt; if (b.z > 160) { b.st = 'gone'; b.t = 0; } }
    else if (b.st === 'gone' && b.t > 15) { b.st = 'peck'; b.z = 0; b.x += rr(-60, 60); }
  }
}

// ---------- update ----------
function updPlay(dt) {
  if (G.inputLock > 0) { G.inputLock -= dt; IN.p = {}; }
  const sc = G.sc, p = G.p;
  G.t += dt; G.day = (G.day + dt / 420) % 1; G.seeCD -= dt; G.argueCD -= dt;
  if (G.comboT > 0) { G.comboT -= dt; if (G.comboT <= 0) G.combo = 0; }
  G.meter = Math.min(100, G.meter + dt * 3);
  if (G.bassT > 0) { G.bassT -= dt; if (G.bassT <= 0) G.bassSolo = 0; }
  if (G.shoulderBird > 0) { G.shoulderBird -= dt; if (p.st !== 'idle') G.shoulderBird = 0; }
  if (G.gymSign > 0) G.gymSign -= dt;
  if (G.talk) { const tk = G.talk; tk.t += dt; if (tk.t > tk.dur) nextTalk(); else if (tk.t > 0.25 && inPressAny('punch', 'act', 'start', 'jump', 'kick')) { nextTalk(); IN.p = {}; } }
  updPlayer(p, dt);
  if (G.carry) G.carry.coffee = Math.min(100, G.carry.coffee);
  for (const e of sc.ents) { if (e.dead) continue; if (e.kind === 'enemy') updEnemy(e, dt); else updNPC(e, dt); }
  sc.ents = sc.ents.filter(e => !e.dead);
  autoPickups(p);
  for (const pk of sc.picks) { pk.t += dt; if (pk.z > 0 || pk.vz > 0) { pk.z += pk.vz * dt; pk.vz -= GRAV * dt; if (pk.z <= 0) { pk.z = 0; pk.vz = pk.vz < -100 ? -pk.vz * 0.3 : 0; } } }
  // projectiles
  for (const pj of sc.proj) {
    pj.t += dt; pj.x += pj.vx * dt;
    if (pj.back && pj.t > 0.35) { const dx = p.x - pj.x; pj.vx = Math.sign(dx) * 280; if (Math.abs(dx) < 10) { pj.done = 1; if (!p.weapon) { p.weapon = pj.id; p.wdur = pj.dur; AU.sfx('pickup'); } else dropItem(pj.id, p.x, p.y); } }
    const A = weaponAtk(pj.id);
    for (const e of sc.ents) if ((e.kind === 'enemy' || e.kind === 'npc') && !pj.hit.has(e.id) && Math.abs(e.x - pj.x) < 12 && Math.abs(e.y - pj.y) < 10 && !['kod', 'ko'].includes(e.st)) { pj.hit.add(e.id); hitEnt(e, A, { x: pj.x - Math.sign(pj.vx) * 5, dir: Math.sign(pj.vx) }); AU.sfx(WEAPONS[pj.id].sfx); G.freeze = 0.05; G.shake = 3; if (!pj.back) { pj.done = 1; if (pj.dur > 1) sc.picks.push({ id: pj.id, x: pj.x, y: pj.y, z: 20, vz: 80, t: 0, dur: pj.dur - 1 }); } }
    for (const pr of sc.props) if (!pr.dead && !pj.hit.has('p' + pr.id) && Math.abs(pr.x - pj.x) < 10 && Math.abs(pr.y - pj.y) < 10) { pj.hit.add('p' + pr.id); hitProp(pr, A, p); }
    if (!pj.back && pj.t > 0.8) { pj.done = 1; sc.picks.push({ id: pj.id, x: pj.x, y: pj.y, z: 25, vz: 40, t: 0, dur: pj.dur }); }
    if (pj.x < 0 || pj.x > sc.w) { pj.done = 1; }
  }
  sc.proj = sc.proj.filter(pj => !pj.done);
  // props
  for (const pr of sc.props) { if (pr.flash > 0) pr.flash -= dt; if (pr.shk > 0) pr.shk -= dt; if (pr.kind === 'mannequin' && !pr.fallen && Math.abs(pr.x - p.x) < 14 && Math.abs(pr.y - p.y) < 20) { pr.fallen = 1; AU.sfx('brk', 0.4); addFloat(pr.x, pr.y - 40, tr(L.mannequin[0]), '#ffd0e0'); } }
  sc.props = sc.props.filter(pr => !pr.dead);
  for (const m of sc.ents) if (m.dog) { const ox = m.dogX; m.dogX = m.dogX == null ? m.x : lerp(m.dogX, m.x + m.dir * 14, Math.min(1, dt * 3)); m.dogOdo = (m.dogOdo || 0) + (ox == null ? 0 : Math.abs(m.dogX - ox)); }   // dogOdo: distance the dog walked (gait sync)
  tickEvents(dt); missionTick(dt);
  // particles / floats / bubbles
  juiceUpdate(dt);
  for (const q of G.parts) { q.t += dt; q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; if (q.grav) { q.vz -= GRAV * dt; if (q.z < 0) { q.z = 0; q.vz = -q.vz * 0.3; q.vx *= 0.6; } } }
  G.parts = G.parts.filter(q => q.t < q.life);
  for (const f of G.floats) f.t += dt; G.floats = G.floats.filter(f => f.t < 1);
  for (const b of G.bubbles) b.t += dt; G.bubbles = G.bubbles.filter(b => b.t < b.dur && !b.e.dead);
  if (G.ann) { G.ann.t += dt; if (G.ann.t > 1.8) G.ann = null; }
  if (G.achQ.length) { G.achQ[0].t += dt; if (G.achQ[0].t > 3) G.achQ.shift(); }
  // district banner
  if (sc.outdoor && sc.exits) for (const ex of sc.exits) if (!G.fadeTo && !G.talk && ((ex.x < sc.w / 2 && p.x < ex.x + 4) || (ex.x > sc.w / 2 && p.x > ex.x - 4))) enterScene(ex.to);
  if (sc.id === 'street') { const d = districtAt(p.x); if (G.curDist !== d.id) { G.curDist = d.id; G.distName = T('district_' + d.id); G.distT = 2.5; } }
  if (G.distT > 0) G.distT -= dt;
  // camera
  const tx = clamp(p.x - W / 2 + p.dir * 24, 0, sc.w - W); G.camX = lerp(G.camX, tx, Math.min(1, dt * 5)); G.camX = clamp(G.camX, 0, sc.w - W);
  G.prompt = G.talk ? null : nearestInteract();
  if (inPress('pause')) openPause();
  if (inPress('map')) { G.mode = 'map'; AU.sfx('blip'); }
  if (Math.floor(G.t * 2) !== Math.floor((G.t - dt) * 2)) updateMusic();
  if (G.ultT > 0) { G.ultT -= dt; if (G.ultT <= 0) unlockAch('demasiada'); }
  if (G.foodBuff > 0) G.foodBuff -= dt; if (G.stingerT > 0) G.stingerT -= dt; if (G.victoryT > 0) G.victoryT -= dt; if (G.impact) { G.impact.t += dt; if (G.impact.t > 0.18) G.impact = null; }
  if (G.bigShadow > 0) G.bigShadow -= dt; else if (p.st === 'idle' && chance(dt * 0.01)) { G.bigShadow = 3; }
  G.saveT = (G.saveT || 0) + dt; if (G.saveT > 15) { G.saveT = 0; saveWorld(); }
  if (G.zoomPulse > 0) { G.zoomPulse -= dt; G.zoom = 1 + 0.28 * Math.min(1, G.zoomPulse * 3); G.zoomAt = [p.x - G.camX, p.y - 32]; } else if (G.zoom > 1 && G.mode === 'play') G.zoom = 1;
}

// ---------- rendering ----------
const SS = 2; // backbuffer supersampling: logic stays 384x216, art can be drawn at 2x detail
const [GC, G0] = mkCanvas(W * SS, H * SS); let g = G0;   // g = current draw target (the backbuffer, or the night foreground layer)
const [FGC, FGX] = mkCanvas(W * SS, H * SS);   // NIGHT-001: night foreground layer (sprites, props, cars), tinted on its own
let LID = 0;
let D, CV;
function rPose(p) {
  const o = {}, run = p.st === 'run', s = Math.sin(p.t * (run ? 17 : 11)), wq = Math.floor(p.t * 10) % 2;
  o.t = wq * 0.1; o.ex = 'smirk';
  if (p.st === 'walk' || run) { o.lf = Math.round(s * 3); o.lb = -o.lf; o.lfl = s > 0.5 ? 1 : 0; o.lbl = s < -0.5 ? 1 : 0; o.bob = Math.abs(s) > 0.6 ? 0 : 1; o.bel = Math.abs(s) > 0.6 ? 1 : 0; o.lean = run ? 3 : 1;
    if (run) { o.armF = s > 0 ? 'guard' : 'back'; o.armB = s > 0 ? 'back' : 'guard'; o.ex = 'serious'; } else { o.armF = 'down'; o.armB = 'down'; } if (G.carry) { o.armF = 'watch'; o.ex = 'serious'; } }
  else if (p.st === 'jump') { o.lf = 2; o.lfl = 4; o.lb = -2; o.lbl = 2; o.armF = 'guard'; o.armB = 'up'; o.bel = p.vz > 0 ? 0 : 2; }
  else if (p.st === 'atk') {
    const a = p.atk, A = a.A, act = a.t >= A.a[0] && a.t <= A.a[1], pre = a.t < A.a[0], q = Math.floor(a.t * 12) % 2;
    switch (A.pose) {
      case 'punch': o.armF = act ? 'punch' : 'guard'; o.lean = act ? 2 : pre ? -1 : 1; o.armB = 'guard'; o.lf = 2; o.lb = -2; o.ex = act ? 'shout' : 'serious'; o.bel = act ? 1 : 0; break;
      case 'punch2': o.armF = act ? 'punch' : 'back'; o.lean = act ? 3 : -1; o.chest = 1; o.lf = 3; o.lb = -1; o.ex = 'shout'; o.bel = 1; break;
      case 'slap': o.armF = pre ? 'back' : act ? 'slap' : 'guard'; o.lean = act ? 3 : -2; o.lf = 2; o.lb = -2; o.ex = act ? 'shout' : 'serious'; o.bel = act ? 2 : 0; break;
      case 'kick': o.kick = act ? 1 : 0; o.lfl = pre ? 3 : 0; o.lean = act ? -2 : 0; o.armF = 'guard'; o.armB = 'back'; o.cf = act ? 2 : 0; o.ex = 'serious'; o.bel = act ? 2 : 0; break;
      case 'kickhi': o.kick = act ? 2 : 0; o.lean = act ? -3 : 0; o.armF = 'back'; o.armB = 'guard'; o.cf = 2; o.ex = 'shout'; o.bel = 2; break;
      case 'upper': o.armF = pre ? 'guard' : 'up'; o.bob = pre ? 2 : -1; o.lean = act ? 1 : 0; o.lfl = act ? 1 : 0; o.ex = 'shout'; break;
      case 'mandarria': o.armF = pre ? 'up' : 'punch'; o.armB = pre ? 'up' : 'guard'; o.bob = pre ? -1 : 2; o.lean = pre ? -1 : 3; o.ex = 'shout'; o.bel = pre ? 0 : 3; break;
      case 'jkick': o.kick = 1; o.armF = 'back'; o.armB = 'guard'; o.lb = -3; o.lbl = 4; o.cf = 2; o.ex = 'shout'; o.bel = 2; break;
      case 'charge': o.lean = 3; o.chest = 2; o.armF = 'back'; o.armB = 'back'; o.lf = q ? 3 : -3; o.lb = -o.lf; o.ex = 'shout'; break;
      case 'lipazo': if (pre) { o.lean = -2; o.armF = 'back'; o.armB = 'back'; o.bel = 0; o.ex = 'serious'; } else { o.lean = act ? -1 : 0; o.bel = act ? 6 : 2; o.jig = 1; o.armF = 'back'; o.armB = 'back'; o.ex = act ? 'shout' : 'smirk'; o.lf = 3; o.lb = -2; } break;
      case 'barrigazo': o.lean = -1; o.bel = 5; o.jig = q; o.armF = 'back'; o.armB = 'back'; o.lf = q ? 3 : -3; o.lb = -o.lf; o.lfl = q; o.ex = 'shout'; break;
      case 'slam': o.armF = 'up'; o.armB = 'up'; o.bel = 4; o.lf = 3; o.lfl = 5; o.lb = -3; o.lbl = 5; o.ex = 'shout'; break;
      case 'volumen': o.armF = 'flex'; o.armB = 'flex'; o.chest = a.t > 0.5 ? 2 : 1; o.bel = a.t > 0.5 ? 5 : 2; o.jig = q; o.cf = a.t > 0.5 ? 3 : 1; o.ex = a.t > 0.55 ? 'shout' : 'serious'; break;
      case 'spin': o.kick = 1; o.armF = 'guard'; o.armB = 'back'; o.cf = 3; o.ex = 'shout'; o.bel = 2; break;
      case 'quake': o.armF = 'flex'; o.armB = 'flex'; o.cf = a.t > 0.3 ? 2 + q : 1; o.chest = 1; o.bel = 2; o.ex = a.t > 0.45 ? 'shout' : 'serious'; break;
      case 'nacional': if (a.t < 1.5) { o.armF = 'flex'; o.armB = 'flex'; o.cf = 2 + q; o.chest = 2; o.bel = 3; o.glow = 1; o.ex = 'serious'; } else { o.kick = 2; o.cf = 3; o.ex = 'shout'; o.armF = 'back'; o.bel = 2; } break;
      case 'weapon': o.armF = pre ? 'back' : act ? 'swing' : 'hold'; o.lean = act ? 2 : pre ? -1 : 0; o.lf = 2; o.lb = -2; o.ex = act ? 'shout' : 'serious'; o.bel = act ? 1 : 0; break;
    }
  } else {
    o.bob = Math.floor(p.t * 1.6) % 2; o.bel = o.bob; o.armF = p.weapon ? 'hold' : 'down';
    if (G.carry) { o.armF = 'watch'; o.ex = 'serious'; }
    const r = p.react;
    if (r === 'flex') { o.armF = 'flex'; o.armB = 'flex'; o.cf = Math.floor(p.t * 6) % 2 + 1; o.chest = 1; o.bel = 1; }
    else if (r === 'watch') { o.armF = 'watch'; o.ex = 'serious'; }
    else if (r === 'scratch') o.armF = 'chest';
    else if (r === 'scratchb') { o.armF = 'pat'; o.ex = 'serious'; }
    else if (r === 'yawn') { o.ex = 'yawn'; o.armF = 'chest'; }
    else if (r === 'calves') { o.headDown = 1; o.cf = 1; }
    else if (r === 'lookbelly') { o.headDown = 1; o.armF = 'belly'; o.bel = 2; }
    else if (r === 'belly') { o.armF = 'belly'; o.armB = 'belly'; o.ex = 'smirk'; }
    else if (r === 'pat') { o.armF = 'pat'; o.armB = 'belly'; o.ex = 'laugh'; o.bel = wq; o.jig = 1; }
    else if (r === 'breath') { o.chest = 1 + wq; o.bel = 2 + wq * 2; o.ex = 'serious'; }
    else if (r === 'laugh') { o.ex = 'laugh'; o.armF = 'belly'; o.jig = 1; o.bel = wq; }
    else if (r === 'stare') o.ex = 'serious';
    else if (r === 'stretch') { o.armF = 'up'; o.armB = 'up'; o.chest = 1; o.bel = 2; }
    else if (r === 'salsa') { const k = Math.floor(p.t * 5) % 4; o.lf = [2, 0, -2, 0][k]; o.lb = -o.lf; o.lfl = k % 2; o.armF = k < 2 ? 'guard' : 'up'; o.armB = k < 2 ? 'up' : 'guard'; o.bob = k % 2; o.bel = k % 2 ? 2 : 0; o.ex = 'laugh'; }
  }
  if (p.landT > 0) { o.bob = (o.bob || 0) + 2; o.bel = 3; o.jig = 1; }
  if (p.jigT > 0) { o.bel = (o.bel || 0) + (wq ? 2 : 0); o.jig = 1; if (!p.react && p.st === 'idle') o.ex = 'sad'; }
  return o;
}
const HANDS = { hold: [16, -37, -1.0], back: [-10, -39, -2.4], swing: [20, -37, 0.45], punch: [22, -39, 0], up: [5, -56, -1.57], guard: [17, -37, -0.6], down: [3, -22, 1.3], flex: [12, -56, -1.57], watch: [6, -36, -0.3], chest: [10, -34, 0.8], slap: [20, -40, 0], belly: [18, -29, 0.6], pat: [18, -29, 0.6] };
function hPose(e) {
  const o = { t: (Math.floor(e.t * 20) % 2) / 20 }, s = Math.sin(e.t * (e.st === 'flee' || e.st === 'scared' ? 18 : 10) * (e.look.gait || 1)), L = e.look, en = e.kind === 'enemy';
  const walk = () => { o.lf = Math.round(s * 2); o.lb = -o.lf; o.lfl = s > 0.6 ? 1 : 0; o.lbl = s < -0.6 ? 1 : 0; o.bob = Math.abs(s) > 0.7 ? 0 : 1; };
  switch (e.st) {
    case 'approach': case 'walk': case 'circle': case 'bidle': if (e.moving || e.st === 'walk') walk(); o.armF = en ? 'guard' : (e.phone ? 'phone' : 'down'); o.armB = en ? 'guard' : 'down'; break;
    case 'idle': if (e.moving) walk(); else o.bob = Math.floor(e.t * 1.4) % 2; if (e.role === 'staff' || e.talk) o.armF = Math.floor(e.t * 0.7) % 3 === 0 ? 'guard' : 'down'; if (e.phoneIdle) o.armF = 'phone'; break;
    case 'windup': o.armF = 'back'; o.lean = -1; o.shout = 1; break;
    case 'strike': o.armF = 'punch'; o.lean = 2; o.lf = 2; break;
    case 'ouch': o.armF = 'shake'; o.scared = 1; o.shout = 1; o.lean = -1; break;
    case 'hurt': case 'stagger': o.lean = -2; o.shout = 1; o.armF = 'up'; o.scared = 1; break;
    case 'flex': o.armF = 'flex'; o.armB = 'flex'; o.shout = 1; break;
    case 'fall': case 'ko': case 'down': case 'kod': o.lying = 1; break;
    case 'getup': case 'dismount': o.squat = 3; o.armF = 'down'; break;
    case 'dizzy': o.ko = 1; o.lean = Math.round(Math.sin(e.t * 6) * 1.5); break;
    case 'surrender': o.armF = 'raise'; o.armB = 'raise'; o.scared = 1; o.shout = 1; break;
    case 'flee': case 'scared': walk(); o.armF = 'up'; o.armB = 'up'; o.scared = 1; o.shout = 1; break;
    case 'dance': { const k = Math.floor(e.t * 5 + e.id) % 4; o.lf = [2, 0, -2, 0][k]; o.lb = -o.lf; o.armF = k < 2 ? 'up' : 'guard'; o.armB = k < 2 ? 'guard' : 'up'; o.bob = k % 2; break; }
    case 'ride': case 'rideaway': o.squat = 6; o.armF = 'grab'; break;
    case 'charge': walk(); o.lean = 3; o.armF = 'back'; o.armB = 'back'; o.shout = 1; break;
    case 'slam': o.armF = e.stT < 0.7 ? 'raise' : 'punch'; o.armB = e.stT < 0.7 ? 'raise' : 'down'; o.squat = e.stT > 0.7 ? 3 : 0; o.shout = 1; break;
    case 'nego': o.armF = 'guard'; o.scared = 1; break;
  }
  if (G.talk && G.talk.lines[G.talk.i] && G.talk.lines[G.talk.i][0] === e) { o.armF = Math.floor(e.t * 4) % 2 ? 'guard' : 'down'; o.shout = Math.floor(e.t * 8) % 2; }
  return o;
}
function headH(e) { if (e.kind === 'ricardo') return sheetFor('ricardo') ? 66 : 58; const sh = sheetHeight(e); if (sh) return sh + 4; const L = e.look; return Math.round((L.lH + L.tH + L.hH) * procScale(e)) + 4; }
function drawShadow(x, y, z, w) { const s = Math.max(0.4, 1 - z / 120); g.fillStyle = 'rgba(0,0,0,0.28)'; g.fillRect(Math.round(x - w * s), Math.round(y - 1), Math.round(w * 2 * s), 3); g.fillRect(Math.round(x - w * s + 2), Math.round(y - 2), Math.round(w * 2 * s - 4), 1); }
function drawEntity(e) {
  const x = Math.round(e.x - G.camX) + juiceOffset(e), y = Math.round(e.y - e.z);
  if (x < -60 || x > W + 60) return;
  drawShadow(x, e.y, e.z, e.kind === 'ricardo' ? (G.bigShadow ? 22 : 14) : e.boss ? 15 : 8);
  if (e.mount && (e.st === 'ride' || e.st === 'rideaway' || e.boss)) drawMoto(g, x, e.y, e.dir, e.mount, 0, e.x);
  const fl = e.flash > 0 && Math.floor(e.flash * 40) % 2 === 0, yy = y + (e.st === 'ride' || e.st === 'rideaway' ? -6 : 0);
  e._hand = null; e._an = null; const fromSheet = drawFromSheet(e, x, yy, fl);
  if (fromSheet) { if (e.kind === 'ricardo') e._o = rPose(e); }
  else if (e.kind === 'ricardo') { const o = rPose(e); blitSprite(g, ricardoSprite(o), x, yy, e.dir, false); e._o = o; }
  else { const L = e.look; if (!L.__id) L.__id = ++LID; const ly = ['kod', 'ko', 'fall', 'down'].includes(e.st); const o = ly ? null : hPose(e), k = procScale(e);
    if (k !== 1) { g.save(); g.translate(x, yy); g.scale(k, k); g.translate(-x, -yy); }   // render-only evaluation scale (manifest procScale); position, collision and hitboxes unchanged
    blitSprite(g, sprite('H' + L.__id + (ly ? 'L' : JSON.stringify(o)), c => ly ? drawLying(c, L, {}) : drawHuman(c, L, o)), x, yy, e.dir, fl); if (k !== 1) g.restore(); }
  g.save(); g.translate(x, yy); g.scale(e.dir, 1);
  if (e.kind === 'ricardo') {
    const o = e._o;
    if (e.weapon) { const h = e._hand || HANDS[o.armF] || HANDS.hold; drawWeapon(g, e.weapon, h[0] + (e._hand ? 0 : o.lean || 0), h[1], h[2]); }
    if (G.carry) { P(g, 5 + (o.lean || 0), -38, 4, 5, '#f8f8f0'); P(g, 5 + (o.lean || 0), -38, 4, 1, '#6a3a1a'); if (G.carry.coffee < 40 && Math.floor(G.t * 6) % 2) P(g, 9, -36, 1, 2, '#6a3a1a'); }
    if (G.shoulderBird > 0) drawBird(g, -2, -38, G.t, 'paloma');
  }
  g.restore();
  if (e.st === 'kod' || e.st === 'dizzy') { const sd = e.kind !== 'ricardo' && sheetFor(sheetKey(e)), kh = sd && sd.kodHead; let hx = e.st === 'dizzy' ? x : x - e.dir * Math.round((e.look.tH + 4) * procScale(e)), hy = e.st === 'dizzy' ? y - headH(e) - 2 : y - Math.round(12 * procScale(e)); if (kh && e.st === 'kod') { hx = x + e.dir * kh[0]; hy = y - kh[1]; } /* sheet art: manifest kodHead [ahead, up] game px */ for (let i = 0; i < 3; i++) { const a = G.t * 5 + i * 2.1; P(g, hx + Math.cos(a) * 7, hy + Math.sin(a) * 2, 2, 2, '#ffe040'); } if (e.st === 'kod' && Math.floor(G.t * 2) % 2) drawText(g, 'Z', hx + 6, hy - 10, '#fff', { ol: '#222' }); }
  if (e.dog) { const dx = Math.round((e.dogX || e.x) - G.camX); if (!drawDogSheet(e, dx, e.y + 4)) drawDog(g, dx, e.y + 4, e.dir, G.t, e.dog); }
  if (e.giver && missionAvail(e.giver) && Math.floor(G.t * 3) % 2) drawText(g, '!', x, y - headH(e) - 10, '#ffe040', { ol: '#000' });
  if (e.kind === 'enemy' && !e.boss && e.hp < e.maxhp && !e.counted && e.st !== 'flee') { P(g, x - 8, y - headH(e) - 5, 16, 2, '#400'); P(g, x - 8, y - headH(e) - 5, Math.max(0, Math.round(16 * e.hp / e.maxhp)), 2, '#f44'); }
}
// Render-only scale evaluation (HQ Sync V5.5 item 4): manifest "procScale": {"npc": k, "enemy": k, "props": k, "scenes": "illustrated" | [scene ids]}.
// Scales the DRAWING of procedural humans (no sheet) and props about their ground anchor; x/y, collision, hit and interaction
// boxes are untouched. Absent (all builds so far) = 1 = exactly the old drawing.
function illustratedScene(sc) { return ((AM().backgrounds || {})[sc.id] || []).length > 0; }
function procScaleKind(kind) { const S = AM().procScale; if (!S || !G.sc) return 1; const k = +S[kind] || 1; if (k === 1) return 1;
  const sc = S.scenes || 'illustrated'; if (sc === 'illustrated' ? !illustratedScene(G.sc) : !(sc.indexOf && sc.indexOf(G.sc.id) >= 0)) return 1; return k; }
function procScale(e) { return e.kind === 'ricardo' || sheetFor(sheetKey(e)) ? 1 : procScaleKind(e.kind === 'enemy' ? (e.boss ? 'boss' : 'enemy') : 'npc'); }
function drawProp(pr) {
  const x = Math.round(pr.x - G.camX + (pr.shk > 0 ? Math.round(Math.sin(G.t * 80)) : 0)), y = Math.round(pr.y), k = procScaleKind('props');
  if (x < -40 * k || x > W + 40 * k) return;
  drawShadow(x, y, 0, Math.round((pr.w + 1) * k));
  g.save(); g.translate(x, y); if (k !== 1) g.scale(k, k); FLASH = pr.flash > 0; const dmg = pr.hp < PROPS[pr.kind].hp * 0.5; if (!drawPropSheet(g, pr, dmg, FLASH)) PROPS[pr.kind].draw.call(pr, g, dmg, pr); FLASH = false; g.restore();
  if (pr.secret && Math.floor(G.t * 2) % 3 === 0) P(g, x + 4, y - 16, 1, 1, '#fff');
}
function drawPick(pk) {
  const x = Math.round(pk.x - G.camX), y = Math.round(pk.y - pk.z); if (x < -20 || x > W + 20) return;
  drawShadow(x, pk.y, pk.z, 5);
  const bob = Math.round(Math.sin(pk.t * 4));
  if (WEAPONS[pk.id]) { drawWeapon(g, pk.id, x - 8, y - 3, 0, true); if (Math.floor(pk.t * 3) % 4 === 0) P(g, x - 2, y - 7, 1, 3, '#fff'), P(g, x - 3, y - 6, 3, 1, '#fff'); }
  else if (pk.id === 'f_cachito') { P(g, x - 4, y - 5 + bob, 8, 4, '#e8a848'); P(g, x - 3, y - 6 + bob, 6, 1, '#f0c070'); }
  else if (pk.id === 'f_empanada') { P(g, x - 4, y - 5 + bob, 8, 4, '#e8b040'); P(g, x - 4, y - 2 + bob, 8, 1, '#b07020'); }
  else if (pk.id === 'f_malta') { P(g, x - 2, y - 10 + bob, 4, 9, '#3a1a0a'); P(g, x - 2, y - 7 + bob, 4, 3, '#e8c040'); P(g, x - 1, y - 12 + bob, 2, 2, '#ccc'); }
  else if (pk.id.startsWith('c_')) { P(g, x - 5, y - 8 + bob, 10, 7, '#222'); P(g, x - 4, y - 7 + bob, 8, 3, '#e070e0'); P(g, x - 3, y - 4 + bob, 2, 2, '#888'); P(g, x + 1, y - 4 + bob, 2, 2, '#888'); }
  else if (pk.id === 'm_caja') { P(g, x - 6, y - 9 + bob, 12, 9, '#e8d8a0'); drawText(g, 'T', x - 2, y - 8 + bob, '#c03020'); }
  else if (pk.id === 'm_susy') { P(g, x - 5, y - 5 + bob, 10, 4, '#e8c838'); P(g, x - 5, y - 4 + bob, 10, 1, '#c02020'); }
}
function drawSkyAndBack(sc) {
  if (!sc.outdoor) { if (!drawLayersById(sc.id, 'room')) g.drawImage(sc.bg, Math.round(G.camX), 0, W, H, 0, 0, W, H); if (sc.live) sc.live(); drawExtraLayers(sc.id, false); return; }
  const [top, bot] = skyCols(G.day), nt = nightness(G.day);
  // fully illustrated screen (district art covers every column): skip the hidden procedural sky / Ávila / skyline / street draws
  const covered = coversScreen(illustratedSpans(sc.id)); if (covered) return drawStreetRest(nt, top, true);
  if (drawLayersById(sc.id, 'sky')) return drawStreetRest(nt, top);
  const gr = g.createLinearGradient(0, 0, 0, 130); gr.addColorStop(0, G.rain > 0 ? mix(top, '#606878', 0.6) : top); gr.addColorStop(1, G.rain > 0 ? mix(bot, '#8890a0', 0.6) : bot); g.fillStyle = gr; g.fillRect(0, 0, W, 132);
  if (nt > 0.3) { const r = srand(9); g.fillStyle = `rgba(255,255,255,${nt * 0.8})`; for (let i = 0; i < 50; i++) { const sx = (r() * W * 2 - G.camX * 0.02) % W; g.fillRect(Math.round((sx + W) % W), Math.round(r() * 80), 1, 1); } }
  drawStreetRest(nt, top);
}
function drawStreetRest(nt, top, hidden) {
  const sc = G.sc, sid = sc.id, pc = G.camX + (sc.pOff || 0);
  const k = ((G.day - 0.22) / 0.62); if (hidden) { /* sun / moon behind the art */ } else if (!bgLayers(sid).some(L => L.id === 'sky') && k > 0 && k < 1) { const sx = 30 + k * (W - 60), sy = 100 - Math.sin(k * Math.PI) * 80; g.fillStyle = '#fff4c0'; g.fillRect(sx - 5, sy - 5, 10, 10); g.fillRect(sx - 7, sy - 3, 14, 6); g.fillRect(sx - 3, sy - 7, 6, 14); }
  else { const k2 = ((G.day + 0.16) % 1) / 0.38; const mx = 40 + k2 * (W - 80), my = 90 - Math.sin(k2 * Math.PI) * 60; g.fillStyle = '#f0f0e0'; g.fillRect(mx - 4, my - 4, 8, 8); g.fillStyle = top; g.fillRect(mx - 1, my - 5, 6, 7); }
  if (!hidden && !drawLayersById(sid, 'clouds')) for (const c of G.clouds) { const cx = Math.round(((c.x - G.camX * 0.04 + G.t * c.s) % (W + 80) + W + 80) % (W + 80) - 40); g.fillStyle = G.rain > 0 ? '#8a90a0' : nt > 0.5 ? '#3a4060' : '#ffffff'; g.fillRect(cx, c.y, c.w, 5); g.fillRect(cx + 4, c.y - 3, c.w - 10, 3); g.fillRect(cx + c.w * 0.3, c.y - 6, c.w * 0.35, 3); }
  if (G.flock) { G.flock.t += 1 / 60; G.flock.x += 1.2; if (!hidden) for (let i = 0; i < 6; i++) drawBird(g, G.flock.x - G.camX + i * 14 - (i % 2) * 6, 40 + (i % 3) * 8 + Math.sin(G.flock.t * 3 + i) * 3, G.t + i * 0.3, 'guaca'); if (G.flock.x - G.camX > W + 100) G.flock = null; }
  if (!hidden && !drawLayersById(sid, 'avila')) { g.drawImage(AVILA_FAR, Math.round(pc * 0.04), 0, W, 130, 0, -4, W, 130); g.drawImage(AVILA, Math.round(pc * 0.08), 0, W, 130, 0, 6, W, 130); }
  if (!hidden) {   g.fillStyle = nt > 0.5 ? 'rgba(120,130,170,0.18)' : 'rgba(255,255,255,0.35)'; for (let i = 0; i < 7; i++) { const cx = Math.round(((i * 97 + G.t * 4 - G.camX * 0.06) % (W + 120) + W + 120) % (W + 120) - 60); g.fillRect(cx, 58 + (i % 3) * 6, 46 + (i % 2) * 20, 4); g.fillRect(cx + 8, 55 + (i % 3) * 6, 28, 3); } }
  if (!hidden && !drawLayersById(sid, 'skyline')) g.drawImage(SKYLINE, Math.round(pc * 0.3), 0, W, BASE, 0, 0, W, BASE);
  if (!hidden && !drawLayersById(sid, 'street')) g.drawImage(sc.cv, Math.round(G.camX), 0, W, H, 0, 0, W, H);
  if (sid !== 'street') { drawExtraLayers(sid, false); return; }
  drawExtraLayers(sid, false);
  // animated fountain in Plaza Francia
  const fx0 = 2844 - G.camX; if (fx0 < W && fx0 > -460) { for (let i = 0; i < 12; i++) { const jx = Math.round(fx0 + 20 + i * 38), h = 10 + Math.round(Math.sin(G.t * 3 + i) * 4); for (let k = 0; k < h; k++) { g.fillStyle = k % 3 ? '#c8ecff' : '#ffffff'; g.fillRect(jx, BASE - 4 - k, 1, 1); } g.fillStyle = '#e8f8ff'; g.fillRect(jx - 2, BASE - 4 - h, 5, 1); } g.fillStyle = 'rgba(255,255,255,0.5)'; for (let i = 0; i < 20; i++) g.fillRect(Math.round(fx0 + 4 + ((i * 53 + G.t * 20) % 450)), BASE - 12 + (i % 3) * 3, 3, 1); }
  // gym sign gag
  const gx = 1512 - G.camX; if (gx > -150 && gx < W && (Math.abs(G.p.x - 1582) < 70 || G.gymSign > 0)) { P(g, gx, BASE - 40, 140, 11, '#ffe040'); drawText(g, tr('RICARDO, ¿CUÁL ES TU SECRETO?|RICARDO, WHAT\'S YOUR SECRET?'), gx + 70, BASE - 38, '#e02020', { align: 'c' }); }
}
function drawRoadFront(sc) {
  if (!sc.outdoor) return;
  for (const c of G.cars) drawCar(g, c.x - G.camX, c.laneY || 216, c.dir, c.col, c.kind, c.odo || 0);
}
// EXPERIMENTAL ambient traffic additions (motorcycles, bicycles): manifest traffic = { enabled, extra: [{ kind, weight, speed: [min, max], laneY }] };
// only kinds with an illustrated sheet ever spawn (there is no procedural bicycle); each replaces a regular spawn with probability weight.
// Absent / disabled = traffic exactly as before.
function trafficExtra(c) {
  const T = AM().traffic; if (!T || !T.extra || !T.enabled) return;
  for (const x of T.extra) if (vehicleSheet(x.kind) && Math.random() < (x.weight || 0)) { c.kind = x.kind; c.quiet = 1; if (x.speed) c.spd = G.jam > 0 ? Math.min(c.spd, x.speed[0]) : rr(x.speed[0], x.speed[1]); if (x.laneY) c.laneY = x.laneY; return; }
}
// parked vehicles from data (manifest parked = [{ scene, kind, x, y, dir, col }]), depth-sorted with the actors
function parkedList(sc) { return ((AM().parked) || []).filter(v => v.scene === sc.id && vehicleSheet(v.kind, v.col)); }
// ambient resting dogs (manifest "dogs": [{scene, x, y, dir, key}]): presentation only — no entity, no AI, no hitbox, no sound; skipped without the sheet
// (keys ending in _v7 only while V7 art is active). Plays rest (fallback stand / idle), depth-sorted with the actors.
function restDogList(sc) { const C = AM().characters || {}; return ((AM().dogs) || []).filter(v => v.scene === sc.id && C[v.key] && (!/_v7$/.test(v.key) || G.artKey)); }
function drawRestDog(v, i) { const x = Math.round(v.x - G.camX); if (x < -60 || x > W + 60) return; const d = sheetFor(v.key); if (!d) return; const name = ['rest', 'stand', 'idle'].find(n => d.anims[n]); if (!name) return;
  drawShadow(x, v.y, 0, 9); const f = animFrame(d, name, G.t + (i || 0) * 0.53, null); v._an = name; v._drawn = G.t; drawSheetFrame(g, d, f, x, v.y, v.dir || 1, false); }
function drawParked(v) { const x = v.x - G.camX; if (x < -80 || x > W + 80) return; if (v.kind === 'moto') drawMoto(g, x, v.y, v.dir || 1, v.col || '#c02020', 0, 0); else drawCar(g, x, v.y, v.dir || 1, v.col, v.kind, 0); }
function drawWeather(sc) {
  // at night the rain is drawn over the already-tinted frame, so its colours carry the same night tint (identical result to tinting after)
  const nt = sc.outdoor ? nightness(G.day) : 0, nc = c => { let r = nt > 0.02 ? mix(c, '#0e123c', 0.5 * nt) : c; if (nt > 0.02 && G.outage > 0) r = mix(r, '#00000a', 0.35 * nt); return r; };
  if (sc.outdoor && G.rain > 0) { g.globalAlpha = 0.18; g.fillStyle = nc('#283250'); g.fillRect(0, 0, W, H); g.globalAlpha = 0.6; g.fillStyle = nc('#c8dcff'); for (let i = 0; i < 90; i++) { const x = (i * 37 + G.t * 300 * (1 + (i % 3) * 0.2)) % (W + 40) - 20, y = (i * 61 + G.t * 520) % H; g.fillRect(Math.round(x), Math.round(y), 1, 5); } g.globalAlpha = 1; }
}
// Night rendering (NIGHT-001). Three separate parts, composited in this order:
//  1. ambient night tint (and power-outage darkness) over the BACKGROUND only (nightTint on the backbuffer);
//  2. background emissive light (lit windows, Avila / skyline lights, street glow) added on top of the tinted background,
//     untinted, registered with the same world offsets as the layers it lights (Avila 0.08, skyline 0.3, street 1:1, + the
//     scene's pOff) and clipped off illustrated district spans (their art has no light map);
//  3. the foreground (birds, motos, carts, props, characters, pickups, projectiles, particles, front layers, cars) is drawn
//     into its own layer, given the same ambient tint where it is opaque (source-atop), then composited over the lit
//     background — background lights can never shine through a sprite. Intentional foreground lighting (car headlight
//     beams) is added afterwards; rain is drawn with night-tinted colours; bubbles / HUD stay untinted, as before.
function nightTint(c, nt) {   // one fill = the ambient tint, then (outage) the extra darkness, composed exactly
  const a1 = 0.5 * nt, a2 = G.outage > 0 ? 0.35 * nt : 0, a = 1 - (1 - a1) * (1 - a2), k = v => Math.round((v[0] * a1 * (1 - a2) + v[1] * a2) / a);
  c.fillStyle = `rgba(${k([14, 0])},${k([18, 0])},${k([60, 10])},${a})`; c.fillRect(0, 0, W, H);
}
// background emissive lights are on screen (procedural spans, night, power on): only then is the separate foreground layer needed
function nightLightsVisible(sc, nt) { return sc.outdoor && nt > 0.02 && !G.outage && !coversScreen(illustratedSpans(sc.id)); }
function drawNightEmissive(sc) {
  if (!sc.outdoor || G.noEmissive) return; const nt = nightness(G.day); if (nt <= 0.02 || G.outage > 0) return;
  const cov = illustratedSpans(sc.id); if (coversScreen(cov)) return;   // whole screen is illustrated art: nothing to light
  const pc = G.camX + (sc.pOff || 0);
  g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = nt;
  if (cov.length) { g.beginPath(); let x = 0; for (const [a, b] of cov.sort((u, v) => u[0] - v[0])) { if (a > x) g.rect(x, 0, a - x, H); x = Math.max(x, b); } if (x < W) g.rect(x, 0, W - x, H); g.clip(); }
  g.drawImage(AVILA_N, Math.round(pc * 0.08), 0, W, 130, 0, 6, W, 130); g.drawImage(SKYLINE_N, Math.round(pc * 0.3), 0, W, BASE, 0, 0, W, BASE); g.drawImage(sc.cvN, Math.round(G.camX), 0, W, H, 0, 0, W, H);
  g.restore();
}
function beginNightForeground() { g = FGX; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W * SS, H * SS); g.setTransform(SS, 0, 0, SS, 0, 0); g.imageSmoothingEnabled = false; }
function endNightForeground(nt) {
  g = G0; FGX.save(); FGX.globalCompositeOperation = 'source-atop'; nightTint(FGX, nt); FGX.restore();
  G0.drawImage(FGC, 0, 0, W * SS, H * SS, 0, 0, W, H);
}
function drawHeadlights(sc, nt) {   // intentional foreground lighting
  if (G.outage > 0) return; g.globalAlpha = nt; g.globalCompositeOperation = 'lighter';
  for (const c of G.cars) { const bm = vehicleBeam(c.kind, c.col); if (bm && bm[2] === 0) continue; const [dx, by, len] = bm || [22, 200, 30], x = c.x - G.camX + c.dir * dx; g.fillStyle = 'rgba(255,240,180,0.25)'; g.fillRect(Math.round(x), by, c.dir * len, 10); }
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
  for (const c of G.cars) drawVehicleLights(g, c.kind, c.x - G.camX, c.laneY || 216, c.dir, c.col, c.odo, nt);   // illustrated lamp cells, untinted
}
function drawParts() {
  for (const q of G.parts) {
    const x = Math.round(q.x - G.camX), y = Math.round(q.y - q.z), a = 1 - q.t / q.life;
    if (q.type === 'flash') { g.fillStyle = `rgba(255,255,255,${a})`; const s = Math.round(q.sz * (1 + q.t * 8)); g.fillRect(x - s / 2, y - 1, s, 3); g.fillRect(x - 1, y - s / 2, 3, s); continue; }
    if (q.type === 'ring') { const r = q.sz * (q.t / q.life); g.fillStyle = `rgba(255,255,230,${a})`; for (let i = 0; i < 40; i++) { const an = i / 40 * Math.PI * 2; g.fillRect(Math.round(x + Math.cos(an) * r), Math.round(q.y + Math.sin(an) * r * 0.3), 2, 1); } continue; }
    if (q.type && juiceDrawPart(q, x, y, a)) continue;
    g.fillStyle = q.col; g.fillRect(x, y, q.sz, q.sz);
  }
}
function drawBubble(b) {
  const e = b.e; let x = Math.round(e.x - G.camX), y = Math.round(e.y - e.z - headH(e) - 4);
  const w = b.w, h = b.h, bx = b.rx, by = b.ry;
  const bc = e.kind === 'ricardo' ? '#e0a020' : e.kind === 'enemy' ? '#c02020' : '#305080';
  P(g, bx - 1, by, w + 2, h, bc); P(g, bx, by - 1, w, h + 2, bc); P(g, bx, by, w, h, '#ffffff');
  if (x > bx + 2 && x < bx + w - 2) { P(g, x - 2, by + h, 5, 1, bc); P(g, x - 1, by + h, 3, 2, '#fff'); P(g, x - 2, by + h + 1, 1, 2, bc); P(g, x + 2, by + h + 1, 1, 1, bc); P(g, x - 1, by + h + 2, 2, 1, bc); }
  b.lines.forEach((l, i) => drawText(g, l, bx + 4, by + 3 + i * 10, '#141414'));
  if (b.talk && Math.floor(G.t * 3) % 2) P(g, bx + w - 5, by + h - 4, 3, 2, bc);
}
function hudBox(x, y, w, h) { g.fillStyle = 'rgba(10,12,30,0.72)'; g.fillRect(x, y, w, h); g.fillStyle = 'rgba(255,255,255,0.15)'; g.fillRect(x, y, w, 1); }
function drawHUD() {
  const p = G.p, sc = G.sc;
  hudBox(2, 2, 150, 36); P(g, 3, 3, 34, 34, '#3a2a5a'); P(g, 3, 3, 34, 1, '#6a5a9a');
  if (!drawPortraitAsset(g, 3, 3, portraitEx(), 34)) { g.save(); g.beginPath(); g.rect(3, 3, 34, 34); g.clip(); drawPortrait(g, 2, 0, portraitEx()); g.restore(); } P(g, 37, 3, 1, 34, '#6a5a9a');
  drawText(g, 'RICARDO', 42, 5, '#ffe040', { sh: '#000' }); if (G.foodBuff > 0) drawText(g, 'X2', 146, 5, Math.floor(G.t * 6) % 2 ? '#ffe080' : '#ff8040', { align: 'r' });
  P(g, 42, 15, 70, 7, '#402000'); P(g, 42, 15, 70, 7, '#e8b020'); P(g, 42, 15, 70, 2, '#ffe080'); P(g, 42, 21, 70, 1, '#a06010'); drawText(g, '∞', 73, 15, '#6a2000');
  drawText(g, T('health'), 115, 15, '#fff');
  P(g, 42, 27, 70, 6, '#202040'); P(g, 42, 27, Math.round(70 * G.meter / 100), 6, G.meter >= 100 ? (Math.floor(G.t * 8) % 2 ? '#ff80ff' : '#ff4080') : '#ff8020'); P(g, 42, 27, Math.round(70 * G.meter / 100), 1, '#ffd0a0');
  drawText(g, T('meter'), 115, 26, '#fff');
  // score + time
  hudBox(W - 112, 2, 110, 30);
  drawText(g, T('score'), W - 108, 5, '#aaa'); drawText(g, String(G.score).padStart(7, '0'), W - 6, 5, '#fff', { align: 'r' });
  const nt = nightness(G.day) > 0.5; P(g, W - 108, 15, 5, 5, nt ? '#d0d8ff' : '#ffd040'); drawText(g, nt ? T('night') : T('day'), W - 100, 14, nt ? '#a0b0ff' : '#ffe080');
  if (G.rain > 0) drawText(g, '///', W - 72, 14, '#8ac');
  drawText(g, '♪' + Object.keys(G.sv.tracks).length + '/' + TRACK_ORDER.length, W - 6, 14, '#ff90ff', { align: 'r' });
  // minimap strip
  if (sc.id === 'street') { const mx = W - 108, my = 25, mw = 102; P(g, mx, my, mw, 4, '#334'); DISTRICTS.forEach((d, i) => P(g, mx + d.x0 / STREET_W * mw, my, (d.x1 - d.x0) / STREET_W * mw - 1, 4, ['#5a7a5a', '#5a6a8a', '#8a6a5a'][i])); for (const d of DOORS) P(g, mx + d.x / STREET_W * mw, my + 1, 1, 2, '#fff'); for (const e of sc.ents) if (e.kind === 'enemy' && !e.counted) P(g, mx + e.x / STREET_W * mw, my, 1, 1, '#f44'); P(g, mx + p.x / STREET_W * mw - 1, my - 1, 3, 6, Math.floor(G.t * 4) % 2 ? '#ffe040' : '#fff'); const tg = stepTarget(); if (tg) { const tx = tg.sc === 'street' ? tg.x : (DOORS.find(d => d.to === tg.sc) || {}).x; if (tx != null) P(g, mx + tx / STREET_W * mw - 1, my - 2, 3, 2, '#40ffff'); } }
  else drawText(g, sc.name, W - 6, 23, '#ffd0a0', { align: 'r' });
  // mission tracker
  const s = curStep();
  if (G.mission && s && !G.talk) { const lines = wrapText('★ ' + tr(s.txt), 190); hudBox(2, 40, 196, lines.length * 9 + 12); drawText(g, tr(MISSIONS[G.mission.id].t), 6, 43, '#40ffff'); lines.forEach((l, i) => drawText(g, l, 6, 52 + i * 9, '#fff')); }
  if (G.carry) { const y = G.mission ? 76 : 42; hudBox(2, y, 90, 12); drawText(g, T('coffee'), 5, y + 3, '#e0c090'); P(g, 36, y + 3, 52, 6, '#3a2010'); P(g, 36, y + 3, Math.max(0, Math.round(52 * G.carry.coffee / 100)), 6, G.carry.coffee < 35 ? '#e04020' : '#8a5a2a'); }
  // weapon
  hudBox(2, H - 22, 128, 20);
  if (p.weapon) { const w = WEAPONS[p.weapon]; drawWeapon(g, p.weapon, 8, H - 12, 0); drawText(g, tr(w.n), 34, H - 19, '#fff'); for (let i = 0; i < Math.min(15, p.wdur); i++) P(g, 34 + i * 4, H - 9, 3, 3, w.legendary ? '#ffd840' : '#80e080'); }
  else drawText(g, T('none'), 6, H - 15, '#aaa');
  // combo
  if (G.combo >= 2) { const s2 = G.combo >= 10 ? 3 : 2; drawText(g, String(G.combo), W - 8, 70, G.combo >= 10 ? '#ff60a0' : '#ffe040', { align: 'r', s: s2, ol: '#000' }); drawText(g, T('hits'), W - 8, 72 + 7 * s2, '#fff', { align: 'r', ol: '#000' }); P(g, W - 60, 84 + 7 * s2, Math.round(52 * G.comboT / 1.8), 2, '#ffe040'); }
  // boss bar
  if (G.boss && !G.boss.counted) { const b = G.boss, bw = 220; hudBox(W / 2 - bw / 2 - 4, H - 30, bw + 8, 26); drawText(g, tr(BOSSES[b.boss].name), W / 2, H - 27, '#ff8060', { align: 'c' }); P(g, W / 2 - bw / 2, H - 16, bw, 7, '#400'); const frac = Math.max(0, b.hp / b.maxhp); P(g, W / 2 - bw / 2, H - 16, Math.round(bw * frac), 7, '#e83020'); P(g, W / 2 - bw / 2, H - 16, Math.round(bw * frac), 2, '#ff9070'); if (b.boss === 'trafico' && b.jam > 0) drawText(g, tr('HAY TRÁFICO: BARRA DETENIDA|TRAFFIC JAM: BAR STALLED'), W / 2, H - 9, '#ffe040', { align: 'c' }); if (b.boss === 'dolar') drawText(g, '1 $ = BS. ' + (b.rate || 36).toFixed(2) + (Math.floor(G.t * 3) % 2 ? ' ▲' : ''), W / 2, H - 9, '#80ff80', { align: 'c' }); }
  { const s3 = curStep(), d3 = G.mission && G.mission.d; if (s3 && d3 && d3.timer != null && (s3.k === 'combo' || (s3.k === 'boss' && d3.spawned))) { const tt = Math.max(0, Math.ceil(d3.timer)); hudBox(W / 2 - 30, 40, 60, 16); drawText(g, '⏱ ' + tt, W / 2, 44, tt <= 10 && Math.floor(G.t * 4) % 2 ? '#ff4040' : '#ffe040', { align: 'c' }); if (s3.k === 'combo') drawText(g, G.combo + '/' + s3.n, W / 2, 60, '#fff', { align: 'c', ol: '#000' }); } if (s3 && s3.k === 'protect' && d3.cake && !d3.cake.dead) { hudBox(W / 2 - 50, 40, 100, 14); drawText(g, tr('TORTA|CAKE'), W / 2 - 46, 44, '#ff80a0'); P(g, W / 2 - 10, 45, 56, 5, '#400'); P(g, W / 2 - 10, 45, Math.round(56 * d3.cake.hp / 60), 5, '#ff80a0'); } }
  // prompt
  if (G.prompt && G.mode === 'play') { const it = G.prompt, x = Math.round(it.x - G.camX), lab = 'E: ' + it.label, w = textW(lab) + 8; const bx = clamp(x - w / 2, 2, W - w - 2); hudBox(bx, 118, w, 12); drawText(g, lab, bx + 4, 121, '#ffe040'); }
  // objective arrow
  const tg = stepTarget(); if (tg && !G.talk) { const tx = routeX(sc, tg); if (tx != null) { const sx = tx - G.camX; const bob = Math.round(Math.sin(G.t * 6) * 2); if (sx < 4) drawText(g, '<', 4, 100 + bob, '#40ffff', { s: 2, ol: '#000' }); else if (sx > W - 4) drawText(g, '>', W - 14, 100 + bob, '#40ffff', { s: 2, ol: '#000' }); else drawText(g, 'V', sx - 2, 104 + bob, '#40ffff', { ol: '#000' }); } }
  // district banner
  // location banner; an illustrated room whose art already shows the shop sign ("signage" on its room layer) gets a compact tag
  // instead of the large banner (the HUD keeps the location name either way)
  if (G.distT > 0 && G.distName && !G.ann) {
    const signed = !G.sc.outdoor && bgLayers(G.sc.id).some(L => L.id === 'room' && L.signage), sz = signed ? 1 : 2, bh = signed ? 11 : 20, by = signed ? 34 : 140;
    const a = Math.min(1, G.distT * (signed ? 1.6 : 1)), dw = textW(G.distName, sz) + (signed ? 12 : 20); g.globalAlpha = a; hudBox(W / 2 - dw / 2, by, dw, bh); P(g, W / 2 - dw / 2, by, dw, 1, '#ffe8b0'); drawText(g, G.distName, W / 2, by + 3, '#ffe8b0', { align: 'c', s: sz, sh: '#000' }); g.globalAlpha = 1;
  }
  // announcement
  if (G.ann) { const t = G.ann.t, s = t < 0.08 ? 3 : 2; const lines = wrapText(G.ann.txt, W - 20, s); lines.forEach((l, i) => drawText(g, l, W / 2 + (t < 0.15 ? ri(-2, 2) : 0), 88 + i * 18, G.ann.col, { align: 'c', s, ol: '#000' })); }
  // achievements
  if (G.achQ.length) { const a = G.achQ[0], y = H - 50 + Math.round(Math.max(0, 20 - a.t * 80) + (a.t > 2.7 ? (a.t - 2.7) * 120 : 0)); const w = Math.max(150, textW(a.txt) + 16), x0 = Math.round(W / 2 - w / 2 + 50); hudBox(x0, y, w, 22); P(g, x0, y, 2, 22, '#ffe040'); drawText(g, '★ ' + T('achUnlock'), x0 + w / 2, y + 3, '#ffe040', { align: 'c' }); drawText(g, a.txt, x0 + w / 2, y + 12, '#fff', { align: 'c' }); }
}
function renderPlay() {
  const sc = G.sc;
  drawSkyAndBack(sc);
  const nt = sc.outdoor ? nightness(G.day) : 0, night = nt > 0.02;
  // with no background lights on screen the old single tint over everything is exact and cheaper (no foreground layer)
  const layered = night && nightLightsVisible(sc, nt);
  if (layered) { nightTint(g, nt); drawNightEmissive(sc); beginNightForeground(); }
  try {
  // birds on ground
  for (const b of sc.birds) if (b.st !== 'gone') { const x = b.x - G.camX; if (x > -10 && x < W + 10) { drawBird(g, x, b.y - b.z, G.t, 'paloma'); if (b.st === 'brave') { P(g, x - 4, b.y - 7, 9, 5, '#9a9aa8'); drawText(g, '¡RRRÚ!', x, b.y - 20, '#fff', { align: 'c', ol: '#000' }); } } }
  for (const m of sc.motos) drawMoto(g, m.x - G.camX, m.y, m.dir, m.col, 0, 0);
  for (const ct of sc.carts) { if (ct.car) { drawCar(g, ct.x - G.camX, ct.y + 2, 1, ct.car, 'car', ct.x); continue; } g.save(); g.translate(Math.round(ct.x - G.camX), Math.round(ct.y)); PROPS.cart.draw(g); g.restore(); }
  const list = []; for (const e of sc.ents) list.push(['e', e.y, e]); list.push(['e', G.p.y + 0.1, G.p]); for (const pr of sc.props) list.push(['p', pr.y, pr]); for (const v of parkedList(sc)) list.push(['v', v.y, v]); restDogList(sc).forEach((v, i) => list.push(['d', v.y, v, i])); for (const pk of sc.picks) list.push(['k', pk.y - 0.5, pk]);
  list.sort((a, b) => a[1] - b[1]);
  for (const [k, , o, i] of list) k === 'e' ? drawEntity(o) : k === 'p' ? drawProp(o) : k === 'v' ? drawParked(o) : k === 'd' ? drawRestDog(o, i) : drawPick(o);
  for (const pj of sc.proj) { const x = pj.x - G.camX, y = pj.y - pj.z; drawShadow(x, pj.y, pj.z, 4); drawWeapon(g, pj.id, x - 6, y, G.t * 20); }
  drawParts(); if (G.impact) drawImpact(G.impact); drawExtraLayers(sc.id, true); drawRoadFront(sc);
  } finally { if (layered) endNightForeground(nt); }
  if (night && !layered) nightTint(g, nt);
  if (night) drawHeadlights(sc, nt);
  drawWeather(sc);
  if (G.ultT > 0 && G.ultT > 0.6) { g.fillStyle = 'rgba(0,0,0,0.45)'; g.fillRect(0, 0, W, H); const p = G.p; if (!drawFromSheet(p, Math.round(p.x - G.camX), Math.round(p.y), false)) blitSprite(g, ricardoSprite(rPose(p)), p.x - G.camX, p.y, p.dir, false); for (const e of sc.ents) if (e.kind === 'enemy' && Math.abs(e.x - p.x) < 240 && Math.floor(G.t * 4) % 2) drawText(g, '!?', e.x - G.camX, e.y - 50, '#fff', { ol: '#000' }); if (G.ultT > 1.2) drawText(g, tr('¡ESO NO ES NATURAL!|THAT\'S NOT NATURAL!'), W / 2, 40, '#ff4040', { align: 'c', s: 2, ol: '#000' }); }
  for (const f of G.floats) drawText(g, f.txt, Math.round(f.x - G.camX), Math.round(f.y - f.t * 24), f.col, { align: 'c', ol: '#000', s: f.big ? 2 : 1 });
  layoutBubbles(); for (const b of G.bubbles) drawBubble(b);
  if (G.mode !== 'intro') drawHUD();
}

// ---------- menus: title, pause, map, settings, jukebox ----------
function menuDraw(items, x, y, opts = {}) {
  G.menuRects = []; const max = opts.max || 99; G.menuOff = clamp(Math.min(G.menuOff || 0, G.sel), G.sel - max + 1, Math.max(0, items.length - max));
  if (items.length > max) { if (G.menuOff > 0) drawText(g, '▲', x, y - 11, '#ffe040', { align: 'c' }); if (G.menuOff + max < items.length) drawText(g, '▼', x, y + max * (opts.gap || 14) - 2, '#ffe040', { align: 'c' }); }
  items.forEach((it, i) => {
    if (i < G.menuOff || i >= G.menuOff + max) { G.menuRects.push([-99, -99, 0, 0]); return; } const row = i - G.menuOff;
    const sel = i === G.sel, lab = typeof it === 'string' ? it : it.label, w = Math.max(opts.w || 0, textW(lab) + 16), bx = opts.align === 'l' ? x : x - w / 2, by = y + row * (opts.gap || 14);
    if (sel) { P(g, bx, by - 3, w, 12, 'rgba(255,224,64,0.22)'); drawText(g, '>', bx - 2, by, '#ffe040'); }
    drawText(g, lab, opts.align === 'l' ? bx + 8 : x, by, sel ? '#ffe040' : (it.dim ? '#777' : '#fff'), { align: opts.align === 'l' ? 'l' : 'c', sh: '#000' });
    G.menuRects.push([bx, by - 3, w, 12]);
  });
}
function menuNav(n) {
  if (inPress('up')) { G.sel = (G.sel + n - 1) % n; AU.sfx('blip'); }
  if (inPress('down')) { G.sel = (G.sel + 1) % n; AU.sfx('blip'); }
  if (G.click && G.menuRects) { const i = G.menuRects.findIndex(([x, y, w, h]) => G.click.x >= x && G.click.x <= x + w && G.click.y >= y && G.click.y <= y + h); G.click = null; if (i >= 0) { G.sel = i; return 'ok'; } return 'tap'; }
  if (inPressAny('punch', 'act', 'start', 'jump')) return 'ok';
  if (inPressAny('kick', 'pause')) return 'back';
  if (inPress('left')) return 'left'; if (inPress('right')) return 'right';
  return null;
}
let titleCam = 2700;
function renderTitleBG() {
  titleCam += 0.25; if (titleCam > 3500) titleCam = 2560;
  const save = G.camX, sv = G.sc; G.camX = titleCam; G.sc = scene('street');
  const dd = G.day; G.day = 0.68; drawSkyAndBack(G.sc); G.day = dd; G.camX = save; G.sc = sv;
  g.fillStyle = 'rgba(10,8,30,0.45)'; g.fillRect(0, 0, W, H);
}
function drawTitleLogo(y) {
  drawText(g, 'RICARDO:', W / 2, y, '#ffffff', { align: 'c', s: 2, ol: '#200000' });
  const t1 = 'BATATAS', t2 = 'DE PLOMO';
  drawText(g, t1, W / 2 + 2, y + 18 + 2, '#5a1000', { align: 'c', s: 5 }); drawText(g, t1, W / 2, y + 18, '#ffb020', { align: 'c', s: 5, ol: '#3a0800' });
  g.save(); g.beginPath(); g.rect(0, y + 18, W, 15); g.clip(); drawText(g, t1, W / 2, y + 18, '#ffe070', { align: 'c', s: 5 }); g.restore();
  drawText(g, t2, W / 2 + 2, y + 58 + 2, '#101830', { align: 'c', s: 4 }); drawText(g, t2, W / 2, y + 58, '#b8c8d8', { align: 'c', s: 4, ol: '#101830' });
  g.save(); g.beginPath(); g.rect(0, y + 58, W, 12); g.clip(); drawText(g, t2, W / 2, y + 58, '#ffffff', { align: 'c', s: 4 }); g.restore();
}
// experimental milestone builds (manifest.milestone) say so on the title screen; production has no milestone
function milestoneTag() { const MS = AM().milestone; if (!MS) return; const t = tr(MS.title).split(' - ').slice(1).join(' - ') || tr(MS.title); drawText(g, t, W / 2, 3, '#80ffff', { align: 'c', ol: '#000' }); drawText(g, tr('F2: ARTE V7 / V4|F2: ART V7 / V4'), W / 2, 12, '#aaa', { align: 'c', ol: '#000' }); }
function renderTitle(dt) {
  renderTitleBG();
  // Ricardo flexing, scaled 2x
  drawRicardoAnim(g, Math.floor(G.t / 2.5) % 2 ? 'pat' : 'flex', G.t, 66, 212, 1, 1.6);
  drawTitleLogo(14);
  const sl = tr(SLOGANS[G.slogan % SLOGANS.length]); drawText(g, sl, W / 2 + 30, 98, '#ffe8b0', { align: 'c', sh: '#000' });
  if (!G.started) { if (Math.floor(G.t * 2) % 2) drawText(g, T('press'), W / 2 + 30, 150, '#fff', { align: 'c', ol: '#000' }); drawText(g, '© 1993 PANADERÍA SOFT · ALTAMIRA', W / 2 + 30, 204, '#aaa', { align: 'c', sh: '#000' }); milestoneTag(); if (IN.anyKey || G.click) { G.started = 1; G.click = null; AU.init(); AU.play('title'); IN.p = {}; } return; }
  if (G.sub === 'controls') { hudBox(20, 104, W - 40, 106); CONTROLS_TXT.forEach((l, i) => drawText(g, tr(l), 28, 110 + i * 11, '#fff')); drawText(g, T('back') + ' (K / ESC)', W / 2, 199, '#ffe040', { align: 'c' }); const r = menuNav(1); if (r) G.sub = null; return; }
  if (G.sub === 'settings') return settingsMenu(130);
  if (G.sub === 'jukebox') return jukeboxMenu(108);
  const has = G.sv.played > 0, items = [T('newgame'), { label: T('cont'), dim: !has }, tr('Ver intro|Watch intro'), T('controls'), T('settings'), T('jukebox'), { label: tr(UI.lang) }];
  if (SAVE_KEY !== PROD_SAVE_KEY) items.push({ label: tr('Importar progreso|Import progress'), dim: !localStorage.getItem(PROD_SAVE_KEY) });
  menuDraw(items, W / 2 + 30, 116, { w: 120, gap: 13 }); milestoneTag();
  const r = menuNav(items.length);
  if (r === 'ok') {
    AU.sfx('blip'); const s = G.sel;
    if (s === 0) { G.sv.played++; G.sv.missions = {}; G.sv.unlock = { terremoto: 0, nacional: 0 }; G.sv.world = null; G.sv.calls = 0; saveGame(); startCinema('operacion', skipped => { startIntro(); if (skipped) endIntro(); }); }   // one skip skips the whole introduction; startIntro still builds the world
    else if (s === 1 && has) startGame(false);
    else if (s === 2) startCinema('operacion', () => { G.mode = 'title'; G.sel = 2; AU.cur = null; AU.play('title'); });
    else if (s === 3) G.sub = 'controls'; else if (s === 4) { G.sub = 'settings'; G.sel = 0; } else if (s === 5) { G.sub = 'jukebox'; G.sel = 0; } else if (s === 6) toggleLang(); else if (s === 7) { const ok = importProdSave(); announce(ok ? tr('PROGRESO IMPORTADO (COPIA)|PROGRESS IMPORTED (COPY)') : tr('NO HAY PROGRESO QUE IMPORTAR|NO PROGRESS TO IMPORT'), ok ? '#80ff80' : '#ff8080'); }
  }
  if (Math.floor(G.t / 4) !== Math.floor((G.t - dt) / 4)) G.slogan++;
}
function toggleLang() { LANG = LANG === 'es' ? 'en' : 'es'; G.sv.lang = LANG; saveGame(); if (window.relabelTouch) relabelTouch(); }
function settingsMenu(y) {
  hudBox(60, y - 8, W - 120, 92);
  const tv = G.sv.touch === 'auto' ? 'AUTO' : G.sv.touch === 'on' ? T('on') : T('off');
  const items = [tr(UI.lang), T('music') + ': ' + Math.round(G.sv.mv * 10), T('sound') + ': ' + Math.round(G.sv.sv * 10), T('touch') + ': ' + tv, T('reset'), T('back')];
  menuDraw(items, W / 2, y, { w: 180, gap: 13 });
  const r = menuNav(items.length), s = G.sel;
  const adj = d => { if (s === 1) G.sv.mv = clamp(Math.round((G.sv.mv + d) * 10) / 10, 0, 1); if (s === 2) G.sv.sv = clamp(Math.round((G.sv.sv + d) * 10) / 10, 0, 1); AU.setVol(G.sv.mv, G.sv.sv); AU.sfx('blip'); saveGame(); };
  if (r === 'left') adj(-0.1); if (r === 'right') adj(0.1);
  if (r === 'ok') { if (s === 0) toggleLang(); if (s === 1) adj(G.sv.mv >= 1 ? -1 : 0.1); if (s === 2) adj(G.sv.sv >= 1 ? -1 : 0.1); if (s === 3) { G.sv.touch = G.sv.touch === 'auto' ? 'on' : G.sv.touch === 'on' ? 'off' : 'auto'; saveGame(); applyTouch(); } if (s === 4) { const l = G.sv.lang; G.sv = defSave(); G.sv.lang = l; saveGame(); announce(T('erased')); } if (s === 5) { G.sub = null; G.sel = 0; } }
  if (r === 'back') { G.sub = null; G.sel = 0; }
}
function jukeboxMenu(y) {
  hudBox(60, y - 8, W - 120, 108);
  const items = TRACK_ORDER.map(id => ({ label: (G.sv.tracks[id] ? '♪ ' + TRACKS[id].name : '♪ ' + T('locked')) + (AU.cur === id ? ' ◄' : ''), dim: !G.sv.tracks[id] })).concat([T('back')]);
  menuDraw(items, W / 2, y + 4, { w: 200, gap: 11, max: 8 });
  const r = menuNav(items.length);
  if (r === 'ok') { if (G.sel === items.length - 1) { G.sub = null; G.sel = 0; if (G.mode === 'title') AU.play('title'); else AU.play('pause'); } else { const id = TRACK_ORDER[G.sel]; if (G.sv.tracks[id]) { AU.cur = null; AU.play(id); } } }
  if (r === 'back') { G.sub = null; G.sel = 0; }
}
function openPause() { G.mode = 'pause'; G.sel = 0; G.sub = null; AU.play('pause'); AU.sfx('blip'); G.tip = pick(TIPS); }
function renderPause() {
  renderPlay(); g.fillStyle = 'rgba(8,6,24,0.78)'; g.fillRect(0, 0, W, H);
  drawText(g, T('paused'), W / 2, 12, '#ffe040', { align: 'c', s: 2, ol: '#000' });
  // bouncing Ricardo dancing to the pause groove
  drawRicardoAnim(g, 'salsa', G.t, 46, 122, 1, 1);
  drawText(g, '♪ ' + TRACKS.pause.name, 46, 128, '#ff90ff', { align: 'c' });
  const tipLines = wrapText(tr(G.tip || TIPS[0]), 300); tipLines.forEach((l, i) => drawText(g, l, W / 2, H - 22 + i * 9, '#aab', { align: 'c' }));
  if (G.sub === 'settings') return settingsMenu(56);
  if (G.sub === 'jukebox') return jukeboxMenu(40);
  if (G.sub) { pausePage(); return; }
  const items = [T('resume'), T('missions'), T('weapons'), T('achievements'), T('stats'), T('jukebox'), T('settings'), T('controls'), T('quit')];
  menuDraw(items, W / 2 + 30, 40, { w: 160, gap: 13 });
  const r = menuNav(items.length);
  if (r === 'ok') { const s = G.sel; if (s === 0) { G.mode = 'play'; updateMusic(true); AU.cur = null; updateMusic(); } else if (s === 8) { saveGame(); toTitle(); } else { G.sub = ['', 'missions', 'weapons', 'ach', 'stats', 'jukebox', 'settings', 'controls'][s]; G.sel = 0; } }
  if (r === 'back' && !inPress('pause')) { G.mode = 'play'; AU.cur = null; updateMusic(); } else if (r === 'back') { G.mode = 'play'; AU.cur = null; updateMusic(); }
}
function pausePage() {
  hudBox(86, 30, W - 96, 150); let y = 36, n = 0; const X = 92, CAP = 14; G.pscroll = G.pscroll || 0;
  const line = (t, c = '#fff') => { wrapText(t, W - 112).forEach(l => { if (n >= G.pscroll && n < G.pscroll + CAP) { drawText(g, l, X, y, c); y += 9; } n++; }); };
  if (G.sub === 'missions') { MORDER.forEach(id => { const M = MISSIONS[id], done = G.sv.missions[id], act = G.mission && G.mission.id === id; line((done ? '✓ ' : act ? '► ' : '· ') + tr(M.t), done ? '#80ff80' : act ? '#40ffff' : '#fff'); line('  ' + tr(M.d), '#aab'); }); }
  if (G.sub === 'weapons') { const ids = Object.keys(WEAPONS); const seen = ids.filter(i => G.sv.weapons[i]); line(seen.length + '/' + ids.length, '#ffe040'); seen.slice(-7).forEach(i => { line(tr(WEAPONS[i].n) + ' · ' + WEAPONS[i].dmg, '#ffe080'); line('  ' + tr(WEAPONS[i].d), '#aab'); }); if (!seen.length) line(tr('Todavía no has agarrado nada. Rompe cosas.|You haven\'t grabbed anything yet. Break stuff.')); }
  if (G.sub === 'ach') { const ids = Object.keys(ACH); line(ids.filter(i => G.sv.ach[i]).length + '/' + ids.length, '#ffe040'); ids.forEach(i => line((G.sv.ach[i] ? '★ ' + tr(ACH[i]) : '☆ ???'), G.sv.ach[i] ? '#ffe040' : '#666')); }
  if (G.sub === 'stats') { unlockAch('incognito'); ['Salud: ∞|Health: ∞', 'Pecho: Barril industrial|Chest: Industrial barrel', 'Batatas: Patrimonio nacional|Calves: National heritage', 'Lipa: Senda|Belly: Massive', 'Definición muscular: En veremos|Muscle definition: We\'ll see', 'Camisa: No existe de esa talla|Shirt: Not made in that size', 'Aerodinámica: Cuestionable|Aerodynamics: Questionable', 'Resistencia: Sobrenatural|Stamina: Supernatural', 'Fuerza: Qué molleja|Strength: Holy molleja', 'Volumen: Permanente|Bulk: Permanent', 'Abdominales: Clasificados|Abs: Classified'].forEach(s => line(tr(s), '#ffe080'));
    line(tr('Malandros desmayados|Thugs knocked out') + ': ' + G.stats.ko); line(tr('Golpes recibidos (sin efecto)|Hits taken (no effect)') + ': ' + G.stats.absorbed); line(tr('Objetos destruidos|Objects destroyed') + ': ' + G.stats.broken); line(tr('Civiles ofendidos|Civilians offended') + ': ' + G.stats.civ); line(tr('Mejor combo|Best combo') + ': ' + Math.max(G.bestCombo, G.sv.best)); }
  if (G.sub === 'controls') CONTROLS_TXT.forEach(l => line(tr(l)));
  if (n > CAP) { drawText(g, (G.pscroll > 0 ? '▲ ' : '  ') + (G.pscroll + 1) + '-' + Math.min(n, G.pscroll + CAP) + '/' + n + (G.pscroll + CAP < n ? ' ▼' : ''), W - 16, 34, '#ffe040', { align: 'r' }); }
  drawText(g, T('back') + ' (K / ESC)', W / 2 + 40, 172, '#ffe040', { align: 'c' });
  if (inPress('down')) { G.pscroll = Math.min(G.pscroll + 3, Math.max(0, n - CAP)); AU.sfx('blip'); return; } if (inPress('up')) { G.pscroll = Math.max(0, G.pscroll - 3); AU.sfx('blip'); return; }
  if (G.click && n > CAP) { const cy = G.click.y; if (cy < 100) { G.pscroll = Math.max(0, G.pscroll - CAP); G.click = null; return; } if (cy < 168) { G.pscroll = Math.min(G.pscroll + CAP, Math.max(0, n - CAP)); G.click = null; return; } }
  const r = menuNav(1); if (r && r !== 'left' && r !== 'right') { G.sub = null; G.sel = 0; G.pscroll = 0; }
}
// ---------- intro cinematic ----------
function startIntro() {
  resetWorld(); G.mode = 'intro'; G.it = 0; G.introStep = 0; AU.play('salsa');
  const p = G.p; p.x = 3440; p.y = 150; p.dir = -1; G.carry = null; G.introCoffee = 1;
  const sc = G.sc; G.introChoros = [mkEnemy('choro', 3240, 158, null), mkEnemy('choro', 3226, 168, null)]; G.introChoros.forEach(e => { e.st = 'walk'; e.dir = 1; sc.ents.push(e); });
}
function updIntro(dt) {
  const p = G.p, sc = G.sc, t = (G.it += dt); G.t += dt;
  for (const b of G.bubbles) b.t += dt; G.bubbles = G.bubbles.filter(b => b.t < b.dur);
  for (const e of sc.ents) if (e.kind === 'npc') updNPC(e, dt);
  if (t < 4) G.camX = lerp(2540, 3260, t / 4); else G.camX = lerp(G.camX, 3250, dt * 3);
  const [c1, c2] = G.introChoros; c1.t += dt; c2.t += dt;
  if (t > 3 && t < 6) { c1.x = Math.min(c1.x + 40 * dt, 3400); c2.x = Math.min(c2.x + 40 * dt, 3386); c1.moving = c2.moving = true; c1.st = c2.st = 'approach'; } else c1.moving = c2.moving = false;
  const lines = [[6, c1, 'Pana, dame el teléfono.|Bro, give me the phone.'], [8, p, '¿Cuál teléfono?|What phone?'], [9.8, c2, '¡El que tienes ahí!|The one you got right there!'], [11.6, p, 'Ah, pensé que querías mi número.|Oh, I thought you wanted my number.'], [13.6, c1, '¡No te hagas el cómico!|Don\'t get funny with me!'], [18.4, c2, 'Marico... ¿tú le viste las batatas a este tipo?|Dude... did you see this guy\'s calves?']];
  for (const [at, who, txt] of lines) if (t >= at && t - dt < at) { G.bubbles = []; say(who, null, { text: tr(txt), force: 1, dur: 2.2 }); AU.sfx('voice'); }
  if (t > 15 && t - dt <= 15) { G.introCoffee = 0; AU.sfx('flex'); }
  if (t > 15.5 && t < 18) { G.zoom = lerp(G.zoom, 3.2, dt * 2.5); G.zoomAt = [p.x - G.camX, p.y - 8]; if (Math.floor(t * 6) !== Math.floor((t - dt) * 6)) { AU.sfx('flex', 0.8); G.shake = 3 + (t - 15.5) * 2; } p.react = 'flex'; p.reactT = 9; }
  if (t > 18) G.zoom = lerp(G.zoom, 1, dt * 4);
  if (t > 20.5 && !G.introFlash) { G.introFlash = 1; G.flash = 1; AU.sfx('secret'); AU.cur = null; AU.play('title'); }
  if (G.flash > 0) G.flash -= dt * 0.8;
  if (t > 24 || (t > 0.6 && (inPressAny('punch', 'kick', 'act', 'start', 'jump', 'pause') || G.click))) { G.click = null; endIntro(); }
}
function renderIntro() {
  renderPlay();
  const p = G.p; if (G.introCoffee) { const x = Math.round(p.x - G.camX) - 9, y = Math.round(p.y) - 38; P(g, x, y, 4, 5, '#f8f8f0'); P(g, x, y, 4, 1, '#6a3a1a'); if (Math.floor(G.t * 3) % 2) P(g, x + 1, y - 3, 1, 2, '#ddd'); }
  P(g, 0, 0, W, 18, '#000'); P(g, 0, H - 18, W, 18, '#000');
  if (G.it < 4) drawText(g, tr('ALTAMIRA, CARACAS · 1993|ALTAMIRA, CARACAS · 1993'), W / 2, 30, '#ffe8b0', { align: 'c', s: 2, ol: '#000' });
  drawText(g, T('skip'), W / 2, H - 12, '#888', { align: 'c' });
  if (G.it > 20.5) { g.fillStyle = 'rgba(0,0,0,0.6)'; g.fillRect(0, 18, W, H - 36); drawTitleLogo(48); drawText(g, T('tagline2'), W / 2, 140, '#ffe8b0', { align: 'c', sh: '#000' }); }
  if (G.flash > 0) { g.fillStyle = `rgba(255,255,255,${Math.min(1, G.flash)})`; g.fillRect(0, 0, W, H); }
}
function endIntro() {
  G.zoom = 1; G.flash = 0; G.mode = 'play'; G.introFlash = 0; G.introCoffee = 0; G.bubbles = []; G.p.react = null;
  for (const e of G.introChoros) { e.st = 'approach'; e.cd = 1; e.tag = null; }
  G.ambT = 40; announce(tr('¡SE PRENDIÓ EL PEO!|IT\'S GOING DOWN!'), '#ffe040'); AU.cur = null; updateMusic();
  G.distName = T('district_altamira'); G.distT = 2.5; G.curDist = 'altamira';
  setTimeout(() => { if (G.mode === 'play') say(G.p, null, { text: tr('J: puño · K: patada · L: Batatazo. Así se habla en Caracas.|J: punch · K: kick · L: Batatazo. That\'s how we talk in Caracas.'), force: 1, dur: 4.5 }); }, 2500);
}
function resetWorld() {
  G.scenes = {}; G.sc = scene('street'); G.p = mkRicardo(3440, 160); G.camX = 3250; G.score = 0; G.combo = 0; G.meter = 40; G.mission = null; G.carry = null; G.boss = null; G.bubbles = []; G.floats = []; G.parts = []; G.cars = []; G.talk = null; G.rain = 0; G.outage = 0; G.day = 0.36; G.evT = 40; G.ambT = 30; G.cachitoLook = 0; G.cachitoFound = 0; G.braveDone = 0;
  G.stats = { ko: 0, civ: 0, broken: 0, absorbed: 0, seen: 0 };
  // weapons scattered for exploration
  const s = G.sc; [['escoba', 140], ['periodico', 2290], ['pan', 3420], ['bate', 1450], ['chancleta', 620], ['sarten', 760], ['cono', 1310], ['platano', 230], ['barrera', 2450], ['paraguas', 3700], ['c_chacao', 1000]].forEach(([id, x]) => s.picks.push({ id, x, y: rr(165, 190), z: 0, vz: 0, t: 0 }));
  // the secret Chacao trash can holds a cassette
  const tc = s.props.find(p => p.kind === 'trash' && p.x === 1120); if (tc) tc.drop = 'c_salsa';
  if (!G.clouds.length) for (let i = 0; i < 8; i++) G.clouds.push({ x: rr(0, W + 80), y: rr(10, 60), w: ri(24, 50), s: rr(2, 6) });
}
function startGame() { resetWorld(); G.mode = 'play'; G.p.x = 3440; G.curDist = null; loadWorld(); AU.cur = null; updateMusic(); announce(tr('¡DE VUELTA EN CARACAS!|BACK IN CARACAS!'), '#ffe040'); }
function toTitle() { saveWorld(); G.mode = 'title'; G.sub = null; G.sel = 0; AU.cur = null; AU.play('title'); }

// ---------- main loop ----------
let last = performance.now();
function frame(now) {
  requestAnimationFrame(frame);
  let dt = Math.min(0.05, (now - last) / 1000); last = now;
  pollGamepad();
  g.setTransform(SS, 0, 0, SS, 0, 0); g.imageSmoothingEnabled = false;
  try {
    if (G.mode === 'title') { G.t += dt; renderTitle(dt); }
    else if (G.mode === 'intro') { updIntro(dt); renderIntro(); }
    else if (G.mode === 'cine') { updCine(dt); renderCine(); }
    else if (G.mode === 'lab') { updLab(dt); renderLab(); }
    else if (G.mode === 'play') {
      let gdt = dt; if (G.freeze > 0) { G.freeze -= dt; gdt = 0; } if (G.slowT > 0) { G.slowT -= dt; gdt *= 0.3; }
      if (gdt > 0) updPlay(gdt); else { if (inPress('pause')) openPause(); }
      renderPlay();
    }
    else if (G.mode === 'pause') { G.t += dt; renderPause(); }
    else if (G.mode === 'map') { G.t += dt; renderMap(); }
  } catch (err) { console.error(err); }
  if (G.fadeTo) { G.fade += dt * 5; if (G.fade >= 1) { const f = G.fadeTo; G.fadeTo = null; f(); } }
  else if (G.fade > 0) G.fade -= dt * 4;
  if (G.fade > 0) { g.fillStyle = `rgba(0,0,0,${Math.min(1, G.fade)})`; g.fillRect(0, 0, W, H); }
  // present with shake + zoom
  if (G.shake > 0) G.shake = Math.max(0, G.shake - dt * 30);
  const sx = G.shake > 0.3 ? Math.round(rr(-G.shake, G.shake)) : 0, sy = G.shake > 0.3 ? Math.round(rr(-G.shake, G.shake) * 0.6) : 0;
  D.fillStyle = '#000'; D.fillRect(0, 0, W * SS, H * SS); D.imageSmoothingEnabled = false;
  if (G.zoom > 1.01 && G.zoomAt) { const zw = W / G.zoom, zh = H / G.zoom, zx = clamp(G.zoomAt[0] - zw / 2, 0, W - zw), zy = clamp(G.zoomAt[1] - zh / 2, 0, H - zh); D.drawImage(GC, zx * SS, zy * SS, zw * SS, zh * SS, sx * SS, sy * SS, W * SS, H * SS); }
  else D.drawImage(GC, sx * SS, sy * SS);
  if (G.mode === 'play') G.click = null;
  endInputFrame();
}
function boot() {
  CV = document.getElementById('cv'); CV.width = W * SS; CV.height = H * SS; D = CV.getContext('2d');
  G.sv = loadSave(); LANG = G.sv.lang || 'es'; AU.setVol(G.sv.mv, G.sv.sv);
  buildAvila(); buildSkyline(); buildStreet(); buildInteriors(); buildCastellana(); buildInteriorsV3(); signStreetExit();
  resetWorld(); G.mode = 'title'; loadAssets(() => { SPR.clear(); const MS = AM().milestone; if (MS) { G.artKey = MS.artKey || null; G.juice = !!MS.juice; document.title = tr(MS.title).replace(/ - /g, ' — '); } if (/lab/.test(location.hash) || (AM().preview && !MS)) startLab(); });
  CV.addEventListener('pointerdown', e => { const r = CV.getBoundingClientRect(); G.click = { x: (e.clientX - r.left) / r.width * W, y: (e.clientY - r.top) / r.height * H }; IN.anyKey = true; AU.init(); });
  initTouch(); resize(); window.addEventListener('resize', resize); window.addEventListener('orientationchange', () => setTimeout(resize, 200));
  window.__G = G; window.__IN = IN; window.__B = { interactables, restDogList, procScale, procScaleKind, exportRicardoTemplate, exportBackgroundTemplates, ricardoSprite, blitSprite, drawPortrait, rPose, enterScene, startMission, talkTo, scene, spawnGroup, mkBoss, hitEnt, ATK, curStep, runTalk, unlockAch, startCinema, mayorCall, endCinema, finishMission, lab: startLab, labAct, sheetForRaw, expKeys, animFrame, animDurations, sheetHand, ricardoAnimFor: ricardoAnim, resolveAnimFor: resolveAnim, hitBox, labAnims, saveWorld, loadWorld, startGame, saveGame, toTitle, importProdSave, startIntro, endIntro, saveKeys: [SAVE_KEY, PROD_SAVE_KEY], portraitKey, sheetHeight, portraitEx, resolveNPCAnim, npcAnim, AM, sheetKey, startAtk, weaponAtk, artSheet, propCell, nearestInteract, assetImg: k => ASSETS.img[k], cineData: () => ({ shots: CINEMAS.operacion, speakers: SPEAKERS }), renderPlay, backbuffer: () => GC, setAssetImg: (k, im) => { ASSETS.img[k] = im; }, vehicleSheet, drawCarFn: drawCar }; requestAnimationFrame(frame);
}

// speech bubbles: stack without overlapping each other or the HUD
function layoutBubbles() {
  const placed = [], hud = [[0, 0, 154, 40], [W - 114, 0, 114, 32]];
  if (G.mission && !G.talk) hud.push([0, 38, 200, 34]);
  const list = G.bubbles.slice().sort((a, b) => (b.talk || 0) - (a.talk || 0) || (a.e.kind === 'ricardo' ? -1 : 1));
  const hit = (x, y, w, h) => placed.concat(hud).find(r => x < r[0] + r[2] + 2 && x + w + 2 > r[0] && y < r[1] + r[3] + 2 && y + h + 2 > r[1]);
  for (const b of list) {
    const e = b.e, x = Math.round(e.x - G.camX), y = Math.round(e.y - e.z - headH(e) - 4);
    b.w = Math.max(...b.lines.map(l => textW(l))) + 8; b.h = b.lines.length * 10 + 4;
    let bx = clamp(x - b.w / 2, 2, W - b.w - 2), by = clamp(y - b.h - 4, 2, H - b.h - 30);
    for (let k = 0; k < 8; k++) { const r = hit(bx, by, b.w, b.h); if (!r) break; const up = r[1] - b.h - 3, down = r[1] + r[3] + 3; by = (up >= 2 && k < 4 && !hud.includes(r)) ? up : down; if (by + b.h > H - 26) { by = clamp(y - b.h - 4, 2, H - b.h - 30); bx = clamp(bx + (x < W / 2 ? b.w + 4 : -b.w - 4), 2, W - b.w - 2); } }
    b.rx = bx; b.ry = by; placed.push([bx, by, b.w, b.h]);
  }
}
