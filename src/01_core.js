// ===== CORE: utils, bitmap font, input =====
const W = 384, H = 216;
const rr = (a, b) => a + Math.random() * (b - a);
const ri = (a, b) => Math.floor(rr(a, b + 1));
const pick = a => a[Math.floor(Math.random() * a.length)];
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const lerp = (a, b, t) => a + (b - a) * t;
const chance = p => Math.random() < p;
function srand(seed) { let s = (seed >>> 0) || 1; return () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return (s >>> 0) / 4294967296; }; }
const _shc = new Map();
function shade(hex, amt) {
  const k = hex + amt; if (_shc.has(k)) return _shc.get(k);
  let n = parseInt(hex.slice(1), 16), r = n >> 16, g = (n >> 8) & 255, b = n & 255;
  const f = v => clamp(Math.round(amt < 0 ? v * (1 + amt) : v + (255 - v) * amt), 0, 255);
  const out = '#' + ((1 << 24) | (f(r) << 16) | (f(g) << 8) | f(b)).toString(16).slice(1);
  _shc.set(k, out); return out;
}
function mix(h1, h2, t) {
  const a = parseInt(h1.slice(1), 16), b = parseInt(h2.slice(1), 16);
  const f = s => Math.round(lerp((a >> s) & 255, (b >> s) & 255, t));
  return '#' + ((1 << 24) | (f(16) << 16) | (f(8) << 8) | f(0)).toString(16).slice(1);
}
function R(c, x, y, w, h, col) { c.fillStyle = col; c.fillRect(Math.round(x), Math.round(y), w, h); }
function mkCanvas(w, h) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const c = cv.getContext('2d'); c.imageSmoothingEnabled = false; return [cv, c]; }

// ---- 5x7 bitmap font with Spanish accents ----
const GL = {
  A: '.###.|#...#|#...#|#####|#...#|#...#|#...#', B: '####.|#...#|#...#|####.|#...#|#...#|####.',
  C: '.###.|#...#|#....|#....|#....|#...#|.###.', D: '####.|#...#|#...#|#...#|#...#|#...#|####.',
  E: '#####|#....|#....|####.|#....|#....|#####', F: '#####|#....|#....|####.|#....|#....|#....',
  G: '.###.|#...#|#....|#.###|#...#|#...#|.####', H: '#...#|#...#|#...#|#####|#...#|#...#|#...#',
  I: '###|.#.|.#.|.#.|.#.|.#.|###', J: '..###|...#.|...#.|...#.|...#.|#..#.|.##..',
  K: '#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#', L: '#....|#....|#....|#....|#....|#....|#####',
  M: '#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#', N: '#...#|#...#|##..#|#.#.#|#..##|#...#|#...#',
  O: '.###.|#...#|#...#|#...#|#...#|#...#|.###.', P: '####.|#...#|#...#|####.|#....|#....|#....',
  Q: '.###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#', R: '####.|#...#|#...#|####.|#.#..|#..#.|#...#',
  S: '.####|#....|#....|.###.|....#|....#|####.', T: '#####|..#..|..#..|..#..|..#..|..#..|..#..',
  U: '#...#|#...#|#...#|#...#|#...#|#...#|.###.', V: '#...#|#...#|#...#|#...#|#...#|.#.#.|..#..',
  W: '#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.', X: '#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#',
  Y: '#...#|#...#|.#.#.|..#..|..#..|..#..|..#..', Z: '#####|....#|...#.|..#..|.#...|#....|#####',
  '0': '.###.|#...#|#..##|#.#.#|##..#|#...#|.###.', '1': '.#.|##.|.#.|.#.|.#.|.#.|###',
  '2': '.###.|#...#|....#|...#.|..#..|.#...|#####', '3': '#####|...#.|..#..|...#.|....#|#...#|.###.',
  '4': '...#.|..##.|.#.#.|#..#.|#####|...#.|...#.', '5': '#####|#....|####.|....#|....#|#...#|.###.',
  '6': '..##.|.#...|#....|####.|#...#|#...#|.###.', '7': '#####|....#|...#.|..#..|.#...|.#...|.#...',
  '8': '.###.|#...#|#...#|.###.|#...#|#...#|.###.', '9': '.###.|#...#|#...#|.####|....#|...#.|.##..',
  '!': '#|#|#|#|#|.|#', '¡': '#|.|#|#|#|#|#', '?': '.###.|#...#|....#|...#.|..#..|.....|..#..',
  '¿': '..#..|.....|..#..|.#...|#....|#...#|.###.', '.': '.|.|.|.|.|.|#', ',': '..|..|..|..|..|.#|#.',
  ':': '.|#|.|.|.|#|.', ';': '..|.#|..|..|..|.#|#.', "'": '#|#|.|.|.|.|.', '"': '#.#|#.#|...|...|...|...|...',
  '-': '....|....|....|####|....|....|....', '+': '.....|..#..|..#..|#####|..#..|..#..|.....',
  '/': '....#|...#.|...#.|..#..|.#...|.#...|#....', '(': '..#|.#.|#..|#..|#..|.#.|..#', ')': '#..|.#.|..#|..#|..#|.#.|#..',
  '%': '##..#|##..#|...#.|..#..|.#...|#..##|#..##', '=': '.....|.....|#####|.....|#####|.....|.....',
  '*': '.....|#.#.#|.###.|#####|.###.|#.#.#|.....', '$': '..#..|.####|#.#..|.###.|..#.#|####.|..#..',
  '&': '.##..|#..#.|.##..|.##.#|#..#.|#..#.|.##.#', '>': '#...|.#..|..#.|...#|..#.|.#..|#...',
  '<': '...#|..#.|.#..|#...|.#..|..#.|...#', '_': '.....|.....|.....|.....|.....|.....|#####',
  '∞': '.......|.......|.##.##.|#..#..#|#..#..#|.##.##.|.......', '♥': '.....|##.##|#####|#####|.###.|..#..|.....',
  '#': '.#.#.|#####|.#.#.|.#.#.|#####|.#.#.|.....', '★': '..#..|..#..|#####|.###.|.#.#.|#...#|.....',
  '×': '.....|#...#|.#.#.|..#..|.#.#.|#...#|.....', '·': '.|.|.|#|.|.|.', '…': '.....|.....|.....|.....|.....|.....|#.#.#',
  '✓': '.....|....#|...##|#.##.|###..|.#...|.....', '►': '#...|##..|###.|####|###.|##..|#...', '◄': '...#|..##|.###|####|.###|..##|...#', '☆': '..#..|..#..|##.##|#...#|.#.#.|#.#.#|.....',
  '▲': '.....|..#..|.###.|#####|.....|.....|.....', '▼': '.....|#####|.###.|..#..|.....|.....|.....', '⏱': '..#..|.###.|#.#.#|#.###|#...#|.###.|.....',
  '—': '......|......|......|######|......|......|......', '♪': '..##.|..#.#|..#..|..#..|###..|###..|.....',
};
const ACC = { 'Á': ['A', 'a'], 'É': ['E', 'a'], 'Í': ['I', 'a'], 'Ó': ['O', 'a'], 'Ú': ['U', 'a'], 'Ñ': ['N', 't'], 'Ü': ['U', 'd'] };
const GLC = {};
for (const k in GL) { const rows = GL[k].split('|'); GLC[k] = { rows, w: rows[0].length }; }
function glyphOf(ch) { if (ch === ' ') return null; return GLC[ch] || GLC[ACC[ch] ? ACC[ch][0] : '?']; }
function textW(s, sc = 1) {
  s = String(s).toUpperCase(); let w = 0;
  for (const ch of s) { const g = glyphOf(ch); w += (g ? g.w + 1 : 4); }
  return Math.max(0, w - 1) * sc;
}
function drawText(c, s, x, y, col = '#fff', o = {}) {
  s = String(s).toUpperCase(); const sc = o.s || 1;
  if (o.align === 'c') x -= textW(s, sc) / 2; else if (o.align === 'r') x -= textW(s, sc);
  x = Math.round(x); y = Math.round(y);
  if (o.sh || o.ol) { const o2 = { s: sc };
    if (o.sh) drawText(c, s, x + sc, y + sc, o.sh, o2);
    if (o.ol) { const oo = Math.max(1, Math.round(sc / 2)); for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [1, 1], [-1, 1], [1, -1], [-1, -1]]) drawText(c, s, x + dx * oo, y + dy * oo, o.ol, o2); } }
  c.fillStyle = col; let cx = x;
  for (const ch of s) {
    const g = glyphOf(ch);
    if (!g) { cx += 4 * sc; continue; }
    for (let r = 0; r < 7; r++) { const row = g.rows[r]; for (let i = 0; i < row.length; i++) if (row[i] === '#') c.fillRect(cx + i * sc, y + r * sc, sc, sc); }
    const a = ACC[ch];
    if (a) {
      const m = a[1], mid = cx + Math.floor(g.w / 2) * sc;
      if (m === 'a') { c.fillRect(mid + sc, y - 3 * sc, sc, sc); c.fillRect(mid, y - 2 * sc, sc, sc); }
      if (m === 't') { c.fillRect(cx + sc, y - 3 * sc, 2 * sc, sc); c.fillRect(cx + 4 * sc, y - 3 * sc, sc, sc); c.fillRect(cx, y - 2 * sc, sc, sc); c.fillRect(cx + 3 * sc, y - 2 * sc, sc, sc); }
      if (m === 'd') { c.fillRect(cx + sc, y - 2 * sc, sc, sc); c.fillRect(cx + 3 * sc, y - 2 * sc, sc, sc); }
    }
    cx += (g.w + 1) * sc;
  }
}
function wrapText(s, maxW, sc = 1) {
  const words = String(s).split(' '), lines = []; let cur = '';
  for (const w of words) { const t = cur ? cur + ' ' + w : w; if (textW(t, sc) > maxW && cur) { lines.push(cur); cur = w; } else cur = t; }
  if (cur) lines.push(cur); return lines;
}

// ---- Input: keyboard, gamepad, touch ----
const KEYMAP = {
  ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down',
  KeyJ: 'punch', KeyZ: 'punch', KeyK: 'kick', KeyX: 'kick', KeyL: 'special', KeyC: 'special', Space: 'jump', KeyE: 'act', KeyQ: 'drop',
  ShiftLeft: 'run', ShiftRight: 'run', KeyM: 'map', Escape: 'pause', KeyP: 'pause', Enter: 'start', Tab: 'map'
};
const IN = { k: {}, t: {}, g: {}, p: {}, last: {}, tapDir: { left: -9, right: -9 }, dashRun: false, anyKey: false };
function inHeld(a) { return !!(IN.k[a] || IN.t[a] || IN.g[a] || (a === 'run' && IN.t.runStick)); }
function inPress(a) { return !!IN.p[a]; }
function inPressAny(...a) { return a.some(x => IN.p[x]); }
function inFire(a) { IN.p[a] = true; IN.last[a] = performance.now() / 1000; IN.anyKey = true; if (window.AU) AU.init();
  if (a === 'punch' || a === 'kick' || a === 'special') { const h = d => IN.k[d] || IN.t[d] || IN.g[d]; IN.pdir = IN.pdir || {}; IN.pdir[a] = (h('down') ? 1 : 0) - (h('up') ? 1 : 0); }
  if (a === 'left' || a === 'right') { const now = performance.now() / 1000; IN.dashRun = now - IN.tapDir[a] < 0.28; IN.tapDir[a] = now; } }
window.addEventListener('keydown', e => {
  const a = KEYMAP[e.code]; if (!a) { IN.anyKey = true; if (window.AU) AU.init(); return; }
  e.preventDefault(); if (!IN.k[a]) inFire(a); IN.k[a] = true;
});
window.addEventListener('keyup', e => { const a = KEYMAP[e.code]; if (a) { IN.k[a] = false; e.preventDefault(); } });
window.addEventListener('blur', () => { IN.k = {}; IN.t = {}; });
const GPMAP = { 0: 'jump', 1: 'kick', 2: 'punch', 3: 'special', 4: 'drop', 5: 'act', 6: 'run', 7: 'run', 8: 'map', 9: 'pause', 12: 'up', 13: 'down', 14: 'left', 15: 'right' };
function pollGamepad() {
  const pads = navigator.getGamepads ? navigator.getGamepads() : []; const ng = {};
  for (const gp of pads) {
    if (!gp) continue;
    gp.buttons.forEach((b, i) => { const a = GPMAP[i]; if (a && b.pressed) ng[a] = true; });
    const ax = gp.axes[0] || 0, ay = gp.axes[1] || 0;
    if (ax < -0.4) ng.left = true; if (ax > 0.4) ng.right = true; if (ay < -0.4) ng.up = true; if (ay > 0.4) ng.down = true;
    if (Math.abs(ax) > 0.92) ng.run = true;
  }
  for (const a in ng) if (!IN.g[a]) inFire(a);
  IN.g = ng;
}
function endInputFrame() { IN.p = {}; }
function buffered(a, win = 0.22) { return performance.now() / 1000 - (IN.last[a] || -9) < win; }
function consume(a) { IN.last[a] = -9; }
