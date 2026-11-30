// ===== WORLD v3: La Castellana side street + San Ignacio, Metro station, El Alazán, Miga's =====
const CAST_W = 1920;
let CAST, CAST_N;
function buildCastellana() {
  const [cv, c] = mkCanvas(CAST_W, H), [nv, n] = mkCanvas(CAST_W, H), r = srand(777);
  for (let x = 0; x < CAST_W; x += 16) for (let y = BASE; y < 198; y += 8) { const plaza = x >= 700 && x < 1100; const col = plaza ? ((x / 16 + y / 8) % 2 ? '#c8b89a' : '#bcac8c') : ((x / 16 + y / 8) % 2 ? '#c4baa8' : '#b6ac98'); P(c, x, y, 16, 8, col); P(c, x, y, 16, 1, shade(col, 0.1)); P(c, x, y, 1, 8, shade(col, -0.12)); }
  P(c, 0, BASE, CAST_W, 3, '#8a8274'); P(c, 0, 198, CAST_W, 3, '#d8d4c8'); P(c, 0, 201, CAST_W, 1, '#6a6a6a'); P(c, 0, 202, CAST_W, 14, '#3a3a42'); for (let x = 0; x < CAST_W; x += 24) P(c, x, 209, 12, 1, '#e8e8e8');
  // entry arch sign from Altamira
  P(c, 30, BASE - 50, 2, 52, '#555'); P(c, 6, BASE - 60, 70, 10, '#1a6a3a'); drawText(c, '← ALTAMIRA', 41, BASE - 58, '#fff', { align: 'c' });
  building(c, n, r, 60, 150, 112, { wall: '#e8dcc8', rail: true, tank: true, store: { sign: 'FARMACIA LA CASTELLANA', sbg: '#18a058', goods: ['#e8e8e8', '#60a0e0'] } });
  // El Alazán: classic steakhouse — dark wood, red awning, horse sign
  { const x = 220, w = 170; P(c, x, BASE - 62, w, 62, '#5a3620'); for (let i = 0; i < w; i += 6) P(c, x + i, BASE - 62, 1, 62, '#4a2a16'); awning(c, x + 4, BASE - 34, w - 8, '#a01818', '#f0e0c0');
    signBoard(c, n, x + 20, BASE - 56, w - 40, 'EL ALAZÁN', '#2a1408', '#f0c860', true); P(c, x + 12, BASE - 54, 10, 8, '#c08040'); P(c, x + 20, BASE - 58, 4, 4, '#c08040'); P(c, x + 12, BASE - 46, 2, 4, '#c08040'); P(c, x + 19, BASE - 46, 2, 4, '#c08040');
    P(c, x + 78, BASE - 26, 16, 26, '#2a1408'); P(c, x + 80, BASE - 24, 12, 24, '#7a4020'); P(c, x + 89, BASE - 13, 2, 2, '#e0c040'); P(c, x + 20, BASE - 22, 44, 14, '#f8d898'); P(c, x + 110, BASE - 22, 44, 14, '#f8d898'); n.fillStyle = '#ffd890'; n.fillRect(x + 20, BASE - 22, 44, 14); n.fillRect(x + 110, BASE - 22, 44, 14); }
  building(c, n, r, 400, 120, 138, { wall: '#c8d0d8', glass: '#4a6a8a', band: true, ww: 8, gx: 12, gy: 12, antenna: true });
  // Plaza La Castellana: fountain + samanes + benches
  tree(c, 730, BASE + 2, 40, '#2f7f3a'); tree(c, 1070, BASE + 2, 36, '#3a8a3a'); palm(c, 800, BASE + 3, 50); palm(c, 1010, BASE + 3, 46);
  P(c, 860, BASE - 14, 120, 14, '#d8d0c0'); P(c, 864, BASE - 11, 112, 9, '#3a8ac0'); P(c, 912, BASE - 34, 16, 20, '#e8e4dc'); P(c, 904, BASE - 36, 32, 3, '#f4f0e8');
  drawText(c, 'PLAZA LA CASTELLANA', 920, BASE - 74, '#fff', { align: 'c', sh: '#000' });
  for (const x of [760, 1030]) { P(c, x, BASE + 4, 24, 3, '#7a5a3a'); P(c, x, BASE - 2, 24, 2, '#7a5a3a'); }
  // Miga's: bright modern bakery-café
  { const x = 1130, w = 160; P(c, x, BASE - 70, w, 70, '#f4f0e4'); P(c, x, BASE - 70, w, 4, '#2a2a2a'); P(c, x + 6, BASE - 50, w - 12, 50, '#2a3440'); P(c, x + 8, BASE - 48, w - 16, 46, '#b8d8e8'); for (let i = 0; i < 6; i++) P(c, x + 14 + i * 22, BASE - 16, 14, 8, ['#e0a050', '#c87830', '#f0d090'][i % 3]);
    signBoard(c, n, x + 30, BASE - 66, w - 60, "MIGA'S", '#2a2a2a', '#f8e8c8', true); P(c, x + 72, BASE - 30, 16, 30, '#3a2a1a'); P(c, x + 74, BASE - 28, 12, 28, '#8ab0d0'); for (let i = 0; i < 3; i++) { P(c, x + 16 + i * 50, BASE + 6, 12, 2, '#eee'); P(c, x + 21 + i * 50, BASE + 8, 2, 8, '#aaa'); } }
  building(c, n, r, 1300, 180, 124, { wall: '#e0c8a8', rail: true, tank: true, store: { sign: 'QUINTA EL DESCANSO · SE ALQUILA', sbg: '#6a4a2a', grill: true } });
  building(c, n, r, 1490, 160, 100, { wall: '#d8e8f0', rail: true, store: { sign: SIGNS[10].split('|')[0], sbg: '#3050a0' } });
  // end of the walkable street: construction barrier toward Los Palos Grandes
  P(c, 1840, BASE - 40, 60, 40, '#f0c020'); for (let i = 0; i < 60; i += 10) P(c, 1840 + i, BASE - 40, 5, 40, '#202020'); drawText(c, 'LOS PALOS GRANDES', 1870, BASE - 52, '#fff', { align: 'c', sh: '#000' }); drawText(c, 'PRÓXIMAMENTE', 1870, BASE - 30, '#e02020', { align: 'c' });
  for (let x = 140; x < CAST_W; x += 220) { P(c, x, BASE - 46, 2, 48, '#3a3a3a'); P(c, x - 4, BASE - 48, 10, 3, '#3a3a3a'); P(c, x - 3, BASE - 45, 8, 2, '#f8f0c0'); n.fillStyle = 'rgba(255,230,150,0.9)'; n.fillRect(x - 3, BASE - 45, 8, 2); }
  CAST = cv; CAST_N = nv;
}
function buildInteriorsV3() {
  { // CENTRO SAN IGNACIO — multi-level mall atrium
    const [cv, c] = interiorBase(640, '#e8dcc8', '#d8d0c0', '#c8c0b0');
    for (let f = 0; f < 3; f++) { const y = 18 + f * 38; P(c, 0, y + 30, 640, 4, '#8a6a4a'); P(c, 0, y + 26, 640, 2, '#c8c8d0'); for (let x = 20; x < 620; x += 90) { P(c, x, y, 70, 26, '#3a3a44'); P(c, x + 2, y + 2, 66, 22, ['#c8e0f0', '#f0d8e0', '#e8e0c0', '#d0f0d8'][(x / 90 + f) % 4]); for (let k = 0; k < 5; k++) P(c, x + 6 + k * 12, y + 12, 8, 10, pick(['#e03030', '#30a0e0', '#202020', '#f0d040', '#e070a8'])); } }
    for (let i = 0; i < 40; i++) { P(c, 300 + i * 2, 140 - i * 2.6, 40, 3, '#9a9aa8'); } P(c, 296, 36, 4, 108, '#666'); P(c, 380, 36, 4, 108, '#666');
    signBoard(c, null, 220, 2, 200, 'CENTRO SAN IGNACIO', '#5a3a20', '#ffe8b0'); for (let x = 30; x < 640; x += 120) { P(c, x, 120, 10, 24, '#7a5a3a'); P(c, x - 6, 108, 22, 14, '#3a9a3a'); }
    doorExit(c, 24); INTERIORS.sanignacio = cv;
  }
  { // METRO — ticket hall, turnstiles, escalator, platform
    const [cv, c] = interiorBase(640, '#d8d4cc', '#9a968c', '#8a867c');
    P(c, 0, 0, 640, 30, '#4a4a52'); for (let x = 0; x < 640; x += 40) P(c, x, 22, 30, 3, '#f8f0d8');
    P(c, 20, 40, 120, 50, '#c8c0b0'); P(c, 30, 50, 46, 30, '#2a3a4a'); drawText(c, 'TAQUILLA', 53, 44, '#2a2a2a', { align: 'c' }); P(c, 84, 50, 46, 30, '#2a3a4a');
    metroSign(c, null, 160, 40); drawText(c, 'METRO DE CARACAS · ESTACIÓN ALTAMIRA', 330, 46, '#f07a10', { align: 'c', sh: '#000' });
    for (let i = 0; i < 4; i++) { P(c, 170 + i * 26, 110, 6, 34, '#9a9aa8'); P(c, 164 + i * 26, 106, 18, 6, '#c8c8d0'); P(c, 176 + i * 26, 118, 12, 3, '#e04040'); }
    for (let i = 0; i < 30; i++) P(c, 290 + i * 3, 140 - i * 3, 34, 2, i % 2 ? '#7a7a82' : '#5a5a62');
    P(c, 400, 60, 240, 70, '#2a2a30'); P(c, 400, 126, 240, 6, '#e8d040'); P(c, 400, 128, 240, 1, '#202020');
    for (let x = 410; x < 640; x += 60) { P(c, x, 70, 40, 24, '#e8e0d0'); drawText(c, 'MALTA', x + 20, 78, '#c02030', { align: 'c' }); }
    signBoard(c, null, 420, 34, 200, 'ANDÉN · DIRECCIÓN PROPATRIA', '#f07a10', '#ffffff');
    doorExit(c, 24); INTERIORS.metro = cv;
  }
  { // EL ALAZÁN — wood, grill, cowhide
    const [cv, c] = interiorBase(420, '#6a3a20', '#5a3a24', '#4a2a18');
    for (let x = 0; x < 420; x += 8) P(c, x, 14, 1, 130, '#5a2e18');
    P(c, 260, 60, 140, 80, '#2a2a2a'); P(c, 266, 66, 128, 40, '#c83010'); for (let i = 0; i < 8; i++) P(c, 272 + i * 15, 80 + (i % 2) * 6, 12, 6, '#8a3a1a'); P(c, 270, 106, 120, 4, '#888');
    signBoard(c, null, 60, 24, 160, 'PARRILLA EL ALAZÁN', '#2a1408', '#f0c860');
    P(c, 70, 50, 60, 40, '#f4f0e8'); for (let k = 0; k < 6; k++) P(c, 74 + (k * 13) % 50, 54 + (k * 7) % 30, 10, 7, '#2a2a2a');
    doorExit(c, 24); INTERIORS.alazan = cv;
  }
  { // MIGA'S — bright bakery café
    const [cv, c] = interiorBase(384, '#f8f4ea', '#e8e4dc', '#d8d4cc');
    P(c, 160, 96, 200, 46, '#3a3a3a'); P(c, 162, 84, 196, 14, '#d8f0f8'); for (let i = 0; i < 14; i++) P(c, 168 + i * 13, 88, 9, 7, ['#e0a050', '#c87830', '#f0d090', '#e8c8e0'][i % 4]);
    P(c, 170, 20, 180, 50, '#2a2a2a'); drawText(c, "MIGA'S", 260, 26, '#f8e8c8', { align: 'c', s: 2 }); drawText(c, 'CAFÉ · PANES · TORTAS', 260, 48, '#fff', { align: 'c' });
    for (let k = 0; k < 4; k++) { P(c, 30 + k * 30, 40, 22, 30, '#c8a070'); P(c, 33 + k * 30, 44, 16, 6, '#3a8a3a'); }
    doorExit(c, 24); INTERIORS.migas = cv;
  }
}
// live background animation for interiors that need it
function drawMetroLive() {
  const sc = G.sc; sc.trainT = (sc.trainT || 0) + 1 / 60; const cyc = sc.trainT % 18;
  let tx = cyc < 3 ? 640 - (cyc / 3) * 240 : cyc < 9 ? 400 : cyc < 12 ? 400 - ((cyc - 9) / 3) * 420 : 900;
  const x = Math.round(tx - G.camX);
  if (x < W) { P(g, x, 72, 260, 54, '#e8e4dc'); P(g, x, 72, 260, 3, '#f07a10'); P(g, x, 118, 260, 4, '#f07a10'); for (let i = 0; i < 8; i++) { P(g, x + 8 + i * 32, 82, 20, 16, '#3a4a5a'); P(g, x + 10 + i * 32, 84, 6, 4, '#9ab8d0'); } if (cyc >= 3 && cyc < 9) for (let i = 0; i < 4; i++) P(g, x + 30 + i * 60, 100, 14, 22, '#2a2a2a'); }
  sc.trainHere = cyc >= 3 && cyc < 9;
}
