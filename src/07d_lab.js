// ===== ANIMATION LAB (art pipeline test bench; renders only — gameplay code untouched) =====
// Opens with #lab in the URL, automatically in preview builds (manifest.preview), or __B.lab().
// Shows Ricardo's sheet animations on the real Plaza Altamira / Chacao / interior backgrounds, live V4 vs
// experimental external art (characters.ricardo_exp), with frame stepping, speed, onion skin, guides and zoom.
const LAB_ATK_DUR = { punch: 0.2, cross: 0.24, slap: 0.42, kick: 0.32, roundhouse: 0.42, uppercut: 0.42, mandarria: 0.52, jumpkick: 0.6, pechazo: 0.46,
  batatazo: 0.62, terremoto: 1.15, lipazo: 0.48, barrigazo: 0.62, bellyslam: 0.9, volumen: 1.25, nacional: 2.3, weapon: 0.4 };
const LAB_HIT = { punch: [2, 26], cross: [2, 28], slap: [2, 30], kick: [4, 34], roundhouse: [-6, 36], uppercut: [2, 28], mandarria: [-12, 40], jumpkick: [2, 32],
  pechazo: [0, 24], lipazo: [0, 32], barrigazo: [0, 28], batatazo: [-42, 42] };
// (multi-sheet compare: V4 + every ricardo_exp* sheet)
const LAB_BG = ['plaza', 'chacao', 'panaderia', 'flat'], LAB_VIEW = ['live', 'exp', 'side'];
// transition chains: [anim, seconds] (attacks use their real duration when seconds is omitted)
// ---- character-scale test (experimental, lab only): the dummy is drawn scaled to a target height; its hitbox (w 7) is NOT changed
const LAB_SCALES = [37, 44, 48, 52, 56, 60];
// body zones as fractions of the target's height (feet = 0): where a blow lands
const LAB_ZONES = [[0.84, 1.01, 'CABEZA|HEAD'], [0.74, 0.84, 'CUELLO|NECK'], [0.55, 0.74, 'PECHO|CHEST'], [0.36, 0.55, 'BARRIGA|BELLY'], [0.0, 0.36, 'PIERNAS|LEGS']];
// approved concept references (manifest labRefs, cut from concept boards by tools/pipeline/concept_ref.py): lab contact tests only
function labRefs() { return Object.entries(AM().labRefs || {}).filter(([k, r]) => ASSETS.img[r.image]); }
function labZone(f, Z = LAB_ZONES) { if (f > 1.01) return 'ENCIMA|ABOVE'; const z = Z.find(([a, b]) => f >= a && f < b); return z ? z[2] : 'PIERNAS|LEGS'; }
// leading tip of a cell (rightmost opaque column above the boots' rows) -> [game px ahead of the anchor, game px above the ground]
function labTip(d, f) {
  if (!d._px) { const [cv, c] = mkCanvas(d._im.width, d._im.height); c.drawImage(d._im, 0, 0); d._px = c.getImageData(0, 0, cv.width, cv.height); }
  d._tips = d._tips || {}; if (d._tips[f.i] !== undefined) return d._tips[f.i];
  const P_ = d._px, cols = d._cols, cx = (f.i % cols) * d.frameW, cy = Math.floor(f.i / cols) * d.frameH, ax = f.ax != null ? f.ax : d.anchor[0], ay = f.ay != null ? f.ay : d.anchor[1];
  const lim = Math.round(d.frameH * 0.86); let best = -1, ys = [];
  for (let x = d.frameW - 1; x >= 0 && best < 0; x--) for (let y = 0; y < lim; y++) if (P_.data[((cy + y) * P_.width + cx + x) * 4 + 3] > 127) { best = x; break; }
  if (best < 0) return (d._tips[f.i] = null);
  for (let x = best; x > best - 4; x--) for (let y = 0; y < lim; y++) if (P_.data[((cy + y) * P_.width + cx + x) * 4 + 3] > 127) ys.push(y);
  const ym = ys.reduce((a, b) => a + b, 0) / ys.length;
  return (d._tips[f.i] = [(best - ax) / d.density, (ay - ym) / d.density, (ay - Math.min(...ys)) / d.density, (ay - Math.max(...ys)) / d.density]);
}
const LAB_SEQ = [
  { n: 'idle > walk > run > idle', s: [['idle', 1.0], ['walk', 1.4], ['run', 1.4], ['idle', 1.0]] },
  { n: 'idle > jab > cross > kick > idle', s: [['idle', 0.8], ['punch'], ['idle', 0.15], ['cross'], ['idle', 0.15], ['kick'], ['idle', 1.0]] },
  { n: 'idle > jab x3 > idle', s: [['idle', 0.8], ['punch'], ['idle', 0.12], ['punch'], ['idle', 0.12], ['punch'], ['idle', 1.0]] },
  { n: 'walk > jab > walk > idle', s: [['walk', 1.0], ['punch'], ['walk', 1.0], ['idle', 0.8]] },
  { n: 'idle > jump > land > idle', s: [['idle', 0.8], ['jump'], ['land'], ['idle', 1.0]] },
  { n: 'relaxed > idle > walk > relaxed', s: [['relaxed', 1.5], ['idle', 0.8], ['walk', 1.0], ['relaxed', 1.5]] },
  { n: 'idle > lipazo > batatazo > victory', s: [['idle', 0.8], ['lipazo'], ['idle', 0.15], ['batatazo'], ['victory', 1.6]] },
  { n: 'idle > relaxed > pat > relaxed > idle', s: [['idle', 1.0], ['to_relaxed'], ['relaxed', 1.2], ['pat', 1.2], ['relaxed', 0.8], ['to_fight'], ['idle', 1.0]] },
];
function labSeqStep(d, L) {
  const S = LAB_SEQ[L.seq - 1], dur = st => { if (st[1]) return st[1]; const a = d.anims[st[0]]; if (!a) return 0; return a.sync === 'attack' ? (LAB_ATK_DUR[st[0]] || 0.4) : animDurations(a) ? a._durTot : a.frames.length / (a.fps || 10); };
  const steps = S.s.filter(st => d.anims[st[0]] || resolveAnim(d, st[0])).filter(st => dur(st) > 0), tot = steps.reduce((x, st) => x + dur(st), 0);
  let t = L.t % tot; for (const st of steps) { const u = dur(st); if (t < u) return { name: st[0], t, sync: (d.anims[st[0]] || {}).sync === 'attack' || st[0].startsWith('to_') ? t / u : null }; t -= u; }
  return { name: 'idle', t: 0, sync: null };
}
const hasExp = () => expKeys().length > 0;
// lab views: 0 = all side by side, then one view per sheet (live first)
const labViews = () => ['all', 'ricardo'].concat(expKeys());
function labAnims() {
  const a = Object.keys((sheetForRaw('ricardo') || { anims: {} }).anims), b = [].concat(...expKeys().map(k => Object.keys(sheetForRaw(k).anims)));
  const all = a.concat(b.filter(x => !a.includes(x))), first = ['idle', 'stance', 'walk', 'run', 'punch', 'kick'];
  return first.filter(x => all.includes(x)).concat(all.filter(x => !first.includes(x)));
}
function startLab() {
  resetWorld(); G.mode = 'lab'; G.zoom = 1; G.artKey = null;
  G.lab = { i: 0, t: 0, speed: 1, pause: false, k: 0, onion: false, guides: true, zoom: 1, view: hasExp() ? 0 : 1, bg: 0, seq: 0, dummy: true, tread: true, scaleI: 0, keys: [], btns: [] };
}
window.addEventListener('keydown', e => {
  if (e.code === 'F2' && hasExp() && G.mode !== 'lab') { const ks = [null].concat(expKeys()); G.artKey = ks[(ks.indexOf(G.artKey || null) + 1) % ks.length]; announce(tr('ARTE|ART') + ': ' + artLabel(G.artKey), '#80ffff'); e.preventDefault(); return; }
  if (G.mode === 'lab' && G.lab) { G.lab.keys.push(e.code); e.preventDefault(); }
});
function labAct(c) {
  const L = G.lab, A = labAnims();
  if (c === 'ArrowRight' || c === 'next') { L.i = (L.i + 1) % A.length; L.t = 0; L.k = 0; }
  else if (c === 'ArrowLeft' || c === 'prev') { L.i = (L.i + A.length - 1) % A.length; L.t = 0; L.k = 0; }
  else if (c === 'ArrowUp' || c === 'faster') L.speed = Math.min(2, L.speed * 2);
  else if (c === 'ArrowDown' || c === 'slower') L.speed = Math.max(0.125, L.speed / 2);
  else if (c === 'Space' || c === 'pause') L.pause = !L.pause;
  else if (c === 'Period' || c === 'step') { L.pause = true; L.k++; }
  else if (c === 'Comma') { L.pause = true; L.k = Math.max(0, L.k - 1); }
  else if (c === 'KeyO' || c === 'onion') L.onion = !L.onion;
  else if (c === 'KeyG' || c === 'guides') L.guides = !L.guides;
  else if (c === 'KeyZ' || c === 'zoom') L.zoom = L.zoom >= 3 ? 1 : L.zoom + 1;
  else if (c === 'KeyC' || c === 'view') { const n = labViews().length; L.view = hasExp() ? (L.view + 1) % n : 1; }
  else if (c === 'KeyB' || c === 'bg') L.bg = (L.bg + 1) % LAB_BG.length;
  else if (c === 'KeyS' || c === 'seq') { L.seq = (L.seq + 1) % (LAB_SEQ.length + 1); L.t = 0; L.pause = false; }
  else if (c === 'KeyD' || c === 'dummy') L.dummy = !L.dummy;
  else if (c === 'KeyH' || c === 'scale') { L.scaleI = (L.scaleI + 1) % (LAB_SCALES.length + 1 + labRefs().length); L.dummy = true; }
  else if (c === 'KeyT' || c === 'tread') L.tread = !L.tread;
  else if (c === 'KeyP' || c === 'play') { const vk = labViews()[L.view], ex = vk === 'all' ? expKeys().slice(-1)[0] || null : vk === 'ricardo' ? null : vk; resetWorld(); G.lab = null; G.mode = 'play'; G.artKey = ex; G.p.x = 3010; G.p.y = 176; G.camX = 2830; G.zoom = 1; AU.init(); AU.cur = null; updateMusic(); announce(ex ? artLabel(ex) + ' · F2' : 'PLAZA ALTAMIRA', '#80ffff'); }
  else if (c === 'Escape' || c === 'exit') { G.lab = null; G.zoom = 1; G.artKey = (AM().milestone || {}).artKey || null; toTitle(); }
}
function updLab(dt) {
  const L = G.lab; if (!L) return; G.t += dt;
  while (L.keys.length) { labAct(L.keys.shift()); if (!G.lab) return; }
  if (G.click) { const c = G.click; G.click = null; const b = L.btns.find(([x, y, w, h]) => c.x >= x && c.x <= x + w && c.y >= y && c.y <= y + h); if (b) { labAct(b[4]); if (!G.lab) return; } }
  IN.p = {};
  if (!L.pause) L.t += dt * L.speed;
}
// frame index for a sheet/anim at the lab clock (attacks: play, then hold 0.4 s, repeat)
function labFrame(d, name) {
  const L = G.lab, a = d.anims[name]; if (!a) return null; const n = a.frames.length;
  if (L.pause) return { k: L.k % n, n };
  if (a.sync === 'attack') { const dur = LAB_ATK_DUR[name] || 0.4, cyc = dur + 0.4, tt = L.t % cyc; if (tt > dur) return { k: n - 1, n, hold: 1 }; const f = animFrame(d, name, 0, tt / dur); return { k: f.k, n }; }
  const f = animFrame(d, name, L.t, null); L.k = f.k; return { k: f.k, n };
}
function labDraw(key, name, x, y, label) {
  const d = sheetForRaw(key); if (!d) { drawText(g, label + ': -', x, y - 40, '#f88', { align: 'c', ol: '#000' }); return; }
  const L = G.lab; let seqS = null; if (L.seq) { seqS = labSeqStep(d, L); name = seqS.name; }
  const nm = d.anims[name] ? name : resolveAnim(d, name);
  if (!nm) { drawText(g, label + ': ' + tr('sin animación|no anim'), x, y - 40, '#f88', { align: 'c', ol: '#000' }); return; }
  const fr = d.anims[nm].frames, get = k => { const f = fr[(k + fr.length) % fr.length]; return typeof f === 'number' ? { i: f } : f; };
  let fi; if (seqS) { const f0 = animFrame(d, nm, seqS.t, seqS.sync); fi = { k: f0.k, n: fr.length }; } else fi = labFrame(d, nm);
  const air = nm === 'jump' || nm === 'jumpkick' || nm === 'bellyslam' ? 14 : 0;
  drawShadow(x, y, air, 14);
  if (L.onion && fr.length > 1) { g.globalAlpha = 0.3; drawSheetFrame(g, d, get(fi.k - 1), x, y - air, 1, false); g.globalAlpha = 1; }
  const f = get(fi.k); drawSheetFrame(g, d, f, x, y - air, 1, false);
  if (L.guides) {
    const den = d.density, ax = d.anchor[0] / den, ay = d.anchor[1] / den;
    g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 0.5; g.strokeRect(x - ax + 0.5, y - air - ay + 0.5, d.frameW / den - 1, d.frameH / den - 1);
    P(g, x - 30, y, 60, 1, 'rgba(255,60,60,0.8)'); P(g, x, y - 4, 1, 9, '#40a0ff'); P(g, x - 4, y, 9, 1, '#40a0ff');
    P(g, x - 26, y - 67, 52, 1, 'rgba(80,220,100,0.7)');
    const hit = LAB_HIT[nm]; if (hit) { g.fillStyle = 'rgba(255,150,30,0.35)'; g.fillRect(x + hit[0], y - 50, hit[1] - hit[0], 30); }
    if (hit && L.dummy && (labViews()[L.view] !== 'all' || expKeys().length < 2)) {   // a real enemy whose centre sits at the furthest distance the engine still counts as a hit
      const e = L._dummy || (L._dummy = mkEnemy('choro', 0, 0, null)); e.x = x + hit[1] + (e.w || 6) * 0.5 + G.camX; e.y = y; e.dir = -1; e.st = 'idle'; e.flash = 0; e.t = 0;
      const ref = L.scaleI > LAB_SCALES.length ? labRefs()[L.scaleI - LAB_SCALES.length - 1] : null;
      // an experimental V7 enemy sheet (characters.choro_v7) is drawn in V7 views: real illustrated contact test, measured body zones
      const cs = key !== 'ricardo' && sheetForRaw('choro_v7'), dk = !!cs && !L.scaleI, fightH = cs ? (cs.fightHeight || cs.height) : 0;
      const tH = ref ? ref[1].poseHeight : L.scaleI ? LAB_SCALES[L.scaleI - 1] : dk ? fightH : 0, base = cs ? fightH : e.look.lH + e.look.tH + e.look.hH, sc = ref || dk ? 1 : tH ? tH / base : 1, ex = Math.round(e.x - G.camX);
      if (ref) { const R = ref[1], im = ASSETS.img[R.image], den = R.density || 2; drawShadow(ex, y, 0, 8); g.drawImage(im, Math.round(ex - R.anchor[0] / den), Math.round(y - R.anchor[1] / den), im.width / den, im.height / den); drawText(g, R.label + ' (' + tr('CONCEPTO|CONCEPT') + ')', ex, y + 15, '#ffb0ff', { align: 'c', ol: '#000' }); }
      else { const ak = G.artKey; if (cs) G.artKey = key; g.save(); g.translate(ex, y); g.scale(sc, sc); g.translate(-ex, -y); drawEntity(e); g.restore(); G.artKey = ak; }
      drawText(g, 'MAX', x + hit[1] + 3, y + 6, '#ffb060', { align: 'c', ol: '#000' });
      if (tH) {   // scale test overlays (also always on for the V7 enemy sheet): target height, body zones, dummy ground anchor, damage-registration edge, actual contact point
        const dh = ref ? Math.round(tH) : Math.round(base * sc), right = ex + 10;
        P(g, ex - 12, y - dh, 24, 1, '#ffffff'); drawText(g, dh + 'px', right + 2, y - dh - 3, '#fff', { ol: '#000' });
        const BZ = dk && cs.bodyZones ? LAB_ZONES.map(([a, b, n], zi) => { const z = cs.bodyZones[['head', 'neck', 'chest', 'belly', 'legs'][zi]]; return z ? [z[0] / dh, z[1] / dh, n] : [a, b, n]; }) : LAB_ZONES;
        L._zones = BZ;
        BZ.forEach(([a, b], zi) => P(g, right, Math.round(y - dh * b), 2, Math.max(1, Math.round(dh * (b - a))), ['#ff6060', '#ffa040', '#60d0ff', '#ffe040', '#80ff80'][zi]));
        P(g, ex - 3, y, 7, 1, '#40a0ff'); P(g, ex, y - 2, 1, 5, '#40a0ff');
        P(g, x + hit[1] + 3, y - dh - 6, 1, dh + 6, 'rgba(255,150,30,0.9)'); drawText(g, 'DMG', x + hit[1] + 3, y - dh - 13, '#ffb060', { align: 'c', ol: '#000' });
        const tip = labTip(d, f);
        if (tip) {
          const tx = Math.round(x + tip[0]), ty = Math.round(y - air - tip[1]);
          P(g, tx - 4, ty, 9, 1, '#ff2020'); P(g, tx, ty - 4, 1, 9, '#ff2020'); P(g, tx - 1, ty - 1, 3, 3, '#ffff60');
          const frac = tip[1] / dh, zone = labZone(frac, L._zones);
          L._contact = { ref: ref ? ref[0] : dk ? 'choro_v7' : null, anim: nm, k: fi.k, tipAhead: tip[0], tipH: +tip[1].toFixed(1), tipTop: +tip[2].toFixed(1), tipBot: +tip[3].toFixed(1), dummyH: dh, frac: +frac.toFixed(2), zone: tr(zone), dmgEdge: hit[1] + 3.5 };
          drawText(g, `${tr('CONTACTO|CONTACT')} ${tip[1].toFixed(0)}px = ${Math.round(frac * 100)}% ${tr(zone)}`, W / 2, 40, frac > 1.01 ? '#ff6060' : '#80ff80', { align: 'c', ol: '#000' });
        }
      }
    }
    const h = sheetHand(d, nm, f); if (h) { P(g, Math.round(x + h[0]) - 1, Math.round(y - air + h[1]) - 1, 3, 3, '#ff40ff'); }
  }
  drawText(g, label, x, y + 6, key === 'ricardo' ? '#ffd060' : '#80ffff', { align: 'c', ol: '#000' });
  const du = animDurations(d.anims[nm]); drawText(g, `${fi.k + 1}/${fi.n}${fi.hold ? ' ·' : ''} c${f.i}${du ? ' ' + Math.round(du[fi.k] * 1000) + 'ms' : ''}`, x, y + 15, '#fff', { align: 'c', ol: '#000' });
  return { nm, n: fi.n, a: d.anims[nm] };
}
function renderLab() {
  const L = G.lab; if (!L) return; const A = labAnims(), name = A[L.i % A.length], bg = LAB_BG[L.bg];
  if (bg === 'flat') { g.fillStyle = '#5a5a66'; g.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 8) for (let x = (y / 8) % 2 * 8; x < W; x += 16) P(g, x, y, 8, 8, '#626270'); }
  const tspd = L.tread && !L.seq ? ({ walk: 72, run: 135 })[name] || 0 : 0, tx = tspd * L.t;   // treadmill offset (game px)
  if (bg === 'flat') { for (let i = -1; i < W / 16 + 2; i++) P(g, Math.round(i * 16 - (tx % 16)), 186, 8, 2, '#8a8a99'); }
  else { const sid = bg === 'plaza' || bg === 'chacao' ? 'street' : bg; G.sc = scene(sid); G.camX = (bg === 'plaza' ? 2830 : bg === 'chacao' ? 520 : 0) + (sid === 'street' ? tx % 900 : 0); drawSkyAndBack(G.sc); }
  if (tspd) { for (let i = -1; i < W / 12 + 2; i++) P(g, Math.round(i * 12 - (tx % 12)), (bg === 'panaderia' ? 186 : 178) + 2, 4, 1, 'rgba(255,255,255,0.55)'); drawText(g, tr('CINTA|TREADMILL') + ' ' + tspd + ' px/s', W - 4, 23, '#9cf', { align: 'r' }); }
  const gy = bg === 'panaderia' ? 186 : 178; let info;
  const views = labViews(), vk = views[L.view % views.length] || 'ricardo';
  if (vk === 'all') { const ks = ['ricardo'].concat(expKeys()), sp = W / ks.length; ks.forEach((k, i) => { const r = labDraw(k, name, Math.round(sp * (i + 0.5)), gy, artLabel(k)); if (r && (k !== 'ricardo' || !info)) info = r; }); }
  else info = labDraw(vk, name, W / 2, gy, artLabel(vk));
  const zx = L.view === 2 ? W / 2 : W / 2; G.zoom = L.zoom; G.zoomAt = [zx, gy - 34];
  // header
  g.fillStyle = 'rgba(0,0,0,0.6)'; g.fillRect(0, 0, W, 31);
  const delivered = [].concat(...expKeys().map(k => AM().characters[k].delivered || []));
  drawText(g, L.seq ? `LAB · SEC ${L.seq}: ${LAB_SEQ[L.seq - 1].n}` : `LAB · ${name}${delivered.includes(name) ? ' ★' + tr('NUEVO|NEW') : ''}`, 4, 3, '#ffe040');
  const a = info && info.a; const tim = !a ? '' : a.sync === 'attack' ? `attack-sync ${LAB_ATK_DUR[name] || '?'}s` : animDurations(a) ? `${a.frames.length} pasos · ciclo ${a._durTot.toFixed(2)}s` : `${a.fps} fps · ciclo ${(a.frames.length / a.fps).toFixed(2)}s`;
  drawText(g, `${tim} · x${L.speed}${L.pause ? ' · PAUSA' : ''}${L.onion ? ' · ONION' : ''} · ${bg.toUpperCase()} · ${vk === 'all' ? tr('TODOS|ALL') : artLabel(vk)}`, 4, 12, '#ccc');
  drawText(g, `${L.i % A.length + 1}/${A.length}`, W - 4, 3, '#aaa', { align: 'r' });
  // touch/mouse buttons
  const B = [['◄', 'prev'], ['►', 'next'], ['-', 'slower'], ['+', 'faster'], ['II', 'pause'], ['>|', 'step'], ['ONION', 'onion'], ['GUIA', 'guides'], ['ZOOM', 'zoom'], ['VISTA', 'view'], ['FONDO', 'bg'], ['SEC', 'seq'], ['MUÑECO', 'dummy'], ['ESCALA', 'scale'], ['CINTA', 'tread'], ['JUGAR', 'play'], ['SALIR', 'exit']];
  L.btns = []; const rowsN = B.reduce((acc, [lab]) => { const w = textW(lab) + 6; if (acc.x + w > W - 2) { acc.r++; acc.x = 2; } acc.x += w + 2; return acc; }, { r: 1, x: 2 }).r;
  let x = 2, y = H - 13 * rowsN; g.fillStyle = 'rgba(0,0,0,0.6)'; g.fillRect(0, y - 2, W, 13 * rowsN + 2);
  for (const [lab, act] of B) { const w = textW(lab) + 6; if (x + w > W - 2) { x = 2; y += 13; } g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(x, y, w, 11); drawText(g, lab, x + 3, y + 2, '#fff'); L.btns.push([x, y, w, 11, act]); x += w + 2; }
  drawText(g, tr('FLECHAS anim/vel · ESPACIO · , . cuadro · ESC · F2 en juego|ARROWS anim/speed · SPACE · , . frame · ESC · F2 in game'), 4, 21, '#888');
}
