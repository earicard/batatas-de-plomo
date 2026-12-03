// ===== ASSETS: external sprite sheets, portraits and background layers (procedural fallback) =====
// Rendering only. Combat, hitboxes and timing stay in 06_entities; sheets just pick frames.
const ASSETS = { img: {}, white: {}, ready: false };
function loadAssets(cb) {
  const keys = Object.keys(ASSET_DATA); let n = keys.length;
  const done = () => { ASSETS.ready = true; cb && cb(); };
  if (!n) return done();
  keys.forEach(k => { const im = new Image(); im.onload = () => { ASSETS.img[k] = im; if (--n === 0) done(); }; im.onerror = () => { console.warn('asset failed to load:', k); if (--n === 0) done(); }; im.src = ASSET_DATA[k]; });
}
const AM = () => ASSET_MANIFEST || {};
// Art pipeline: preview builds may ship experimental sheets characters.ricardo_exp* (each with a "label");
// G.artKey selects which one draws Ricardo (render only; null = live art)
const expKeys = () => Object.keys(AM().characters || {}).filter(k => k.startsWith('ricardo_exp') && sheetForRaw(k));
const artLabel = k => !k || k === 'ricardo' ? 'V4 LIVE' : ((AM().characters[k] || {}).label || k.replace('ricardo_', '').toUpperCase());
function sheetFor(key) {
  if (key === 'ricardo' && G.artKey) { const x = sheetForRaw(G.artKey); if (x) return x; }
  return sheetForRaw(key);
}
function sheetForRaw(key) {
  const d = (AM().characters || {})[key]; if (!d) return null;
  const im = ASSETS.img[d.image]; if (!im) return null;
  if (!d._cols) { d._cols = Math.max(1, Math.floor(im.width / d.frameW)); d._im = im; d.anchor = d.anchor || [d.frameW / 2, d.frameH]; d.density = d.density || 1; d.anims = d.anims || {}; }
  return d;
}
// When an animation is missing, fall back along this chain, then to procedural art.
const ANIM_FALLBACK = { look: 'relaxed', relaxed: 'idle', to_relaxed: 'relaxed', to_fight: 'idle', cross: 'punch', slap: 'punch', uppercut: 'punch', mandarria: 'punch', weapon: 'punch', roundhouse: 'kick', jumpkick: 'kick', batatazo: 'roundhouse',
  pechazo: 'run', barrigazo: 'lipazo', lipazo: 'belly', bellyslam: 'jump', terremoto: 'volumen', nacional: 'volumen', volumen: 'flex', run: 'walk', jump: 'idle', land: 'idle',
  belly: 'idle', pat: 'belly', scratchb: 'pat', scratch: 'idle', flex: 'idle', breath: 'idle', laugh: 'idle', watch: 'idle', yawn: 'idle', stretch: 'idle', salsa: 'idle', victory: 'salsa', bellyhit: 'idle',
  windup: 'idle', strike: 'punch', ouch: 'hurt', hurt: 'idle', getup: 'idle', dizzy: 'idle', surrender: 'idle', flee: 'walk', dance: 'idle', ride: 'idle', taunt: 'idle', charge: 'walk', slam: 'strike', nego: 'idle', fall: 'ko', down: 'ko', kod: 'ko' };
function resolveAnim(d, name) { let n = name, g = 0; while (n && !d.anims[n] && g++ < 8) n = ANIM_FALLBACK[n]; return n && d.anims[n] ? n : null; }
function animFrame(d, name, t, sync, win) {
  const a = d.anims[name], fr = a.frames; let k;
  if (sync != null && win && a.contact) k = contactFrame(a, clamp(sync, 0, 0.999), win, t);
  else if (sync != null) {
    if (a.syncWeights) { const tot = a.syncWeights.reduce((x, y) => x + y, 0); let acc = 0, s2 = clamp(sync, 0, 0.999) * tot; k = 0; while (k < fr.length - 1 && s2 >= acc + a.syncWeights[k]) { acc += a.syncWeights[k]; k++; } }
    else k = Math.min(fr.length - 1, Math.floor(clamp(sync, 0, 0.999) * fr.length));
  }
  else if (animDurations(a)) { const du = a._dur, tot = a._durTot; let tt = a.loop === false ? Math.min(t, tot - 1e-3) : t % tot; k = 0; while (tt >= du[k] && k < fr.length - 1) { tt -= du[k]; k++; } }
  else { const step = Math.floor(t * (a.fps || 8)); k = a.loop === false ? Math.min(fr.length - 1, step) : step % fr.length; }
  // frames may repeat a cell (e.g. ping-pong / holds) — the returned k identifies the sequence position, i the cell
  const f = fr[k]; return typeof f === 'number' ? { i: f, k } : Object.assign({ k }, f);
}
// provisional attack art ("contact": [c0, c1] sequence positions, 0-based): pre-contact frames fill [0, start of the real damage
// window], the contact frames cover the whole window (cycling every "contactLoop" s when given, e.g. a spin), the rest fill the
// recovery — so the contact pose is on screen for the attack's actual hit frames whatever its ATK timing (weapons included)
function contactFrame(a, s, win, t) {
  const n = a.frames.length, c0 = a.contact[0], c1 = a.contact[1], w0 = Math.min(win[0], 1), w1 = Math.min(Math.max(win[1], w0), 1);
  const seg = (lo, hi, i0, i1) => i1 < i0 ? i0 : Math.min(i1, i0 + Math.floor((s - lo) / Math.max(hi - lo, 1e-6) * (i1 - i0 + 1)));
  if (s < w0) return c0 > 0 ? seg(0, w0, 0, c0 - 1) : c0;
  if (s < w1 || c1 >= n - 1) { if (a.contactLoop) return c0 + Math.floor((s - w0) * (win[2] || 1) / a.contactLoop) % (c1 - c0 + 1); return seg(w0, w1, c0, c1); }
  return seg(w1, 1, c1 + 1, n - 1);
}
// per-frame durations: anim.durations[] or frame objects with "d" (seconds); falls back to fps
function animDurations(a) {
  if (a._dur === undefined) { const fr = a.frames; a._dur = a.durations ? a.durations.slice() : fr.some(f => typeof f === 'object' && f.d) ? fr.map(f => (typeof f === 'object' && f.d) || 1 / (a.fps || 8)) : null; a._durTot = a._dur ? a._dur.reduce((x, y) => x + y, 0) : 0; }
  return a._dur;
}
function sheetWhite(d) { if (!ASSETS.white[d.image]) { const [cv, c] = mkCanvas(d._im.width, d._im.height); c.drawImage(d._im, 0, 0); c.globalCompositeOperation = 'source-in'; c.fillStyle = '#fff'; c.fillRect(0, 0, cv.width, cv.height); ASSETS.white[d.image] = cv; } return ASSETS.white[d.image]; }
function drawSheetFrame(c, d, f, x, y, dir, white, sc = 1) {
  const den = d.density, col = f.i % d._cols, row = Math.floor(f.i / d._cols), ax = f.ax != null ? f.ax : d.anchor[0], ay = f.ay != null ? f.ay : d.anchor[1];
  c.save(); c.translate(Math.round(x), Math.round(y)); c.scale(dir * (d.facing || 1) * (f.flip ? -1 : 1) * sc / den, sc / den);
  c.drawImage(white ? sheetWhite(d) : d._im, col * d.frameW, row * d.frameH, d.frameW, d.frameH, -ax, -ay, d.frameW, d.frameH); c.restore();
}
// weapon attachment point in game pixels relative to the feet (facing right)
function sheetHand(d, name, f) { const h = f.hand || d.anims[name].hand || d.hand; if (!h) return null; return [(f.flip ? -1 : 1) * (h[0] - d.anchor[0]) / d.density, (h[1] - d.anchor[1]) / d.density, h[2] != null ? h[2] : -1]; }
const POSE2ANIM = { punch: 'punch', punch2: 'cross', slap: 'slap', kick: 'kick', kickhi: 'roundhouse', jkick: 'jumpkick', upper: 'uppercut', mandarria: 'mandarria', charge: 'pechazo', lipazo: 'lipazo', barrigazo: 'barrigazo', slam: 'bellyslam', spin: 'batatazo', quake: 'terremoto', nacional: 'nacional', volumen: 'volumen', weapon: 'weapon' };
const REACT2ANIM = { flex: 'flex', pat: 'pat', scratchb: 'scratchb', scratch: 'scratch', salsa: 'salsa', belly: 'belly', breath: 'breath', laugh: 'laugh', watch: 'watch', yawn: 'yawn', calves: 'flex', lookbelly: 'belly', stretch: 'stretch', stare: 'idle', look: 'look' };
function ricardoAnim(p) {
  if (p.st === 'atk') { const A = p.atk.A; return [POSE2ANIM[A.pose] || 'punch', p.atk.t / A.d, null, [A.a[0] / A.d, A.a[1] / A.d, A.d]]; }
  // jump/land frames may be driven by the real physics (manifest sync "air" / "land"): the art follows the engine, never the reverse
  if (p.st === 'jump') { const d = sheetFor('ricardo'), a = d && d.anims[resolveAnim(d, 'jump')]; return ['jump', a && a.sync === 'air' ? clamp((JUMP_VZ - p.vz) / (2 * JUMP_VZ), 0, 0.999) : null]; }
  if (p.st === 'walk' || p.st === 'run') return [p.st, null];
  if (p.landT > 0) { const d = sheetFor('ricardo'), a = d && d.anims[resolveAnim(d, 'land')]; return ['land', a && a.sync === 'land' ? clamp(1 - p.landT / LAND_T, 0, 0.999) : null]; }
  if (p.jigT > 0 && !p.react) return ['bellyhit', null];
  if (p.react) return [G.victoryT > 0 ? 'victory' : (REACT2ANIM[p.react] || 'idle'), null];
  // fighting idle <-> relaxed idle, with optional one-shot transition animations from the sheet
  const tr2 = p.relaxed ? 'to_relaxed' : 'to_fight', d = sheetFor('ricardo'), ta = d && d.anims[tr2];
  if (ta && p.relaxFlipT != null) { const dur = animDurations(ta) ? ta._durTot : ta.frames.length / (ta.fps || 10), k = (G.t - p.relaxFlipT) / dur; if (k >= 0 && k < 1) return [tr2, k]; if (k >= 1) return [p.relaxed ? 'relaxed' : 'idle', null, G.t - p.relaxFlipT - dur]; }   // the breathing cycle starts on its frame 1 right where the transition ends
  return [p.relaxed ? 'relaxed' : 'idle', null];
}
function npcAnim(e) {
  const st = e.st;
  // (checked first: idle / walk would otherwise return below) friendly NPCs standing still: conversation (in a talk or speaking a bubble), phone, shop work — each falls back to idle
  if (e.kind === 'npc' && (st === 'idle' || st === 'walk') && !e.moving) {
    if ((G.talk && G.talk.who && G.talk.who.includes(e)) || G.bubbles.some(b => b.e === e)) return ['talk', null];
    if (e.phoneIdle) return ['phone', null];
    if (e.role === 'staff' && e.fixed) return ['work', null];
  }
  if (['approach', 'circle', 'walk', 'bidle', 'idle', 'scared', 'flee'].includes(st)) return [(st === 'flee' || st === 'scared') ? 'flee' : e.moving ? 'walk' : 'idle', null];
  // an enemy whose punch lands on Ricardo switches to "ouch" at the hit test (0.06 s into the strike): keep showing the strike's
  // contact cell for STRIKE_HOLD s so the blow reads (presentation only; the state change and timing are untouched)
  if (st === 'ouch' && e.stT < STRIKE_HOLD) return ['strike', null, 0.1];
  // lying / airborne states pass through by name (fall, ko, down, kod); a sheet that only has "ko" still covers them via NPC_FALLBACK
  return [st, null];
}
// NPC sheets (enemies, bosses, civilians): state -> animation fallback chain, so a character with the required set
// (idle, walk, hurt, ko) never drops to procedural art mid-fight. Checked before the general ANIM_FALLBACK.
const STRIKE_HOLD = 0.12;
const NPC_FALLBACK = { talk: 'idle', phone: 'idle', work: 'idle', dance: 'idle', strike: 'windup', windup: 'idle', recover: 'idle', ouch: 'hurt', stagger: 'hurt', hurt: 'idle', fall: 'ko', down: 'ko', kod: 'ko',
  getup: 'idle', dizzy: 'kod', surrender: 'hurt', flee: 'walk', scared: 'flee', dismount: 'getup', ride: 'idle', rideaway: 'ride', flex: 'idle', charge: 'walk', slam: 'strike', nego: 'surrender', bidle: 'idle', taunt: 'idle' };
// one-shot NPC animations (loop:false) play from the start of the state (e.stT) and hold their last frame (see drawFromSheet)
function resolveNPCAnim(d, name) { let n = name, g = 0; while (n && !d.anims[n] && g++ < 10) n = NPC_FALLBACK[n] || ANIM_FALLBACK[n]; return n && d.anims[n] ? n : null; }
// standing height in game px of an entity drawn from a sheet (manifest "height"), used for speech bubbles / effects; null = procedural
function sheetHeight(e) { const d = sheetFor(sheetKey(e)); return d && d.height ? d.height : null; }
// experimental V7 builds: while V7 art is active (G.artKey), a character with a "<key>_v7" sheet uses it (whole character, every state);
// F2 back to live art shows the live/procedural character again, so generations never mix
// e.sheet overrides the key (e.g. a shop's own baker); civilians default to civ_<look kind> (shop staff) or civ_<role>;
// a sheet may list "variants" (other sheet keys): each NPC picks one by id, so a crowd of the same role is not identical
function sheetKey(e) {
  if (e.kind === 'ricardo') return 'ricardo';
  const C = AM().characters || {}; let k = e.sheet || (e.npcId && (AM().npcSheets || {})[e.npcId]) || (e.boss ? e.boss : e.kind === 'enemy' ? e.etype : 'civ_' + (e.lookKind || e.role));   // manifest npcSheets: { npcId: sheetKey } gives a named NPC (e.g. the panadero) its own art as data
  // "bind": a sheet drawn only for entities whose procedural look matches (e.g. {"fem": false} = men only), so one character's art
  // never replaces unrelated identities sharing the same role; others keep their own art / procedural look
  const fits = key => { const c = C[key]; if (!c) return false; const b = c.bind; return !b || Object.keys(b).every(f => !!(f === 'named' ? e.npcId : (e.look || {})[f]) === !!b[f]); };   // "named": story NPCs with an npcId (Carmen, witnesses) keep their own identity
  if (G.artKey && fits(k + '_v7')) k += '_v7';
  else if (C[k] && !fits(k)) return '__unbound';
  const vs = C[k] && C[k].variants; if (vs && vs.length) { const all = [k].concat(vs).filter(v => C[v]); k = all[(e.id || 0) % all.length]; }
  return k;
}
// street dogs (ambient companions; sheet "dog", V7 "dog_v7", optional variants): stand / walk / rest from the owner's movement only — no animal AI
function drawDogSheet(e, x, y) {
  const C = AM().characters || {}; let k = G.artKey && C.dog_v7 ? 'dog_v7' : C.dog ? 'dog' : null; if (!k) return false;
  const vs = C[k].variants; if (vs && vs.length) { const all = [k].concat(vs).filter(v => C[v]); k = all[(e.id || 0) % all.length]; }
  const d = sheetFor(k); if (!d) return false;
  const want = e.moving ? 'walk' : (e.st === 'idle' && e.stT > 4 ? 'rest' : 'stand'), name = [want, 'stand', 'idle'].find(n => d.anims[n]); if (!name) return false;
  const sp = name === 'walk' && d.anims.walk.speed, tt = sp && e.dogOdo != null ? e.dogOdo / sp : G.t + (e.id || 0) * 0.37;   // walk declared with speed: frames follow the distance walked (foot-matched at any owner speed)
  const f = animFrame(d, name, tt, null); e._dog = [k, name, f, tt]; drawSheetFrame(g, d, f, x, y, e.dir, false); return true;
}
// returns true if the entity was drawn from a sheet
function drawFromSheet(e, x, y, white) {
  const d = sheetFor(sheetKey(e)); if (!d) return false;
  const rk = e.kind === 'ricardo', [want, sync, tAt, win] = rk ? ricardoAnim(e) : npcAnim(e);
  let name = rk ? resolveAnim(d, want) : resolveNPCAnim(d, want);
  if (!rk && tAt != null && name !== want) { name = resolveNPCAnim(d, e.st); }   // the held pose is missing: plain state art
  if (!name) return false;
  // looping locomotion with a manifest "speed" (game px/s the cycle was drawn for) plays faster/slower with the entity's real speed
  const a = d.anims[name], mv = rk || !a.speed ? 0 : e.st === 'flee' ? 120 : e.st === 'scared' ? 90 : (e.spd || 0), tl = mv ? e.t * mv / a.speed : e.t;
  const f = animFrame(d, name, rk ? (tAt != null ? tAt : e.p_animT || e.t) : tAt != null && name === want ? tAt : (a.loop === false ? e.stT || 0 : tl), sync, win);
  drawSheetFrame(g, d, f, x, y, e.dir, white); e._hand = sheetHand(d, name, f); e._an = name; e._fi = f.i; return true;
}
// portraits.<who> (any speaker: ricardo, alcalde, secretaria, enemy types, bosses). Ricardo follows the active art: an experimental
// sheet may name its own portrait set (characters.ricardo_exp.portrait = "ricardo_v7"), so V7 art never shows a V4 face.
function portraitKey(who) { if (who === 'ricardo' && G.artKey) { const c = (AM().characters || {})[G.artKey]; if (c && c.portrait && (AM().portraits || {})[c.portrait]) return c.portrait; } return who; }
function hasPortraitAsset(who) { const d = (AM().portraits || {})[portraitKey(who)]; return !!(d && ASSETS.img[d.image]); }
function drawPortraitAsset(c, x, y, ex, size, who = 'ricardo') {
  const d = (AM().portraits || {})[portraitKey(who)]; if (!d || !ASSETS.img[d.image]) return false;
  const im = ASSETS.img[d.image], fr = d.frames || {}, i = fr[ex] != null ? fr[ex] : fr.smirk || 0, cols = Math.max(1, Math.floor(im.width / d.frameW));
  c.drawImage(im, (i % cols) * d.frameW, Math.floor(i / cols) * d.frameH, d.frameW, d.frameH, x, y, size, size); return true;
}
// ---- vehicles (art/ART_SPEC_VEHICLES_V7.md) ----
// manifest.vehicles.<kind> (car, jeep, bus = por puesto, moto, optional bike…): { image, frameW, frameH, density, anchor: [ax, ay],
//   anims: { drive: {frames}, drive_left?: {frames} (unmirrored art for leftward travel, e.g. readable signage), lights?: {frames} },
//   wheelPx: game px travelled per drive frame (wheel animation follows distance, stationary = frame 0), variants?: [kind keys],
//   colors?: [procedural colours mapped to variants in order], beam?: [dx, y, len] (night headlight beam) }
// Anchor = ground contact under the vehicle's centre (wheels' bottom). Missing sheet / image -> procedural drawCar / drawMoto.
const VEH_COLORS = ['#e0e0d8', '#c02828', '#2850a0', '#e8c040', '#3a3a3a', '#2a8a4a', '#8a5a3a'];
function vehicleSheet(kind, col) {
  const V = AM().vehicles || {}; let d = V[kind]; if (!d) return null;
  if (d.variants && d.variants.length && col) {   // procedural colour -> variant (stable per vehicle)
    const pal = d.colors || VEH_COLORS, i = pal.indexOf(col), all = [kind].concat(d.variants), k = all[(i < 0 ? 0 : i) % all.length];
    if (V[k]) d = V[k];
  }
  const im = d && ASSETS.img[d.image]; if (!im) return null;
  if (!d._cols) d._cols = Math.max(1, Math.floor(im.width / d.frameW));
  return d;
}
function drawVehicleSheet(c, kind, x, y, dir, col, odo, lightsOnly) {
  const d = vehicleSheet(kind, col); if (!d) return false;
  const left = dir < 0 && d.anims.drive_left, a = lightsOnly ? (left ? d.anims.lights_left : d.anims.lights) : left ? d.anims.drive_left : d.anims.drive; if (!a) return !lightsOnly;   // drive_left sheets need their own lights_left (no lamp glow otherwise)
  const fr = a.frames, wp = d.wheelPx || 6, k = odo == null ? 0 : Math.floor(Math.abs(odo) / wp) % fr.length, f = fr[Math.min(k, fr.length - 1)], i = typeof f === 'number' ? f : f.i;
  const den = d.density || 2, ax = d.anchor ? d.anchor[0] : d.frameW / 2, ay = d.anchor ? d.anchor[1] : d.frameH;
  c.save(); c.translate(Math.round(x), Math.round(y)); c.scale((left ? 1 : dir) / den, 1 / den);
  c.drawImage(ASSETS.img[d.image], (i % d._cols) * d.frameW, Math.floor(i / d._cols) * d.frameH, d.frameW, d.frameH, -ax, -ay, d.frameW, d.frameH); c.restore(); return true;
}
// night: vehicle lamp cells ("lights" anim) are added after the night composite so they glow untinted (and never light anything behind)
function drawVehicleLights(c, kind, x, y, dir, col, odo, nt) { c.save(); c.globalAlpha = nt; c.globalCompositeOperation = 'lighter'; const r = drawVehicleSheet(c, kind, x, y, dir, col, odo, true); c.restore(); return r; }
function vehicleBeam(kind, col) { const d = vehicleSheet(kind, col); return d && d.beam ? d.beam : null; }

// ---- props and weapons (handoffs ART_SPEC_PROPS_WEAPONS_V7.md) ----
// manifest.props.<kind>: { image, frameW, frameH, density, anchor: [ax, ay] (ground contact = the prop's x / depth line),
//   states: { intact, damaged?, fallen?, broken? }, variants?: { <crate fruit colour>: { intact, damaged? } }, screen?: { frames, ms } }
// manifest.weapons.<id>: { image, frameW, frameH, density, grip: [gx, gy], states: { held, ground? } } — art points right (+X) from the grip.
// Rendering only: HP, collision, hits, drops, pickup and save data are untouched. Any gap -> the procedural drawing of that item only.
// Like every V7 sheet, drawn only while V7 art is active (F2 / V4 LIVE = procedural).
function artSheet(group, key) {
  if (!G.artKey) return null; const d = (AM()[group] || {})[key]; if (!d) return null;
  const im = ASSETS.img[d.image]; if (!im) return null;
  if (!d._cols) { d._im = im; d._cols = Math.max(1, Math.floor(im.width / d.frameW)); d._n = d._cols * Math.max(1, Math.floor(im.height / d.frameH)); d.density = d.density || 2; }
  return d;
}
function propCell(d, pr, dmg) {
  const st = d.states || {}, V = (pr.fruit && d.variants && d.variants[pr.fruit]) || st;
  if (pr.kind === 'mannequin' && pr.fallen) return st.fallen;   // no fallen cell -> procedural fallen mannequin
  if (pr.kind === 'scale' && pr.broken) return st.broken;
  if (d.screen && d.screen.frames && d.screen.frames.length) return d.screen.frames[Math.floor(performance.now() / (d.screen.ms || 400)) % d.screen.frames.length];
  return dmg && V.damaged != null ? V.damaged : V.intact != null ? V.intact : st.intact;
}
// called inside drawProp's translated / scaled context (origin = prop ground anchor)
function drawPropSheet(c, pr, dmg, white) {
  const d = artSheet('props', pr.kind); if (!d) return false; const i = propCell(d, pr, dmg); if (i == null || i < 0 || i >= d._n) return false;
  const ax = d.anchor ? d.anchor[0] : d.frameW / 2, ay = d.anchor ? d.anchor[1] : d.frameH;
  c.save(); c.scale(1 / d.density, 1 / d.density);
  c.drawImage(white ? sheetWhite(d) : d._im, (i % d._cols) * d.frameW, Math.floor(i / d._cols) * d.frameH, d.frameW, d.frameH, -ax, -ay, d.frameW, d.frameH); c.restore(); return true;
}
function drawWeaponSheet(c, id, x, y, ang, ground) {
  const d = artSheet('weapons', id); if (!d || !d.grip) return false; const st = d.states || {}, i = ground && st.ground != null ? st.ground : st.held;
  if (i == null || i < 0 || i >= d._n) return false;
  c.save(); c.translate(x, y); if (ang) c.rotate(ang); c.scale(1 / d.density, 1 / d.density);
  c.drawImage(d._im, (i % d._cols) * d.frameW, Math.floor(i / d._cols) * d.frameH, d.frameW, d.frameH, -d.grip[0], -d.grip[1], d.frameW, d.frameH); c.restore(); return true;
}

// ---- background layers ----
// manifest.backgrounds[sceneId] = [{ id, image, parallax, x, y, density, repeat, front }]
// ids that replace procedural layers: sky, clouds, avila, skyline, street (exteriors) / room (interiors). Other ids are extra layers.
function bgLayers(sid) { return ((AM().backgrounds || {})[sid] || []).filter(L => ASSETS.img[L.image]); }
function drawLayer(L, a = 0, b = W) {
  const im = ASSETS.img[L.image], den = L.density || 1, w = im.width / den, h = im.height / den;
  let px = -G.camX * (L.parallax != null ? L.parallax : 1) + (L.x || 0); const py = L.y || 0;
  if (L.repeat) {   // tiles, each clipped to the visible span [a, b)
    px = ((px % w) + w) % w - w;
    for (let x = px; x < Math.min(b, W); x += w) { const x0 = Math.round(x), lo = Math.max(a, x0, 0), hi = Math.min(b, x0 + w, W); if (hi > lo) g.drawImage(im, (lo - x0) * den, 0, (hi - lo) * den, im.height, lo, py, hi - lo, h); }
    return;
  }
  // non-repeating: blit only the visible columns (screen span [a, b), whole game px) instead of the whole wide strip
  const x0 = Math.round(px), lo = Math.max(a, x0, 0), hi = Math.min(b, x0 + w, W); if (hi <= lo) return;
  g.drawImage(im, (lo - x0) * den, 0, (hi - lo) * den, im.height, lo, py, hi - lo, h);
}
// does the union of screen spans cover every column?
function coversScreen(spans) { let x = 0; for (const [a, b] of spans.slice().sort((u, v) => u[0] - v[0])) { if (a > x) return false; x = Math.max(x, b); if (x >= W) return true; } return x >= W; }
// district-aware layers: a layer with "region": [x0, x1] (street-plane world x) is clipped to that span of the screen and never
// replaces procedural art elsewhere — any id, any parallax (a district's own sky / Ávila / skyline / street stack, drawn in
// manifest order over the procedural scene). Layers without a region keep the old meaning (reserved ids replace scene-wide).
function drawLayersById(sid, id) { let any = false; for (const L of bgLayers(sid)) if (L.id === id && !L.region) { drawLayer(L); any = true; } return any; }
function regionSpan(L) { return [Math.round(L.region[0] - G.camX), Math.round(L.region[1] - G.camX)]; }
function drawExtraLayers(sid, front) {
  for (const L of bgLayers(sid)) {
    if (!!L.front !== !!front) continue;
    if (L.region) { const [a, b] = regionSpan(L); if (a >= W || b <= 0) continue; drawLayer(L, a, b); }   // blit only its district span
    else if (!['sky', 'clouds', 'avila', 'skyline', 'street', 'room'].includes(L.id)) drawLayer(L);
  }
}
// screen spans covered by opaque illustrated districts (night glow of the procedural art is kept off them)
function illustratedSpans(sid) {
  return bgLayers(sid).filter(L => !L.front && (L.region || (!['sky', 'clouds', 'avila', 'skyline', 'street', 'room'].includes(L.id) && ASSETS.img[L.image].height / (L.density || 1) >= H)))
    .map(L => L.region ? regionSpan(L) : (x0 => [Math.round(x0), Math.round(x0 + ASSETS.img[L.image].width / (L.density || 1))])(-G.camX * (L.parallax != null ? L.parallax : 1) + (L.x || 0))).filter(([a, b]) => a < W && b > 0);
}

// ---- template exporter: renders the procedural Ricardo into a sheet + manifest to paint over ----
const TEMPLATE_ANIMS = [
  ['idle', 4, () => [0, 0.63].map(t => ({ t }))], ['walk', 10, () => [0, 1, 2, 3].map(i => ({ st: 'walk', t: i * Math.PI / 2 / 11 }))],
  ['run', 14, () => [0, 1, 2, 3].map(i => ({ st: 'run', t: i * Math.PI / 2 / 17 }))], ['jump', 6, () => [{ st: 'jump', vz: 100 }, { st: 'jump', vz: -100 }]], ['land', 8, () => [{ landT: 0.1 }]],
  ['bellyhit', 10, () => [{ jigT: 0.5, t: 0 }, { jigT: 0.5, t: 0.1 }]],
  ...Object.entries(POSE2ANIM).map(([pose, name]) => [name, 0, () => { const key = { punch: 'jab', punch2: 'cross', kickhi: 'round', jkick: 'jkick', spin: 'batatazo', quake: 'terremoto' }[pose] || pose; const A = key === 'weapon' ? weaponAtk('bate') : ATK[key]; return A ? [0.12, 0.38, 0.62, 0.88].map(f => ({ st: 'atk', atk: { A, t: f * A.d } })) : []; }]),
  ...['flex', 'pat', 'scratchb', 'belly', 'breath', 'laugh', 'watch', 'yawn', 'stretch'].map(r => [r, 6, () => [0, 0.1].map(t => ({ react: r, t }))]),
  ['salsa', 5, () => [0, 0.2, 0.4, 0.6].map(t => ({ react: 'salsa', t }))], ['victory', 5, () => [0, 0.2, 0.4, 0.6].map(t => ({ react: 'salsa', t }))],
];
function exportRicardoTemplate() {
  const FW = 80, FH = 76, DEN = 2, AX = 34, AY = 72, cols = 8, frames = [];
  for (const [name, fps, gen] of TEMPLATE_ANIMS) { const list = gen(); if (!list.length) continue; frames.push(...list.map(o => ({ name, fps, o }))); }
  const rows = Math.ceil(frames.length / cols), [cv, c] = mkCanvas(cols * FW * DEN, rows * FH * DEN), anims = {};
  frames.forEach((fr, i) => {
    const p = Object.assign({ t: 0, st: 'idle', dir: 1, vz: 0 }, fr.o), o = rPose(p), s = ricardoSprite(o);
    c.drawImage(s.cv, SPOX - AX, SPOY - AY, FW, FH, (i % cols) * FW * DEN, Math.floor(i / cols) * FH * DEN, FW * DEN, FH * DEN);
    (anims[fr.name] = anims[fr.name] || { frames: [], fps: fr.fps || undefined }).frames.push(i);
  });
  for (const k in anims) { if (!anims[k].fps) { delete anims[k].fps; anims[k].sync = 'attack'; } }
  const man = { image: 'sprites/ricardo.png', frameW: FW * DEN, frameH: FH * DEN, density: DEN, anchor: [AX * DEN, AY * DEN], facing: 1, hand: [(AX + 16) * DEN, (AY - 37) * DEN, -1.0], anims };
  return { png: cv.toDataURL('image/png'), manifest: man };
}
function exportBackgroundTemplates() { const out = {}; for (const [k, cv] of Object.entries({ sky_avila_far: AVILA_FAR, avila: AVILA, skyline: SKYLINE, street: STREET, street_night_lights: STREET_N })) out[k] = cv.toDataURL('image/png'); for (const k in INTERIORS) out['room_' + k] = INTERIORS[k].toDataURL('image/png'); return out; }

// draw Ricardo by animation name anywhere (title, pause, cinematics): sheet first, procedural fallback
const ANIM2POSE = { flex: { armF: 'flex', armB: 'flex', cf: 2, chest: 1, bel: 1 }, pat: { armF: 'pat', armB: 'belly', bel: 1, jig: 1, ex: 'laugh' }, salsa: { armF: 'up', armB: 'guard', ex: 'laugh' }, victory: { armF: 'belly', armB: 'flex', ex: 'laugh', cf: 2 }, idle: {}, stance: { armF: 'guard', armB: 'guard', ex: 'serious' }, reference: {}, relaxed: {} };
function drawRicardoAnim(c, name, t, x, y, dir = 1, sc = 1, white = false) {
  const d = sheetFor('ricardo');
  if (d) { const n = resolveAnim(d, name); if (n) { drawSheetFrame(c, d, animFrame(d, n, t, null), x, y, dir, white, sc); return; } }
  blitSprite(c, ricardoSprite(ANIM2POSE[name] || {}), x, y, dir, white, sc);
}
