// ===== WORLD: Caracas backgrounds (Ávila, skyline, Chacao, Av. Miranda, Altamira) + interiors =====
const BASE = 132, STREET_W = 3840;
const DISTRICTS = [{ id: 'chacao', x0: 0, x1: 1280, music: 'chacao' }, { id: 'miranda', x0: 1280, x1: 2560, music: 'chacao' }, { id: 'altamira', x0: 2560, x1: 3840, music: 'salsa' }];
const districtAt = x => DISTRICTS.find(d => x >= d.x0 && x < d.x1) || DISTRICTS[2];

// ---- sky palette by time of day (0..1, 0.25 = 6am sunrise, 0.5 noon, 0.75 sunset) ----
const SKYK = [[0, '#0b0e2a', '#1c2050'], [0.22, '#2a2050', '#e07850'], [0.3, '#5aa0e0', '#f0c890'], [0.5, '#3a8ae0', '#a8d8f8'], [0.7, '#4a8ad0', '#f0c080'], [0.77, '#5a3a78', '#f07848'], [0.84, '#141838', '#3a2a58'], [1, '#0b0e2a', '#1c2050']];
function skyCols(t) { for (let i = 0; i < SKYK.length - 1; i++) { const a = SKYK[i], b = SKYK[i + 1]; if (t >= a[0] && t <= b[0]) { const k = (t - a[0]) / (b[0] - a[0]); return [mix(a[1], b[1], k), mix(a[2], b[2], k)]; } } return ['#3a8ae0', '#a8d8f8']; }
function nightness(t) { if (t < 0.2 || t > 0.86) return 1; if (t < 0.3) return 1 - (t - 0.2) / 0.1; if (t > 0.76) return (t - 0.76) / 0.1; return 0; }

let AVILA, AVILA_N, AVILA_FAR, SKYLINE, SKYLINE_N;
function buildAvila() {
  const w = W + Math.ceil(STREET_W * 0.08) + 40, h = 130; const [cv, c] = mkCanvas(w, h); const [nv, n] = mkCanvas(w, h);
  const r = srand(77); const hts = [];
  for (let x = 0; x < w; x++) { const t = x / w; hts[x] = 46 + Math.sin(t * 5.2 + 1) * 16 + Math.sin(t * 13 + 2) * 7 + Math.sin(t * 31) * 3 + Math.sin(t * 2.1) * 10 - Math.max(0, 22 - Math.abs(x - w * 0.62) * 0.12); }
  for (let x = 0; x < w; x++) {
    const top = Math.round(hts[x]), gully = (Math.sin(x * 0.21) + Math.sin(x * 0.083 + 1)) > 1.1;
    for (let y = top; y < h; y++) { const d = (y - top) / (h - top); let col = mix('#5f9a68', '#2c5a3a', Math.min(1, d * 1.4)); if (gully && y > top + 4) col = shade(col, -0.18); if (y === top) col = '#8ab888'; c.fillStyle = col; c.fillRect(x, y, 1, 1); }
    if (r() < 0.06 && top < 60) { c.fillStyle = '#7aa878'; c.fillRect(x, top + 2 + Math.floor(r() * 10), 1, 3); }
  }
  // Hotel Humboldt on the summit + teleférico cable
  let px = 0; for (let x = 0; x < w; x++) if (hts[x] < hts[px]) px = x;
  const hy = Math.round(hts[px]);
  c.fillStyle = '#e8e8e0'; c.fillRect(px - 3, hy - 16, 7, 17); c.fillStyle = '#b8b8b0'; c.fillRect(px + 2, hy - 16, 2, 17);
  for (let i = 0; i < 6; i++) { c.fillStyle = '#5a6a7a'; c.fillRect(px - 2, hy - 15 + i * 2.6, 5, 1); n.fillStyle = '#ffe9a0'; if (i % 2) n.fillRect(px - 2, Math.round(hy - 15 + i * 2.6), 5, 1); }
  c.fillStyle = '#d0d0c8'; c.fillRect(px - 5, hy - 1, 11, 2);
  c.fillStyle = '#3a4a4a'; for (let x = px + 10; x < px + 150; x++) { const y = Math.round(hy + (x - px - 10) * 0.42); c.fillRect(x, y, 1, 1); }
  // forest texture: clumps of tree crowns with light on top
  const r2 = srand(5);
  for (let i = 0; i < 2600; i++) { const x = Math.floor(r2() * w), top = Math.round(hts[x] || 60), y = top + 3 + Math.floor(r2() * (h - top - 6)); const d = (y - top) / (h - top); c.fillStyle = mix('#7cb07a', '#244a30', d); c.fillRect(x, y, 2, 1); c.fillStyle = mix('#5a8a5a', '#1c3a26', d); c.fillRect(x, y + 1, 2, 1); }
  AVILA = cv; AVILA_N = nv;
  // distant blue ridge behind El Ávila (atmospheric depth)
  const fw = W + Math.ceil(STREET_W * 0.04) + 40; const [fv, f] = mkCanvas(fw, 130);
  for (let x = 0; x < fw; x++) { const t = x / fw, top = Math.round(30 + Math.sin(t * 7 + 2) * 12 + Math.sin(t * 17) * 5 + Math.sin(t * 3.1) * 8); for (let y = top; y < 130; y++) { f.fillStyle = mix('#9ab8c8', '#7a98a8', (y - top) / 100); f.fillRect(x, y, 1, 1); } }
  AVILA_FAR = fv;
}
function buildSkyline() {
  const w = W + Math.ceil(STREET_W * 0.3) + 40, h = BASE; const [cv, c] = mkCanvas(w, h); const [nv, n] = mkCanvas(w, h); const r = srand(1234);
  // far hills with ranchos (barrios) at the edges
  for (let x = 0; x < w; x++) { const hh = 96 + Math.sin(x * 0.01) * 6; c.fillStyle = '#6a8a78'; c.fillRect(x, hh, 1, h - hh); }
  for (let i = 0; i < 260; i++) { const x = Math.floor(r() * w), y = 98 + Math.floor(r() * 20); c.fillStyle = pick(['#c8684a', '#e0a050', '#d8c8a0', '#a0583a', '#e8d8b0', '#7a9ac0']); c.fillRect(x, y, 4, 3); if (r() < 0.4) { n.fillStyle = '#ffd88a'; n.fillRect(x + 1, y + 1, 1, 1); } }
  let x = 0;
  while (x < w) {
    const bw = 14 + Math.floor(r() * 26), bh = 26 + Math.floor(r() * 62), col = pick(['#8ca0b4', '#9aa8b0', '#7a8c9c', '#a8b4bc', '#8494a0', '#b0b8b8']);
    c.fillStyle = col; c.fillRect(x, h - bh, bw, bh); c.fillStyle = shade(col, -0.15); c.fillRect(x + bw - 3, h - bh, 3, bh);
    for (let wy = h - bh + 3; wy < h - 4; wy += 4) for (let wx = x + 2; wx < x + bw - 4; wx += 3) { c.fillStyle = shade(col, -0.25); c.fillRect(wx, wy, 2, 2); if (r() < 0.3) { n.fillStyle = r() < 0.5 ? '#ffe090' : '#e8f0ff'; n.fillRect(wx, wy, 2, 2); } }
    if (r() < 0.2) { c.fillStyle = '#c03030'; c.fillRect(x + bw / 2, h - bh - 6, 1, 6); n.fillStyle = '#ff3030'; n.fillRect(x + bw / 2, h - bh - 6, 1, 1); }
    x += bw + Math.floor(r() * 6);
  }
  SKYLINE = cv; SKYLINE_N = nv;
}

// ---- facade helpers (drawn into the big street canvas) ----
function signBoard(c, n, x, y, w, txt, bg, fg, glow) {
  P(c, x, y, w, 11, bg); P(c, x, y, w, 1, shade(bg, 0.3)); P(c, x, y + 10, w, 1, shade(bg, -0.35));
  const lines = wrapText(txt, w - 4); drawText(c, lines[0], x + w / 2, y + 2, fg, { align: 'c' });
  if (glow && n) { n.fillStyle = bg; n.globalAlpha = 0.9; n.fillRect(x - 1, y - 1, w + 2, 13); n.globalAlpha = 1; drawText(n, lines[0], x + w / 2, y + 2, '#fff', { align: 'c' }); }
}
function awning(c, x, y, w, a, b) { for (let i = 0; i < w; i += 4) { P(c, x + i, y, Math.min(4, w - i), 6, (i / 4) % 2 ? a : b); P(c, x + i, y + 6, Math.min(4, w - i), 1, shade((i / 4) % 2 ? a : b, -0.3)); } }
function windows(c, n, r, x, y0, y1, w, o) {
  const ww = o.ww || 6, wh = o.wh || 8, gx = o.gx || 11, gy = o.gy || 14;
  for (let y = y0; y + wh < y1; y += gy) for (let wx = x + 4; wx + ww < x + w - 2; wx += gx) {
    P(c, wx - 1, y - 1, ww + 2, wh + 2, shade(o.wall, -0.25)); P(c, wx, y, ww, wh, o.glass || '#5a7a9a'); P(c, wx, y, 2, 2, '#9cc0dc');
    if (o.rail) { P(c, wx - 1, y + wh, ww + 2, 1, '#333'); for (let k = 0; k < ww + 2; k += 2) P(c, wx - 1 + k, y + wh - 3, 1, 3, '#444'); }
    if (o.bars) for (let k = 1; k < ww; k += 2) P(c, wx + k, y, 1, wh, '#3a3a3a');
    if (r() < 0.22) { P(c, wx + 1, y + wh + 1, 4, 3, '#c8c8c0'); P(c, wx + 1, y + wh + 1, 4, 1, '#e8e8e0'); }
    if (r() < 0.38 && n) { n.fillStyle = r() < 0.7 ? '#ffd87a' : '#c8e0ff'; n.fillRect(wx, y, ww, wh); }
    if (r() < 0.05) { P(c, wx, y + 1, ww, 3, pick(['#e03030', '#30a0e0', '#f0d040'])); }
  }
}
function building(c, n, r, x, w, h, o) {
  const wall = o.wall, top = BASE - h;
  P(c, x, top, w, h, wall); P(c, x, top, 2, h, shade(wall, 0.12)); P(c, x + w - 3, top, 3, h, shade(wall, -0.18));
  P(c, x - 1, top - 3, w + 2, 3, shade(wall, -0.28)); P(c, x - 1, top - 3, w + 2, 1, shade(wall, 0.2));
  if (o.tank) { P(c, x + w - 16, top - 12, 10, 9, '#8a8a8a'); P(c, x + w - 15, top - 14, 8, 2, '#a0a0a0'); }
  if (o.antenna) { P(c, x + 6, top - 16, 1, 13, '#555'); P(c, x + 3, top - 12, 7, 1, '#555'); }
  windows(c, n, r, x, top + 6, BASE - 34, w, Object.assign({ wall }, o));
  if (o.band) for (let y = top + 6; y < BASE - 34; y += 14) P(c, x, y + 10, w, 2, shade(wall, 0.15));
  // shop level
  P(c, x, BASE - 32, w, 32, o.shop || shade(wall, -0.08)); P(c, x, BASE - 33, w, 2, shade(wall, -0.35));
  if (o.store) {
    const s = o.store, sx = x + (s.dx || 6), sw = s.w || w - 12;
    P(c, sx, BASE - 22, sw, 22, '#2a3440'); P(c, sx + 2, BASE - 20, sw - 4, 18, s.glass || '#6a8aa8'); P(c, sx + 3, BASE - 19, 6, 2, '#b0d0e8');
    if (s.door) { const dx = x + s.door - 7; P(c, dx, BASE - 22, 14, 22, '#3a2a1a'); P(c, dx + 1, BASE - 21, 12, 21, s.dcol || '#7a5030'); P(c, dx + 2, BASE - 19, 10, 9, '#8ab0d0'); P(c, dx + 10, BASE - 10, 2, 2, '#e0c040'); }
    if (s.grill) for (let k = sx + 2; k < sx + sw - 2; k += 2) P(c, k, BASE - 20, 1, 18, 'rgba(40,40,40,0.55)');
    if (s.goods) for (let k = 0; k < s.goods.length * 3; k++) P(c, sx + 5 + (k * 7) % (sw - 10), BASE - 9 - (k % 2) * 5, 4, 4, s.goods[k % s.goods.length]);
    if (s.awn) awning(c, x + 2, BASE - 31, w - 4, s.awn[0], s.awn[1]);
    if (s.sign) signBoard(c, n, x + 4, BASE - 46 + (s.awn ? 0 : 6), w - 8, s.sign, s.sbg || '#c03030', s.sfg || '#fff', true);
  }
}
function palm(c, x, y, h) {
  for (let i = 0; i < h; i++) P(c, x + Math.round(Math.sin(i * 0.08) * 2), y - i, 3, 1, i % 4 ? '#8a6a4a' : '#6a4a30');
  const tx = x + Math.round(Math.sin(h * 0.08) * 2) + 1, ty = y - h;
  for (const [dx, dy] of [[-1, 0], [1, 0], [-0.7, -0.5], [0.7, -0.5], [0.3, 0.6], [-0.3, 0.6]]) for (let i = 0; i < 14; i++) P(c, tx + dx * i, ty + dy * i + i * i * 0.04, 2, 2, i < 4 ? '#3a8a3a' : '#2a7a34');
  P(c, tx - 1, ty, 3, 3, '#5a3a1a');
}
function tree(c, x, y, h, col) {
  P(c, x - 1, y - h, 3, h, '#6a4a30'); P(c, x - 3, y - 2, 7, 2, '#5a3a20');
  const cx = x, cy = y - h; const r = srand(x);
  for (let i = 0; i < 70; i++) { const a = r() * Math.PI * 2, d = r() * 14; P(c, cx + Math.cos(a) * d * 1.4, cy + Math.sin(a) * d * 0.7, 4, 3, r() < 0.3 ? shade(col, 0.2) : r() < 0.5 ? shade(col, -0.2) : col); }
  if (col === '#c84040' || r() < 0.3) for (let i = 0; i < 12; i++) P(c, cx + (r() - 0.5) * 34, cy + (r() - 0.5) * 16, 2, 2, '#f06a30');
}
function metroSign(c, n, x, y) { P(c, x, y, 22, 14, '#f07a10'); P(c, x + 1, y + 1, 20, 12, '#ffffff'); P(c, x + 4, y + 3, 3, 8, '#f07a10'); P(c, x + 15, y + 3, 3, 8, '#f07a10'); P(c, x + 7, y + 4, 2, 3, '#f07a10'); P(c, x + 13, y + 4, 2, 3, '#f07a10'); P(c, x + 9, y + 6, 4, 2, '#f07a10'); if (n) { n.fillStyle = '#ffb060'; n.fillRect(x, y, 22, 14); } }
function metroEntrance(c, n, x, label) {
  P(c, x, BASE - 22, 46, 22, '#cfcac0'); P(c, x + 4, BASE - 18, 38, 18, '#2a2a30'); for (let i = 0; i < 6; i++) P(c, x + 6, BASE - 16 + i * 3, 34, 1, '#55555c');
  P(c, x - 2, BASE - 26, 50, 4, '#9a9a9a'); metroSign(c, n, x + 12, BASE - 46); P(c, x + 22, BASE - 32, 2, 6, '#666');
  drawText(c, label, x + 23, BASE - 56, '#fff', { align: 'c', sh: '#000' });
}

let STREET, STREET_N;
function buildStreet() {
  const [cv, c] = mkCanvas(STREET_W, H); const [nv, n] = mkCanvas(STREET_W, H); const r = srand(42);
  // ground
  for (let x = 0; x < STREET_W; x += 16) for (let y = BASE; y < 198; y += 8) { const plaza = (x >= 2780 && x < 3370) || (x >= 330 && x < 570); const col = plaza ? ((x / 16 + y / 8) % 2 ? '#c87a5a' : '#b8684a') : ((x / 16 + y / 8) % 2 ? '#bcb2a0' : '#b0a694'); P(c, x, y, 16, 8, col); P(c, x, y, 16, 1, shade(col, 0.1)); P(c, x, y, 1, 8, shade(col, -0.12)); }
  P(c, 0, BASE, STREET_W, 3, '#8a8274'); P(c, 0, 198, STREET_W, 3, '#d8d4c8'); P(c, 0, 201, STREET_W, 1, '#6a6a6a');
  P(c, 0, 202, STREET_W, 14, '#3a3a42'); for (let x = 0; x < STREET_W; x += 24) P(c, x, 209, 12, 1, '#e8e8e8');
  for (let x = 1290; x < 2550; x += 70) { P(c, x, 202, 40, 14, '#3a3a42'); for (let k = 0; k < 40; k += 6) P(c, x + k, 202, 3, 14, '#d8d8d8'); }
  // ===== CHACAO =====
  building(c, n, r, 0, 40, 70, { wall: '#d8c8a8', rail: true });
  // Mercado Municipal de Chacao
  { const x = 40, w = 220, h = 74; P(c, x, BASE - h, w, h, '#e8dcc0'); P(c, x - 4, BASE - h - 10, w + 8, 10, '#3a7a5a'); for (let i = 0; i < w + 8; i += 6) P(c, x - 4 + i, BASE - h - 10, 1, 10, '#2a5a42');
    signBoard(c, n, x + 30, BASE - h + 4, w - 60, 'MERCADO MUNICIPAL DE CHACAO', '#2a6a4a', '#fff', true);
    for (let i = 0; i < 5; i++) { const ax = x + 12 + i * 42; P(c, ax, BASE - 44, 30, 44, '#5a4a3a'); P(c, ax + 2, BASE - 42, 26, 42, i === 2 ? '#2a2018' : '#8a6a4a'); P(c, ax, BASE - 48, 30, 5, '#c8b890'); if (i !== 2) for (let k = 0; k < 4; k++) P(c, ax + 4 + k * 6, BASE - 14, 5, 5, ['#e8a020', '#e03030', '#60b030', '#f0d040'][k]); }
    P(c, x + 96, BASE - 56, 28, 8, '#f0d040'); drawText(c, 'ENTRADA', x + 110, BASE - 55, '#2a2a2a', { align: 'c' }); }
  building(c, n, r, 262, 70, 62, { wall: '#e8e8e0', store: { sign: 'FARMACIA', sbg: '#18a058', door: 22, goods: ['#e8e8e8', '#60a0e0', '#e86060'] }, rail: true, tank: true });
  P(c, 300, BASE - 58, 10, 10, '#18c068'); P(c, 303, BASE - 58, 4, 10, '#fff'); P(c, 300, BASE - 55, 10, 4, '#fff'); n.fillStyle = '#40ff90'; n.fillRect(300, BASE - 58, 10, 10);
  // Plaza Bolívar de Chacao
  tree(c, 350, BASE + 2, 34, '#3a8a3a'); tree(c, 552, BASE + 2, 38, '#2f7f3a');
  { const sx = 450; P(c, sx - 16, BASE - 18, 32, 18, '#d8d0c0'); P(c, sx - 18, BASE - 20, 36, 3, '#e8e0d0'); P(c, sx - 12, BASE - 22, 24, 2, '#bab2a2'); drawText(c, 'BOLÍVAR', sx, BASE - 12, '#6a5a40', { align: 'c' });
    P(c, sx - 12, BASE - 36, 22, 10, '#4a5a4a'); P(c, sx - 14, BASE - 40, 8, 6, '#4a5a4a'); P(c, sx + 8, BASE - 30, 3, 8, '#4a5a4a'); P(c, sx - 10, BASE - 26, 3, 5, '#4a5a4a'); P(c, sx + 5, BASE - 26, 3, 5, '#4a5a4a');
    P(c, sx - 3, BASE - 48, 7, 13, '#3a4a3a'); P(c, sx - 2, BASE - 54, 5, 6, '#3a4a3a'); P(c, sx + 3, BASE - 52, 9, 2, '#3a4a3a'); P(c, sx - 1, BASE - 56, 4, 2, '#3a4a3a'); }
  drawText(c, 'PLAZA BOLÍVAR DE CHACAO', 450, BASE - 74, '#fff', { align: 'c', sh: '#000' });
  // Iglesia San José de Chacao
  { const x = 572, w = 128; P(c, x, BASE - 66, w, 66, '#f4f0e6'); P(c, x, BASE - 66, w, 2, '#ffffff'); P(c, x + w - 3, BASE - 66, 3, 66, '#d8d0c0');
    for (let i = 0; i < w; i += 3) P(c, x + i, BASE - 70, 3, 4, i % 6 ? '#b0503a' : '#c0604a');
    P(c, x + 38, BASE - 96, 52, 30, '#f4f0e6'); P(c, x + 34, BASE - 98, 60, 3, '#e8c86a'); P(c, x + 52, BASE - 112, 24, 16, '#f4f0e6'); P(c, x + 61, BASE - 120, 6, 8, '#f4f0e6'); P(c, x + 63, BASE - 128, 2, 9, '#c8a040'); P(c, x + 60, BASE - 125, 8, 2, '#c8a040');
    for (const bx of [44, 72]) { P(c, x + bx, BASE - 92, 12, 18, '#5a4a3a'); P(c, x + bx + 3, BASE - 88, 6, 7, '#c8a040'); }
    P(c, x + 50, BASE - 40, 28, 40, '#6a3a1a'); P(c, x + 52, BASE - 38, 24, 38, '#8a4a22'); P(c, x + 63, BASE - 38, 2, 38, '#5a2a10'); P(c, x + 46, BASE - 46, 36, 6, '#e8c86a');
    for (const wx of [12, 100]) { P(c, x + wx, BASE - 54, 14, 22, '#3a5a8a'); P(c, x + wx + 2, BASE - 52, 4, 4, '#e8c040'); P(c, x + wx + 8, BASE - 46, 4, 4, '#e04040'); }
    drawText(c, 'IGLESIA SAN JOSÉ', x + 64, BASE - 62, '#8a6a30', { align: 'c' }); }
  building(c, n, r, 704, 150, 58, { wall: '#f0d878', rail: true, store: { sign: 'AREPERA LA REINA', sbg: '#e05020', door: 75, awn: ['#e05020', '#f8e8c0'], goods: ['#f0e0b0', '#f8f0d0'] } });
  building(c, n, r, 858, 104, 80, { wall: '#c8d8e0', store: { sign: SIGNS[1].split('|')[0], sbg: '#3050a0', grill: true, goods: ['#222', '#3a8ae0'] }, tank: true });
  metroEntrance(c, n, 970, 'METRO CHACAO');
  building(c, n, r, 1024, 120, 90, { wall: '#e0b890', rail: true, store: { sign: 'TASCA Y LICORERÍA EL DESPECHO', sbg: '#6a1a8a', door: 60, goods: ['#3a6a2a', '#8a2a2a', '#e8c040'] }, antenna: true });
  building(c, n, r, 1148, 132, 68, { wall: '#f0e8d8', store: { sign: SIGNS[5].split('|')[0], sbg: '#2a8a4a', awn: ['#e8c838', '#2a8a4a'], goods: ['#e03030', '#f0d040', '#e8e8e8'] } });
  // ===== AV. FRANCISCO DE MIRANDA =====
  building(c, n, r, 1280, 120, 118, { wall: '#a8aeb4', glass: '#4a6a8a', ww: 8, gx: 12, gy: 12, band: true, store: { sign: SIGNS[8].split('|')[0], sbg: '#444', grill: true }, antenna: true });
  building(c, n, r, 1404, 100, 96, { wall: '#d0b8a0', rail: true, store: { sign: SIGNS[3].split('|')[0], sbg: '#c02828', goods: ['#888', '#aaa'] } });
  building(c, n, r, 1508, 148, 84, { wall: '#3a3a44', glass: '#8a4a4a', store: { sign: 'GIMNASIO EL TRONCO', sbg: '#e02020', door: 74, sfg: '#ffe040', glass: '#a0b0c0', goods: ['#222', '#555'] } });
  // bus stop / parada
  P(c, 1664, BASE - 30, 50, 3, '#3a7ac0'); P(c, 1666, BASE - 27, 2, 27, '#888'); P(c, 1710, BASE - 27, 2, 27, '#888'); P(c, 1670, BASE - 26, 36, 18, 'rgba(160,200,230,0.5)'); P(c, 1672, BASE - 10, 32, 2, '#7a5a3a');
  P(c, 1716, BASE - 46, 2, 46, '#777'); P(c, 1710, BASE - 52, 14, 8, '#2060c0'); drawText(c, 'P', 1715, BASE - 51, '#fff');
  building(c, n, r, 1728, 170, 76, { wall: '#f4e0e8', rail: true, store: { sign: "BOUTIQUE PA' LUCIRSE", sbg: '#e070a8', door: 85, goods: ['#e070a8', '#30b0b0', '#f0d040'] } });
  // Centro San Ignacio (modern terraced mall)
  { const x = 1902, w = 200; P(c, x, BASE - 100, w, 100, '#c8b898'); for (let i = 0; i < 5; i++) { const y = BASE - 96 + i * 18; P(c, x - 4 + i * 2, y, w + 8 - i * 4, 4, '#8a6a4a'); P(c, x + 4, y + 4, w - 8, 12, '#4a6a7a'); for (let k = 0; k < w - 8; k += 10) P(c, x + 4 + k, y + 4, 1, 12, '#6a4a30'); for (let k = 6; k < w; k += 22) P(c, x + k, y - 4, 8, 4, '#3a9a3a'); }
    for (let k = 0; k < 400; k++) if (r() < 0.25) { n.fillStyle = '#ffe0a0'; n.fillRect(x + 6 + Math.floor(r() * (w - 12)), BASE - 90 + Math.floor(r() * 5) * 18, 6, 10); }
    signBoard(c, n, x + 40, BASE - 110, 120, 'CENTRO SAN IGNACIO', '#5a3a20', '#ffe8b0', true); }
  building(c, n, r, 2106, 150, 72, { wall: '#ffffff', store: { sign: "ARTURO'S", sbg: '#d01818', sfg: '#ffe040', door: 75, awn: ['#d01818', '#ffffff'], goods: ['#e8a040', '#d01818'] } });
  P(c, 2112, BASE - 70, 14, 12, '#ffe040'); P(c, 2115, BASE - 68, 8, 8, '#d01818'); P(c, 2122, BASE - 72, 3, 3, '#d01818');
  // billboard
  { const x = 2262; P(c, x + 30, BASE - 70, 3, 70, '#666'); P(c, x + 90, BASE - 70, 3, 70, '#666'); P(c, x, BASE - 112, 124, 44, '#f8f8f0'); P(c, x + 2, BASE - 110, 120, 40, '#20a0d0'); drawText(c, 'HOY SÍ HAY', x + 62, BASE - 102, '#fff', { align: 'c', s: 2, sh: '#106080' }); drawText(c, 'SISTEMA', x + 62, BASE - 86, '#ffe040', { align: 'c', s: 2, sh: '#106080' }); n.fillStyle = 'rgba(255,255,220,0.25)'; n.fillRect(x, BASE - 112, 124, 44); }
  building(c, n, r, 2392, 168, 102, { wall: '#b8c0a8', rail: true, store: { sign: SIGNS[9].split('|')[0], sbg: '#2a2a2a', grill: false }, tank: true });
  P(c, 2440, BASE - 20, 60, 20, '#222'); P(c, 2436, BASE - 23, 68, 3, '#f0d040');
  // ===== ALTAMIRA =====
  // Edificio Altamira (curved modernist landmark)
  { const x = 2560, w = 210, h = 112; for (let i = 0; i < w; i++) { const k = i / w, curve = Math.sin(k * Math.PI) * 10; const col = mix('#e8e4d8', '#c8c4b8', Math.abs(k - 0.35)); P(c, x + i, BASE - h + 10 - curve, 1, h - 10 + curve, col); }
    for (let f = 0; f < 6; f++) { for (let i = 4; i < w - 4; i++) { const curve = Math.sin(i / w * Math.PI) * 10, y = BASE - h + 18 + f * 14 - curve; P(c, x + i, y, 1, 6, (i % 8) ? '#4a6a8a' : '#8a9aa8'); if (f < 5 && (Math.floor(i / 8) + f) % 3 === 0) { n.fillStyle = '#ffe2a0'; n.fillRect(x + i, Math.round(y), 1, 6); } } }
    P(c, x, BASE - 26, w, 26, '#b8b0a0'); for (let i = 8; i < w; i += 24) P(c, x + i, BASE - 26, 4, 26, '#d8d0c0');
    drawText(c, 'EDIFICIO ALTAMIRA', x + w / 2, BASE - h + 4, '#5a5040', { align: 'c' }); }
  // Plaza Francia: obelisk, reflecting pool, palms
  palm(c, 2800, BASE + 4, 56); palm(c, 2860, BASE + 2, 48); palm(c, 3290, BASE + 2, 52); palm(c, 3350, BASE + 4, 58);
  { const ox = 3070; P(c, 2840, BASE - 18, 460, 18, '#d8d0c0'); P(c, 2840, BASE - 18, 460, 2, '#f0e8d8'); P(c, 2844, BASE - 15, 452, 13, '#3a8ac0');
    P(c, ox - 22, BASE - 30, 44, 12, '#e8e4dc'); P(c, ox - 26, BASE - 33, 52, 4, '#f4f0e8'); P(c, ox - 18, BASE - 38, 36, 6, '#dcd8d0');
    for (let y = 0; y < 84; y++) { const hw = Math.round(8 - y * 0.04); P(c, ox - hw, BASE - 38 - y, hw, 1, '#f4f2ec'); P(c, ox - hw, BASE - 38 - y, 1, 1, '#ffffff'); P(c, ox, BASE - 38 - y, hw, 1, '#c4c2ba'); P(c, ox + hw - 1, BASE - 38 - y, 1, 1, '#a8a69e'); if (y % 14 === 0) { P(c, ox - hw, BASE - 38 - y, hw * 2, 1, '#dedcd4'); } }
    for (let y = 0; y < 9; y++) { const w2 = Math.max(1, Math.round((9 - y) / 2)); P(c, ox - w2, BASE - 122 - y, w2, 1, '#eeece4'); P(c, ox, BASE - 122 - y, w2, 1, '#bcbab2'); }
    P(c, ox - 1, BASE - 132, 2, 2, '#e8d070');
    n.fillStyle = 'rgba(255,240,200,0.35)'; n.fillRect(ox - 10, BASE - 132, 20, 96);
    drawText(c, 'PLAZA FRANCIA', ox, BASE - 28 + 1, '#8a7a5a', { align: 'c' }); }
  metroEntrance(c, n, 3318, 'METRO ALTAMIRA');
  building(c, n, r, 3376, 180, 84, { wall: '#f8e8c8', rail: true, store: { sign: 'PANADERÍA LA FLOR DE ALTAMIRA', sbg: '#8a4a1a', sfg: '#ffe8b0', door: 90, awn: ['#8a4a1a', '#f8e8c8'], goods: ['#d8a050', '#e8c070', '#b87830'] } });
  // Caracas Palace style tower
  { const x = 3560, w = 120, h = 128; P(c, x, BASE - h, w, h, '#2a3a4a'); for (let y = BASE - h + 4; y < BASE - 30; y += 6) { P(c, x + 4, y, w - 8, 4, '#4a6a8a'); for (let k = x + 4; k < x + w - 4; k += 5) if (r() < 0.35) { n.fillStyle = '#ffe4a8'; n.fillRect(k, y, 4, 4); } }
    P(c, x, BASE - 30, w, 30, '#1a242e'); P(c, x + 40, BASE - 24, 40, 24, '#c8a860'); signBoard(c, n, x + 14, BASE - h - 12, w - 28, 'CARACAS PALACE', '#1a242e', '#e8c860', true); }
  building(c, n, r, 3684, 156, 76, { wall: '#d8e8d0', rail: true, store: { sign: 'CAFÉ MARRONCITO INTERGALÁCTICO', sbg: '#3a2a6a', sfg: '#f0c8ff', goods: ['#8a5a3a', '#f0e0c0'] } });
  // street furniture: lamps, benches, trees along sidewalk
  for (let x = 120; x < STREET_W; x += 220) { P(c, x, BASE - 46, 2, 48, '#3a3a3a'); P(c, x - 4, BASE - 48, 10, 3, '#3a3a3a'); P(c, x - 3, BASE - 45, 8, 2, '#f8f0c0'); n.fillStyle = 'rgba(255,230,150,0.9)'; n.fillRect(x - 3, BASE - 45, 8, 2); n.fillStyle = 'rgba(255,220,140,0.12)'; n.beginPath(); n.moveTo(x - 3, BASE - 43); n.lineTo(x - 22, BASE + 30); n.lineTo(x + 24, BASE + 30); n.lineTo(x + 5, BASE - 43); n.fill(); }
  for (const x of [380, 520, 2900, 3220]) { P(c, x, BASE + 4, 24, 3, '#7a5a3a'); P(c, x, BASE - 2, 24, 2, '#7a5a3a'); P(c, x + 2, BASE + 7, 2, 4, '#444'); P(c, x + 20, BASE + 7, 2, 4, '#444'); }
  for (const x of [1350, 1490, 1850, 2230, 2520]) tree(c, x, BASE + 2, 30, pick(['#3a8a3a', '#c84040', '#2f7f3a']));
  // overhead cables between posts (Caracas has plenty)
  for (let x = 120; x + 220 < STREET_W; x += 220) { for (let k = 0; k <= 220; k++) { const yy = BASE - 52 + Math.round(Math.sin(k / 220 * Math.PI) * 9); c.fillStyle = 'rgba(20,20,26,0.75)'; c.fillRect(x + k, yy, 1, 1); if (k % 3 === 0) c.fillRect(x + k, yy + 4, 1, 1); } }
  // traffic lights at the intersections
  for (const x of [1270, 2550]) { P(c, x, BASE - 58, 2, 60, '#2a2a2a'); P(c, x - 3, BASE - 72, 8, 16, '#1a1a1a'); P(c, x - 1, BASE - 70, 4, 3, '#e03020'); P(c, x - 1, BASE - 66, 4, 3, '#5a4a10'); P(c, x - 1, BASE - 62, 4, 3, '#1a4a1a'); n.fillStyle = '#ff4030'; n.fillRect(x - 1, BASE - 70, 4, 3); P(c, x - 20, BASE - 56, 22, 2, '#2a2a2a'); }
  // tropical bushes and flowers at building bases
  const rb = srand(31);
  for (let x = 30; x < STREET_W; x += 90 + Math.floor(rb() * 60)) { if ((x > 2840 && x < 3300) || (x > 330 && x < 570)) continue; for (let i = 0; i < 14; i++) P(c, x + rb() * 18, BASE - 6 + rb() * 6, 3, 3, rb() < 0.5 ? '#2f7f3a' : '#3f9a48'); for (let i = 0; i < 4; i++) P(c, x + rb() * 18, BASE - 6 + rb() * 5, 2, 2, pick(['#e04070', '#f0a020', '#e8e040', '#ff6090'])); }
  // parked motorbikes + manholes + drains
  for (const [x, col] of [[1240, '#c02020'], [1750, '#2050c0'], [2210, '#202020'], [3530, '#e0b020']]) drawMoto(c, x, BASE + 12, 1, col);
  for (let x = 200; x < STREET_W; x += 410) { P(c, x, 186, 12, 5, '#6a665c'); P(c, x + 1, 187, 10, 3, '#5a564c'); for (let k = 2; k < 11; k += 3) P(c, x + k, 188, 1, 1, '#7a766c'); }
  for (let x = 90; x < STREET_W; x += 160) { P(c, x, 197, 10, 2, '#3a3a3a'); for (let k = 1; k < 10; k += 2) P(c, x + k, 197, 1, 2, '#1a1a1a'); }
  // extra palms through Chacao and Altamira
  for (const x of [20, 690, 1010, 2575, 3555, 3700, 3830]) palm(c, x, BASE + 3, 44 + (x % 17));
  // Venezuelan ads
  signBoard(c, n, 1416, BASE - 90, 76, 'MALTA FRÍA', '#c02030', '#ffe060', true);
  signBoard(c, n, 2408, BASE - 96, 80, 'COCOSETTE', '#3a2010', '#f8e0a0', true);
  signBoard(c, n, 3700, BASE - 70, 120, 'POLAR: LA QUE NOS UNE', '#1a5ab0', '#ffffff', true);
  // street name signs
  for (const [x, t] of [[300, 'CALLE ELICE'], [1300, 'AV. FCO. DE MIRANDA'], [2580, 'AV. LUIS ROCHE'], [3700, 'AV. SAN JUAN BOSCO']]) { P(c, x, BASE - 40, 2, 42, '#555'); P(c, x - 30, BASE - 48, 62, 9, '#1a6a3a'); P(c, x - 30, BASE - 48, 62, 1, '#fff'); drawText(c, t, x + 1, BASE - 47, '#fff', { align: 'c' }); }
  // graffiti
  drawText(c, 'BATATAS DE ORIGEN DESCONOCIDO', 2480, BASE - 8, '#e03080', { align: 'c' });
  drawText(c, 'RICARDO ESTUVO AQUÍ', 1180, BASE - 4 - 30, '#30a0e0', { align: 'c' });
  STREET = cv; STREET_N = nv;
}

// ---- interiors ----
const INTERIORS = {};
function interiorBase(w, wall, floorA, floorB) {
  const [cv, c] = mkCanvas(w, H);
  P(c, 0, 0, w, 150, wall); P(c, 0, 0, w, 14, shade(wall, -0.35)); for (let x = 16; x < w; x += 64) { P(c, x, 14, 24, 3, '#fff8d0'); }
  for (let x = 0; x < w; x += 16) for (let y = 146; y < H; y += 10) P(c, x, y, 16, 10, ((x / 16) + Math.floor(y / 10)) % 2 ? floorA : floorB);
  P(c, 0, 144, w, 4, shade(wall, -0.4));
  return [cv, c];
}
function doorExit(c, x) { P(c, x - 10, 108, 20, 38, '#4a3020'); P(c, x - 8, 110, 16, 36, '#8ab0d0'); P(c, x - 12, 98, 24, 9, '#1a8a3a'); drawText(c, 'SALIDA', x, 99, '#fff', { align: 'c' }); }
function buildInteriors() {
  { // PANADERÍA
    const [cv, c] = interiorBase(384, '#f4ecd8', '#e8e0d0', '#b8a890');
    for (let x = 0; x < 384; x += 8) for (let y = 96; y < 144; y += 8) P(c, x, y, 8, 8, (x / 8 + y / 8) % 2 ? '#e8f0f8' : '#5a8ac8');
    for (let s = 0; s < 3; s++) { P(c, 140, 34 + s * 18, 220, 3, '#8a5a2a'); for (let i = 0; i < 20; i++) P(c, 144 + i * 11, 26 + s * 18, 9, 8, ['#d8a050', '#c88a3a', '#e8c070'][(i + s) % 3]); }
    P(c, 120, 104, 250, 34, '#8a5a2a'); P(c, 122, 92, 246, 14, '#cfe8f4'); P(c, 122, 92, 246, 1, '#ffffff');
    for (let i = 0; i < 18; i++) { const x = 128 + i * 13; if (i < 7) { P(c, x, 99, 9, 4, '#e8a848'); P(c, x + 1, 98, 7, 1, '#f0c070'); } else if (i < 12) { P(c, x, 97, 8, 6, '#c87a3a'); P(c, x + 3, 99, 2, 2, '#8a4a1a'); } else { P(c, x, 98, 11, 5, '#d89a50'); P(c, x + 3, 100, 1, 1, '#c02020'); P(c, x + 7, 100, 1, 1, '#30a030'); } }
    P(c, 40, 74, 50, 30, '#c8c8d0'); P(c, 44, 78, 42, 16, '#9a9aa8'); P(c, 50, 94, 6, 8, '#333'); P(c, 74, 94, 6, 8, '#333'); P(c, 46, 70, 38, 4, '#e8e8f0');
    P(c, 20, 30, 100, 36, '#2a2a2a'); drawText(c, 'MARRONCITO', 70, 34, '#fff', { align: 'c' }); drawText(c, 'CACHITO', 70, 44, '#ffe080', { align: 'c' }); drawText(c, 'GOLFEADO', 70, 54, '#ffe080', { align: 'c' });
    for (let i = 0; i < 3; i++) { const bx = 296 + i * 26; P(c, bx, 118, 22, 20, '#a06a30'); for (let k = 0; k < 5; k++) P(c, bx + 2 + k * 4, 106 - (k % 2) * 3, 3, 14, '#e0a858'); }
    P(c, 20, 120, 60, 3, '#c8c8d0'); for (let k = 0; k < 5; k++) P(c, 24 + k * 11, 113, 8, 7, '#e8a848');
    signBoard(c, null, 196, 4, 120, 'PAN DE JAMÓN TODO EL AÑO', '#8a4a1a', '#ffe8b0');
    doorExit(c, 20 + 10); INTERIORS.panaderia = cv;
  }
  { // AREPERA
    const [cv, c] = interiorBase(420, '#f8d860', '#d8d0c0', '#c03020');
    P(c, 40, 92, 200, 50, '#8a3a1a'); P(c, 40, 90, 200, 4, '#c8c0b0'); P(c, 60, 78, 80, 12, '#2a2a2a'); for (let i = 0; i < 6; i++) { P(c, 64 + i * 12, 80, 9, 5, '#f0e0b0'); P(c, 65 + i * 12, 80, 7, 1, '#fff4d0'); }
    P(c, 160, 70, 60, 20, '#d0d0d8'); P(c, 164, 74, 52, 12, '#b0b0b8');
    P(c, 250, 24, 150, 64, '#2a5a2a'); P(c, 252, 26, 146, 60, '#3a3a2a');
    ['REINA PEPIADA', 'PELÚA', 'DOMINÓ', 'CATIRA', 'TEQUEÑOS (6)'].forEach((t, i) => drawText(c, t, 260, 30 + i * 11, '#fff'));
    P(c, 40, 24, 46, 60, '#e83020'); drawText(c, 'MALTA', 63, 30, '#fff', { align: 'c' }); P(c, 54, 42, 18, 34, '#3a1a0a'); P(c, 56, 52, 14, 10, '#e8c040');
    P(c, 330, 4, 2, 12, '#555'); P(c, 320, 14, 22, 3, '#888');
    doorExit(c, 400); INTERIORS.arepera = cv;
  }
  { // ARTURO'S
    const [cv, c] = interiorBase(420, '#ffffff', '#f0e8d8', '#d01818');
    for (let x = 0; x < 420; x += 20) P(c, x, 96, 10, 48, '#d01818');
    P(c, 160, 92, 240, 50, '#d01818'); P(c, 160, 90, 240, 4, '#f0f0f0');
    for (let i = 0; i < 6; i++) { const x = 176 + i * 36; P(c, x, 76, 14, 14, '#d01818'); P(c, x, 76, 14, 3, '#fff'); P(c, x + 2, 72, 10, 5, '#e8a040'); }
    P(c, 160, 22, 240, 46, '#1a1a1a'); drawText(c, "ARTURO'S", 280, 28, '#ffe040', { align: 'c', s: 2 }); drawText(c, 'COMBO FAMILIAR · POLLO · PAPAS', 280, 48, '#fff', { align: 'c' });
    P(c, 30, 30, 40, 40, '#ffe040'); P(c, 38, 38, 24, 24, '#d01818'); P(c, 56, 34, 6, 6, '#d01818');
    for (let i = 0; i < 4; i++) { P(c, 60 + i * 22, 118, 18, 3, '#d01818'); P(c, 62 + i * 22, 112, 14, 6, '#e8a040'); }
    signBoard(c, null, 20, 76, 110, 'NUEVO: COMBO LIPA', '#d01818', '#ffe040');
    doorExit(c, 24); INTERIORS.arturos = cv;
  }
  { // MERCADO
    const [cv, c] = interiorBase(576, '#e8dcc0', '#9a9488', '#8a8478');
    for (let x = 0; x < 576; x += 48) { P(c, x, 0, 4, 146, '#3a7a5a'); for (let k = 0; k < 48; k += 8) P(c, x + k, 18 + (k % 16 ? 4 : 0), 8, 1, '#3a7a5a'); }
    const stalls = [['#e8a020', '#f0c040'], ['#e03030', '#c02020'], ['#60b030', '#3a8a20'], ['#f0d040', '#e8b020'], ['#e870b0', '#f0f0f0', '#e83030']];
    stalls.forEach((cols, i) => { const x = 40 + i * 100; P(c, x, 96, 80, 46, '#8a6a3a'); awning(c, x - 4, 60, 88, '#3a7a5a', '#f0f0e0'); for (let k = 0; k < 40; k++) P(c, x + 4 + (k * 7) % 72, 88 - Math.floor(k / 10) * 4 + (k % 3), 4, 4, cols[k % cols.length]); });
    signBoard(c, null, 200, 24, 176, '¡LA LECHOSA ESTÁ BARATA!', '#3a7a5a', '#fff');
    doorExit(c, 24); INTERIORS.mercado = cv;
  }
  { // GYM
    const [cv, c] = interiorBase(480, '#2a2a34', '#3a3a3a', '#2a2a2a');
    for (let x = 120; x < 400; x += 46) { P(c, x, 40, 40, 100, '#7a9ab8'); P(c, x + 3, 43, 34, 94, '#a8c8e8'); P(c, x + 6, 46, 6, 40, '#d0e8f8'); }
    P(c, 20, 60, 80, 6, '#555'); for (let i = 0; i < 6; i++) P(c, 24 + i * 12, 52, 8, 14, ['#c03030', '#3060c0', '#202020'][i % 3]);
    signBoard(c, null, 140, 18, 220, 'NUNCA TE SALTES LEG DAY', '#e02020', '#ffe040');
    P(c, 410, 30, 56, 70, '#e8e040'); drawText(c, 'PROTEÍNA', 438, 40, '#202020', { align: 'c' }); drawText(c, 'BOLIVARIANA', 438, 52, '#202020', { align: 'c' }); P(c, 428, 64, 20, 28, '#202020');
    for (const tx of [130, 186]) { P(c, tx, 120, 40, 6, '#333'); P(c, tx + 30, 98, 4, 24, '#555'); P(c, tx + 26, 96, 12, 5, '#222'); P(c, tx + 28, 97, 8, 3, '#40e080'); }
    P(c, 250, 112, 80, 3, '#888'); P(c, 246, 104, 6, 18, '#c03030'); P(c, 328, 104, 6, 18, '#c03030'); P(c, 260, 126, 60, 4, '#3a2a5a');
    signBoard(c, null, 20, 24, 90, 'DEFINICIÓN OPCIONAL', '#202020', '#ffe040');
    doorExit(c, 470 - 10); INTERIORS.gym = cv;
  }
  { // TASCA EL DESPECHO
    const [cv, c] = interiorBase(420, '#5a2a1a', '#7a4a2a', '#6a3a20');
    for (let x = 0; x < 420; x += 6) P(c, x, 20, 3, 124, '#4a2010');
    P(c, 180, 92, 230, 52, '#3a1a0a'); P(c, 180, 90, 230, 4, '#a06a30');
    for (let i = 0; i < 14; i++) { const bx = 190 + i * 15; P(c, bx, 34, 4, 14, ['#2a6a2a', '#8a2a2a', '#d8b040', '#2a4a8a'][i % 4]); P(c, bx + 1, 30, 2, 4, '#222'); P(c, bx, 54, 4, 14, ['#d8b040', '#2a6a2a', '#8a2a2a'][i % 3]); P(c, bx + 1, 50, 2, 4, '#222'); }
    P(c, 186, 48, 220, 2, '#8a5a2a'); P(c, 186, 68, 220, 2, '#8a5a2a');
    signBoard(c, null, 200, 6, 190, 'TASCA EL DESPECHO', '#1a5ab0', '#ffffff');
    P(c, 30, 30, 50, 60, '#1a5ab0'); drawText(c, 'POLAR', 55, 36, '#fff', { align: 'c' }); P(c, 46, 48, 18, 34, '#e8e8f0'); P(c, 50, 54, 10, 10, '#1a5ab0');
    P(c, 100, 40, 54, 70, '#3a2a1a'); P(c, 104, 44, 46, 30, '#c84040'); drawText(c, 'ROCOLA', 127, 80, '#ffe040', { align: 'c' }); for (let k = 0; k < 5; k++) P(c, 108 + k * 8, 92, 5, 10, ['#ff4040', '#40ff80', '#4080ff', '#ffe040', '#ff40ff'][k]);
    doorExit(c, 24); INTERIORS.tasca = cv;
  }
  { // ROPA
    const [cv, c] = interiorBase(384, '#f8e0ec', '#f4f0f0', '#e8d8e0');
    for (let r = 0; r < 2; r++) { P(c, 110 + r * 130, 60, 110, 2, '#888'); for (let i = 0; i < 12; i++) { P(c, 114 + r * 130 + i * 9, 62, 7, 24, pick(['#e03030', '#30a0e0', '#f0d040', '#30b060', '#e070a8', '#f0f0f0', '#202020'])); P(c, 116 + r * 130 + i * 9, 60, 3, 2, '#888'); } }
    signBoard(c, null, 120, 22, 220, 'CAMISAS 2X1 · TALLA RICARDO: AGOTADA', '#e070a8', '#fff');
    P(c, 20, 92, 70, 50, '#c8a8b8'); P(c, 20, 90, 70, 3, '#f0e0e8');
    doorExit(c, 374 - 10); INTERIORS.ropa = cv;
  }
}
