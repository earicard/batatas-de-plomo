// ===== CINEMA: data-driven cutscene player (OPERACIÓN BATATA + mayor phone calls) =====
// A cinematic is a list of SHOTS. Shot fields (all optional except one of bg/lines/auto):
//   id, bg ('cinema/xx.png' manifest image | '@snap' frozen game frame), fb (procedural fallback fn),
//   music (track id | '' = silence | undefined = keep), sfx, zoom [from,to], at [[cx,cy],[cx,cy]] focus 0..1,
//   trans ('fade' | 'cut' | 'flash' | 'white'), shake, cap ('es|en' big caption), title (draw logo reveal),
//   auto (seconds to hold after the last line / with no lines), dim (0..1 overlay), onStart(), lines[]
// Line fields: who ('ricardo'|'alcalde'|'secretaria'|'tv'|'narr'), t ('es|en'), ex (Ricardo expression),
//   sfx, shake, flash, punch (zoom punch-in), stop (cut music), music, auto (auto-advance secs), speed (chars/s)
const SPEAKERS = {
  ricardo: { name: 'RICARDO', col: '#ffb020' },
  alcalde: { name: 'EL ALCALDE|THE MAYOR', col: '#80c0ff', img: 'cinema/p_alcalde.png' },
  secretaria: { name: 'LA SECRETARIA|THE SECRETARY', col: '#ff90b0', img: 'cinema/p_secretaria.png' },
  tv: { name: 'NOTICIERO 1993|NEWS 1993', col: '#ffe040' },
  narr: { name: '', col: '#ffffff' },
};
const CINEMAS = {
  operacion: [
    { id: 'panorama', bg: 'cinema/c1_caracas.png', music: 'cine', zoom: [1.0, 1.12], at: [[0.3, 0.5], [0.5, 0.55]], trans: 'fade', cap: 'CARACAS, 1993|CARACAS, 1993',
      lines: [{ who: 'narr', t: 'Altamira. Domingo, 4:47 de la tarde.|Altamira. Sunday, 4:47 PM.' }, { who: 'narr', t: 'La ciudad descansa. El tráfico, no.|The city rests. The traffic does not.' }] },
    { id: 'tv', bg: 'cinema/c4_tv.png', trans: 'flash', sfx: 'blip', zoom: [1.05, 1.0],
      lines: [{ who: 'tv', t: '¡Última hora! Malandros sueltos, cola hasta Petare y el gym de Chacao alborotado.|Breaking news! Thugs on the loose, traffic to Petare and the Chacao gym in an uproar.' },
              { who: 'tv', t: 'Y un "jefecito" se adueñó de la Plaza Altamira. Con cajas de mango.|And a "jefecito" has taken over Plaza Altamira. With mango crates.' }] },
    { id: 'office', bg: 'cinema/c2_office.png', trans: 'fade', zoom: [1.0, 1.06], at: [[0.5, 0.45], [0.5, 0.4]],
      lines: [{ who: 'alcalde', t: '¡Comuníquenme con Ricardo!|Get me Ricardo!', shake: 3 },
              { who: 'secretaria', t: 'Señor alcalde, es domingo.|Mr. Mayor, it is Sunday.' },
              { who: 'alcalde', t: '¡COÑO, POR ESO!|EXACTLY! THAT\'S WHY!', shake: 6, punch: 1, sfx: 'slap' }] },
    { id: 'apartment', bg: 'cinema/c3_apartment.png', trans: 'cut', sfx: 'ring', zoom: [1.0, 1.0], at: [[0.45, 0.55], [0.45, 0.55]], music: 'noche',
      lines: [{ who: 'narr', t: '*RIIING* *RIIING*|*RIIING* *RIIING*', sfx: 'ring', auto: 1.4 },
              { who: 'ricardo', t: 'Aló.|Hello.', ex: 'yawn', sfx: 'phone' },
              { who: 'alcalde', t: 'Ricardo, es el alcalde. Tenemos una emergencia.|Ricardo, it\'s the mayor. We have an emergency.' },
              { who: 'ricardo', t: '¿Se fue la luz?|Did the power go out?', ex: 'smirk' },
              { who: 'alcalde', t: 'Peor. Se robaron el camión de los tequeños.|Worse. They hijacked the tequeño truck.' },
              { who: 'ricardo', t: '...', ex: 'serious', auto: 1.2 },
              { who: 'alcalde', t: 'Y se acabó la Polar en todo Altamira.|And there\'s no Polar left in all of Altamira.' },
              { who: 'ricardo', t: 'Se prendió el peo.|Now it\'s on.', ex: 'serious', stop: 1, punch: 1, flash: 1, sfx: 'thunder' }] },
    { id: 'prudente', bg: 'cinema/c3_apartment.png', trans: 'cut', zoom: [1.5, 1.5], at: [[0.45, 0.45], [0.45, 0.45]],
      lines: [{ who: 'alcalde', t: 'Y Ricardo... sea prudente, por favor.|And Ricardo... please be prudent.' },
              { who: 'ricardo', t: '¿Con qué?|With what?', ex: 'smirk', auto: 1.6 }] },
    { id: 'belly', bg: 'cinema/c5_belly.png', trans: 'white', sfx: 'flex', shake: 4, music: 'trinidad', zoom: [1.15, 1.0], cap: 'SENDA LIPA|SENDA LIPA', auto: 1.3 },
    { id: 'fists', bg: 'cinema/c5_fists.png', trans: 'white', sfx: 'punch', shake: 4, zoom: [1.15, 1.0], cap: 'PUÑOS DE PLOMO|LEAD FISTS', auto: 1.2 },
    { id: 'calves', bg: 'cinema/c5_calves.png', trans: 'white', sfx: 'kick', shake: 5, zoom: [1.2, 1.0], at: [[0.5, 0.75], [0.5, 0.6]], cap: 'BATATAS|BATATAS', auto: 1.3 },
    { id: 'face', bg: 'cinema/c5_face.png', trans: 'white', sfx: 'clang', zoom: [1.25, 1.0], at: [[0.5, 0.3], [0.5, 0.45]], auto: 1.4 },
    { id: 'title', bg: 'cinema/c6_title.png', trans: 'flash', sfx: 'secret', shake: 6, music: 'title', zoom: [1.1, 1.0], title: 1, auto: 4.8 },
  ],
};
// Mayor calls after missions: one short exchange each, cycling, never the same twice in a row.
const MAYOR_CALLS = [
  [['alcalde', 'Ricardo, ¿cómo va todo por allá?|Ricardo, how is everything going?'], ['ricardo', 'Chamo, yo soy el plomo.|Pal, I am the lead.', 'smirk']],
  [['alcalde', '¿Cuándo me entrega el informe?|When will I get the report?'], ['ricardo', 'Cuando terminen las hallacas.|When the hallacas are done.', 'smirk']],
  [['alcalde', 'La prensa dice que usted no siente dolor.|The press says you can\'t feel pain.'], ['ricardo', 'Siento hambre. Es peor.|I feel hunger. It\'s worse.', 'hungry']],
  [['secretaria', 'El alcalde pregunta si usted cobra por esto.|The mayor asks if you charge for this.'], ['ricardo', 'En tequeños. Por docena.|In tequeños. By the dozen.', 'smirk']],
  [['alcalde', '¿Necesita refuerzos?|Do you need backup?'], ['ricardo', 'Necesito un cachito de jamón.|I need a ham cachito.', 'hungry']],
  [['alcalde', 'Ricardo, ¡salió en el noticiero!|Ricardo, you were on the news!'], ['ricardo', '¿Me sacaron las pantorrillas?|Did they get my calves in?', 'laugh'], ['alcalde', 'Solo la barriga. No cabía lo demás.|Just the belly. Nothing else fit.']],
  [['secretaria', 'Le paso al alcalde. Está almorzando.|Putting the mayor on. He\'s having lunch.'], ['alcalde', '¡Mmf! ¡Excelente trabajo, mmf!|Mmf! Excellent work, mmf!'], ['ricardo', '¿Eso es un tequeño? Cuelgue.|Is that a tequeño? Hang up.', 'serious']],
  [['alcalde', 'Ricardo, la ciudad le debe una.|Ricardo, the city owes you one.'], ['ricardo', 'Que me la paguen en Polar fría.|Pay me in cold Polar.', 'laugh']],
];

function cineImg(k) { return k && ASSETS.img[k]; }
function startCinema(id, onEnd, opts = {}) {
  const shots = Array.isArray(id) ? id : CINEMAS[id]; if (!shots || !shots.length) { onEnd && onEnd(); return; }
  AU.init(); const prevMode = G.mode;
  let snap = null; if (opts.snap) { snap = mkCanvas(W * SS, H * SS)[0]; snap.getContext('2d').drawImage(GC, 0, 0); }
  G.cine = { id: typeof id === 'string' ? id : 'custom', shots, si: -1, li: 0, t: 0, lt: 0, total: 0, onEnd, prevMode, snap, keepMusic: !!opts.keepMusic, hold: 0.25 };
  G.mode = 'cine'; G.zoom = 1; G.shake = 0; IN.p = {}; G.click = null; cineShot(0);
}
function cineShot(i) {
  const C = G.cine; C.si = i; C.li = 0; C.t = 0; C.lt = 0; C.chars = 0; C.flash = 0;
  const S = C.shots[i]; if (!S) return endCinema();
  if (S.music !== undefined && !C.keepMusic) { AU.cur = null; AU.pend = null; AU.stEnd = 0; if (S.music) AU.play(S.music); }
  if (S.sfx) AU.sfx(S.sfx); if (S.shake) G.shake = S.shake; if (S.trans === 'flash' || S.trans === 'white') C.flash = 1;
  if (S.onStart) S.onStart(); cineLineStart();
}
function cineLine() { const C = G.cine, S = C.shots[C.si]; return S && S.lines ? S.lines[C.li] : null; }
function cineLineStart() {
  const C = G.cine, L = cineLine(); C.lt = 0; C.chars = 0; C.punch = 0; if (!L) return;
  if (L.sfx) AU.sfx(L.sfx); if (L.shake) G.shake = L.shake; if (L.flash) C.flash = 1; if (L.punch) C.punch = 1;
  if (L.stop) { AU.cur = null; AU.pend = null; AU.stEnd = 0; } if (L.music) { AU.cur = null; AU.play(L.music); }
  if (L.who !== 'ricardo' && L.who !== 'narr') AU.sfx('voice', 0.5);
}
function cineNext() {
  const C = G.cine, S = C.shots[C.si];
  if (S.lines && C.li < S.lines.length - 1) { C.li++; cineLineStart(); return; }
  cineShot(C.si + 1);
}
function endCinema(skipped) {
  const C = G.cine; if (!C) return; G.cine = null; G.flash = 0; G.shake = 0; G.zoom = 1;
  if (C.id === 'operacion') { if (!G.sv.tracks.cine) { G.sv.tracks.cine = 1; saveGame(); } }
  IN.p = {}; G.click = null; G.inputLock = 0.35; // never leak the skip/advance press into an attack
  G.mode = C.prevMode === 'cine' ? 'play' : C.prevMode;
  if (C.onEnd) C.onEnd(!!skipped);
}
const SKIP_RECT = [W - 74, 3, 71, 13];
function updCine(dt) {
  const C = G.cine; if (!C) { G.mode = 'play'; return; }
  C.t += dt; C.lt += dt; C.total += dt; C.hold = Math.max(0, C.hold - dt); if (C.flash > 0) C.flash = Math.max(0, C.flash - dt * 3);
  const S = C.shots[C.si], L = cineLine();
  const txt = L ? tr(L.t) : '', speed = (L && L.speed) || 38;
  C.chars = Math.min(txt.length, C.chars + dt * speed);
  const full = C.chars >= txt.length;
  if (full && L && !C.fullAt) C.fullAt = C.lt; if (!full) C.fullAt = 0;
  // skip: ESC / P / gamepad START / touch SKIP button
  const ck = G.click; let tapSkip = false, tap = false;
  if (ck) { G.click = null; const [x, y, w, h] = SKIP_RECT; if (ck.x >= x && ck.x <= x + w && ck.y >= y && ck.y <= y + h) tapSkip = true; else tap = true; }
  if (C.hold <= 0 && (inPress('pause') || tapSkip)) { AU.sfx('blip'); return endCinema(true); }
  const adv = C.hold <= 0 && (tap || inPressAny('punch', 'kick', 'act', 'jump', 'start', 'special'));
  if (adv) {
    C.hold = 0.12;
    if (L && !full) { C.chars = txt.length; return; }   // first press completes the typewriter
    AU.sfx('blip', 0.4); return cineNext();
  }
  // auto-advance: per-line auto, shots without lines, and a safety net so nothing ever waits forever
  if (L) { if (full && L.auto != null && C.lt - (C.fullAt || 0) >= L.auto) return cineNext(); if (full && C.lt - (C.fullAt || 0) > 9) return cineNext(); }
  else if (C.t >= (S.auto || 3)) return cineNext();
  if (C.total > 240) endCinema(true);
}
function ease(t) { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }
function cineBG(S, C) {
  const dur = Math.max(2.5, (S.auto || 0) + (S.lines ? S.lines.length * 3 : 0)), k = ease(C.t / dur);
  const z0 = S.zoom ? S.zoom[0] : 1, z1 = S.zoom ? S.zoom[1] : 1; let z = z0 + (z1 - z0) * k;
  if (C.punch) { C.punch = Math.max(0, C.punch - 0.02); } const pz = C.punch ? 0.12 * Math.min(1, C.punch * 1.4) : 0; z += pz;
  const a0 = S.at ? S.at[0] : [0.5, 0.5], a1 = S.at ? S.at[1] : a0, cx = a0[0] + (a1[0] - a0[0]) * k, cy = a0[1] + (a1[1] - a0[1]) * k;
  if (S.bg === '@snap' && C.snap) { g.drawImage(C.snap, 0, 0, W, H); return; }
  const im = cineImg(S.bg);
  if (im) {
    const iw = im.width, ih = im.height, sw = iw / z, sh = ih / z, sx = clamp(cx * iw - sw / 2, 0, iw - sw), sy = clamp(cy * ih - sh / 2, 0, ih - sh);
    g.drawImage(im, sx, sy, sw, sh, 0, 0, W, H);
  } else if (S.fb) S.fb(C);
  else { // procedural fallback: dusk gradient + Ricardo from the sheet
    const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#2a1c4a'); gr.addColorStop(0.6, '#c05a40'); gr.addColorStop(1, '#201018'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    drawRicardoAnim(g, 'flex', G.t, W / 2, H - 20, 1, 1.4);
  }
}
function renderCine() {
  const C = G.cine; if (!C) return; const S = C.shots[C.si]; if (!S) return;
  G.t += 1 / 60;
  cineBG(S, C);
  if (S.dim) { g.fillStyle = `rgba(0,0,0,${S.dim})`; g.fillRect(0, 0, W, H); }
  // letterbox bars for the illustrated sequence
  if (!C.snap) { g.fillStyle = '#000'; g.fillRect(0, 0, W, 10); g.fillRect(0, H - 10, W, 10); }
  if (S.cap) { const a = clamp(C.t * 3, 0, 1); g.globalAlpha = a; drawText(g, tr(S.cap), W / 2, S.lines ? 20 : H / 2 - 14, '#ffe8b0', { align: 'c', s: S.lines ? 2 : 3, ol: '#000' }); g.globalAlpha = 1; }
  if (S.title) cineTitle(C);
  const L = cineLine();
  if (L) cineBox(L, C);
  if (C.flash > 0) { g.fillStyle = `rgba(255,255,255,${C.flash})`; g.fillRect(0, 0, W, H); }
  if (S.trans === 'fade' && C.t < 0.4) { g.fillStyle = `rgba(0,0,0,${1 - C.t / 0.4})`; g.fillRect(0, 0, W, H); }
  // skip hint (also a touch target)
  const [x, y, w, h] = SKIP_RECT; g.fillStyle = 'rgba(0,0,0,0.55)'; g.fillRect(x, y, w, h);
  drawText(g, tr('SALTAR ►►|SKIP ►►'), x + w / 2, y + 3, '#fff', { align: 'c' });
  if (C.si === 0 && C.total < 4 && !G.cine.snap) drawText(g, tr('ESC / START: saltar · J / toque: seguir|ESC / START: skip · J / tap: next'), W / 2, H - 8, '#aaa', { align: 'c' });
}
function cineTitle(C) {
  const t = C.t, y = Math.round(lerp(-80, 12, ease(t / 0.6)));
  drawTitleLogo(y);
  const words = [tr('MUCHO PECHO.|ALL CHEST.'), tr('SENDA LIPA.|ALL BELLY.'), 'BATATAS DE PLOMO.'];
  words.forEach((w, i) => { const ti = t - 1.1 - i * 0.7; if (ti < 0) return; if (ti < 0.05 && !C['w' + i]) { C['w' + i] = 1; AU.sfx('punch'); G.shake = 2; } const s = ti < 0.15 ? 3 : 2; drawText(g, w, W / 2, 148 + i * 16, i === 2 ? '#ffb020' : '#ffffff', { align: 'c', s, ol: '#200000' }); });
}
function cineBox(L, C) {
  const sp = SPEAKERS[L.who] || SPEAKERS.narr, txt = tr(L.t).slice(0, Math.floor(C.chars));
  const narr = L.who === 'narr', bx = 8, by = H - 62, bw = W - 16, bh = 50;
  g.fillStyle = 'rgba(8,8,24,0.86)'; g.fillRect(bx, by, bw, bh); g.fillStyle = sp.col; g.fillRect(bx, by, bw, 1); g.fillRect(bx, by + bh - 1, bw, 1);
  let tx = bx + 8;
  if (!narr && L.who !== 'tv') {
    const px = bx + 4, py = by + 3, ps = 44; g.fillStyle = '#000'; g.fillRect(px - 1, py - 1, ps + 2, ps + 2);
    if (L.who === 'ricardo') { if (!drawPortraitAsset(g, px, py, L.ex || 'smirk', ps)) drawPortrait(g, px, py, L.ex || 'smirk', 1); }
    else { const im = cineImg(sp.img); if (im) g.drawImage(im, 0, 0, im.width, im.height, px, py, ps, ps); }
    tx = px + ps + 8;
  }
  if (sp.name) drawText(g, tr(sp.name), tx, by + 5, sp.col, { sh: '#000' });
  const lines = wrapText(tr(L.t), bx + bw - tx - 8, 1); let shown = 0;
  // typewriter that respects the final wrapping (no reflow while typing)
  lines.forEach((ln, i) => { const rem = Math.max(0, txt.length - shown); const part = ln.slice(0, rem); shown += ln.length + 1; if (part) drawText(g, part, tx, by + (sp.name ? 17 : 10) + i * 10, narr ? '#ffe8b0' : '#ffffff', { sh: '#000' }); });
  const full = C.chars >= tr(L.t).length; if (full && Math.floor(G.t * 3) % 2) drawText(g, '▼', bx + bw - 10, by + bh - 10, '#ffe040');
}

// ---- mayor phone calls (short cinematic over a frozen frame of the game) ----
function mayorCall(tries = 0) {
  if (G.mode !== 'play' || G.talk || G.boss || G.mission || G.cine) { if (tries < 6) setTimeout(() => mayorCall(tries + 1), 2500); return; }
  const n = MAYOR_CALLS.length; let i = (G.sv.calls || 0) % n; G.sv.calls = (G.sv.calls || 0) + 1; saveGame();
  const lines = [{ who: 'narr', t: '*RIIING* ...el teléfono público de la esquina. Es para Ricardo.|*RIIING* ...the corner payphone. It\'s for Ricardo.', sfx: 'ring', auto: 1.6 }]
    .concat(MAYOR_CALLS[i].map(([who, t, ex]) => ({ who, t, ex })));
  startCinema([{ id: 'call', bg: '@snap', dim: 0.35, lines }], null, { snap: true, keepMusic: true });
}
