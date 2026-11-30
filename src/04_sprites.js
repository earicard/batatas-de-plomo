// ===== SPRITES: procedural pixel-art characters, weapons, props =====
let FLASH = false;
function P(c, x, y, w, h, col) { c.fillStyle = FLASH ? '#ffffff' : col; c.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h)); }

// ---------- RICARDO ----------
const RSK = '#c68657', RSD = '#9c6239', RSL = '#e3a877', RJ = '#3a62b0', RJD = '#27457f', RJL = '#7aa2e0', RH = '#111114';
const CW = [5, 6, 8, 10, 11, 12, 12, 12, 11, 9]; // calf row widths ankle->knee: LAS BATATAS
const TWR = [13, 13, 14, 14, 15, 16, 17, 19, 20, 21, 22, 22, 23, 23, 22, 19];
function rLeg(c, x, lift, back, cf) {
  const col = back ? RJD : RJ, dk = back ? '#1c3260' : RJD, lt = back ? RJ : RJL;
  P(c, x - 3, -20 - Math.min(lift, 2), 7, 8, col);
  P(c, x - 3, -20, 1, 8, dk);
  for (let i = 0; i < 10; i++) {
    const w = CW[i] + cf, y = -3 - i - lift, left = x - Math.ceil(w * 0.62);
    P(c, left, y, w, 1, col); P(c, left, y, 1, 1, dk); P(c, left + w - 1, y, 1, 1, lt);
  }
  if (!back) { P(c, x - 4 - cf, -9 - lift, 1, 3, RJL); P(c, x, -13 - lift, 3, 1, RJL); }
  P(c, x - 3, -3 - lift, 8, 3, back ? '#cfcfcf' : '#f6f6f6'); P(c, x - 3, -1 - lift, 8, 1, '#9a9a9a'); P(c, x, -3 - lift, 2, 1, '#bbb');
}
function rKickLeg(c, x, hi, cf) {
  const y = hi ? -30 : -21;
  P(c, x - 3, -20, 7, 6, RJ);
  P(c, x + 1, y, 9, 7, RJ); P(c, x + 1, y, 9, 1, RJL);
  for (let i = 0; i < 10; i++) { const h = CW[9 - i] + cf, xx = x + 10 + i; P(c, xx, y, 1, h, RJ); P(c, xx, y + h - 1, 1, 1, RJD); P(c, xx, y, 1, 1, RJL); }
  P(c, x + 20, y - 2, 3, 9, '#f6f6f6'); P(c, x + 23, y - 2, 1, 9, '#9a9a9a');
}
function rArm(c, st, x, back, t) {
  const s = back ? RSD : RSK, d = back ? '#7a4a2a' : RSD, l = back ? RSK : RSL;
  switch (st) {
    case 'punch': P(c, x, -37, 7, 5, s); P(c, x + 7, -36, 7, 4, s); P(c, x + 1, -37, 5, 1, l); P(c, x + 13, -38, 5, 6, l); P(c, x + 13, -33, 5, 1, d); break;
    case 'up': P(c, x, -46, 5, 10, s); P(c, x + 4, -44, 1, 6, l); P(c, x - 1, -51, 6, 5, l); break;
    case 'guard': P(c, x, -37, 5, 7, s); P(c, x + 2, -32, 8, 4, s); P(c, x + 9, -34, 4, 5, l); P(c, x + 4, -36, 1, 3, l); break;
    case 'flex': P(c, x, -37, 7, 5, s); P(c, x + 2, -40, 5, 3, l); P(c, x + 5, -47, 5, 10, s); P(c, x + 5, -50, 5, 3, l); P(c, x + 9, -46, 1, 8, d); break;
    case 'watch': P(c, x, -37, 5, 6, s); P(c, x - 1, -35, 10, 4, s); P(c, x + 3, -35, 2, 4, '#d8d8d8'); P(c, x + 4, -34, 1, 1, '#333'); break;
    case 'chest': { const w = Math.floor(t * 10) % 2; P(c, x, -37, 5, 7, s); P(c, x + 1 + w, -32, 6, 4, s); P(c, x + 5 + w, -33, 3, 4, l); break; }
    case 'hold': P(c, x, -37, 5, 6, s); P(c, x + 2, -33, 8, 4, s); P(c, x + 9, -35, 4, 5, l); break;
    case 'back': P(c, x - 9, -36, 10, 5, s); P(c, x - 12, -37, 4, 6, l); break;
    case 'swing': P(c, x, -37, 6, 5, s); P(c, x + 5, -35, 8, 4, s); P(c, x + 12, -36, 4, 5, l); break;
    case 'slap': P(c, x, -37, 7, 4, s); P(c, x + 7, -37, 8, 4, s); P(c, x + 14, -39, 3, 8, l); P(c, x + 17, -38, 1, 6, l); break;
    default: P(c, x, -37, 5, 8, s); P(c, x + 4, -35, 1, 5, l); P(c, x, -29, 5, 6, s); P(c, x, -37, 1, 14, d); P(c, x, -23, 5, 3, l);
  }
}
function drawRicardo(c, o) {
  const ln = o.lean || 0, b = o.bob || 0, cf = o.cf || 0, t = o.t || 0;
  rArm(c, o.armB || 'down', ln - 4, true, t);
  if (o.kickB) rKickLeg(c, -2, false, cf); else rLeg(c, -2 + (o.lb || 0), o.lbl || 0, true, cf);
  if (o.kick) rKickLeg(c, 1, o.kick === 2, cf); else rLeg(c, 2 + (o.lf || 0), o.lfl || 0, false, cf);
  // belt + torso
  P(c, ln - 6, -22 + b, 14, 2, '#4a2a14'); P(c, ln + 5, -22 + b, 2, 2, '#e0bc44');
  for (let i = 0; i < 16; i++) {
    const w = TWR[i] + (o.chest || 0) * (i > 6 ? 2 : 1), y = -23 - i + b, left = ln - 6 - Math.floor((w - 13) * 0.4);
    P(c, left, y, w, 1, RSK); P(c, left, y, 1, 1, RSD); P(c, left + w - 1, y, 1, 1, RSL);
    if (i === 9) { P(c, left + w - 11, y, 10, 1, RSD); P(c, left + w - 4, y - 2, 1, 1, '#7a3e22'); }
    if (i === 14) P(c, left + 2, y, w - 6, 1, RSL);
  }
  P(c, ln + 1, -28 + b, 2, 1, RSD); P(c, ln + 4, -28 + b, 2, 1, RSD); P(c, ln + 1, -26 + b, 2, 1, RSD); P(c, ln + 4, -26 + b, 2, 1, RSD); P(c, ln + 3, -24 + b, 1, 1, RSD);
  P(c, ln + 4, -34 + b, 1, 1, '#3a2416'); P(c, ln + 6, -35 + b, 1, 1, '#3a2416'); P(c, ln + 5, -33 + b, 1, 1, '#3a2416');
  // neck + head
  const hy = -49 + b + (o.headDown ? 1 : 0), hx = ln - 3 + (o.headDown ? 1 : 0);
  P(c, ln - 1, -41 + b, 7, 3, RSD);
  P(c, hx, hy, 9, 9, RSK); P(c, hx, hy, 1, 9, RSD); P(c, hx + 8, hy + 6, 2, 2, RSK);
  P(c, hx + 4, hy + 6, 5, 3, '#a8734d');
  P(c, hx - 1, hy - 2, 10, 3, RH); P(c, hx - 1, hy + 1, 3, 4, RH); P(c, hx + 6, hy, 3, 1, RH); P(c, hx + 2, hy - 2, 5, 1, '#3c3c4a');
  P(c, hx + 2, hy + 3, 2, 3, RSD);
  if (o.yawn) { P(c, hx + 6, hy + 6, 3, 2, '#4a1414'); P(c, hx + 6, hy + 3, 2, 1, RH); }
  else if (o.shout) { P(c, hx + 6, hy + 6, 3, 2, '#4a1414'); P(c, hx + 6, hy + 3, 1, 1, '#111'); P(c, hx + 5, hy + 2, 3, 1, RH); }
  else { P(c, hx + 6, hy + 4, 1, 1, '#111'); P(c, hx + 5, hy + 3, 3, 1, RH); P(c, hx + 6, hy + 7, 3, 1, RSD); }
  if (o.glow) { P(c, hx + 6, hy + 4, 1, 1, '#ff4'); }
  rArm(c, o.armF || 'down', ln + 3, false, t);
}

// ---------- GENERIC HUMAN RIG (NPCs, enemies, bosses) ----------
function hArm(c, p, st, x, y, back, t) {
  const sk = back ? shade(p.skin, -0.2) : p.skin, s = p.sleeve ? (back ? shade(p.top, -0.25) : p.top) : sk, aw = p.aw, L = p.aL, h2 = Math.ceil(L / 2);
  let hx = x, hy = y + L;
  switch (st) {
    case 'punch': P(c, x, y + 1, h2, aw, s); P(c, x + h2, y + 1, L - h2 + 2, aw, sk); P(c, x + L + 1, y, 3, aw + 1, shade(sk, 0.1)); hx = x + L + 2; hy = y + 1; break;
    case 'up': case 'raise': P(c, x, y - L + 2, aw, h2, sk); P(c, x, y - h2 + 2, aw, h2, s); P(c, x, y - L, aw + 1, 2, sk); hx = x; hy = y - L; break;
    case 'guard': P(c, x, y, aw, h2, s); P(c, x, y + h2 - 1, h2 + 2, aw, sk); P(c, x + h2 + 1, y + h2 - 2, 2, aw + 1, sk); hx = x + h2 + 2; hy = y + h2 - 1; break;
    case 'hold': P(c, x, y, aw, h2, s); P(c, x + 1, y + h2 - 2, h2, aw, sk); hx = x + h2 + 1; hy = y + h2 - 2; break;
    case 'phone': P(c, x, y, aw, h2, s); P(c, x + 1, y - 1, aw, h2, sk); P(c, x + 2, y - 3, 2, 3, '#1c1c24'); P(c, x + 2, y - 3, 2, 1, '#6af'); break;
    case 'back': P(c, x - h2, y + 1, h2 + 1, aw, s); P(c, x - L, y + 1, h2, aw, sk); hx = x - L; hy = y + 1; break;
    case 'shake': { const w = Math.floor(t * 20) % 2 * 2 - 1; P(c, x, y, aw, h2, s); P(c, x + w, y + h2, aw, h2, sk); P(c, x + w - 1, y + L - 1, aw + 2, 3, '#e8a0a0'); break; }
    case 'flex': P(c, x, y, h2 + 1, aw, s); P(c, x + h2, y - h2 + 1, aw, h2, sk); P(c, x + 1, y - 2, h2 - 1, 2, shade(sk, 0.15)); break;
    case 'grab': P(c, x, y + 2, h2, aw, s); P(c, x + h2, y + 2, h2, aw, sk); hx = x + L; hy = y + 2; break;
    default: P(c, x, y, aw, h2, s); P(c, x, y + h2, aw, L - h2, sk); P(c, x, y + L, aw, 2, shade(sk, -0.1));
  }
  return [hx, hy];
}
function hLeg(c, p, x, lift, back, kick) {
  const lw = p.lw, k = Math.round(p.lH / 2), col = back ? shade(p.bot, -0.25) : p.bot;
  const shin = (p.botT === 'shorts' || p.botT === 'skirt') ? (back ? shade(p.skin, -0.2) : p.skin) : col;
  const shoe = back ? shade(p.shoe, -0.2) : p.shoe, x0 = x - Math.floor(lw / 2);
  if (kick) { const y = -p.lH + 1; P(c, x0, -p.lH, lw + 1, 4, col); P(c, x0 + 1, y, p.lH - 2, lw, shin); P(c, x0 + 1, y, k, lw, col); P(c, x0 + p.lH - 1, y - 1, 3, lw + 2, shoe); return; }
  P(c, x0, -p.lH, lw, p.lH - k, col);
  P(c, x0, -k - lift, lw, k - 2, shin);
  if (p.calf) P(c, x0 - 1, -k + 1 - lift, 1, 3, shin);
  P(c, x0, -2 - lift, lw + 2, 2, shoe);
}
function hTorso(c, p, ln, hipY, shY) {
  const tw = p.tw, x0 = -Math.floor(tw / 2) + ln, h = hipY - shY, top = p.top, dk = shade(top, -0.25), lt = shade(top, 0.18);
  if (p.botT === 'skirt') P(c, x0 - 1, hipY - 1, tw + 2, Math.round(p.lH * 0.5), p.bot);
  if (p.topT === 'dress') P(c, x0 - 1, hipY - 1, tw + 2, Math.round(p.lH * 0.55), top);
  P(c, x0, shY, tw, h, top); P(c, x0, shY, 1, h, dk); P(c, x0 + tw - 1, shY + 1, 1, h - 2, lt);
  if (p.belly) { P(c, x0 + tw, shY + Math.floor(h * 0.45), p.belly, Math.ceil(h * 0.5), top); P(c, x0 + tw + p.belly - 1, shY + Math.floor(h * 0.45) + 1, 1, Math.ceil(h * 0.5) - 2, lt); }
  const fx = x0 + tw - 1;
  switch (p.topT) {
    case 'tie': P(c, fx - 2, shY, 3, 2, '#f4f4f4'); P(c, fx - 1, shY + 2, 1, h - 4, p.acc2 || '#a02030'); break;
    case 'tank': P(c, x0 + 1, shY, 2, 2, p.skin); P(c, fx - 2, shY, 2, 2, p.skin); break;
    case 'jacket': P(c, fx - 2, shY, 2, h, p.acc2 || '#ddd'); P(c, fx - 3, shY, 1, h, dk); break;
    case 'stripes': for (let i = 1; i < h; i += 3) P(c, x0, shY + i, tw, 1, p.acc2 || lt); break;
    case 'polo': P(c, fx - 3, shY, 4, 2, lt); break;
    case 'bare': P(c, fx - 6, shY + Math.floor(h * 0.4), 6, 1, shade(p.skin, -0.25)); P(c, fx - 3, shY + h - 4, 1, 1, shade(p.skin, -0.25)); break;
    case 'vest': P(c, x0, shY, 3, h, p.acc2 || '#ff8a00'); P(c, fx - 2, shY, 3, h, p.acc2 || '#ff8a00'); P(c, x0, shY + 4, tw, 1, '#e8e8a0'); break;
  }
  if (p.chain) { P(c, fx - 6, shY + 3, 1, 1, '#ffd84a'); P(c, fx - 5, shY + 4, 3, 1, '#ffd84a'); P(c, fx - 2, shY + 3, 1, 1, '#ffd84a'); P(c, fx - 4, shY + 5, 2, 2, '#ffe680'); }
  if (p.botT !== 'skirt' && p.topT !== 'dress') { P(c, x0, hipY - 1, tw + (p.belly ? 0 : 0), 2, p.bot); P(c, x0, hipY - 1, tw, 1, shade(p.bot, -0.3)); }
  if (p.badge) { P(c, x0 + 2, shY + 3, 3, 3, p.badge); }
}
function hHead(c, p, ln, y, o) {
  const hx = -3 + ln, hw = 7, hh = p.hH, sk = p.skin, sd = shade(sk, -0.22), hr = p.hair, hd = shade(hr, -0.3);
  P(c, hx + 2, y + hh - 1, 3, 2, sd);
  P(c, hx, y, hw, hh, sk); P(c, hx, y, 1, hh, sd); P(c, hx + 2, y + 3, 1, 2, sd);
  const ey = y + 3;
  if (o.ko) { P(c, hx + 4, ey - 1, 1, 1, '#111'); P(c, hx + 6, ey - 1, 1, 1, '#111'); P(c, hx + 5, ey, 1, 1, '#111'); P(c, hx + 4, ey + 1, 1, 1, '#111'); P(c, hx + 6, ey + 1, 1, 1, '#111'); }
  else { P(c, hx + 5, ey, 1, 1, '#140c0c'); if (o.scared) { P(c, hx + 4, ey - 1, 1, 1, '#fff'); P(c, hx + 6, ey - 1, 1, 1, '#fff'); } }
  P(c, hx + 4, ey - 1, 3, 1, hr === '#e8e8e8' ? '#aaa' : hd);
  P(c, hx + 7, ey + 1, 1, 2, sk);
  const my = y + hh - 3;
  if (o.shout || o.ko || o.scared) P(c, hx + 5, my, 2, 2, '#5a1418'); else P(c, hx + 5, my, 2, 1, shade(sk, -0.4));
  if (p.beard) P(c, hx + 2, y + hh - 3, 5, 3, hr);
  if (p.must) P(c, hx + 4, my - 1, 4, 1, hr);
  if (p.lips) P(c, hx + 5, my, 2, 1, '#b83a4a');
  const hs = p.hs, cc = p.capC || '#c03030';
  switch (hs) {
    case 'short': P(c, hx, y - 1, hw, 2, hr); P(c, hx, y, 2, 3, hr); break;
    case 'bald': P(c, hx + 3, y, 2, 1, shade(sk, 0.3)); P(c, hx, y + 2, 2, 2, hr); break;
    case 'long': P(c, hx - 1, y - 1, hw + 1, 2, hr); P(c, hx - 1, y, 3, hh + 3, hr); P(c, hx + 1, y, 1, 2, hr); break;
    case 'bun': P(c, hx, y - 1, hw, 2, hr); P(c, hx, y, 2, 3, hr); P(c, hx - 1, y - 3, 3, 3, hr); break;
    case 'afro': P(c, hx - 2, y - 4, hw + 3, 5, hr); P(c, hx - 2, y, 4, 5, hr); break;
    case 'pony': P(c, hx, y - 1, hw, 2, hr); P(c, hx, y, 2, 3, hr); P(c, hx - 2, y + 1, 2, 2, hr); P(c, hx - 3, y + 3, 2, 5, hr); break;
    case 'mohawk': P(c, hx + 1, y - 4, 4, 4, hr); P(c, hx, y, 1, 3, shade(sk, -0.3)); break;
    case 'slick': P(c, hx - 1, y - 2, hw + 1, 3, hr); P(c, hx - 1, y, 2, 3, hr); P(c, hx + 1, y - 2, 4, 1, shade(hr, 0.35)); break;
    case 'curly': for (let i = 0; i < hw + 1; i += 2) P(c, hx - 1 + i, y - 2 + (i % 4 ? 1 : 0), 2, 2, hr); P(c, hx - 1, y, 2, 4, hr); break;
    case 'gray': P(c, hx, y + 1, 2, 3, '#ddd'); P(c, hx + 1, y, 2, 1, '#ddd'); break;
    case 'cap': P(c, hx - 1, y - 2, hw + 1, 3, cc); P(c, hx + 5, y, 4, 1, shade(cc, -0.3)); P(c, hx, y + 1, 1, 2, hr); break;
    case 'capb': P(c, hx - 1, y - 2, hw + 1, 3, cc); P(c, hx - 4, y, 4, 1, shade(cc, -0.3)); P(c, hx + 6, y + 1, 1, 1, hr); break;
    case 'helmet': P(c, hx - 1, y - 3, hw + 3, hh - 1, cc); P(c, hx + 4, y + 1, 5, 3, '#223040'); P(c, hx + 5, y + 1, 2, 1, '#8ac'); P(c, hx, y - 2, 4, 1, shade(cc, 0.3)); break;
    case 'band': P(c, hx, y - 1, hw, 2, hr); P(c, hx, y, 2, 3, hr); P(c, hx, y + 1, hw, 1, cc); P(c, hx - 2, y + 1, 2, 2, cc); break;
    case 'bandana': P(c, hx - 1, y - 2, hw + 1, 3, cc); P(c, hx - 3, y, 2, 3, cc); P(c, hx + 1, y - 1, 1, 1, '#fff'); P(c, hx + 4, y - 1, 1, 1, '#fff'); break;
    case 'hat': P(c, hx - 2, y - 1, hw + 5, 1, cc); P(c, hx, y - 4, hw, 3, cc); P(c, hx, y - 2, hw, 1, '#222'); break;
  }
  if (p.glass === 'sun') { P(c, hx + 3, ey - 1, 5, 2, '#101014'); P(c, hx + 6, ey - 1, 1, 1, '#7af'); }
  else if (p.glass) { P(c, hx + 4, ey - 1, 3, 3, '#444'); P(c, hx + 5, ey, 1, 1, '#cde'); }
}
function drawHuman(c, p, o) {
  if (o.lying) return drawLying(c, p, o);
  const b = o.bob || 0, ln = o.lean || 0, hipY = -p.lH + (o.squat || 0), shY = hipY - p.tH + b, hy = shY - p.hH;
  const sx = Math.floor(p.tw / 2) - p.aw;
  hArm(c, p, o.armB || 'down', -Math.floor(p.tw / 2) + ln, shY + 1, true, o.t || 0);
  hLeg(c, p, -2 + (o.lb || 0), o.lbl || 0, true, false);
  hLeg(c, p, 1 + (o.lf || 0), o.lfl || 0, false, o.kick);
  hTorso(c, p, ln, hipY, shY);
  hHead(c, p, ln + Math.floor(p.tw / 2) - 4, hy, o);
  const hand = hArm(c, p, o.armF || 'down', sx + ln, shY + 1, false, o.t || 0);
  if (p.bag && !o.armF) P(c, sx + ln - 1, shY + p.aL - 1, 5, 6, p.bag);
  return hand;
}
function drawLying(c, p, o) {
  const tH = p.tH, lH = p.lH, th = Math.max(5, Math.round(p.tw * 0.55));
  P(c, 0, -3, lH, 3, p.bot); P(c, 1, -5, lH - 2, 2, shade(p.bot, -0.2)); P(c, lH, -5, 2, 5, p.shoe);
  P(c, -tH, -th, tH, th, p.top); P(c, -tH, -th, tH, 1, shade(p.top, 0.2));
  if (p.belly) P(c, -tH + 2, -th - p.belly, tH - 4, p.belly, p.top);
  const hx = -tH - p.hH + 1, hy = -7;
  P(c, hx, hy, p.hH, 7, p.skin); P(c, hx, hy, 2, 7, p.hair);
  if (p.hs === 'cap' || p.hs === 'capb' || p.hs === 'helmet' || p.hs === 'bandana') P(c, hx - 2, hy, 3, 7, p.capC || '#c03030');
  P(c, hx + 3, hy + 1, 1, 1, '#111'); P(c, hx + 5, hy + 1, 1, 1, '#111'); P(c, hx + 4, hy + 2, 1, 1, '#111');
  P(c, hx + 3, hy + 4, 3, 1, '#5a1418');
  P(c, -tH + 2, -th - 2, 6, 2, p.skin);
}

// ---------- NPC generator ----------
const SKINS = ['#f1c9a5', '#e0ac7e', '#c68b5a', '#a86c3f', '#8a5430', '#6b3e22', '#f5d6bd', '#d29a6a', '#5a321c'];
const HAIRC = ['#1a1410', '#2c1e14', '#4a2e18', '#7a4a20', '#b88040', '#e8e8e8', '#9a9a9a', '#5a1a10', '#d8b060'];
const TOPC = ['#d03838', '#3878d0', '#38a858', '#e8c838', '#e8e8e8', '#e070a8', '#6a3ab0', '#f08030', '#30b0b0', '#383848', '#a0a0b8', '#58402c', '#ffffff', '#88c8f0', '#c8e070'];
const BOTC = ['#2a3a6a', '#3a3a44', '#5a4a3a', '#c8b898', '#1c1c24', '#6a7a9a', '#384a2a', '#8a2a3a'];
const SHOEC = ['#222', '#6a3a1a', '#eee', '#a03030', '#3050a0', '#444'];
function mkPerson(kind, rnd = Math.random) {
  const pk = a => a[Math.floor(rnd() * a.length)];
  const fem = rnd() < 0.5;
  const p = {
    h: 0, lH: 15 + Math.floor(rnd() * 4), tH: 11 + Math.floor(rnd() * 3), hH: 7, tw: 8 + Math.floor(rnd() * 4), lw: 3, aw: 2, aL: 11,
    skin: pk(SKINS), hair: pk(HAIRC), top: pk(TOPC), bot: pk(BOTC), shoe: pk(SHOEC), topT: pk(['plain', 'plain', 'stripes', 'polo', 'jacket', 'tank']),
    botT: 'pants', sleeve: rnd() < 0.6, fem, hs: fem ? pk(['long', 'bun', 'pony', 'curly', 'afro', 'long']) : pk(['short', 'short', 'bald', 'curly', 'cap', 'slick', 'afro', 'gray']),
    beard: !fem && rnd() < 0.2, must: !fem && rnd() < 0.18, glass: rnd() < 0.15 ? (rnd() < 0.5 ? 'sun' : 'yes') : null, capC: pk(TOPC), acc2: pk(TOPC), lips: fem && rnd() < 0.5,
    belly: rnd() < 0.2 ? 2 : 0, bag: fem && rnd() < 0.35 ? pk(['#a04a20', '#202020', '#e8c8a0', '#c03070']) : null,
  };
  if (fem) { p.tw = Math.max(8, p.tw - 1); if (rnd() < 0.35) p.botT = 'skirt'; else if (rnd() < 0.2) { p.topT = 'dress'; } }
  else if (rnd() < 0.15) p.botT = 'shorts';
  if (p.hair === '#e8e8e8' || p.hair === '#9a9a9a') { p.old = true; p.lH -= 1; }
  // occupation presets
  const presets = {
    business: () => { p.topT = 'tie'; p.top = pk(['#f4f4f4', '#d8e4f0', '#e8e0d0']); p.bot = pk(['#2a2a38', '#3a3a44', '#283048']); p.sleeve = true; p.shoe = '#1a1a1a'; p.acc2 = pk(['#a02030', '#2040a0', '#208040']); },
    jogger: () => { p.botT = 'shorts'; p.topT = 'tank'; p.shoe = '#eee'; p.hs = fem ? 'pony' : 'band'; },
    senora: () => { p.fem = true; p.hs = pk(['bun', 'curly', 'gray']); p.hair = pk(['#2c1e14', '#e8e8e8', '#5a1a10']); p.bag = '#e8d0a0'; p.belly = 2; p.topT = pk(['dress', 'plain']); p.lips = true; p.beard = false; p.must = false; },
    viejo: () => { p.hs = pk(['bald', 'gray', 'hat']); p.hair = '#d8d8d8'; p.topT = 'polo'; p.top = pk(['#f0e8d0', '#c8e0f0', '#e8d0e0']); p.bot = '#8a7a60'; p.must = rnd() < 0.6; p.belly = 2; p.lH = 14; p.fem = false; p.beard = false; },
    worker: () => { p.topT = 'vest'; p.hs = 'hat'; p.capC = '#f0c020'; p.bot = '#3a4a6a'; p.shoe = '#6a3a1a'; },
    vendor: () => { p.hs = 'cap'; p.topT = 'plain'; p.top = '#e8e8e8'; p.belly = 3; },
    staff: () => { p.topT = 'polo'; p.hs = fem ? 'bun' : 'cap'; },
    trendy: () => { p.glass = 'sun'; p.topT = pk(['jacket', 'plain']); p.top = pk(['#111', '#f4f4f4', '#e070a8', '#30b0b0']); p.hs = fem ? 'long' : 'slick'; p.shoe = '#eee'; },
    gym: () => { p.topT = 'tank'; p.tw += 2; p.aw = 3; p.hs = fem ? 'pony' : 'short'; p.botT = 'shorts'; p.shoe = '#eee'; },
    tourist: () => { p.hs = 'hat'; p.capC = '#e8d8a0'; p.top = pk(['#f08030', '#30b0b0', '#e8c838']); p.topT = 'stripes'; p.botT = 'shorts'; p.skin = pk(['#f5d6bd', '#f1c9a5']); p.bag = '#202020'; },
    police: () => { p.top = '#2a3a6a'; p.bot = '#1c2440'; p.hs = 'cap'; p.capC = '#1c2440'; p.topT = 'polo'; p.badge = '#e0c040'; p.sleeve = true; },
  };
  if (presets[kind]) presets[kind]();
  return p;
}

// enemy outfits (fictional gangs; varied looks)
function mkEnemyLook(type) {
  const p = mkPerson('none');
  p.fem = false; p.lips = false; p.bag = null;
  const pk = pick;
  switch (type) {
    case 'choro': Object.assign(p, { hs: pk(['capb', 'cap', 'short']), capC: pk(['#c02828', '#202020', '#f0f0f0']), topT: 'tank', top: pk(['#e8e8e8', '#d8c838', '#c03030']), botT: 'shorts', bot: pk(['#3a4a8a', '#202020', '#6a6a6a']), shoe: pk(['#eee', '#c03030']), tw: 9, belly: 0 }); break;
    case 'malandro': Object.assign(p, { hs: 'bandana', capC: pk(['#202020', '#a02020', '#2040a0']), topT: 'jacket', top: pk(['#202028', '#5a1a1a', '#1a3a2a']), acc2: '#e8e8e8', chain: true, bot: '#1c1c24', tw: 11, aw: 3, beard: chance(0.5) }); break;
    case 'motorizado': Object.assign(p, { hs: 'helmet', capC: pk(['#e03030', '#2060e0', '#f0c020']), topT: 'jacket', top: '#202020', acc2: '#e04040', bot: '#2a3a6a', tw: 10 }); break;
    case 'buscapleitos': Object.assign(p, { hs: 'mohawk', hair: pk(['#e03080', '#30d0e0', '#e0e030']), topT: 'stripes', top: '#f04090', acc2: '#ffe040', bot: '#203060', tw: 10, aw: 3 }); break;
    case 'pavosaurio': Object.assign(p, { hs: 'slick', glass: 'sun', topT: 'polo', top: pk(['#f8a8c8', '#a8e0f8', '#f8f0a0']), bot: '#e8e0c8', shoe: '#e8e8e8', tw: 9, lH: 18 }); break;
    case 'gymbro': Object.assign(p, { hs: 'band', capC: '#f02020', topT: 'tank', top: pk(['#111', '#f0f0f0', '#e02020']), bot: '#202028', botT: 'shorts', tw: 15, aw: 4, aL: 12, shoe: '#eee', calf: false }); break;
  }
  return p;
}
function mkBossLook(id) {
  if (id === 'jefecito') return { lH: 22, tH: 19, hH: 8, tw: 20, lw: 5, aw: 5, aL: 16, skin: '#b87a4a', hair: '#101010', hs: 'slick', glass: 'sun', top: '#efe9da', topT: 'jacket', acc2: '#e03838', chain: true, bot: '#efe9da', botT: 'pants', shoe: '#7a3a10', sleeve: true, belly: 4, must: true };
  if (id === 'temu') return { lH: 21, tH: 21, hH: 8, tw: 26, lw: 2, aw: 7, aL: 17, skin: '#d87a38', hair: '#202020', hs: 'short', glass: null, top: '#d87a38', topT: 'bare', bot: '#e02040', botT: 'shorts', shoe: '#f0f0f0', sleeve: false, belly: 0, must: false, beard: true };
}

// ---------- vehicles & animals ----------
function drawMoto(c, x, y, dir, col, t) {
  c.save(); c.translate(Math.round(x), Math.round(y)); c.scale(dir, 1);
  const wy = -5; for (const wx of [-10, 10]) { P(c, wx - 4, wy - 1, 9, 7, '#151515'); P(c, wx - 2, wy + 1, 5, 3, '#888'); P(c, wx - 1, wy + 2, 3, 1, '#ccc'); }
  P(c, -9, -14, 18, 6, col); P(c, -6, -17, 10, 3, '#202020'); P(c, 6, -20, 2, 8, '#999'); P(c, 6, -21, 5, 2, '#222');
  P(c, -12, -9, 8, 2, '#aaa'); P(c, 8, -16, 3, 3, '#ffe080'); P(c, -4, -10, 10, 3, '#333');
  c.restore();
}
function drawCar(c, x, y, dir, col, kind) {
  c.save(); c.translate(Math.round(x), Math.round(y)); c.scale(dir, 1);
  const L = kind === 'jeep' ? 40 : kind === 'bus' ? 64 : 46, Hh = kind === 'bus' ? 26 : 12;
  P(c, -L / 2, -Hh - 6, L, Hh, col); P(c, -L / 2, -Hh - 6, L, 1, shade(col, 0.3));
  if (kind === 'bus') { for (let i = 0; i < 6; i++) P(c, -L / 2 + 4 + i * 10, -28, 8, 8, '#9cc8e8'); P(c, -L / 2, -18, L, 3, '#fff'); drawText(c, 'POR PUESTO', 0, -16, '#222', { align: 'c' }); }
  else { const rf = kind === 'jeep' ? [-14, -24, 30, 8] : [-14, -26, 26, 9]; P(c, rf[0], rf[1], rf[2], rf[3], shade(col, -0.1)); P(c, rf[0] + 2, rf[1] + 2, rf[2] / 2 - 3, rf[3] - 2, '#9cc8e8'); P(c, rf[0] + rf[2] / 2 + 1, rf[1] + 2, rf[2] / 2 - 3, rf[3] - 2, '#9cc8e8'); }
  P(c, L / 2 - 3, -12, 3, 3, '#ffe9a0'); P(c, -L / 2, -12, 2, 3, '#e03030'); P(c, -L / 2, -8, L, 2, '#333');
  for (const wx of [-L / 2 + 9, L / 2 - 9]) { P(c, wx - 4, -7, 9, 7, '#111'); P(c, wx - 2, -5, 5, 3, '#999'); }
  c.restore();
}
function drawDog(c, x, y, dir, t, col) {
  c.save(); c.translate(Math.round(x), Math.round(y)); c.scale(dir, 1);
  const s = Math.floor(t * 8) % 2; P(c, -6, -8, 11, 5, col); P(c, 4, -11, 5, 5, col); P(c, 8, -9, 2, 2, '#222'); P(c, 5, -12, 2, 2, shade(col, -0.3)); P(c, 6, -10, 1, 1, '#111');
  P(c, -8, -10 + s, 3, 2, col); P(c, -5, -3, 2, 3 - s, col); P(c, 2, -3, 2, 2 + s, col); P(c, -2, -3, 2, 2 + s, shade(col, -0.2));
  c.restore();
}
function drawBird(c, x, y, t, kind) {
  x = Math.round(x); y = Math.round(y);
  if (kind === 'paloma') { P(c, x - 3, y - 4, 6, 3, '#8a8a98'); P(c, x + 2, y - 6, 3, 3, '#6a6a7a'); P(c, x + 5, y - 5, 1, 1, '#e0a020'); P(c, x - 1, y - 1, 1, 1, '#c05050'); P(c, x + 1, y - 1, 1, 1, '#c05050'); P(c, x + 2, y - 4, 1, 1, '#5a8a6a'); return; }
  const f = Math.floor(t * 10) % 2;
  P(c, x - 4, y, 9, 3, '#e02020'); P(c, x + 4, y - 1, 3, 3, '#e02020'); P(c, x + 6, y, 2, 2, '#f0e0c0'); P(c, x - 8, y + 1, 5, 2, '#2060e0');
  if (f) { P(c, x - 3, y - 5, 5, 5, '#2060e0'); P(c, x - 2, y - 5, 3, 2, '#f0d020'); } else { P(c, x - 3, y + 3, 5, 4, '#2060e0'); P(c, x - 2, y + 5, 3, 2, '#f0d020'); }
}

// ---------- WEAPONS ----------
// segs: [length, thickness, color] drawn along the swing angle
const WEAPONS = {
  periodico: { n: 'Periódico enrollado|Rolled-up newspaper', dmg: 15, rng: 26, spd: 0.24, dur: 14, segs: [[14, 3, '#e8e4d8']], sfx: 'punch', d: 'Últimas Noticias. Las últimas noticias son que te pegaron.|Latest news: you got hit.' },
  chancleta: { n: 'Chancleta|Flip-flop', dmg: 20, rng: 24, spd: 0.2, dur: 20, segs: [[2, 2, '#333'], [8, 5, '#2050c0']], sfx: 'slap', d: 'Tecnología militar desarrollada por madres venezolanas.|Military tech developed by Venezuelan moms.', throwBack: true },
  escoba: { n: 'Escoba|Broom', dmg: 25, rng: 36, spd: 0.32, dur: 12, segs: [[18, 2, '#c8a060'], [6, 5, '#e8d040']], sfx: 'whoosh', d: 'Barre el piso. Y a los malandros.|Sweeps floors. And thugs.' },
  pan: { n: 'Pan francés|French baguette', dmg: 25, rng: 30, spd: 0.26, dur: 10, segs: [[18, 3, '#d8a050']], sfx: 'punch', d: 'Comprado ayer. Dureza estructural comparable al concreto armado.|Bought yesterday. Structural hardness of reinforced concrete.' },
  arepa: { n: 'Arepa congelada|Frozen arepa', dmg: 30, rng: 22, spd: 0.26, dur: 10, segs: [[2, 2, '#e8e0c0'], [7, 7, '#f0e8c8']], sfx: 'clang', d: 'Viuda y congelada. Como el corazón de tu ex.|Plain and frozen. Like your ex\'s heart.' },
  sarten: { n: 'Sartén|Frying pan', dmg: 35, rng: 28, spd: 0.3, dur: 18, segs: [[8, 2, '#5a3a1a'], [9, 8, '#2a2a2e']], sfx: 'clang', d: 'Viene con aceite de las empanadas de ayer.|Comes with oil from yesterday\'s empanadas.' },
  bandeja: { n: 'Bandeja|Serving tray', dmg: 40, rng: 26, spd: 0.3, dur: 12, segs: [[2, 2, '#ccc'], [3, 12, '#c8c8d0']], sfx: 'clang', d: 'Robada de una arepera. Devuélvela después.|Borrowed from an arepera. Return it later.' },
  bate: { n: 'Bate de béisbol|Baseball bat', dmg: 45, rng: 34, spd: 0.34, dur: 16, segs: [[7, 2, '#7a4a20'], [13, 4, '#c08a4a']], sfx: 'kick', d: 'Firmado por un pelotero de los Leones. O eso dijeron.|Signed by a Leones player. Supposedly.' },
  silla: { n: 'Silla plástica|Plastic chair', dmg: 50, rng: 30, spd: 0.36, dur: 6, segs: [[4, 2, '#e8e8e8'], [10, 10, '#f4f4f4']], sfx: 'brk', d: 'El arma oficial de cualquier reunión familiar que salió mal.|Official weapon of every family party gone wrong.' },
  cuatro: { n: 'Cuatro venezolano|Venezuelan cuatro', dmg: 55, rng: 32, spd: 0.34, dur: 8, segs: [[10, 2, '#8a5a2a'], [10, 8, '#c8883a']], sfx: 'clang', d: 'Cuatro cuerdas. Múltiples aplicaciones.|Four strings. Many applications.' },
  barrera: { n: 'Barrera de estacionamiento|Parking barrier', dmg: 60, rng: 46, spd: 0.42, dur: 8, segs: [[8, 3, '#e8e8e8'], [8, 3, '#e03030'], [8, 3, '#e8e8e8'], [8, 3, '#e03030']], sfx: 'kick', d: 'Estacionamiento exclusivo. Ahora más exclusivo.|Exclusive parking. Now more exclusive.' },
  mandarria: { n: 'Mandarria de caricatura|Cartoon sledgehammer', dmg: 75, rng: 34, spd: 0.5, dur: 10, segs: [[14, 2, '#8a5a2a'], [6, 10, '#5a5a6a']], sfx: 'boom', d: 'Pesa 40 kilos. Ricardo dice que es liviana.|Weighs 40 kilos. Ricardo says it\'s light.' },
  cono: { n: 'Cono de tráfico|Traffic cone', dmg: 22, rng: 26, spd: 0.26, dur: 10, segs: [[3, 2, '#333'], [10, 6, '#f07020']], sfx: 'punch', d: 'Lo único que se respeta en el tráfico caraqueño.|The only thing respected in Caracas traffic.' },
  platano: { n: 'Plátano gigante|Giant plantain', dmg: 32, rng: 30, spd: 0.3, dur: 12, segs: [[20, 5, '#e8c830']], sfx: 'punch', d: 'Maduro. Muy maduro. Peligrosamente maduro.|Ripe. Very ripe. Dangerously ripe.' },
  tequeno: { n: 'Tequeño legendario|Legendary tequeño', dmg: 48, rng: 28, spd: 0.28, dur: 30, segs: [[16, 6, '#e8b050']], sfx: 'secret', d: 'Contiene queso. Presuntamente.|Contains cheese. Allegedly.' },
  frescolita: { n: 'Frescolita gigante|Giant Frescolita', dmg: 38, rng: 28, spd: 0.3, dur: 12, segs: [[4, 3, '#e8e8e8'], [12, 7, '#e83850']], sfx: 'clang', d: 'Burbujeante y contundente.|Bubbly and blunt.' },
  queso: { n: 'Queso de mano gigante|Giant queso de mano', dmg: 42, rng: 24, spd: 0.32, dur: 14, segs: [[3, 2, '#f0f0e0'], [9, 10, '#f8f4e0']], sfx: 'punch', d: 'Fresco del mercado. Golpea suavecito pero firme.|Fresh from the market. Soft but firm.' },
  pollo: { n: 'Pollo inflable|Inflatable chicken', dmg: 8, rng: 30, spd: 0.18, dur: 40, segs: [[4, 2, '#f0c020'], [12, 8, '#f8f8f8']], sfx: 'squeak', d: 'No hace daño. Hace humillación.|Does no damage. Does humiliation.' },
  paraguas: { n: 'Paraguas sospechoso|Suspiciously sturdy umbrella', dmg: 34, rng: 34, spd: 0.3, dur: 20, segs: [[16, 2, '#222'], [5, 6, '#4060c0']], sfx: 'whoosh', d: 'Aguanta aguaceros y malandros.|Survives downpours and thugs.' },
  dorada: { n: 'Chancleta dorada|Golden flip-flop', dmg: 100, rng: 28, spd: 0.2, dur: 999, segs: [[2, 2, '#a08020'], [8, 6, '#ffd840']], sfx: 'slap', d: 'Reliquia ancestral. Su precisión aumenta cuando el usuario dice: ven acá.|Ancestral relic. More accurate when you yell: come here.', throwBack: true, legendary: true },
};
function drawStick(c, x, y, ang, segs, sc = 1) {
  const dx = Math.cos(ang), dy = Math.sin(ang); let d = 0;
  for (const [len, th, col] of segs) {
    for (let i = 0; i < len; i++) { const px = x + dx * (d + i) * sc, py = y + dy * (d + i) * sc; P(c, px - Math.floor(th / 2), py - Math.floor(th / 2), th, th, (i === len - 1 && th > 3) ? shade(col, -0.25) : (i === 0 && th > 3) ? shade(col, 0.15) : col); }
    d += len;
  }
}
function drawWeapon(c, id, x, y, ang) { const w = WEAPONS[id]; if (!w) return; drawStick(c, x, y, ang, w.segs); if (w.legendary) P(c, x + Math.cos(ang) * 8, y + Math.sin(ang) * 8 - 3, 1, 1, '#fff'); }

// ---------- PROPS ----------
const PROPS = {
  trash: { hp: 30, w: 8, draw(c, d) { P(c, -6, -16, 12, 16, '#2a7a3a'); P(c, -7, -18, 14, 3, '#1f5a2a'); P(c, -4, -12, 8, 1, '#1f5a2a'); P(c, -4, -8, 8, 1, '#1f5a2a'); if (d) P(c, -2, -15, 2, 5, '#123'); }, debris: ['#2a7a3a', '#d8d0b0', '#a08060'], drop: 0.35 },
  box: { hp: 18, w: 8, draw(c, d) { P(c, -7, -13, 14, 13, '#b8884a'); P(c, -7, -13, 14, 2, '#d0a060'); P(c, -1, -13, 2, 13, '#d8c8a0'); if (d) P(c, -5, -9, 4, 1, '#5a3a1a'); }, debris: ['#b8884a', '#d0a060'], drop: 0.4 },
  chair: { hp: 10, w: 6, weapon: 'silla', draw(c, d) { P(c, -6, -9, 12, 2, '#f4f4f4'); P(c, -6, -18, 2, 11, '#e8e8e8'); P(c, -6, -18, 9, 2, '#f4f4f4'); P(c, -5, -7, 1, 7, '#d0d0d0'); P(c, 4, -7, 1, 7, '#d0d0d0'); }, debris: ['#f4f4f4', '#d8d8d8'] },
  table: { hp: 25, w: 12, draw(c, d) { P(c, -13, -14, 26, 3, '#f0f0f0'); P(c, -11, -11, 2, 11, '#d0d0d0'); P(c, 9, -11, 2, 11, '#d0d0d0'); if (d) P(c, -2, -14, 1, 3, '#888'); }, debris: ['#f0f0f0', '#d0d0d0'] },
  crate: { hp: 16, w: 9, draw(c, d) { P(c, -9, -11, 18, 11, '#a0703a'); for (let i = -9; i < 9; i += 4) P(c, i, -11, 1, 11, '#6a4a20'); const f = this.fruit || '#e8a020'; for (let i = -7; i < 8; i += 4) P(c, i, -14, 3, 3, f); }, debris: ['#a0703a', '#e8a020', '#e03030', '#60b030', '#f0d040'], drop: 0.3 },
  cone: { hp: 6, w: 4, weapon: 'cono', draw(c) { P(c, -5, -2, 10, 2, '#222'); P(c, -3, -9, 6, 7, '#f07020'); P(c, -2, -13, 4, 4, '#f07020'); P(c, -3, -7, 6, 2, '#f8f8f8'); }, debris: ['#f07020', '#fff'] },
  pot: { hp: 12, w: 6, draw(c) { P(c, -5, -9, 10, 9, '#b0583a'); P(c, -6, -10, 12, 2, '#c8684a'); P(c, -6, -18, 4, 8, '#3a9a3a'); P(c, -1, -21, 3, 11, '#2a8a3a'); P(c, 2, -16, 4, 6, '#4aaa4a'); P(c, -2, -22, 3, 2, '#e04060'); }, debris: ['#b0583a', '#3a9a3a', '#6a4a2a'] },
  kiosk: { hp: 60, w: 14, draw(c, d) { P(c, -15, -30, 30, 30, '#2a5aa0'); P(c, -17, -33, 34, 4, '#1a3a70'); P(c, -12, -26, 24, 12, '#e8e0c8'); for (let i = 0; i < 4; i++) P(c, -11 + i * 6, -25, 4, 9, ['#e03030', '#f0d040', '#30a0e0', '#e8e8e8'][i]); drawText(c, 'PRENSA', 0, -32 + 1, '#fff', { align: 'c' }); }, debris: ['#2a5aa0', '#e8e0c8', '#e03030', '#f0d040'], drop: 0.9, drops: ['periodico'] },
  barrel: { hp: 22, w: 7, draw(c) { P(c, -6, -15, 12, 15, '#3060a0'); P(c, -6, -11, 12, 1, '#20407a'); P(c, -6, -5, 12, 1, '#20407a'); P(c, -4, -15, 2, 15, '#5080c0'); }, debris: ['#3060a0', '#5080c0'], drop: 0.3 },
  cart: { hp: 20, w: 9, draw(c) { P(c, -9, -16, 18, 10, '#a8b0b8'); for (let i = -8; i < 9; i += 3) P(c, i, -16, 1, 10, '#787f88'); P(c, 9, -20, 2, 6, '#787f88'); P(c, -8, -3, 3, 3, '#222'); P(c, 5, -3, 3, 3, '#222'); P(c, -9, -6, 18, 2, '#787f88'); }, debris: ['#a8b0b8', '#787f88'] },
  domino: { hp: 30, w: 12, interact: 'domino', draw(c) { P(c, -13, -13, 26, 3, '#2a8a4a'); P(c, -11, -10, 2, 10, '#7a5a3a'); P(c, 9, -10, 2, 10, '#7a5a3a'); for (let i = -9; i < 10; i += 4) P(c, i, -14, 3, 1, '#f8f8f8'); }, debris: ['#2a8a4a', '#f8f8f8', '#7a5a3a'], drops: ['bandeja'], drop: 0.5 },
  arcade: { hp: 80, w: 9, interact: 'arcade', draw(c) { P(c, -9, -34, 18, 34, '#3a1a5a'); P(c, -7, -30, 14, 10, '#101020'); P(c, -6, -29, 12, 8, ['#20e0a0', '#e02080', '#e0e020'][Math.floor(performance.now() / 400) % 3]); P(c, -8, -18, 16, 4, '#5a2a8a'); P(c, -5, -17, 2, 2, '#e03030'); P(c, 2, -17, 2, 2, '#3060e0'); P(c, -9, -37, 18, 4, '#f0c020'); }, debris: ['#3a1a5a', '#5a2a8a', '#20e0a0'] },
  mannequin: { hp: 8, w: 5, draw(c, d, e) { if (e && e.fallen) { P(c, -14, -4, 18, 4, '#e8dcd0'); P(c, -18, -5, 5, 5, '#e8dcd0'); P(c, -12, -6, 10, 3, '#e070a8'); return; } P(c, -1, -2, 2, 2, '#666'); P(c, -1, -18, 2, 16, '#e8dcd0'); P(c, -4, -30, 8, 13, '#e070a8'); P(c, -2, -36, 5, 6, '#e8dcd0'); P(c, -6, -29, 2, 10, '#e8dcd0'); P(c, 4, -29, 2, 10, '#e8dcd0'); }, debris: ['#e8dcd0', '#e070a8'] },
  scale: { hp: 999, w: 6, interact: 'scale', draw(c, d, e) { P(c, -6, -3, 12, 3, '#d0d0d8'); P(c, -1, -24, 2, 21, '#a0a0a8'); P(c, -5, -30, 10, 7, '#e8e8f0'); P(c, -3, -28, 6, 3, e && e.broken ? '#e03030' : '#40e040'); }, debris: [] },
  vending: { hp: 70, w: 9, draw(c) { P(c, -9, -32, 18, 32, '#c02030'); P(c, -7, -29, 10, 22, '#1a1a24'); for (let r = 0; r < 4; r++) for (let k = 0; k < 2; k++) P(c, -6 + k * 5, -28 + r * 5, 3, 3, ['#e8c040', '#30a050', '#e04040', '#4060e0'][(r + k) % 4]); P(c, 4, -26, 3, 6, '#e8e8e8'); drawText(c, 'MALTA', 0, -36, '#fff', { align: 'c' }); }, debris: ['#c02030', '#e8c040', '#30a050'], drop: 1, drops: ['frescolita'] },
};
