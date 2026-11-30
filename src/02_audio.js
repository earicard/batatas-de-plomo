// ===== AUDIO: Web Audio synth, pattern sequencer, SFX =====
const AU = window.AU = {
  c: null, mv: 0.55, sv: 0.75, cur: null, pend: null, step: 0, bar: 0, next: 0, enabled: true,
  init() {
    if (this.c) { if (this.c.state === 'suspended') this.c.resume(); return; }
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
    try { this.c = new C(); } catch (e) { return; }
    const c = this.c;
    const comp = c.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4; comp.connect(c.destination);
    this.mus = c.createGain(); this.mus.gain.value = this.mv; this.mus.connect(comp);
    this.fx = c.createGain(); this.fx.gain.value = this.sv; this.fx.connect(comp);
    this.mfade = c.createGain(); this.mfade.connect(this.mus);
    const nb = c.createBuffer(1, c.sampleRate, c.sampleRate), d = nb.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.noise = nb;
    setInterval(() => this.tick(), 25);
  },
  setVol(m, s) { this.mv = m; this.sv = s; if (this.c) { this.mus.gain.value = m; this.fx.gain.value = s; } },
  t() { return this.c ? this.c.currentTime : 0; },
  play(id) {
    if (!this.c || this.cur === id && !this.pend) return;
    if (this.pend === id) return;
    if (!this.cur) { this._start(id); return; }
    this.pend = id;
  },
  _start(id) {
    this.cur = id; this.pend = null; this.step = 0; this.bar = 0; this.next = this.c.currentTime + 0.06;
    const g = this.mfade.gain; g.cancelScheduledValues(this.next); g.setValueAtTime(1, this.next);
    if (id && TRACKS[id] && !TRACKS[id].comp) compileTrack(TRACKS[id]);
  },
  stop() { this.cur = null; this.pend = null; },
  stinger(id, bars) { if (!this.c || !TRACKS[id]) return; const ret = this.cur; this._start(id); const T2 = TRACKS[id]; this.stEnd = this.c.currentTime + bars * 16 * 60 / T2.bpm / 4; this.stRet = ret; },
  tick() {
    const c = this.c; if (!c || !this.cur) { if (c && this.pend) this._start(this.pend); return; }
    const T = TRACKS[this.cur]; if (!T) return;
    const sd = 60 / T.bpm / 4;
    while (this.next < c.currentTime + 0.14) {
      if (this.step === 0 && this.stEnd && this.next >= this.stEnd - 0.05) { const r = this.stRet; this.stEnd = 0; this._start(r || 'salsa'); return; }
      if (this.step === 0 && this.pend !== null && this.pend !== undefined) {
        const p = this.pend; this.pend = null;
        if (!p) { this.cur = null; return; }
        this._start(p); return;
      }
      playStep(T, this.bar, this.step, this.next, sd, this.mfade);
      this.next += sd * (this.step % 2 ? 1 - (T.swing || 0) : 1 + (T.swing || 0));
      if (++this.step >= 16) { this.step = 0; this.bar = (this.bar + 1) % T.len; }
    }
  },
  sfx(n, v = 1) { if (!this.c || !this.enabled) return; try { SFX[n] && SFX[n](this.c, this.c.currentTime, v, this.fx); } catch (e) { } }
};

// --- synthesis helpers ---
function osc(c, type, f, t, dest) { const o = c.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t); if (dest) o.connect(dest); return o; }
function gainEnv(c, dest, t, a, peak, dec, sus, end) {
  const g = c.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(peak, t + a);
  g.gain.exponentialRampToValueAtTime(Math.max(0.0001, peak * sus), t + a + dec);
  g.gain.setValueAtTime(Math.max(0.0001, peak * sus), end); g.gain.exponentialRampToValueAtTime(0.0001, end + 0.05); g.connect(dest); return g;
}
function noiseSrc(c, t, dur, dest) { const s = c.createBufferSource(); s.buffer = AU.noise; s.connect(dest); s.start(t, Math.random() * 0.5); s.stop(t + dur); return s; }
function filt(c, type, f, q, dest) { const b = c.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q || 1; b.connect(dest); return b; }
const mtof = m => 440 * Math.pow(2, (m - 69) / 12);
const PC = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
function noteMidi(s) { const m = /^([A-G])([#b]?)(-?\d)$/.exec(s); if (!m) return null; return 12 * (+m[3] + 1) + PC[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0); }
const QUAL = { '': [0, 4, 7], m: [0, 3, 7], '7': [0, 4, 7, 10], m7: [0, 3, 7, 10], maj7: [0, 4, 7, 11], '9': [0, 4, 7, 10, 14], m9: [0, 3, 7, 10, 14], dim: [0, 3, 6], sus: [0, 5, 7], '6': [0, 4, 7, 9], m6: [0, 3, 7, 9] };
function chordMidis(s) { const m = /^([A-G][#b]?)(.*)$/.exec(s); if (!m) return null; let r = 48 + PC[m[1][0]] + (m[1][1] === '#' ? 1 : m[1][1] === 'b' ? -1 : 0); if (r < 53) r += 12; const q = QUAL[m[2]] || QUAL['']; return q.map(i => r + i); }

const INST = {
  slap(c, t, f, d, v, acc, dest) { // FM-ish slap bass
    const end = t + Math.max(0.08, d * 0.9);
    const g = gainEnv(c, dest, t, 0.003, 0.5 * v * (acc ? 1.2 : 1), 0.12, 0.45, end);
    const lp = filt(c, 'lowpass', 300, acc ? 9 : 6, g);
    lp.frequency.setValueAtTime(acc ? 4200 : 2400, t); lp.frequency.exponentialRampToValueAtTime(acc ? 700 : 260, t + 0.14);
    const o1 = osc(c, 'sawtooth', f, t, lp), o2 = osc(c, 'square', f * 1.003, t, lp);
    const mg = c.createGain(); mg.gain.setValueAtTime(f * (acc ? 3 : 1.6), t); mg.gain.exponentialRampToValueAtTime(1, t + 0.06);
    const mod = osc(c, 'sine', f * 2, t, mg); mg.connect(o1.frequency);
    [o1, o2, mod].forEach(o => { o.start(t); o.stop(end + 0.08); });
    if (acc) { const ng = gainEnv(c, dest, t, 0.001, 0.25 * v, 0.02, 0.01, t + 0.02); noiseSrc(c, t, 0.03, filt(c, 'highpass', 2500, 1, ng)); }
  },
  tri(c, t, f, d, v, acc, dest) {
    const end = t + d * 0.95; const g = gainEnv(c, dest, t, 0.005, 0.55 * v, 0.2, 0.6, end);
    const o = osc(c, 'triangle', f, t, g); o.start(t); o.stop(end + 0.08);
  },
  lead(c, t, f, d, v, acc, dest) {
    const end = t + d * 0.92; const g = gainEnv(c, dest, t, 0.006, 0.16 * v, 0.15, 0.7, end);
    const lp = filt(c, 'lowpass', 3800, 1, g);
    const o = osc(c, 'square', f, t, lp);
    if (d > 0.25) { const l = osc(c, 'sine', 5.5, t, null); const lg = c.createGain(); lg.gain.value = f * 0.012; l.connect(lg); lg.connect(o.frequency); l.start(t + 0.12); l.stop(end + 0.08); }
    o.start(t); o.stop(end + 0.08);
  },
  brass(c, t, fs, d, v, acc, dest) {
    const end = t + d * 0.9; const g = gainEnv(c, dest, t, 0.025, 0.085 * v, 0.2, 0.65, end);
    const lp = filt(c, 'lowpass', 600, 2, g); lp.frequency.setValueAtTime(500, t); lp.frequency.linearRampToValueAtTime(2600, t + 0.05); lp.frequency.exponentialRampToValueAtTime(1300, t + 0.3);
    for (const f of fs) for (const dt of [-7, 7]) { const o = osc(c, 'sawtooth', f, t, lp); o.detune.value = dt; o.start(t); o.stop(end + 0.08); }
  },
  pno(c, t, fs, d, v, acc, dest) {
    const end = t + Math.min(d, 0.6); const g = gainEnv(c, dest, t, 0.002, 0.09 * v, 0.35, 0.2, end);
    for (const f of fs) { const o = osc(c, 'triangle', f, t, g); const o2 = osc(c, 'square', f * 2, t, filt(c, 'lowpass', 1800, 1, gainEnv(c, g, t, 0.001, 0.25, 0.08, 0.1, end))); o.start(t); o.stop(end + 0.1); o2.start(t); o2.stop(end + 0.1); }
  },
};
const DRUM = {
  k(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.9 * v, 0.22, 0.01, t + 0.22); const o = osc(c, 'sine', 150, t, g); o.frequency.exponentialRampToValueAtTime(42, t + 0.12); o.start(t); o.stop(t + 0.3); },
  s(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.45 * v, 0.14, 0.01, t + 0.15); noiseSrc(c, t, 0.18, filt(c, 'bandpass', 1900, 0.8, g)); const g2 = gainEnv(c, d, t, 0.001, 0.3 * v, 0.07, 0.01, t + 0.07); const o = osc(c, 'triangle', 220, t, g2); o.frequency.exponentialRampToValueAtTime(140, t + 0.07); o.start(t); o.stop(t + 0.1); },
  h(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.13 * v, 0.035, 0.01, t + 0.035); noiseSrc(c, t, 0.05, filt(c, 'highpass', 7500, 1, g)); },
  o(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.12 * v, 0.2, 0.05, t + 0.2); noiseSrc(c, t, 0.25, filt(c, 'highpass', 6500, 1, g)); },
  c(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.13 * v, 0.09, 0.05, t + 0.1); const bp = filt(c, 'bandpass', 800, 3, g); [540, 800].forEach(f => { const o = osc(c, 'square', f, t, bp); o.start(t); o.stop(t + 0.15); }); },
  l(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.3 * v, 0.04, 0.01, t + 0.04); const o = osc(c, 'sine', 2500, t, g); o.start(t); o.stop(t + 0.06); },
  g(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.45 * v, 0.18, 0.01, t + 0.18); const o = osc(c, 'sine', 210, t, g); o.frequency.exponentialRampToValueAtTime(170, t + 0.12); o.start(t); o.stop(t + 0.2); },
  G(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.4 * v, 0.1, 0.01, t + 0.1); const o = osc(c, 'sine', 330, t, g); o.frequency.exponentialRampToValueAtTime(280, t + 0.08); o.start(t); o.stop(t + 0.12); noiseSrc(c, t, 0.02, filt(c, 'highpass', 3000, 1, gainEnv(c, d, t, 0.001, 0.15 * v, 0.02, 0.01, t + 0.02))); },
  t(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.3 * v, 0.2, 0.02, t + 0.2); const o = osc(c, 'triangle', 520, t, g); o.frequency.exponentialRampToValueAtTime(440, t + 0.2); o.start(t); o.stop(t + 0.25); noiseSrc(c, t, 0.08, filt(c, 'bandpass', 4000, 1, gainEnv(c, d, t, 0.001, 0.12 * v, 0.06, 0.01, t + 0.06))); },
  x(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.2 * v, 0.9, 0.01, t + 0.9); noiseSrc(c, t, 1, filt(c, 'highpass', 4000, 0.7, g)); },
  r(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.25 * v, 0.03, 0.01, t + 0.03); noiseSrc(c, t, 0.04, filt(c, 'bandpass', 3200, 4, g)); },
};
const CHINST = { bass: 'slap', tri: 'tri', lead: 'lead', lead2: 'lead', brass: 'brass', pno: 'pno' };
function compileTrack(T) {
  T.comp = {}; T.len = T.len || 4;
  for (const ch in T.ch) {
    const bars = T.ch[ch].map(b => {
      if (isDrumCh(ch)) return (b || '').padEnd(16, '.').slice(0, 16).split('');
      const toks = (b || '').trim() ? b.trim().split(/\s+/) : [];
      const out = new Array(16).fill(null);
      toks.slice(0, 16).forEach((tk, i) => {
        if (tk === '.' || tk === '-') return;
        let [n, len] = tk.split(':'); const acc = n.endsWith('^'); if (acc) n = n.slice(0, -1);
        const chord = (ch === 'brass' || ch === 'pno');
        let fs;
        if (chord) { const mm = chordMidis(n) || (noteMidi(n) != null ? [noteMidi(n)] : null); if (!mm) return; fs = mm.map(mtof); }
        else { const m = noteMidi(n); if (m == null) return; fs = mtof(m); }
        out[i] = { f: fs, l: +(len || (chord ? 2 : 1)), acc };
      });
      return out;
    });
    T.comp[ch] = bars;
  }
}
function playStep(T, bar, step, t, sd, dest) {
  const c = AU.c, vol = T.vol || {};
  for (const ch in T.comp) {
    const bars = T.comp[ch]; if (!bars.length) continue; const b = bars[bar % bars.length]; if (!b) continue;
    const ev = b[step]; if (!ev || ev === '.') continue;
    const v = vol[ch] == null ? 1 : vol[ch];
    if (isDrumCh(ch)) { const fn = DRUM[ev]; if (fn) fn(c, t, v, dest); continue; }
    const fn = INST[CHINST[ch]]; fn(c, t, ev.f, ev.l * sd, v, ev.acc, dest);
  }
}

// ===== Original soundtrack (pattern data) =====
const TRACKS = {
  title: { name: 'Batatas de Plomo', bpm: 104, len: 8, swing: 0.04, ch: {
    bass: ['E1:2 . E2^ . E1 E1 . D2^ . E1 . G1 . A1 . B1', 'E1:2 . E2^ . E1 . G2^ . E1 E1 . D2 . B1 . D2^', 'C2:2 . C3^ . C2 C2 . B2^ . C2 . G1 . A1 . B1', 'D2:2 . D3^ . D2 . A1 . D2 D2 . F#2^ . E2 D2 B1'],
    brass: ['Em7:2 . . . . . . . . . Em7:1 . . Em7:2 . .', 'Em7:2 . . . . . . . . . Em7:1 . . Em7:2 . .', 'Cmaj7:2 . . . . . . . . . Cmaj7:1 . . Cmaj7:2 . .', 'D:2 . . . . . . . . . D:1 . . D7:2 . .'],
    lead: ['B4:2 . . G4 . A4 . B4:3 . . D5 . B4 . A4 G4', 'E4:4 . . . . . . . G4 . A4 . B4 . D5 .', 'E5:2 . D5 . B4:2 . G4 . A4:3 . . G4 . E4 . .', 'F#4:2 . A4 . D5:3 . . C5 . B4 . A4:2 . F#4 .', 'B4:2 . . G4 . A4 . B4:3 . . D5 . E5 . D5 B4', 'E4:4 . . . . . . . G4 . A4 . B4 . D5 .', 'E5:2 . D5 . B4:2 . G4 . A4:3 . . G4 . E4 . .', 'D5:2 . E5 . F#5:4 . . . E5 . D5 . B4 . A4 .'],
    dr: ['k.h.s.hkk.h.s.hh', 'k.h.s.hkk.h.s.hh', 'k.h.s.hkk.h.s.hh', 'k.h.s.hkk.s.ssss'],
    pc: ['c...c...c...c.c.'] }, vol: { lead: 1.1 } },
  salsa: { name: 'Salsa en Altamira', bpm: 100, len: 8, ch: {
    bass: ['. . . G1:3 . . C2:4 . . . . G1:3 . . C2:2 .', '. . . C2:3 . . F2:4 . . . . C2:3 . . F2:2 .', '. . . D2:3 . . G1:4 . . . . D2:3 . . G1:2 .', '. . . C2:3 . . F2:4 . . . . C2:3 . . F2:2 .', '. . . G1:3 . . C2:4 . . . . G1:3 . . C2:2 .', '. . . C2:3 . . F2:4 . . . . C2:3 . . F2:2 .', '. . . D2:3 . . G1:4 . . . . D2:3 . . G1:2 .', '. . . G1:3 . . C2:4 . . . . G1:3 . . C2:2 .'],
    pno: ['C:1 . C:1 C:1 . C:1 . C:1 C:1 . C:1 C:1 . C:1 . .', 'F:1 . F:1 F:1 . F:1 . F:1 F:1 . F:1 F:1 . F:1 . .', 'G7:1 . G7:1 G7:1 . G7:1 . G7:1 G7:1 . G7:1 G7:1 . G7:1 . .', 'F:1 . F:1 F:1 . F:1 . F:1 F:1 . F:1 F:1 . F:1 . .', 'C:1 . C:1 C:1 . C:1 . C:1 C:1 . C:1 C:1 . C:1 . .', 'F:1 . F:1 F:1 . F:1 . F:1 F:1 . F:1 F:1 . F:1 . .', 'G7:1 . G7:1 G7:1 . G7:1 . G7:1 G7:1 . G7:1 G7:1 . G7:1 . .', 'C:1 . C:1 C:1 . C:1 . C:1 C:1 . C:1 C:1 . C:1 . .'],
    lead: ['', '', '', '', 'E5:2 . . E5 . G5:2 . . E5 . D5 . C5:3 . . .', 'A4:2 . C5 . . F5:3 . . E5 . C5 . A4:2 . . .', 'B4:2 . D5 . . G5:3 . . F5 . D5 . B4 . G4 .', 'A4 . C5 . F5 . E5 . D5:2 . C5 . . . . .'],
    brass: ['', '', '', 'F:1 . . F:1 . . . . G:1 . . G:1 . G7:2 . .', '', '', '', 'C:2 . . . . . . . . . C:1 . C:3 . . .'],
    pc: ['l..l..l...l.l...'], dr: ['k.......k.......'], tri: [] }, vol: { pno: 1.2 }, extra: { cow: 'c.c.c.c.c.c.c.c.', conga: '..g...GG..g...GG' } },
  chacao: { name: 'Chacao Funk', bpm: 108, len: 4, swing: 0.06, ch: {
    bass: ['A1:2 . A2^ . . A1 C2 . D2 . E2^ . G2 . E2 D2', 'A1:2 . A2^ . . A1 C2 . D2^ D2 . C2 . A1 G1 .', 'A1:2 . A2^ . . A1 C2 . D2 . E2^ . G2 . E2 D2', 'D2:2 . D3^ . . D2 F2 . G2^ . A2 . C3^ . A2 G2'],
    pno: ['Am7:2 . . . . . Am7:1 . . . D9:2 . . . . .', 'Am7:2 . . . . . Am7:1 . . . D9:2 . . . . .', 'Am7:2 . . . . . Am7:1 . . . D9:2 . . . . .', 'Dm7:2 . . . . . Dm7:1 . . . G7:2 . . . . .'],
    lead: ['. . . . E5 . G5 . A5:2 . G5 . E5 . D5 .', 'C5:4 . . . . . . . A4 . C5 . D5 . E5 .', '. . . . E5 . G5 . A5:2 . C6 . A5 . G5 .', 'F5:2 . E5 . D5:2 . C5 . D5:6 . . . . .'],
    dr: ['k..hs.hkk.h.s.h.', 'k..hs.hkk.h.s.h.', 'k..hs.hkk.h.s.h.', 'k..hs.hkk.s.s.ss'], pc: ['..c...c...c...c.'] } },
  pause: { name: 'Pausa, Pana', bpm: 112, len: 4, swing: 0.08, ch: {
    bass: ['G1 . G2^ G1 . G1 Bb1 . C2 . G2^ . F2 . D2 C2', 'G1 . G2^ . G1 G1 . F2^ . G1 . Bb1 C2 . Db2 D2', 'Eb2 . Eb3^ Eb2 . Eb2 G2 . Bb2^ . Eb2 . D2 . C2 Bb1', 'D2 . D3^ D2 . D2 F#2 . A2^ . C3^ . A2 F#2 D2 C2'],
    lead: ['. . . . Bb4 . C5 . . . . . D5 . . .', '. . . . . . . . G5 . F5 . D5 . C5 Bb4', 'Eb5:2 . . G5 . . Bb5:2 . . G5 . Eb5 . . .', 'F#5:2 . . A5 . . C6 . A5 . F#5 . D5 . . .'],
    pno: ['Gm7:1 . . . . . . . . . Gm7:1 . . . . .', 'Gm7:1 . . . . . . . . . Gm7:1 . . . . .', 'Ebmaj7:1 . . . . . . . . . Ebmaj7:1 . . . . .', 'D7:1 . . . . . . . . . D7:1 . . . . .'],
    dr: ['k.hsk.hsk.hs.khs', 'k.hsk.hsk.hs.khs', 'k.hsk.hsk.hs.khs', 'k.hsk.hsk.ssstss'], pc: ['...c...c...c..cc'] }, vol: { bass: 1.15 } },
  combat: { name: 'Se Prendió el Peo', bpm: 138, len: 4, ch: {
    bass: ['A1 A1 A2^ A1 . A1 G2^ . A1 A1 A2^ . C3^ . B2 G2', 'F1 F1 F2^ F1 . F1 E2^ . G1 G1 G2^ . B2^ . G2 E2', 'A1 A1 A2^ A1 . A1 G2^ . A1 A1 A2^ . C3^ . B2 G2', 'F1 F1 F2^ F1 . F1 E2^ . E1 E1 E2^ . G#2^ . E2 B1'],
    lead: ['A4:2 . C5 . E5:2 . D5 C5 . A4 . G4:2 . A4 . .', 'F4:2 . A4 . C5:2 . B4 A4 . G4 . B4:2 . E5 . .', 'A4:2 . C5 . E5:2 . D5 C5 . A4 . G4:2 . A4 . .', 'E5:2 . D5 . C5 . B4 . A4:2 . G#4 . E4:2 . .'],
    brass: ['Am:1 . . Am:1 . . Am:1 . . . . . . . . .', 'F:1 . . F:1 . . G:1 . . . . . . . . .', 'Am:1 . . Am:1 . . Am:1 . . . . . . . . .', 'F:1 . . F:1 . . E:2 . . . . . E7:2 . . .'],
    dr: ['k.h.s.h.k.k.s.hs', 'k.h.s.h.k.k.s.hs', 'k.h.s.h.k.k.s.hs', 'k.s.s.ssk.s.ssss'], pc: ['x...............', '', '', ''] } },
  jazz: { name: 'Cachito y Café', bpm: 92, len: 4, swing: 0.12, ch: {
    tri: ['G2:4 . . . Bb2:4 . . . D3:4 . . . F2:4 . . .', 'C2:4 . . . E2:4 . . . G2:4 . . . Bb2:4 . . .', 'F2:4 . . . A2:4 . . . C3:4 . . . E2:4 . . .', 'D2:4 . . . F#2:4 . . . A2:4 . . . C3:4 . . .'],
    pno: ['Gm7:3 . . . . . Gm7:2 . . . . . . . . .', 'C7:3 . . . . . C7:2 . . . . . . . . .', 'Fmaj7:3 . . . . . Fmaj7:2 . . . . . . . . .', 'D7:3 . . . . . D7:2 . . . . . . . . .'],
    lead: ['. . A4:2 . Bb4 . D5:4 . . . C5 . Bb4:2 . . .', 'A4:6 . . . . . G4 . E4 . . . C4:4 . . .', '. . E4 F4 A4:2 . C5:4 . . . A4 . G4:2 . . .', 'F#4:2 . A4 . C5:2 . D5 . Eb5:4 . . . D5 . . .'],
    dr: ['h..h.h.hh..h.h.h'], pc: ['k.......k.......'] }, vol: { lead: 0.7 } },
  boss: { name: 'Jefecito Time', bpm: 152, len: 4, ch: {
    bass: ['D1 D2^ D1 D1 . D1 C2^ D1 . D1 F2^ . E2^ . C2 A1', 'Bb1 Bb2^ Bb1 Bb1 . Bb1 A2^ . C2 C3^ C2 . E3^ . C3 A2'],
    lead: ['D5:2 . . A4 . D5 . F5:2 . E5 . D5 . C5 A4 .', 'Bb4:3 . . F5:3 . . E5:2 . C5:2 . A4:4 . . . . .', 'D5:2 . . A4 . D5 . F5:2 . G5 . A5 . F5 E5 .', 'Bb5:3 . . A5:3 . . G5:2 . E5:2 . C#5:4 . . . . .'],
    brass: ['Dm:1 . . Dm:1 . . . . Dm:1 . . . . . . .', 'Bb:1 . . Bb:1 . . . . C:1 . . . . . . .'],
    dr: ['kkh.s.hkk.hks.hs', 'kkh.s.hkk.hks.hs', 'kkh.s.hkk.hks.hs', 'k.s.s.ssk.ssssss'], pc: ['x...............', '', '', ''] } },
  gym: { name: 'Nunca te Saltes Leg Day', bpm: 124, len: 4, ch: {
    bass: ['E1 E2^ E1 E2^ E1 E2^ E1 E2^ G1 G2^ G1 G2^ A1 A2^ B1 B2^', 'C2 C3^ C2 C3^ C2 C3^ C2 C3^ D2 D3^ D2 D3^ B1 B2^ B1 B2^'],
    lead: ['E5 . E5 . G5 . E5 . . D5 . B4 . A4 . .', 'C5:2 . E5 . G5:2 . E5 . D5 . F#5 . A5:3 . . .'],
    brass: ['Em:1 . . . . . . . . . Em:1 . Em:1 . . .', 'C:1 . . . . . . . . . D:1 . B7:1 . . .'],
    dr: ['k.o.s.o.k.o.s.oh'], pc: ['c.c.c.c.c.c.c.c.'] } },
};
Object.assign(TRACKS, {
  lipa: { name: 'Senda Lipa Funk', bpm: 94, len: 4, swing: 0.1, ch: {
    bass: ['E1:3 . . E2^ . . G1 A1 . . E1 . D2^ . B1 G1', 'E1:3 . . E2^ . . G1 A1 . A1 C2 . D2^ D#2^ E2^ .', 'A1:3 . . A2^ . . C2 D2 . . A1 . G2^ . E2 D2', 'B1:2 . B2^ . A1:2 . A2^ . G1:2 . G2^ . F#1 F#2^ B1 .'],
    brass: ['', 'E7:1 . . E7:1 . . . . . . . . E7:2 . . .', '', 'B7:2 . . . A7:2 . . . G7:2 . . . F#7:1 . B7:1 .'],
    lead: ['. . . . B4 . D5 . E5:3 . . D5 . B4 . .', '. . . . . . . . G5 . E5 . D5 . B4 .', '. . . . C5 . E5 . A5:3 . . G5 . E5 . .', 'D#5:2 . F#5 . B5:4 . . . A5 . F#5 . D#5 . . .'],
    dr: ['k..ks.h.k.hks.h.', 'k..ks.h.k.hks.h.', 'k..ks.h.k.hks.h.', 'k.k.s.ssk.k.ssss'], pc: ['c..c..c...c.c...'] }, vol: { bass: 1.25 } },
  gaita: { name: 'Gaitas de Plomo', bpm: 118, len: 4, swing: 0.16, ch: {
    bass: ['G1:2 . D2 . G1:2 . D2 . G1 . D2 . G1 . B1 .', 'D2:2 . A1 . D2:2 . A1 . D2 . A1 . D2 . F#1 .', 'C2:2 . G1 . C2:2 . G1 . D2:2 . A1 . D2 . F#2 .', 'G1:2 . D2 . G1:2 . D2 . G1 . B1 . D2 . G1 .'],
    pno: ['G:1 . G:1 G:1 . G:1 G:1 . G:1 . G:1 G:1 . G:1 G:1 .', 'D7:1 . D7:1 D7:1 . D7:1 D7:1 . D7:1 . D7:1 D7:1 . D7:1 D7:1 .', 'C:1 . C:1 C:1 . C:1 C:1 . D7:1 . D7:1 D7:1 . D7:1 D7:1 .', 'G:1 . G:1 G:1 . G:1 G:1 . G:1 . G:1 G:1 . G:1 G:1 .'],
    lead: ['B4 . D5 . G5:2 . F#5 E5 D5:2 . B4 . D5 . .', 'A4 . C5 . F#5:2 . E5 D5 C5:2 . A4 . F#4 . .', 'E5 . G5 . E5 . C5 . F#5 . A5 . F#5 . D5 .', 'G5:3 . . F#5 . D5 . B4:2 . G4:4 . . . . .'],
    dr: ['g.GgG.g.g.GgG.gG'], pc: ['h.hhh.hhh.hhh.hh'], pc2: ['k.....k.....k...'] }, vol: { pno: 1.1 } },
  noche: { name: 'Caracas de Noche', bpm: 82, len: 4, swing: 0.1, ch: {
    tri: ['D2:3 . . A2 . . C3:2 . D2:3 . . F2 . . A2:2 .', 'G1:3 . . D2 . . F2:2 . G1:3 . . B1 . . D2:2 .', 'C2:3 . . G2 . . Bb2:2 . C2:3 . . E2 . . G2:2 .', 'A1:3 . . E2 . . G2:2 . A1:3 . . C#2 . . E2:2 .'],
    pno: ['Dm9:6 . . . . . . . Dm9:4 . . . . . . .', 'G9:6 . . . . . . . G9:4 . . . . . . .', 'Cm9:6 . . . . . . . C9:4 . . . . . . .', 'A7:6 . . . . . . . A7:4 . . . . . . .'],
    lead: ['. . . . F5:4 . . . E5:2 . D5:2 . A4:4 . . .', '. . . . B4:2 . D5:2 . F5:6 . . . . . . .', '. . . . Eb5:4 . . . D5:2 . C5:2 . G4:4 . . .', 'C#5:4 . . . E5:4 . . . G5:6 . . . . . . .'],
    dr: ['k...h...k.k.h...'], pc: ['..r...r...r...r.'] }, vol: { lead: 0.6, pno: 1.3 } },
  trinidad: { name: 'La Santísima Trinidad', bpm: 146, len: 4, ch: {
    bass: ['C2 C3^ C2 C2 G1 G2^ G1 G1 A1 A2^ A1 A1 F1 F2^ G1 G2^', 'C2 C3^ C2 C2 G1 G2^ G1 G1 A1 A2^ A1 A1 F1 F2^ G1 G2^', 'F1 F2^ F1 F1 C2 C3^ C2 C2 D2 D3^ D2 D2 G1 G2^ G1 B1', 'C2 C3^ E2 G2 C3^ G2 E2 C2 G1 G2^ B1 D2 G2^ . G1 .'],
    brass: ['C:2 . . . G:2 . . . Am:2 . . . F:1 . G:1 .', 'C:2 . . . G:2 . . . Am:2 . . . F:1 . G:1 .', 'F:2 . . . C:2 . . . Dm:2 . . . G:2 . . .', 'C:1 . C:1 . C:1 . . . G:1 . G:1 . G7:3 . . .'],
    lead: ['G5:2 . E5 . G5 . C6:3 . . B5 . A5 . G5 .', 'E5:2 . D5 . C5 . D5:3 . . E5 . F5 . D5 .', 'A5:2 . F5 . A5 . C6:3 . . D6 . C6 . B5 .', 'C6:3 . . B5 . G5 . E5 . D5 . C5:4 . . .'],
    dr: ['k.h.s.hkk.h.s.hs', 'k.h.s.hkk.h.s.hs', 'k.h.s.hkk.h.s.hs', 'k.s.s.ssk.s.ssss'], pc: ['x.......c.c.c.c.', '', '', ''] } },
});
// Opening cinematic theme — original: D minor tension ostinato, brass hits, then a lift to F
TRACKS.cine = { name: 'Operación Batata', bpm: 96, len: 4, ch: {
  bass: ['D2 . D2 . D3^ . D2 . C2 . C2 . C3^ . A1 .', 'Bb1 . Bb1 . Bb2^ . Bb1 . A1 . A1 . A2^ . C2 .', 'D2 . D2 . D3^ . D2 . C2 . C2 . C3^ . A1 .', 'G1 . G1 . G2^ . G1 . A1 . A1 . A2^ C#2 E2 A2^'],
  pno: ['Dm:4 . . . . . . . C:4 . . . . . . .', 'Bb:4 . . . . . . . A7:4 . . . . . . .', 'Dm:4 . . . . . . . C:4 . . . . . . .', 'Gm:4 . . . . . . . A7:4 . . . . . . .'],
  lead: ['. . . . . . . . . . . . A4 . D5 .', 'F5:4 . . . E5:2 . D5:2 . C#5:6 . . . . . . .', '. . . . . . . . . . . . A4 . D5 . ', 'G5:3 . . F5 . E5 . D5 . E5:6 . . . . . .'],
  brass: ['Dm:1 . . . . . . . . . . . . . . .', '', 'Dm:1 . . . . . . . . . . . . . . .', 'Gm:1 . . Gm:1 . . A7:2 . . . . . . . . .'],
  dr: ['k.......k..k....', 'k.......k..k....', 'k.......k..k....', 'k...s...k.k.s.ss'], pc: ['....h.......h...'] }, vol: { lead: 0.9, pno: 1.1 } };
const TRACK_ORDER = ['title', 'cine', 'salsa', 'chacao', 'pause', 'combat', 'jazz', 'boss', 'gym', 'lipa', 'gaita', 'noche', 'trinidad'];
// salsa extras: merge cowbell & conga into percussion via extra channels
TRACKS.salsa.ch.pc2 = [TRACKS.salsa.extra.cow]; TRACKS.salsa.ch.pc3 = [TRACKS.salsa.extra.conga];
// patch compile for extra perc channels
// pc2/pc3 treated as drum channels
function isDrumCh(ch) { return ch === 'dr' || ch === 'pc' || ch === 'pc2' || ch === 'pc3'; }

// ===== SFX =====
const SFX = {
  punch(c, t, v, d) { DRUM.k(c, t, 0.6 * v, d); const g = gainEnv(c, d, t, 0.001, 0.5 * v, 0.06, 0.01, t + 0.06); noiseSrc(c, t, 0.08, filt(c, 'lowpass', 2200, 1, g)); },
  kick(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 1 * v, 0.25, 0.01, t + 0.25); const o = osc(c, 'sine', 120, t, g); o.frequency.exponentialRampToValueAtTime(35, t + 0.2); o.start(t); o.stop(t + 0.3); const g2 = gainEnv(c, d, t, 0.001, 0.6 * v, 0.1, 0.01, t + 0.1); noiseSrc(c, t, 0.12, filt(c, 'lowpass', 1500, 1, g2)); },
  slap(c, t, v, d) { const g = gainEnv(c, d, t, 0.0005, 1.2 * v, 0.09, 0.01, t + 0.09); noiseSrc(c, t, 0.12, filt(c, 'highpass', 1200, 0.7, g)); DRUM.k(c, t, 0.5, d); const g2 = gainEnv(c, d, t + 0.02, 0.001, 0.3 * v, 0.3, 0.01, t + 0.35); noiseSrc(c, t + 0.02, 0.4, filt(c, 'bandpass', 3000, 2, g2)); },
  whoosh(c, t, v, d) { const g = gainEnv(c, d, t, 0.03, 0.18 * v, 0.12, 0.01, t + 0.15); const b = filt(c, 'bandpass', 400, 2, g); b.frequency.exponentialRampToValueAtTime(3000, t + 0.15); noiseSrc(c, t, 0.2, b); },
  clang(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.35 * v, 0.6, 0.01, t + 0.7); [523, 1187, 1763, 2410].forEach(f => { const o = osc(c, 'square', f, t, filt(c, 'bandpass', f, 8, g)); o.start(t); o.stop(t + 0.8); }); },
  trombone(c, t, v, d) { [[311, 0], [293, 0.28], [277, 0.56], [262, 0.84]].forEach(([f, dt], i) => { const e = t + dt; const g = gainEnv(c, d, e, 0.02, 0.18 * v, 0.2, 0.7, e + (i === 3 ? 0.7 : 0.24)); const lp = filt(c, 'lowpass', 900, 3, g); const o = osc(c, 'sawtooth', f, e, lp); if (i === 3) { const l = c.createOscillator(); l.frequency.value = 6; const lg = c.createGain(); lg.gain.value = 8; l.connect(lg); lg.connect(o.frequency); l.start(e); l.stop(e + 0.8); } o.start(e); o.stop(e + 0.85); }); },
  jump(c, t, v, d) { const g = gainEnv(c, d, t, 0.002, 0.12 * v, 0.12, 0.01, t + 0.12); const o = osc(c, 'square', 180, t, g); o.frequency.exponentialRampToValueAtTime(520, t + 0.1); o.start(t); o.stop(t + 0.15); },
  land(c, t, v, d) { DRUM.k(c, t, 0.4 * v, d); },
  brk(c, t, v, d) { for (let i = 0; i < 4; i++) { const e = t + i * 0.025; const g = gainEnv(c, d, e, 0.001, 0.4 * v, 0.05, 0.01, e + 0.05); noiseSrc(c, e, 0.07, filt(c, 'bandpass', 800 + Math.random() * 2400, 2, g)); } },
  pickup(c, t, v, d) { [660, 880, 1320].forEach((f, i) => { const e = t + i * 0.05; const g = gainEnv(c, d, e, 0.002, 0.13 * v, 0.06, 0.3, e + 0.06); const o = osc(c, 'square', f, e, g); o.start(e); o.stop(e + 0.12); }); },
  door(c, t, v, d) { [392, 523].forEach((f, i) => { const e = t + i * 0.08; const g = gainEnv(c, d, e, 0.002, 0.12 * v, 0.1, 0.2, e + 0.1); const o = osc(c, 'triangle', f, e, g); o.start(e); o.stop(e + 0.2); }); },
  horn(c, t, v, d) { const g = gainEnv(c, d, t, 0.01, 0.07 * v, 0.05, 0.9, t + 0.35); [370, 466].forEach(f => { const o = osc(c, 'square', f, t, filt(c, 'lowpass', 1500, 1, g)); o.start(t); o.stop(t + 0.42); }); },
  combo(c, t, v, d) { [523, 659, 784, 1047].forEach((f, i) => { const e = t + i * 0.045; const g = gainEnv(c, d, e, 0.002, 0.12 * v, 0.08, 0.2, e + 0.08); const o = osc(c, 'square', f, e, g); o.start(e); o.stop(e + 0.15); }); },
  mission(c, t, v, d) { [[523, 0], [659, 0.12], [784, 0.24], [1047, 0.36], [784, 0.5], [1047, 0.6]].forEach(([f, dt], i) => { const e = t + dt; INST.brass(c, e, [f, f * 1.25], i === 5 ? 0.6 : 0.12, 1.4 * v, false, d); }); },
  secret(c, t, v, d) { INST.brass(c, t, [261, 329, 392, 523, 659], 0.9, 2.2 * v, true, d); DRUM.x(c, t, v, d); DRUM.k(c, t, v, d); const g = gainEnv(c, d, t, 0.001, 0.5 * v, 0.6, 0.01, t + 0.6); const o = osc(c, 'sawtooth', 65, t, filt(c, 'lowpass', 400, 1, g)); o.start(t); o.stop(t + 0.7); },
  thunder(c, t, v, d) { const g = gainEnv(c, d, t, 0.01, 1 * v, 1.8, 0.01, t + 1.8); noiseSrc(c, t, 2, filt(c, 'lowpass', 300, 1, g)); DRUM.k(c, t, v, d); },
  squeak(c, t, v, d) { const g = gainEnv(c, d, t, 0.002, 0.15 * v, 0.12, 0.01, t + 0.12); const o = osc(c, 'sine', 900, t, g); o.frequency.exponentialRampToValueAtTime(2400, t + 0.1); o.start(t); o.stop(t + 0.15); },
  cash(c, t, v, d) { SFX.brk(c, t, 0.4 * v, d); const g = gainEnv(c, d, t + 0.08, 0.001, 0.2 * v, 0.6, 0.01, t + 0.7); [2093, 2637].forEach(f => { const o = osc(c, 'sine', f, t + 0.08, g); o.start(t + 0.08); o.stop(t + 0.8); }); },
  flex(c, t, v, d) { INST.slap(c, t, 41.2, 0.2, 1.3 * v, true, d); INST.slap(c, t + 0.12, 82.4, 0.25, 1.3 * v, true, d); },
  alarm(c, t, v, d) { for (let i = 0; i < 6; i++) { const e = t + i * 0.18; const g = gainEnv(c, d, e, 0.005, 0.06 * v, 0.05, 0.9, e + 0.15); const o = osc(c, 'square', i % 2 ? 1100 : 750, e, g); o.start(e); o.stop(e + 0.2); } },
  blip(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.1 * v, 0.04, 0.01, t + 0.04); const o = osc(c, 'square', 990, t, g); o.start(t); o.stop(t + 0.06); },
  ko(c, t, v, d) { const g = gainEnv(c, d, t, 0.002, 0.15 * v, 0.4, 0.1, t + 0.4); const o = osc(c, 'square', 700, t, g); o.frequency.exponentialRampToValueAtTime(110, t + 0.4); o.start(t); o.stop(t + 0.5); },
  boom(c, t, v, d) { const g = gainEnv(c, d, t, 0.002, 1.1 * v, 0.7, 0.01, t + 0.7); const o = osc(c, 'sine', 90, t, g); o.frequency.exponentialRampToValueAtTime(28, t + 0.6); o.start(t); o.stop(t + 0.8); noiseSrc(c, t, 0.7, filt(c, 'lowpass', 600, 1, gainEnv(c, d, t, 0.002, 0.6 * v, 0.6, 0.01, t + 0.6))); },
  voice(c, t, v, d) { const g = gainEnv(c, d, t, 0.01, 0.12 * v, 0.15, 0.4, t + 0.2); const f1 = filt(c, 'bandpass', 800, 5, g), f2 = filt(c, 'bandpass', 1200, 5, g); const base = 110 + Math.random() * 60; const o = osc(c, 'sawtooth', base, t, f1); o.connect(f2); o.frequency.linearRampToValueAtTime(base * 1.4, t + 0.06); o.frequency.linearRampToValueAtTime(base * 0.8, t + 0.25); o.start(t); o.stop(t + 0.3); },
  bark(c, t, v, d) { SFX.voice(c, t, 1.4 * v, d); },
  ring(c, t, v, d) { for (let r = 0; r < 2; r++) for (let i = 0; i < 14; i++) { const e = t + r * 0.55 + i * 0.028; const g = gainEnv(c, d, e, 0.001, 0.07 * v, 0.02, 0.6, e + 0.024); [1046, 1318].forEach(f => { const o = osc(c, 'square', f + (i % 2) * 40, e, g); o.start(e); o.stop(e + 0.03); }); } },
  phone(c, t, v, d) { const g = gainEnv(c, d, t, 0.001, 0.3 * v, 0.05, 0.01, t + 0.06); noiseSrc(c, t, 0.06, filt(c, 'bandpass', 1800, 3, g)); DRUM.k(c, t + 0.05, 0.3 * v, d); },
  splash(c, t, v, d) { const g = gainEnv(c, d, t, 0.01, 0.3 * v, 0.5, 0.01, t + 0.5); noiseSrc(c, t, 0.6, filt(c, 'bandpass', 1500, 0.6, g)); },
  boing(c, t, v, d) { const g = gainEnv(c, d, t, 0.002, 0.4 * v, 0.35, 0.01, t + 0.4); const o = osc(c, 'sine', 90, t, g); o.frequency.setValueAtTime(90, t); o.frequency.linearRampToValueAtTime(240, t + 0.06); o.frequency.exponentialRampToValueAtTime(70, t + 0.35); const l = c.createOscillator(); l.frequency.value = 22; const lg = c.createGain(); lg.gain.value = 30; l.connect(lg); lg.connect(o.frequency); l.start(t); l.stop(t + 0.4); o.start(t); o.stop(t + 0.42); DRUM.k(c, t, 0.7 * v, d); },
  pat(c, t, v, d) { for (let i = 0; i < 2; i++) { const e = t + i * 0.16; const g = gainEnv(c, d, e, 0.001, 0.35 * v, 0.07, 0.01, e + 0.07); noiseSrc(c, e, 0.08, filt(c, 'lowpass', 900, 1, g)); const g2 = gainEnv(c, d, e, 0.001, 0.4 * v, 0.1, 0.01, e + 0.1); const o = osc(c, 'sine', 110, e, g2); o.frequency.exponentialRampToValueAtTime(70, e + 0.1); o.start(e); o.stop(e + 0.12); } },
  eat(c, t, v, d) { for (let i = 0; i < 3; i++) { const e = t + i * 0.11; const g = gainEnv(c, d, e, 0.001, 0.25 * v, 0.05, 0.01, e + 0.05); noiseSrc(c, e, 0.06, filt(c, 'bandpass', 1400 + i * 300, 2, g)); } },
  bird(c, t, v, d) { for (let i = 0; i < 3; i++) { const e = t + i * 0.09; const g = gainEnv(c, d, e, 0.002, 0.06 * v, 0.06, 0.01, e + 0.06); const o = osc(c, 'sine', 2200, e, g); o.frequency.exponentialRampToValueAtTime(3400, e + 0.05); o.start(e); o.stop(e + 0.08); } },
};
