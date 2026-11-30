// ===== ENTITIES, COMBAT, AI =====
const GRAV = 620;
const JUMP_VZ = 230, LAND_T = 0.18;   // jump launch speed and landing-pose time (unchanged values, named for the art sync)
let EID = 1;
function mkEnt(kind, x, y, o = {}) { return Object.assign({ id: EID++, kind, x, y, z: 0, vx: 0, vy: 0, vz: 0, dir: 1, st: 'idle', stT: 0, t: Math.random() * 9, hp: 30, maxhp: 30, flash: 0, sayCD: 0, dead: false, w: 7 }, o); }

// ---------- attacks ----------
const ATK = {
  jab: { d: 0.2, a: [0.04, 0.11], r: [2, 26], dmg: 10, kb: 50, stun: 0.3, sfx: 'punch', pose: 'punch', chain: 'cross', ch: 0.1 },
  cross: { d: 0.24, a: [0.05, 0.13], r: [2, 28], dmg: 12, kb: 70, stun: 0.35, sfx: 'punch', pose: 'punch2', chain: 'slap', ch: 0.12 },
  slap: { d: 0.42, a: [0.12, 0.2], r: [2, 30], dmg: 22, kb: 190, stun: 0.5, sfx: 'slap', pose: 'slap', spin: 1, big: 1, name: 'LA CACHETADA CARAQUEÑA|THE CARAQUEÑA SLAP', shake: 3, launch: 60 },
  kick: { d: 0.32, a: [0.09, 0.18], r: [4, 34], dmg: 18, kb: 150, stun: 0.5, sfx: 'kick', pose: 'kick', chain: 'round', chk: 1, ch: 0.16, shake: 2 },
  round: { d: 0.42, a: [0.12, 0.24], r: [-6, 36], dmg: 22, kb: 210, launch: 130, sfx: 'kick', pose: 'kickhi', shake: 3, big: 1 },
  upper: { d: 0.42, a: [0.1, 0.2], r: [2, 28], dmg: 24, kb: 60, launch: 290, sfx: 'kick', pose: 'upper', name: '¡EL MOLLEJAZO!|THE MOLLEJAZO!', shake: 4, big: 1 },
  mandarria: { d: 0.52, a: [0.22, 0.3], r: [-12, 40], dmg: 26, kb: 120, launch: 90, sfx: 'boom', pose: 'mandarria', shock: 1, name: 'LA MANDARRIA|THE SLEDGEHAMMER', shake: 6, big: 1 },
  jkick: { d: 0.6, a: [0, 0.6], r: [2, 32], dmg: 22, kb: 190, launch: 60, sfx: 'kick', pose: 'jkick', air: 1, shake: 2 },
  charge: { d: 0.46, a: [0.05, 0.42], r: [0, 24], dmg: 20, kb: 230, launch: 110, sfx: 'kick', pose: 'charge', move: 210, name: '¡EL PECHAZO!|THE CHEST BUMP!', shake: 4, multi: 0.12, big: 1 },
  batatazo: { d: 0.62, a: [0.1, 0.52], r: [-42, 42], around: 1, dmg: 28, kb: 230, launch: 160, sfx: 'kick', pose: 'spin', cost: 25, name: '¡EL BATATAZO!', shake: 5, multi: 0.16, big: 1 },
  terremoto: { d: 1.15, a: [0.55, 0.65], r: [-220, 220], dy: 70, around: 1, dmg: 16, kb: 70, launch: 210, sfx: 'boom', pose: 'quake', cost: 50, name: '¡EL TERREMOTO DE ALTAMIRA!|THE ALTAMIRA EARTHQUAKE!', shake: 10, quake: 1, big: 1 },
  lipazo: { d: 0.48, a: [0.15, 0.27], r: [0, 32], dmg: 24, kb: 250, launch: 130, sfx: 'boing', pose: 'lipazo', name: '¡EL LIPAZO!|THE BELLY BUMP!', shake: 4, big: 1, belly: 1 },
  barrigazo: { d: 0.62, a: [0.05, 0.56], r: [0, 28], dmg: 26, kb: 290, launch: 160, sfx: 'boing', pose: 'barrigazo', move: 250, multi: 0.12, name: '¡EL BARRIGAZO NACIONAL!|THE NATIONAL BELLY CHARGE!', shake: 5, big: 1, belly: 1 },
  slam: { d: 0.9, a: [9, 9], r: [-50, 50], dy: 24, around: 1, dmg: 30, kb: 200, launch: 190, sfx: 'boom', pose: 'slam', air: 1, slam: 1, name: '¡LA LIPA DE PLOMO!|THE LEAD BELLY SLAM!', shake: 8, big: 1, belly: 1 },
  volumen: { d: 1.25, a: [0.62, 0.72], r: [-120, 120], dy: 50, around: 1, dmg: 20, kb: 170, launch: 190, sfx: 'boom', pose: 'volumen', cost: 40, name: '¡VOLUMEN PERMANENTE!|PERMANENT BULK!', shake: 9, big: 1, volumen: 1 },
  nacional: { d: 2.3, a: [1.65, 1.85], r: [-240, 240], dy: 80, around: 1, dmg: 70, kb: 420, launch: 320, sfx: 'thunder', pose: 'nacional', cost: 100, name: '¡EL BATATAZO NACIONAL!|THE NATIONAL BATATAZO!', shake: 14, ult: 1, big: 1 },
};
function weaponAtk(id) { const w = WEAPONS[id]; return { d: w.spd + 0.12, a: [w.spd * 0.4, w.spd * 0.8], r: [2, w.rng], dmg: w.dmg, kb: 70 + w.dmg * 2.6, launch: w.dmg > 40 ? 120 : 0, stun: 0.45, sfx: w.sfx, pose: 'weapon', weapon: id, shake: w.dmg > 40 ? 4 : 2, big: w.dmg >= 45 }; }

// ---------- player ----------
function mkRicardo(x, y) { return mkEnt('ricardo', x, y, { hp: Infinity, maxhp: Infinity, w: 9, weapon: null, wdur: 0, idleT: 0, react: null, reactT: 0, atk: null, jkUsed: false }); }
function startAtk(p, name, A) {
  A = A || ATK[name];
  if (A.cost) { if (G.meter < A.cost) { say(p, null, { text: T('needMeter'), force: 1 }); AU.sfx('trombone', 0.6); return false; } G.meter -= A.cost; }
  p.atk = { A, name, t: 0, hit: new Set(), mt: 0, chained: false, t0: performance.now() / 1000 };
  p.st = 'atk'; p.stT = 0; p.react = null; p.calmT = 0;
  if (A.name) announce(tr(A.name), A.ult ? '#ffe040' : '#ffffff');
  if (A.ult) { G.ultT = A.d; AU.sfx('secret'); }
  if (A.quake) { AU.sfx('flex'); }
  if (name === 'barrigazo') { const m = G.sc.ents.find(e => e.kind === 'enemy' && !e.counted && e.etype === 'malandro'); if (m && chance(0.6)) { say(m, null, { text: tr('¡No vas a poder correr con esa barriga!|You can\'t run with that belly!'), force: 1 }); sayLater(m, tr('Bueno, tampoco había que demostrarlo.|Well, you didn\'t have to prove it.'), 1.5); } }
  if (!A.ult && !A.quake) AU.sfx('whoosh', 0.6);
  if (G.carry) G.carry.coffee -= A.cost ? 25 : 6;
  return true;
}
function updPlayer(p, dt) {
  // combat-calm timer (presentation only): fighting idle near hostiles / right after combat, relaxed after ~5 s of calm
  const hostile = !!G.boss || G.sc.ents.some(e => e.kind === 'enemy' && !e.counted && !e.defeated && e.st !== 'flee' && Math.abs(e.x - p.x) < 170 && Math.abs(e.y - p.y) < 60);
  p.calmT = hostile ? 0 : (p.calmT || 0) + dt;
  const rel = p.calmT >= RELAX_AFTER; if (rel !== !!p.relaxed) { p.relaxed = rel; p.relaxFlipT = G.t; if (rel) p.idleT = 0; if (!rel && p.react && !p.reactForced) p.react = null; }
  p.t += dt; p.stT += dt; if (p.flash > 0) p.flash -= dt; if (p.sayCD > 0) p.sayCD -= dt; if (p.landT > 0) p.landT -= dt; if (p.jigT > 0) p.jigT -= dt;
  const sc = G.sc;
  if (G.talk || G.mode !== 'play') { p.vx = 0; p.vy = 0; if (p.st !== 'atk') p.st = 'idle'; physics(p, dt); return; }
  const hp = a => inHeld(a) || inPress(a); // a tap in the same frame as the button still counts
  let mx = (hp('right') ? 1 : 0) - (hp('left') ? 1 : 0), my = (hp('down') ? 1 : 0) - (hp('up') ? 1 : 0);
  if (!inHeld('left') && !inHeld('right')) IN.dashRun = false;
  const running = (inHeld('run') || IN.dashRun) && mx !== 0;
  // attack in progress
  if (p.st === 'atk') {
    const a = p.atk, A = a.A; a.t += dt;
    if (A.move) p.x += p.dir * A.move * dt * (a.t < A.d * 0.8 ? 1 : 0.3);
    if (A.air) { p.x += p.vx * dt; if (A.slam && p.z > 0) p.vz = Math.min(p.vz, -260); if (p.z <= 0 && a.t > 0.05) { if (A.slam) { a.t = A.a[0]; const A2 = Object.assign({}, A, { a: [0, 1] }); doHits(p, A2, a); ring(p.x, p.y, 70); AU.sfx('boom'); AU.sfx('boing'); G.shake = 9; G.freeze = 0.12; dust(p.x - 10, p.y); dust(p.x + 10, p.y); for (const pr of G.sc.props) if (Math.abs(pr.x - p.x) < 80 && !pr.dead) pr.shk = 0.4; unlockAch('barriga'); p.landT = 0.3; } p.st = 'idle'; p.atk = null; AU.sfx('land', 0.6); return physics(p, dt); } }
    if (A.pose === 'spin' && Math.floor(a.t / 0.07) !== Math.floor((a.t - dt) / 0.07)) p.dir *= -1;
    if (A.multi) { a.mt += dt; if (a.mt > A.multi) { a.mt = 0; a.hit.clear(); } }
    if (a.t >= A.a[0] && a.t <= A.a[1]) doHits(p, A, a);
    if (A.ult && a.t > 0.2 && a.t < 1.6) { G.shake = Math.max(G.shake, 2); if (Math.random() < 0.3) spawnPart(p.x + rr(-20, 20), p.y, 30, { col: '#ffe040', vz: 60, life: 0.5 }); }
    if (A.quake && a.t > 0.5 && !a.q) { a.q = 1; doQuake(); }
    if (A.volumen && a.t > 0.6 && !a.q) { a.q = 1; ring(p.x, p.y, 120); ring(p.x, p.y, 70); AU.sfx('flex'); AU.sfx('boing'); G.zoomPulse = 0.5; unlockAch('volumen'); setTimeout(() => { const e = G.sc.ents.find(x => x.kind === 'enemy' && !x.counted); if (e) say(e, null, { text: tr('¡MARICO, ESO TIENE GRAVEDAD PROPIA!|DUDE, THAT THING HAS ITS OWN GRAVITY!'), force: 1, dur: 3 }); }, 500); }
    // chaining
    if (A.chain && a.t > A.ch && !a.chained) {
      const btn = A.chk ? 'kick' : 'punch';
      if (buffered(btn, 0.25) && IN.last[btn] > a.startPress + 0.01) { a.chained = true; consume(btn); startAtk(p, A.chain); p.atk.startPress = performance.now() / 1000; return; }
    }
    if (a.t >= A.d) { p.st = 'idle'; p.atk = null; if (A.air && p.z > 0) p.st = 'jump'; for (const btn of ['special', 'kick', 'punch']) if ((IN.last[btn] || 0) > a.t0 + 0.05 && buffered(btn, 0.4)) { p.buf = btn; consume(btn); break; } }
    if (p.z > 0 || p.vz) physics(p, dt);
    return;
  }
  // airborne
  if (p.z > 0 || p.vz > 0) {
    p.st = 'jump'; p.x += p.vx * dt; p.y += my * 30 * dt;
    if (mx) { p.vx = mx * Math.max(70, Math.abs(p.vx)); p.dir = mx; }
    if (inPress('kick') && !p.jkUsed) { p.jkUsed = true; startAtk(p, my > 0 ? 'slam' : 'jkick'); p.atk.startPress = 99; }
    else if (inPress('punch') && !p.jkUsed) { p.jkUsed = true; startAtk(p, 'jkick'); p.atk.startPress = 99; }
    physics(p, dt); return;
  }
  p.jkUsed = false;
  // actions (with input buffering from the previous attack)
  const now = performance.now() / 1000, buf = p.buf; p.buf = null; const pr = b2 => inPress(b2) || buf === b2; if (buf && IN.pdir && IN.pdir[buf] != null) my = IN.pdir[buf];
  if (inPress('jump')) { p.vz = JUMP_VZ; p.z = 0.1; p.vx = mx * (running ? 130 : 70); AU.sfx('jump'); if (G.carry) { G.carry.coffee -= 22; say(p, null, { text: tr('¡Epa, el café!|Whoa, the coffee!'), force: 1 }); } return physics(p, dt); }
  if (pr('punch')) {
    let nm = 'jab';
    if (p.weapon) { const ok = startAtk(p, 'weapon', weaponAtk(p.weapon)); p.atk.startPress = now; return; }
    if (running) nm = 'charge'; else if (my < 0) nm = 'upper'; else if (my > 0) nm = 'mandarria';
    startAtk(p, nm); p.atk.startPress = now; return;
  }
  if (pr('kick')) { startAtk(p, running ? 'barrigazo' : my < 0 ? 'round' : my > 0 ? 'lipazo' : 'kick'); p.atk.startPress = now; if (running && chance(0.3)) G.sprintGag = 1; return; }
  if (pr('special')) {
    let nm = 'batatazo';
    if (inHeld('run') && !mx) { if (startAtk(p, 'volumen')) p.atk.startPress = now; return; }
    if (my < 0) { if (!G.sv.unlock.terremoto) { say(p, null, { text: tr('Eso lo aprendo en el gimnasio El Tronco.|I\'ll learn that at El Tronco gym.'), force: 1 }); return; } nm = 'terremoto'; }
    if (my > 0) { if (!G.sv.unlock.nacional) { say(p, null, { text: tr('Para eso tengo que ganarme Altamira.|I need to earn Altamira for that.'), force: 1 }); return; } nm = 'nacional'; }
    if (startAtk(p, nm)) p.atk.startPress = now; return;
  }
  if (inPress('act')) { doInteract(p); return; }
  if (inPress('drop') && p.weapon) { throwWeapon(p); return; }
  // movement
  const sp = running ? 135 : 72;
  p.vx = mx * sp; p.vy = my * (running ? 60 : 44);
  if (mx) p.dir = mx;
  p.x += p.vx * dt; p.y += p.vy * dt;
  if (mx || my) { p.st = running ? 'run' : 'walk'; p.idleT = 0; p.react = null; if (G.carry && running) G.carry.coffee -= 18 * dt; }
  else {
    p.st = 'idle'; p.idleT += dt;
    if (p.react) { p.reactT -= dt; if (p.reactT <= 0) { p.react = null; p.reactForced = 0; } }
    else if (p.relaxed && p.idleT > 3.5) { p.react = pick(RELAX_REACTS); p.reactT = 2.2; if (p.react === 'pat') AU.sfx('pat'); p.idleT = 0.5; if (p.react === 'flex') { AU.sfx('flex', 0.7); calfAlarm(p); } if (chance(0.35)) say(p, G.rain ? 'rRain' : nightness(G.day) > 0.5 ? 'rNight' : 'rIdle'); if (chance(0.2)) birdLand(p); }
  }
  physics(p, dt);
}
const RELAX_AFTER = 5;   // seconds without combat before Ricardo relaxes
const RELAX_REACTS = ['pat', 'scratchb', 'calves', 'stretch', 'look', 'yawn', 'laugh', 'salsa', 'belly', 'breath', 'watch', 'flex'];
function calfAlarm(p) { if (G.sc.id !== 'street') return; if (chance(0.4)) setTimeout(() => AU.sfx('alarm', 0.5), 200); G.flexes = (G.flexes || 0) + 1; }
function birdLand(p) { if (G.sc.id === 'street') G.shoulderBird = 4; }
function physics(e, dt) {
  const sc = G.sc;
  if (e.z > 0 || e.vz > 0) {
    e.z += e.vz * dt; e.vz -= GRAV * dt;
    if (e.z <= 0) {
      e.z = 0;
      if (e.vz < -260 && (e.st === 'fall' || e.st === 'ko')) { e.vz = -e.vz * 0.35; e.z = 0.1; AU.sfx('land', 0.7); dust(e.x, e.y); G.shake = Math.max(G.shake, 2); }
      else { e.vz = 0; if (e.kind === 'ricardo' && e.st === 'jump') { e.st = 'idle'; e.landT = LAND_T; dust(e.x, e.y); AU.sfx('land', 0.5); } onLand(e); }
    }
    if (e.kind !== 'ricardo') e.x += e.vx * dt;
  } else if (e.kind !== 'ricardo') {
    e.x += e.vx * dt; e.y += e.vy * dt;
    const f = Math.pow(0.0015, dt); e.vx *= f; e.vy *= f;
  }
  if (e.kind !== 'ricardo' && (e.st === 'ko' || e.st === 'fall') && Math.abs(e.vx) > 110) for (const pr of sc.props) if (!pr.dead && !PROPS[pr.kind].protect && Math.abs(pr.x - e.x) < (pr.w || 6) + 4 && Math.abs(pr.y - e.y) < 10) { breakProp(pr, e); e.vx *= -0.45; G.shake = Math.max(G.shake, 4); addFloat(e.x, e.y - 30, '¡CRAC!', '#ffb040'); break; }
  // bounds
  const minX = 8, maxX = sc.w - 8;
  if (e.x < minX) { e.x = minX; if (e.kind !== 'ricardo' && e.vx < -120) { e.vx = -e.vx * 0.4; G.shake = Math.max(G.shake, 3); } }
  if (e.x > maxX && !(e.st === 'flee' && e.kind !== 'ricardo')) { e.x = maxX; if (e.kind !== 'ricardo' && e.vx > 120) { e.vx = -e.vx * 0.4; G.shake = Math.max(G.shake, 3); } }
  e.y = clamp(e.y, sc.top, sc.bot);
}
function onLand(e) {
  if (e.st === 'fall') { e.st = 'down'; e.stT = 0; dust(e.x, e.y); AU.sfx('land'); }
  else if (e.st === 'ko') { e.st = 'kod'; e.stT = 0; dust(e.x, e.y); AU.sfx('ko', 0.6); if (e.kind === 'enemy') onEnemyKO(e); }
}
function hitBox(p, A, e) {
  const dy = Math.abs(e.y - p.y); if (dy > (A.dy || 12)) return false;
  const rel = (e.x - p.x) * (A.around ? 1 : p.dir);
  if (A.around) return Math.abs(rel) <= A.r[1];
  return rel >= A.r[0] - (e.w || 6) && rel <= A.r[1] + (e.w || 6) * 0.5 && Math.abs((p.z || 0) - (e.z || 0)) < 40;
}
function doHits(p, A, a) {
  const sc = G.sc; let any = false;
  for (const e of sc.ents) {
    if (e.dead || a.hit.has(e.id) || e.st === 'kod' || e.st === 'ko' || e.st === 'flee' && e.kind === 'enemy' && e.defeated || e.invul) continue;
    if (e.kind !== 'enemy' && e.kind !== 'npc') continue;
    if (e.kind === 'npc' && A.ult && false) continue;
    if (!hitBox(p, A, e)) continue;
    a.hit.add(e.id); hitEnt(e, A, p); any = true;
    if (A.weapon && p.weapon) { p.wdur--; if (p.wdur <= 0) breakWeapon(p); }
  }
  for (const pr of sc.props) {
    if (pr.dead || a.hit.has('p' + pr.id) || pr.kind === 'scale' || PROPS[pr.kind].protect) continue;
    if (!hitBox(p, A, pr)) continue; a.hit.add('p' + pr.id); hitProp(pr, A, p); any = true;
  }
  if (any) { trinidad(a.name || (A.pose === 'charge' ? 'charge' : ''), A); if (A.belly) unlockAch('lipa'); if (A.big) G.impact = { x: p.x + p.dir * 22, y: p.y - 30, t: 0 };
    G.freeze = A.big ? 0.13 : 0.07; G.shake = Math.max(G.shake, A.shake || 1.5); if (A.weapon) AU.sfx(WEAPONS[A.weapon].sfx); else AU.sfx(A.sfx); if (A.shock && !a.sh) { a.sh = 1; ring(p.x + p.dir * 20, p.y, 50); } juiceAfterHits(); }
  if (A.shock && !a.sh && a.t > A.a[0]) { a.sh = 1; ring(p.x + p.dir * 20, p.y, 50); AU.sfx('boom', 0.6); G.shake = 5; }
}
const POWS = ['¡PAF!', '¡POW!', '¡TAS!', '¡PUM!', '¡ZAS!', '¡CRAC!', '¡PLOMO!'];
function hitEnt(e, A, src) {
  const dmg = Math.round(A.dmg * rr(0.9, 1.12));
  const dir = Math.sign(e.x - src.x) || src.dir;
  e.flash = 0.14; e.hp -= dmg; e.lastHitBy = A;
  spark(e.x - dir * 2, e.y - e.z - (e.boss ? 34 : 22), A.big);
  addFloat(e.x, e.y - e.z - (e.boss ? 52 : 40), String(dmg), A.big ? '#ffe040' : '#ffffff');
  if (A.big && chance(0.5)) addFloat(e.x + rr(-8, 8), e.y - 30, pick(POWS), '#ff5030', 1);
  juiceHit(e, A, src, dir);   // optional presentation (experimental builds only)
  if (e.kind === 'enemy') { G.combo++; G.comboT = 1.8; G.meter = Math.min(100, G.meter + (A.cost ? 1 : 3)); G.score += dmg * (1 + Math.floor(G.combo / 5)) * (G.foodBuff > 0 ? 2 : 1); comboCheck(); }
  if (e.kind === 'npc') onCivHit(e);
  if (e.boss && BOSS_HOOKS[e.boss] && BOSS_HOOKS[e.boss].onHit && e.hp > 0) BOSS_HOOKS[e.boss].onHit(e, dmg);
  if (e.boss && e.hp <= 0) { if (!e.beaten) { e.beaten = 1; bossDefeat(e); } return; }
  if (e.boss) { e.vx = dir * Math.min(A.kb, 120) * 0.5; e.st = e.st === 'windup' || e.st === 'charge' ? e.st : 'hurt'; e.stT = 0; if (A.launch > 200 || A.ult) { e.vz = 120; e.z = 0.1; e.st = 'fall'; } bossHurt(e); return; }
  e.vx = dir * A.kb * (e.heavy ? 0.6 : 1); e.dir = -dir;
  if (A.spin || (A.big && A.launch && chance(0.45))) e.spinT = A.spin ? 0.5 : 0.35;
  if (e.hp <= 0) { e.st = 'ko'; e.stT = 0; e.vz = Math.max(A.launch || 0, 150); e.z = Math.max(e.z, 0.5); e.vx = dir * Math.max(A.kb, 170); if (A.ult || A.big) G.slowT = 0.35; if (e.kind === 'enemy') { G.score += 100; } }
  else if (A.launch || A.kb > 150 || e.z > 0) { e.st = 'fall'; e.stT = 0; e.vz = Math.max(A.launch || 0, e.z > 0 ? 80 : 90); e.z = Math.max(e.z, 0.5); }
  else { e.st = 'hurt'; e.stT = 0; e.stun = A.stun || 0.3; if (chance(0.25) && e.kind === 'enemy') say(e, null, { text: tr(pick(['¡AY!|OW!', '¡Coño!|Dammit!', '¡Mamá!|Mommy!', '¡Uf!|Oof!'])) }); }
  if (e.mount) { e.mount = null; }
}
function hitProp(pr, A, src) {
  pr.hp -= A.dmg; pr.flash = 0.12; pr.shk = 0.2; spark(pr.x, pr.y - 10, false);
  if (pr.hp <= 0) breakProp(pr, src);
}
function breakProp(pr, src) {
  pr.dead = true; const bsc = G.sc; (bsc.brokenSids = bsc.brokenSids || []).push(pr.sid); const d = PROPS[pr.kind]; AU.sfx('brk');
  for (let i = 0; i < 14; i++) spawnPart(pr.x + rr(-6, 6), pr.y, rr(4, 18), { col: pick(d.debris.length ? d.debris : ['#aaa']), vx: rr(-90, 90), vy: rr(-20, 20), vz: rr(60, 200), life: rr(0.6, 1.4), sz: ri(1, 3), grav: 1 });
  if (pr.kind === 'crate') for (let i = 0; i < 6; i++) spawnPart(pr.x, pr.y, 10, { col: pick(['#e8a020', '#e03030', '#60b030', '#f0d040']), vx: rr(-140, 140), vy: rr(-30, 30), vz: rr(80, 220), life: 2.2, sz: 3, grav: 1 });
  G.stats.broken++;
  if (pr.drop) dropItem(pr.drop, pr.x, pr.y);
  else if (d.drops && chance(d.drop)) dropItem(pick(d.drops), pr.x, pr.y);
  else if (d.drop && chance(d.drop)) dropItem(pick(['periodico', 'escoba', 'pan', 'arepa', 'sarten', 'bate', 'cono', 'platano', 'paraguas', 'f_cachito', 'f_empanada', 'f_malta', 'f_cachito']), pr.x, pr.y);
  // shopkeeper complaints
  const sc = G.sc;
  if (sc.id === 'arepera' && (pr.kind === 'chair' || pr.kind === 'table')) talkAmbient('arepera', 2);
  if (sc.id === 'mercado' && pr.kind === 'crate') talkAmbient('mercado', 0);
  if (sc.id === 'arturos') talkAmbient('arturos', 0);
  if (pr.onBreak) pr.onBreak();
}
function talkAmbient(cat, idx) { const n = G.sc.ents.find(e => e.kind === 'npc' && e.role === 'staff' && !e.st.startsWith('k')); if (n) say(n, null, { text: tr(L[cat][idx]), force: 1 }); }
function dropItem(id, x, y) { G.sc.picks.push({ id, x: x + rr(-4, 4), y: clamp(y + rr(-3, 6), G.sc.top, G.sc.bot), z: 10, vz: 90, t: 0 }); }
function breakWeapon(p) { addFloat(p.x, p.y - 56, tr('¡SE PARTIÓ!|IT BROKE!'), '#ff8040'); for (let i = 0; i < 10; i++) spawnPart(p.x + p.dir * 14, p.y, 30, { col: WEAPONS[p.weapon].segs[0][2], vx: rr(-80, 80), vz: rr(40, 160), life: 1, grav: 1 }); p.weapon = null; AU.sfx('brk'); }
function throwWeapon(p) {
  const id = p.weapon; p.weapon = null; AU.sfx('whoosh');
  G.sc.proj.push({ id, x: p.x + p.dir * 10, y: p.y, z: 30, vx: p.dir * 260, t: 0, dur: p.wdur, back: !!WEAPONS[id].throwBack, owner: p, hit: new Set() });
  p.st = 'atk'; p.atk = { A: { d: 0.25, a: [9, 9], r: [0, 0], pose: 'punch', dmg: 0 }, t: 0, hit: new Set() };
}
function comboCheck() {
  if (G.combo > G.bestCombo) G.bestCombo = G.combo;
  if (G.combo > 0 && G.combo % 5 === 0) { announce(tr(pick(ANNOUNCE)), pick(['#ffe040', '#40e0ff', '#ff60a0'])); AU.sfx('combo'); if (G.combo >= 10 && chance(0.5)) say(G.p, 'rCombo'); }
  if (G.combo >= 20) unlockAch('gym');
  if (G.combo >= 15 && !G.bassSolo) { G.bassSolo = 1; G.bassT = 8; }
}

// ---------- Ricardo gets "hit" (nothing happens to him. ever.) ----------
function ricardoHit(att) {
  const p = G.p; AU.sfx('clang', 0.8); spark(p.x + att.dir * -4, p.y - 32, false, '#c8e8ff');
  G.stats.absorbed++; if (G.stats.absorbed >= 50) unlockAch('nodano');
  if (chance(0.25)) setTimeout(() => AU.sfx('trombone', 0.7), 150);
  if (p.st === 'idle' || p.st === 'walk') { p.react = pick(['yawn', 'watch', 'scratchb', 'stare', 'lookbelly', 'laugh', 'pat']); p.reactT = 1.2; p.idleT = 0; p.reactForced = 1; }
  p.calmT = 0;
  if (p.sayCD <= 0 && chance(0.55)) say(p, 'rHit', { cd: 2.5 });
  if (G.carry) { G.carry.coffee -= 12; }
  p.jigT = 0.6; G.stats.rebote = (G.stats.rebote || 0) + 1; if (G.stats.rebote >= 15) unlockAch('blindaje');
  AU.sfx('boing', 0.8); addFloat(p.x + att.dir * -6, p.y - 40, pick(['¡BOING!', '¡BOIIING!', '¡PLONK!']), '#ffd0a0');
  att.fails = (att.fails || 0) + 1;
  if (!att.boss && chance(0.35)) { att.st = 'fall'; att.stT = 0; att.vz = 120; att.z = 1; att.vx = -att.dir * 150; say(att, null, { text: tr(pick(['¡ME REBOTÓ LA LIPA!|THE BELLY BOUNCED ME!', '¡Eso es un colchón de acero!|That\'s a steel mattress!', '¡¿Qué es esa barriga?!|What IS that belly?!'])), force: 1 }); }
  else { att.st = 'ouch'; att.stT = 0; att.vx = -att.dir * 40; if (chance(0.5)) say(att, 'ouch'); }
}

// ---------- enemies ----------
const ETYPES = {
  choro: { hp: [35, 50], spd: 46, cd: 1.4, lines: 'choroTaunt', ko: 'choroKO', score: 150 },
  malandro: { hp: [60, 90], spd: 52, cd: 1.0, lines: 'malandroThreat', ko: 'choroKO', score: 250 },
  motorizado: { hp: [80, 80], spd: 50, cd: 1.2, lines: 'motoPark', ko: 'choroKO', score: 300 },
  buscapleitos: { hp: [100, 100], spd: 55, cd: 1.0, lines: 'buscaStart', ko: 'choroKO', score: 350 },
  pavosaurio: { hp: [120, 120], spd: 48, cd: 1.3, lines: 'pavoShoes', ko: 'choroKO', score: 400, dodge: 0.25 },
  gymbro: { hp: [150, 150], spd: 44, cd: 1.5, lines: 'gymbro', ko: 'choroKO', score: 450, heavy: 1 },
};
function mkEnemy(type, x, y, tag) {
  const d = ETYPES[type]; const hp = ri(d.hp[0], d.hp[1]);
  const e = mkEnt('enemy', x, y, { etype: type, hp, maxhp: hp, look: mkEnemyLook(type), cd: rr(0.5, 1.5), tag, st: 'approach', heavy: d.heavy, fails: 0, slot: chance(0.5) ? 1 : -1 });
  if (type === 'motorizado') { e.st = 'ride'; e.mount = pick(['#e03030', '#2060e0', '#202020', '#f0c020']); }
  return e;
}
function spawnGroup(types, tag, side) {
  const sc = G.sc, p = G.p, list = [];
  types.forEach((t, i) => {
    const s = side || (i % 2 ? 1 : -1);
    let x = clamp(G.camX + (s > 0 ? W + 20 + i * 12 : -20 - i * 12), 10, sc.w - 10);
    if (sc.id !== 'street') x = s > 0 ? sc.w - 20 : 20;
    const e = mkEnemy(t, x, clamp(p.y + rr(-20, 20), sc.top, sc.bot), tag); e.dir = -s;
    if (t === 'motorizado') e.rv = -s * 150;
    sc.ents.push(e); list.push(e);
  });
  return list;
}
function aiTokens() { return G.sc.ents.filter(e => e.kind === 'enemy' && (e.st === 'windup' || e.st === 'strike')).length; }
function updEnemy(e, dt) {
  e.t += dt; e.stT += dt; if (e.flash > 0) e.flash -= dt; if (e.sayCD > 0) e.sayCD -= dt; if (e.spinT > 0) { e.spinT -= dt; if (Math.floor(e.spinT * 25) % 2) e.dir *= -1; }
  const p = (e.tgt && !e.tgt.dead) ? e.tgt : G.p, d = ETYPES[e.etype] || { spd: 50, cd: 1.2 }, dx = p.x - e.x, dy = p.y - e.y, adx = Math.abs(dx);
  if (G.talk && !e.boss) { physics(e, dt); return; }
  if (e.boss) { updBoss(e, dt); physics(e, dt); return; }
  switch (e.st) {
    case 'ride': {
      e.x += e.rv * dt; e.moving = true; if ((e.rv > 0 && e.x > p.x - 60) || (e.rv < 0 && e.x < p.x + 60) || e.stT > 3) { e.rv = 0; e.st = 'dismount'; e.stT = 0; G.sc.motos.push({ x: e.x, y: e.y, dir: e.dir, col: e.mount, owner: e.id }); e.mount = null; say(e, 'motoPark', { force: 1 }); }
      break;
    }
    case 'dismount': if (e.stT > 0.6) e.st = 'approach'; break;
    case 'approach': case 'circle': {
      e.dir = dx > 0 ? 1 : -1; if (adx > 160 && e.cd > 0.5) e.cd -= dt * 0.5; e.cd -= dt;
      const tok = aiTokens();
      const wantAtk = e.cd <= 0 && tok < 2;
      const tx = p.x - (wantAtk ? 24 : 54) * (e.x < p.x ? 1 : -1), ty = p.y + (wantAtk ? 0 : Math.sin(e.t + e.id) * 14);
      const vx = clamp(tx - e.x, -1, 1) * d.spd * (Math.abs(tx - e.x) > 3 ? 1 : 0), vy = clamp(ty - e.y, -1, 1) * d.spd * 0.6 * (Math.abs(ty - e.y) > 2 ? 1 : 0);
      e.x += vx * dt; e.y += vy * dt; e.moving = Math.abs(vx) + Math.abs(vy) > 5;
      if (wantAtk && adx < 30 && Math.abs(dy) < 8) { e.st = 'windup'; e.stT = 0; if (chance(0.3)) say(e, d.lines); }
      if (e.sayCD <= 0 && chance(0.004)) say(e, d.lines);
      if (e.etype === 'gymbro' && chance(0.003)) { e.st = 'flex'; e.stT = 0; say(e, 'gymbro', { force: 1 }); }
      if (e.fails >= 3 && chance(0.004)) { if (chance(0.5)) { e.st = 'surrender'; e.stT = 0; say(e, 'surrender', { force: 1 }); } else { e.st = 'flee'; e.stT = 0; say(e, 'flee', { force: 1 }); AU.sfx('squeak'); } }
      if (G.sc.ents.filter(x => x.kind === 'enemy' && x.st === 'approach').length >= 2 && G.argueCD <= 0 && chance(0.003)) argue();
      break;
    }
    case 'windup': e.dir = dx > 0 ? 1 : -1; if (e.stT > 0.38) { e.st = 'strike'; e.stT = 0; AU.sfx('whoosh', 0.5); } break;
    case 'strike': if (e.stT > 0.06 && !e.didHit) { e.didHit = 1; if (adx < 34 && Math.abs(dy) < 10) { if (p !== G.p) cakeHit(e, p); else ricardoHit(e); } } if (e.stT > 0.25) { e.didHit = 0; e.st = 'recover'; e.stT = 0; } break;
    case 'recover': if (e.stT > 0.4) { e.st = 'approach'; e.cd = d.cd + rr(0, 1); } break;
    case 'ouch': if (e.stT > 1.0) { e.st = 'approach'; e.cd = d.cd + rr(0.5, 1.2); } break;
    case 'flex': if (e.stT > 1.6) e.st = 'approach'; break;
    case 'hurt': if (e.stT > (e.stun || 0.3)) { e.st = 'approach'; e.cd = Math.min(e.cd, 0.6); if (d.dodge && chance(d.dodge)) { e.y += chance(0.5) ? 16 : -16; } } break;
    case 'down': if (e.stT > 0.8) { e.st = 'getup'; e.stT = 0; } break;
    case 'getup': if (e.stT > 0.35) { e.st = 'approach'; e.cd = 0.8; if (chance(0.15)) say(e, null, { text: tr(pick(['¿¡Qué!?|What?!', '¿Eso fue una barriga?|Was that a belly?', 'Ya va, ya va...|Hold on, hold on...'])) }); if (e.fails >= 2 && chance(0.4)) { e.st = 'flee'; say(e, 'flee', { force: 1 }); } } break;
    case 'kod': if (e.stT > 2.6) { e.st = 'dizzy'; e.stT = 0; } break;
    case 'dizzy': if (e.stT > 1.0) { e.st = 'flee'; e.stT = 0; e.defeated = true; } break;
    case 'surrender': if (e.stT > 2.6) { e.st = 'flee'; e.stT = 0; if (!e.defeated) { e.defeated = true; onEnemyKO(e, true); } } break;
    case 'flee': {
      const away = dx > 0 ? -1 : 1; e.dir = away; e.x += away * 120 * dt; e.moving = true;
      const moto = G.sc.motos.find(m => m.owner === e.id); if (moto && Math.abs(moto.x - e.x) < 12) { G.sc.motos.splice(G.sc.motos.indexOf(moto), 1); e.mount = moto.col; e.st = 'rideaway'; }
      if (e.x < G.camX - 40 || e.x > G.camX + W + 40 || e.x < 2 || e.x > G.sc.w - 2) { e.dead = true; if (!e.defeated) { e.defeated = true; onEnemyKO(e, true); } }
      break;
    }
    case 'rideaway': e.x += e.dir * 200 * dt; if (e.x < G.camX - 60 || e.x > G.camX + W + 60) { e.dead = true; if (!e.defeated) { e.defeated = true; onEnemyKO(e, true); } } break;
  }
  physics(e, dt);
}
function onEnemyKO(e, silent) {
  if (e.counted) return; e.counted = true;
  G.stats.ko++; if (!silent) { if (chance(0.5)) say(e, ETYPES[e.etype] ? ETYPES[e.etype].ko : 'choroKO', { force: 1, dur: 2.2 }); }
  G.score += (ETYPES[e.etype] || { score: 200 }).score;
  if (e.tag) missionEvent('defeat', e);
  if (chance(0.12)) dropItem(pick(['f_cachito', 'f_malta', 'chancleta', 'periodico']), e.x, e.y);
  if (!G.sc.ents.some(x => x.kind === 'enemy' && !x.counted) && chance(0.6)) setTimeout(() => say(G.p, 'rWin'), 700);
}
function argue() {
  const es = G.sc.ents.filter(x => x.kind === 'enemy' && x.st === 'approach'); if (es.length < 2) return;
  G.argueCD = 25; const ex = pick(L.argue);
  sayLater(es[0], tr(ex[0]), 0); sayLater(es[1], tr(ex[1]), 1.3); sayLater(es[0], tr(ex[2]), 2.6);
}

// ---------- civilians ----------
const ROLES = ['business', 'jogger', 'senora', 'viejo', 'worker', 'trendy', 'tourist', 'none', 'none', 'business', 'senora', 'gym'];
function mkCiv(x, y, role, o = {}) {
  const look = mkPerson(role);
  return mkEnt('npc', x, y, Object.assign({ role, look, hp: 30, maxhp: 30, st: 'walk', tx: x, spd: role === 'jogger' ? 70 : rr(22, 34), home: x }, o));
}
function onCivHit(e) {
  G.stats.civ++;
  if (e.sayCD <= 0 || chance(0.5)) say(e, 'civHit', { force: 1 });
  for (const n of G.sc.ents) if (n.kind === 'npc' && n !== e && Math.abs(n.x - e.x) < 120 && n.st === 'walk' && chance(0.5)) { n.st = 'scared'; n.stT = 0; if (chance(0.3)) say(n, 'civScared'); }
}
function updNPC(e, dt) {
  e.t += dt; e.stT += dt; if (e.flash > 0) e.flash -= dt; if (e.sayCD > 0) e.sayCD -= dt; if (e.spinT > 0) { e.spinT -= dt; if (Math.floor(e.spinT * 25) % 2) e.dir *= -1; }
  const p = G.p, dx = p.x - e.x, adx = Math.abs(dx), sc = G.sc;
  e.moving = false;
  if (G.talk && G.talk.who && G.talk.who.includes(e)) { e.dir = dx > 0 ? 1 : -1; physics(e, dt); return; }
  switch (e.st) {
    case 'walk': {
      if (e.fixed) { e.st = 'idle'; break; }
      if (e.chase) e.tx = p.x + (e.x < p.x ? -18 : 18);
      const ddx = e.tx - e.x;
      if (Math.abs(ddx) < 3) { e.st = chance(0.4) ? 'idle' : 'walk'; e.stT = 0; e.tx = clamp(e.home + rr(-180, 180), 20, sc.w - 20); e.ty = rr(sc.top, sc.bot); if (e.st === 'idle') e.idleFor = rr(1.5, 5); }
      else { e.dir = Math.sign(ddx); e.x += e.dir * e.spd * dt; if (e.ty != null) e.y += clamp(e.ty - e.y, -1, 1) * 12 * dt; e.moving = true; }
      if (adx < 50 && Math.abs(p.y - e.y) < 20 && e.sayCD <= 0 && G.seeCD <= 0 && chance(0.02)) { say(e, 'civSee'); G.seeCD = 6; G.stats.seen++; if (G.stats.seen >= 10) unlockAch('marico'); }
      break;
    }
    case 'idle':
      if (!e.fixed && e.stT > (e.idleFor || 3)) { e.st = 'walk'; e.stT = 0; }
      if (e.fixed) { if (e.hx == null) { e.hx = e.x; e.hy = e.y; } const bx = e.hx - e.x, by = e.hy - e.y; if (Math.abs(bx) > 3 || Math.abs(by) > 3) { e.x += clamp(bx, -1, 1) * 40 * dt; e.y += clamp(by, -1, 1) * 25 * dt; e.dir = Math.sign(bx) || e.dir; e.moving = true; break; } }
      if (e.fixed) e.dir = (e.talk && adx < 60) ? (dx > 0 ? 1 : -1) : (e.faceDir || (dx > 0 ? 1 : -1));
      if (adx < 60 && e.sayCD <= 0 && G.seeCD <= 0 && chance(0.008)) { say(e, e.shopCat || (chance(0.5) ? 'civSee' : 'civAmb')); G.seeCD = 5; }
      if (e.sayCD <= 0 && chance(0.002) && G.bubbles.length < 2) say(e, e.shopCat || 'civAmb');
      break;
    case 'scared': e.dir = dx > 0 ? -1 : 1; e.x += e.dir * 90 * dt; e.moving = true; if (e.stT > 2) { e.st = e.fixed ? 'idle' : 'walk'; e.stT = 0; } break;
    case 'dance': e.moving = false; if (e.stT > (e.danceFor || 20)) { e.st = 'walk'; } break;
    case 'hurt': if (e.stT > 0.4) { e.st = 'scared'; e.stT = 0; } break;
    case 'down': if (e.stT > 1.2) { e.st = 'getup'; e.stT = 0; } break;
    case 'getup': if (e.stT > 0.4) { e.st = 'scared'; e.stT = 0; e.hp = Math.max(e.hp, 10); } break;
    case 'kod': if (e.stT > 5) { e.st = 'getup'; e.stT = 0; e.hp = e.maxhp; say(e, 'civRecover', { force: 1 }); } break;
  }
  physics(e, dt);
}

// ---------- bosses ----------
const BOSSES = {
  jefecito: { name: 'EL JEFECITO DE ALTAMIRA|THE ALTAMIRA BOSSMAN', hp: 340, spd: 40,
    intro: [['b', 'Aquí mando yo.|I run this place.'], ['r', '¿Tú eres de la alcaldía?|Are you from city hall?'], ['b', '¡Esta plaza es mía! ¡El obelisco también!|This plaza is mine! The obelisk too!'], ['r', '...'], ['r', 'El obelisco es de todos, pana.|The obelisk belongs to everyone, bro.']],
    lines: ['¡Nadie se mete con el Jefecito!|Nobody messes with the Jefecito!', '¡Te voy a cobrar peaje por pisar la plaza!|I\'ll charge you a toll for this plaza!', '¿Por qué no te duele, marico?|Why doesn\'t it hurt, man?', '¡Mis lentes son de marca!|My shades are designer!'],
    call: '¡MUCHACHOS! ¡VENGAN!|BOYS! GET OVER HERE!', nego: 'Bueno, Ricardo. ¿Y si hablamos como gente civilizada?|Okay, Ricardo. What if we talk like civilized people?', negoR: 'Claro. Hablemos.|Sure. Let\'s talk.',
    defeat: '¡La plaza es tuya! ¡Pero el obelisco lo pago yo!|The plaza is yours! But I\'m still paying for the obelisk!', helpers: ['choro', 'malandro', 'motorizado'] },
  temu: { name: 'EL MISTER VENEZUELA DE TEMU|MISTER VENEZUELA (FROM TEMU)', hp: 380, spd: 36,
    intro: [['b', '¡Esas batatas son operadas!|Those calves are fake!'], ['r', '¿Quieres tocarlas?|Wanna touch them?'], ['b', '¡NO!|NO!'], ['b', '...|...'], ['b', '...¿Pero qué rutina haces?|...But what\'s your routine?']],
    lines: ['¡Yo hago 500 de bíceps diarios!|I do 500 bicep curls a day!', '¡Las piernas son un mito!|Legs are a myth!', '¡Mira este pecho! ¡MÍRALO!|Look at this chest! LOOK AT IT!', '¡Algún día tendré tus batatas!|Someday I\'ll have your calves!'],
    call: '¡BROS! ¡SERIE DE AYUDA!|BROS! HELP SET!', nego: 'Ya va... ¿me pasas tu rutina por WhatsApp?|Wait... can you WhatsApp me your routine?', negoR: 'Camina. Mucho.|Walk. A lot.',
    defeat: '¡Me salté leg day... toda mi vida!|I skipped leg day... my whole life!', helpers: ['gymbro', 'gymbro'] },
};
function mkBoss(id, x, y) {
  const b = BOSSES[id];
  return mkEnt('enemy', x, y, { boss: id, etype: 'boss', look: mkBossLook(id), hp: b.hp, maxhp: b.hp, w: 12, st: 'bidle', heavy: 1, phase: 0, cd: 1.5 });
}
function bossHurt(e) {
  const B = BOSSES[e.boss];
  if (e.sayCD <= 0 && chance(0.3)) { say(e, null, { text: tr(pick(B.lines)) }); e.sayCD = 4; }
  if (e.phase === 0 && e.hp < e.maxhp * 0.6) { e.phase = 1; say(e, null, { text: tr(B.call), force: 1 }); spawnGroup(B.helpers, null); }
  if (e.phase === 1 && e.hp < e.maxhp * 0.25 && e.hp > 0) { e.phase = 2; e.st = 'nego'; e.stT = 0; runTalk([[e, tr(B.nego)], [G.p, '...'], [G.p, tr(B.negoR)]]); }
  if (e.hp <= 0) bossDefeat(e);
}
function updBoss(e, dt) {
  e.t += dt; e.stT += dt; if (e.flash > 0) e.flash -= dt; if (e.sayCD > 0) e.sayCD -= dt;
  const p = G.p, dx = p.x - e.x, adx = Math.abs(dx), B = BOSSES[e.boss];
  if (G.talk) return;
  e.moving = false; if (BOSS_HOOKS[e.boss] && BOSS_HOOKS[e.boss].tick && e.st !== 'kod' && e.st !== 'ko') BOSS_HOOKS[e.boss].tick(e, dt); if (e.dead) return;
  switch (e.st) {
    case 'bidle': case 'approach': {
      e.dir = dx > 0 ? 1 : -1; e.cd -= dt;
      const tx = p.x - 30 * e.dir, ty = p.y;
      if (Math.abs(tx - e.x) > 4) { e.x += Math.sign(tx - e.x) * B.spd * dt; e.moving = true; }
      if (Math.abs(ty - e.y) > 2) { e.y += Math.sign(ty - e.y) * 24 * dt; e.moving = true; }
      if (e.cd <= 0) {
        const r = Math.random();
        if (r < 0.45 && adx < 44) { e.st = 'windup'; e.stT = 0; }
        else if (r < 0.75) { e.st = 'charge'; e.stT = 0; e.chDir = e.dir; say(e, null, { text: e.boss === 'temu' ? tr('¡EMBESTIDA DE PROTEÍNA!|PROTEIN RUSH!') : B.charge ? tr(B.charge) : tr('¡A UN LADO, QUE PASO YO!|OUT OF MY WAY!') }); AU.sfx('horn'); }
        else { e.st = 'slam'; e.stT = 0; }
      }
      break;
    }
    case 'windup': if (e.stT > 0.5) { e.st = 'strike'; e.stT = 0; AU.sfx('whoosh'); } break;
    case 'strike': if (!e.didHit && e.stT > 0.08) { e.didHit = 1; if (adx < 48 && Math.abs(p.y - e.y) < 14) ricardoHit(e); } if (e.stT > 0.35) { e.didHit = 0; e.st = e.st === 'ouch' ? 'ouch' : 'approach'; e.cd = rr(1.2, 2); } break;
    case 'ouch': if (e.stT > 1.1) { e.st = 'approach'; e.cd = 1.4; if (e.sayCD <= 0) { say(e, null, { text: tr(pick(B.lines)) }); e.sayCD = 3; } } break;
    case 'charge': {
      if (e.stT < 0.5) { e.moving = false; break; }
      e.x += e.chDir * 220 * dt; e.moving = true;
      for (const n of G.sc.ents) if (n !== e && n.kind === 'npc' && Math.abs(n.x - e.x) < 14 && Math.abs(n.y - e.y) < 12 && n.st !== 'kod') { n.st = 'fall'; n.vz = 150; n.z = 1; n.vx = e.chDir * 150; }
      for (const pr of G.sc.props) if (!pr.dead && !PROPS[pr.kind].protect && Math.abs(pr.x - e.x) < 12 && Math.abs(pr.y - e.y) < 12) breakProp(pr, e);
      if (!e.didHit && Math.abs(p.x - e.x) < 14 && Math.abs(p.y - e.y) < 12) { e.didHit = 1; ricardoHit(e); e.st = 'stagger'; e.stT = 0; G.shake = 6; AU.sfx('clang'); addFloat(e.x, e.y - 60, tr('¡BOING!|BOING!'), '#fff'); }
      if (e.stT > 2.2 || e.x < 20 || e.x > G.sc.w - 20) { e.didHit = 0; e.st = 'approach'; e.cd = 1.5; }
      break;
    }
    case 'stagger': e.x -= e.chDir * 60 * dt; if (e.stT > 1.4) { e.st = 'approach'; e.didHit = 0; e.cd = 1.2; say(e, null, { text: tr('¿De qué estás hecho? ¿De Ávila?|What are you made of? Mountain?') }); } break;
    case 'slam': if (e.stT > 0.7 && !e.slammed) { e.slammed = 1; ring(e.x, e.y, 80); AU.sfx('boom'); G.shake = 8; for (const n of G.sc.ents) if (n.kind === 'npc' && Math.abs(n.x - e.x) < 90) { n.st = 'fall'; n.vz = 100; n.z = 1; } if (adx < 80) { addFloat(p.x, p.y - 60, tr('*Ricardo ni se movió*|*Ricardo didn\'t budge*'), '#ddd'); setTimeout(() => say(G.p, 'rHit'), 300); } } if (e.stT > 1.3) { e.slammed = 0; e.st = 'approach'; e.cd = 1.8; } break;
    case 'hurt': if (e.stT > 0.25) e.st = 'approach'; break;
    case 'fall': break;
    case 'down': if (e.stT > 0.9) { e.st = 'approach'; e.cd = 0.5; } break;
    case 'nego': if (e.stT > 3) e.st = 'approach'; break;
    case 'kod': if (e.stT > 4 && !e.fled) { e.fled = 1; } break;
  }
  if (e.st === 'fall' && e.z <= 0 && e.vz === 0) { e.st = 'down'; e.stT = 0; }
}
function bossDefeat(e) {
  const B = BOSSES[e.boss];
  e.st = 'ko'; e.vz = 260; e.z = 1; e.vx = (e.x > G.p.x ? 1 : -1) * 200; G.slowT = 1.6; G.freeze = 0.25; G.shake = 12;
  announce(tr('¡JEFE CAYÓ!|BOSS DOWN!'), '#ffe040'); AU.sfx('secret'); G.score += 5000;
  G.boss = null;
  for (const x of G.sc.ents) if (x.kind === 'enemy' && x !== e && !x.counted) { x.st = 'flee'; x.defeated = true; onEnemyKO(x, true); if (chance(0.5)) say(x, 'flee'); }
  setTimeout(() => { say(e, null, { text: tr(B.defeat), force: 1, dur: 3.5 }); G.victoryT = 3; G.p.react = 'salsa'; G.p.reactT = 3; G.p.st = 'idle'; AU.play(G.sc.music || 'salsa'); }, 1400);
  setTimeout(() => missionEvent('boss', e), 2600);
}

// La Santísima Trinidad: Pechazo -> Lipazo -> Batatazo, each landing within 2.5s
function trinidad(name, A) {
  if (!name) return; const now = G.t; G.trin = (G.trin || []).filter(x => now - x.t < 2.5);
  const last = G.trin[G.trin.length - 1];
  if (!last || last.n !== name) G.trin.push({ n: name, t: now });
  const seq = G.trin.map(x => x.n).join(',');
  if (/charge,lipazo,batatazo$/.test(seq)) { G.trin = []; announce(tr('¡LA SANTÍSIMA TRINIDAD!|THE HOLY TRINITY!'), '#ffe040'); AU.sfx('secret'); G.score += 2500; G.meter = 100; G.zoomPulse = 0.6; G.slowT = 0.5; unlockAch('trinidad'); if (G.sv.tracks && !G.sv.tracks.trinidad) unlockTrack('trinidad'); AU.stinger('trinidad', 2); G.stingerT = 3.6; }
}
