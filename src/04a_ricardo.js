// ===== RICARDO v2: heavyweight strongman — pecho de barril, senda lipa, batatas de plomo =====
// Lighting: key light from the front-top (the side he faces). 4-5 shades per material.
const RS = { sk: '#c98a58', sd: '#a2663b', sdd: '#7a4626', sl: '#e2a878', sll: '#f4c89c', hair: '#0e0e12', hair2: '#26263a', hair3: '#45455e', stub: '#9c6c44',
  j: '#3a66b6', jd: '#2a4a8c', jdd: '#1b3062', jl: '#6c96da', jll: '#a2c0ee', shoe: '#f6f6f4', shoed: '#c4c4c8', sole: '#8a8a90', belt: '#3e2412', buckle: '#e8c448' };
const CW = [6, 7, 9, 11, 12, 13, 14, 13, 12, 10];                  // LAS BATATAS: calf row widths, ankle -> knee
const BF = [9, 13, 16, 18, 19, 19, 19, 18, 16, 14];                 // SENDA LIPA: belly front edge, rows bottom -> top
const CF = [15, 16, 16, 16, 15, 15, 14, 12, 10, 7];                 // PECHO DE BARRIL: chest front edge
const BK = [-7, -7, -7, -7, -8, -8, -8, -8, -9, -9, -9, -10, -10, -10, -10, -10, -10, -9, -8, -7]; // broad back
function rLeg(c, x, lift, back, cf) {
  const j = back ? RS.jd : RS.j, jd = back ? RS.jdd : RS.jd, jl = back ? RS.j : RS.jl;
  const ty = -21 - Math.min(lift, 2);
  P(c, x - 4, ty, 8, 9, j); P(c, x - 4, ty, 2, 9, jd); P(c, x + 3, ty + 1, 1, 7, jl); P(c, x - 1, ty + 7, 4, 1, jl);
  for (let i = 0; i < 10; i++) {
    const w = CW[i] + cf, y = -3 - i - lift, left = x - Math.ceil(w * 0.64);
    P(c, left, y, w, 1, j); P(c, left, y, 2, 1, jd); P(c, left + w - 1, y, 1, 1, jl);
    if (i >= 3 && i <= 7 && !back) P(c, left + 2, y, 1, 1, jl);
  }
  if (!back) { P(c, x - 5 - cf, -10 - lift, 1, 2, RS.jll); P(c, x - 3 - cf, -8 - lift, 1, 1, RS.jll); P(c, x + 1, -12 - lift, 2, 1, RS.jll); }
  P(c, x - 4, -3 - lift, 10, 3, back ? RS.shoed : RS.shoe); P(c, x - 4, -1 - lift, 10, 1, RS.sole); P(c, x + 4, -3 - lift, 2, 2, back ? RS.shoed : '#ffffff');
  P(c, x - 1, -3 - lift, 3, 1, RS.shoed); P(c, x - 4, -3 - lift, 1, 2, RS.shoed);
}
function rKickLeg(c, x, hi, cf) {
  const y = hi ? -33 : -23;
  P(c, x - 4, -21, 8, 7, RS.j); P(c, x - 4, -21, 2, 7, RS.jd);
  P(c, x + 1, y, 10, 8, RS.j); P(c, x + 1, y, 10, 1, RS.jl); P(c, x + 1, y + 7, 10, 1, RS.jd);
  for (let i = 0; i < 10; i++) { const h = CW[9 - i] + cf, xx = x + 11 + i; P(c, xx, y, 1, h, RS.j); P(c, xx, y + h - 2, 1, 2, RS.jd); P(c, xx, y, 1, 1, RS.jl); if (i > 2 && i < 7) P(c, xx, y + h - 4, 1, 1, RS.jll); }
  P(c, x + 21, y - 2, 4, 10, RS.shoe); P(c, x + 25, y - 2, 1, 10, RS.sole); P(c, x + 21, y - 2, 4, 1, '#fff');
}
function rFist(c, x, y, s, l, d) { P(c, x, y, 6, 6, s); P(c, x, y, 6, 1, l); P(c, x + 5, y + 1, 1, 4, l); P(c, x + 1, y + 2, 1, 1, d); P(c, x + 1, y + 4, 1, 1, d); P(c, x + 3, y + 2, 1, 1, d); P(c, x, y + 5, 6, 1, d); }
function rArm(c, st, x, back, t) {
  const s = back ? RS.sd : RS.sk, d = back ? RS.sdd : RS.sd, l = back ? RS.sk : RS.sl, ll = back ? RS.sl : RS.sll;
  const delt = () => { P(c, x - 1, -42, 8, 4, s); P(c, x, -42, 5, 1, ll); };
  switch (st) {
    case 'punch': delt(); P(c, x, -41, 9, 6, s); P(c, x + 1, -41, 7, 1, l); P(c, x + 9, -40, 9, 5, s); P(c, x + 9, -40, 8, 1, l); P(c, x + 9, -36, 9, 1, d); rFist(c, x + 17, -42, l, ll, d); break;
    case 'up': delt(); P(c, x, -52, 7, 12, s); P(c, x + 5, -51, 1, 9, l); P(c, x, -52, 1, 12, d); rFist(c, x, -58, l, ll, d); break;
    case 'guard': delt(); P(c, x, -41, 7, 8, s); P(c, x + 5, -40, 1, 6, l); P(c, x + 4, -37, 9, 5, s); P(c, x + 4, -37, 9, 1, l); rFist(c, x + 12, -40, l, ll, d); break;
    case 'flex': delt(); P(c, x, -42, 9, 6, s); P(c, x + 2, -46, 6, 4, l); P(c, x + 3, -47, 4, 1, ll); P(c, x + 7, -53, 6, 12, s); P(c, x + 11, -52, 1, 10, l); rFist(c, x + 7, -58, l, ll, d); break;
    case 'watch': delt(); P(c, x, -41, 6, 7, s); P(c, x - 2, -38, 12, 5, s); P(c, x - 2, -38, 12, 1, l); P(c, x + 3, -38, 3, 5, '#d8d8de'); P(c, x + 4, -37, 1, 2, '#333'); break;
    case 'chest': { const w = Math.floor(t * 10) % 2; delt(); P(c, x, -41, 6, 8, s); P(c, x + 2 + w, -36, 7, 5, s); P(c, x + 7 + w, -38, 4, 5, l); break; }
    case 'belly': delt(); P(c, x, -41, 6, 8, s); P(c, x + 3, -34, 13, 5, s); P(c, x + 3, -34, 13, 1, l); P(c, x + 15, -32, 5, 6, l); P(c, x + 16, -30, 1, 1, d); P(c, x + 18, -30, 1, 1, d); break;
    case 'pat': { const w = Math.floor(t * 10) % 2; delt(); P(c, x, -41, 6, 8, s); P(c, x + 3, -34 + w, 13, 5, s); P(c, x + 15 + w * 2, -32 + w, 5, 6, l); P(c, x + 16 + w * 2, -30 + w, 1, 1, d); break; }
    case 'hold': delt(); P(c, x, -41, 6, 7, s); P(c, x + 3, -37, 9, 5, s); P(c, x + 3, -37, 9, 1, l); rFist(c, x + 11, -39, l, ll, d); break;
    case 'back': delt(); P(c, x - 10, -41, 12, 6, s); P(c, x - 10, -41, 12, 1, l); rFist(c, x - 15, -42, l, ll, d); break;
    case 'swing': delt(); P(c, x, -41, 8, 6, s); P(c, x + 7, -39, 9, 5, s); P(c, x + 7, -39, 9, 1, l); rFist(c, x + 15, -40, l, ll, d); break;
    case 'slap': delt(); P(c, x, -41, 9, 5, s); P(c, x + 9, -41, 9, 5, s); P(c, x + 17, -45, 4, 10, l); P(c, x + 21, -44, 1, 8, l); P(c, x + 18, -45, 1, 10, ll); break;
    default: // hanging at the side, the belly sticks out in front of the hand
      x -= 3; delt(); P(c, x, -41, 7, 10, s); P(c, x + 5, -40, 1, 7, l); P(c, x + 6, -38, 1, 3, ll); P(c, x, -41, 1, 10, d);
      P(c, x + 1, -31, 7, 7, s); P(c, x + 6, -31, 1, 6, l); P(c, x + 1, -31, 1, 7, d); rFist(c, x + 1, -25, l, ll, d);
  }
}
// expressions: smirk, shout, yawn, laugh, sad, hungry, serious
function rHead(c, hx, hy, ex) {
  P(c, hx, hy, 10, 10, RS.sk); P(c, hx, hy, 2, 10, RS.sd); P(c, hx + 9, hy + 2, 2, 6, RS.sk); P(c, hx + 8, hy + 1, 1, 1, RS.sl);
  P(c, hx + 2, hy + 9, 8, 2, RS.sk); P(c, hx + 3, hy + 10, 7, 1, RS.sd); // jaw + double chin
  P(c, hx + 4, hy + 7, 6, 3, RS.stub); P(c, hx + 10, hy + 7, 1, 2, RS.stub);
  P(c, hx + 2, hy + 4, 2, 3, RS.sd); P(c, hx + 3, hy + 5, 1, 1, RS.sdd); // ear
  P(c, hx - 1, hy - 3, 11, 4, RS.hair); P(c, hx - 2, hy - 1, 3, 6, RS.hair); P(c, hx + 8, hy - 2, 3, 2, RS.hair); P(c, hx + 4, hy, 1, 3, RS.hair);
  P(c, hx + 1, hy - 3, 6, 1, RS.hair2); P(c, hx + 2, hy - 2, 3, 1, RS.hair3); P(c, hx - 1, hy - 1, 1, 3, RS.hair2);
  P(c, hx + 9, hy + 4, 2, 3, RS.sk); P(c, hx + 10, hy + 5, 1, 2, RS.sl); P(c, hx + 9, hy + 7, 2, 1, RS.sd); // nose
  const brow = ex === 'shout' || ex === 'serious' ? 1 : 0;
  P(c, hx + 5, hy + 2 + brow, 4, 1, RS.hair); P(c, hx + 8, hy + 3, 1, 1, RS.hair);
  if (ex === 'laugh' || ex === 'yawn') { P(c, hx + 6, hy + 4, 3, 1, RS.sdd); }
  else { P(c, hx + 6, hy + 4, 3, 2, '#f4f0e6'); P(c, hx + 7 + (ex === 'sad' ? 0 : 1), hy + 4, 1, 2, '#141018'); if (ex !== 'shout' && ex !== 'serious') P(c, hx + 6, hy + 4, 3, 1, RS.sd); }
  const my = hy + 8;
  if (ex === 'shout') { P(c, hx + 6, my - 1, 4, 3, '#4a1414'); P(c, hx + 6, my - 1, 4, 1, '#f4f4f0'); }
  else if (ex === 'yawn') { P(c, hx + 6, my - 1, 3, 3, '#4a1414'); }
  else if (ex === 'laugh') { P(c, hx + 6, my - 1, 4, 2, '#4a1414'); P(c, hx + 6, my - 1, 4, 1, '#f4f4f0'); }
  else if (ex === 'sad') { P(c, hx + 6, my, 3, 1, RS.sdd); P(c, hx + 6, my + 1, 1, 1, RS.sdd); }
  else if (ex === 'hungry') { P(c, hx + 6, my, 4, 1, RS.sdd); P(c, hx + 8, my + 1, 2, 1, '#d84a5a'); }
  else { P(c, hx + 6, my, 3, 1, RS.sdd); P(c, hx + 9, my - 1, 1, 1, RS.sdd); }
}
function drawRicardo(c, o) {
  const ln = o.lean || 0, b = o.bob || 0, cf = o.cf || 0, t = o.t || 0, bel = (o.bel || 0), ch = o.chest || 0;
  rArm(c, o.armB || 'down', ln - 7, true, t);
  if (o.kickB) rKickLeg(c, -3, false, cf); else rLeg(c, -3 + (o.lb || 0), o.lbl || 0, true, cf);
  if (o.kick) rKickLeg(c, 2, o.kick === 2, cf); else rLeg(c, 2 + (o.lf || 0), o.lfl || 0, false, cf);
  // jeans waist + belt (belly overhangs the buckle)
  P(c, ln - 7, -22 + b, 15, 2, RS.j); P(c, ln - 7, -23 + b, 15, 1, RS.belt); P(c, ln + 6, -23 + b, 2, 1, RS.buckle);
  // torso: 10 rows of lipa (overhanging the belt) + 10 rows of barrel chest
  for (let i = 0; i < 20; i++) {
    const y = -22 - i + b, belly = i < 10;
    const jig = belly && i > 1 && i < 9 ? bel + ((o.jig || 0) && (i % 2) ? 1 : 0) : 0;
    const front = belly ? BF[i] + jig : CF[i - 10] + ch, back = BK[i] - (belly ? 0 : Math.max(0, ch - 1));
    const left = ln + back, w = front - back;
    P(c, left, y, w, 1, RS.sk); P(c, left, y, 2, 1, RS.sd); P(c, left + 2, y, Math.floor(w * 0.28), 1, '#b67a4b');
    P(c, left + w - 5, y, 4, 1, RS.sl); P(c, left + w - 1, y, 1, 1, RS.sk);
    if (belly) {
      if (i < 2) { P(c, left + 2, y, w - 2, 1, i ? RS.sd : RS.sdd); }
      if (i === 2) P(c, left + w - 6, y, 5, 1, RS.sd);
      if (i >= 4 && i <= 6) P(c, ln + front - 6, y, 3, 1, RS.sll);
    } else {
      if (i === 10) P(c, ln + 3, y, front - 3, 1, RS.sdd);
      if (i === 11) P(c, ln + 4, y, front - 6, 1, RS.sd);
      if (i >= 12 && i <= 15) P(c, ln + front - 7, y, 3, 1, RS.sll);
      if (i >= 17) P(c, left + 3, y, w - 6, 1, RS.sl);
    }
  }
  P(c, ln + BF[4] + bel - 5, -26 + b, 1, 2, RS.sdd); // navel
  P(c, ln + BF[2] - 6, -24 + b, 1, 2, '#4a2c1a'); P(c, ln + BF[3] - 7, -25 + b, 1, 1, '#4a2c1a');
  P(c, ln + CF[3] + ch - 4, -35 + b, 2, 1, '#7e4024');
  for (const [dx, dy] of [[5, -38], [7, -39], [6, -37], [9, -38], [4, -40], [8, -41]]) P(c, ln + dx, dy + b, 1, 1, '#3a2416');
  // neck + head
  P(c, ln - 4, -45 + b, 11, 4, RS.sd); P(c, ln + 2, -45 + b, 5, 4, RS.sk);
  rHead(c, ln - 3 + (o.headDown ? 1 : 0), -55 + b + (o.headDown ? 2 : 0), o.ex || 'smirk');
  if (o.glow) P(c, ln + 4, -50 + b, 1, 1, '#ffff60');
  rArm(c, o.armF || 'down', ln + 2, false, t);
}
// portrait: head + shoulders at 3x for HUD / dialogue
function drawPortrait(c, x, y, ex, sc = 2) {
  c.save(); c.translate(x, y); c.scale(sc, sc);
  P(c, 0, 13, 18, 6, RS.sk); P(c, 0, 13, 18, 1, RS.sl); P(c, 0, 13, 2, 6, RS.sd); P(c, 9, 16, 1, 1, '#3a2416'); P(c, 12, 15, 1, 1, '#3a2416');
  P(c, 4, 10, 9, 4, RS.sd); rHead(c, 3, 2, ex);
  c.restore();
}

// ---------- sprite cache with deliberate dark pixel outlines ----------
const SPR = new Map(), SPW = 128, SPH = 116, SPOX = 60, SPOY = 104;
function outlineCanvas(cv, c) {
  const id = c.getImageData(0, 0, SPW, SPH), d = id.data, o = new Uint8ClampedArray(d);
  for (let y = 0; y < SPH; y++) for (let x = 0; x < SPW; x++) {
    const i = (y * SPW + x) * 4; if (d[i + 3]) continue;
    if ((x > 0 && d[i - 1]) || (x < SPW - 1 && d[i + 7]) || (y > 0 && d[i - SPW * 4 + 3]) || (y < SPH - 1 && d[i + SPW * 4 + 3])) { o[i] = 24; o[i + 1] = 14; o[i + 2] = 30; o[i + 3] = 255; }
  }
  c.putImageData(new ImageData(o, SPW, SPH), 0, 0);
}
function sprite(key, draw) {
  let s = SPR.get(key);
  if (!s) { if (SPR.size > 2600) SPR.clear(); const [cv, c] = mkCanvas(SPW, SPH); c.save(); c.translate(SPOX, SPOY); draw(c); c.restore(); outlineCanvas(cv, c); s = { cv }; SPR.set(key, s); }
  return s;
}
function spriteWhite(s) { if (!s.w) { const [cv, c] = mkCanvas(SPW, SPH); c.drawImage(s.cv, 0, 0); c.globalCompositeOperation = 'source-in'; c.fillStyle = '#ffffff'; c.fillRect(0, 0, SPW, SPH); s.w = cv; } return s.w; }
function ricardoSprite(o) { return sprite('R' + JSON.stringify(o), c => drawRicardo(c, o)); }
function blitSprite(c, s, x, y, dir, white, sc = 1) { c.save(); c.translate(Math.round(x), Math.round(y)); c.scale(dir * sc, sc); c.drawImage(white ? spriteWhite(s) : s.cv, -SPOX, -SPOY); c.restore(); }
