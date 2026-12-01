// ===== V2 additions: boss rivalry lines, achievements, systems =====
BOSSES.temu.lines.push('¡Tú tienes como cuarenta por ciento de grasa corporal!|You must be forty percent body fat!', '¡Mi coach dice que la barriga es debilidad!|My coach says a belly is weakness!', '¡Seis cuadritos, Ricardo! ¡SEIS!|Six-pack, Ricardo! SIX!');
BOSSES.temu.intro.push(['b', '¡Y además tienes barriga! ¡Tú tienes como cuarenta por ciento de grasa corporal!|And you have a belly! You must be forty percent body fat!'], ['r', 'Y tú tienes dos por ciento de pierna.|And you\'re two percent leg.']);
BOSSES.jefecito.lines.push('¡Con esa barriga no me vas a alcanzar!|You won\'t catch me with that belly!', '¡Ríndete, gordito!|Give up, chubby!');
Object.assign(ACH, {
  lipa: 'La Lipa También Pega|The Belly Hits Too', barriga: 'Barriga de Plomo|Lead Belly', trinidad: 'La Santísima Trinidad|The Holy Trinity', volumen: 'Volumen Permanente|Permanent Bulk',
  blindaje: 'Blindaje Cervecero|Beer-Belly Armor', incognito: 'Abdominales en Modo Incógnito|Abs in Incognito Mode', polar: 'Una Polar Más|One More Polar', gimnasio: 'El Gimnasio No Estaba Preparado|The Gym Wasn\'t Ready',
  gravedad: 'Gravedad Propia|Its Own Gravity', nutri: 'El Terror de los Nutricionistas|Terror of Nutritionists', definicion: 'Definición Pendiente|Cut Pending', sendalipa: 'Senda Lipa|What a Belly',
  natural: '100% Natural, Presuntamente|100% Natural, Allegedly', cardio: 'Cero Cardio, Cero Daño|Zero Cardio, Zero Damage', metroviaje: 'Usuario Frecuente del Metro|Frequent Metro Rider',
});
function qi(prefix) { const i = QA.findIndex(q => q[0].startsWith(prefix)); return i < 0 ? 0 : i; }
function portraitEx() { const p = G.p; if (!p) return 'smirk'; if (p.jigT > 0) return 'sad'; if (G.combo >= 5 || p.react === 'laugh' || p.react === 'pat') return 'laugh'; if (p.st === 'atk' && p.atk && p.atk.A && (p.atk.A.big || p.atk.A.ult)) return 'shout'; if (G.boss || p.st === 'atk') return 'serious'; if (G.foodBuff > 0) return 'hungry'; if (p.react === 'yawn') return 'yawn'; return 'smirk'; }
function drawImpact(im) {
  const x = Math.round(im.x - G.camX), y = Math.round(im.y), k = im.t / 0.18, r = 8 + k * 16;
  for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 + 0.3, rr2 = i % 2 ? r * 0.55 : r; for (let d = 4; d < rr2; d += 1.5) P(g, x + Math.cos(a) * d, y + Math.sin(a) * d * 0.8, 2, 2, d > rr2 * 0.6 ? '#ff9020' : '#fff4a0'); }
  P(g, x - 4, y - 4, 9, 9, '#ffffff');
}
// ---- versioned save of the live world (v3; reads v2) ----
const MD_KEYS = ['remaining', 'bossHp', 'bossPhase', 'amb', 'got', 'wave', 'cakeHp', 'started', 'timer'];
function saveWorld() {
  if (!G.p || (G.mode !== 'play' && G.mode !== 'pause' && G.mode !== 'map') || !G.sc) return;
  let m = null;
  if (G.mission && curStep()) { const md = {}; for (const k of MD_KEYS) if (G.mission.d[k] != null) md[k] = G.mission.d[k]; m = { id: G.mission.id, step: G.mission.step, d: md }; }
  const scenes = {};
  for (const id in G.scenes) { const sc = G.scenes[id]; scenes[id] = { broken: sc.brokenSids || [], picks: sc.picks.filter(pk => !pk.id.startsWith('f_') || pk.keep).map(pk => ({ id: pk.id, x: Math.round(pk.x), y: Math.round(pk.y), dur: pk.dur })) }; }
  G.sv.world = { v: 3, sc: G.sc.id, x: Math.round(G.p.x), y: Math.round(G.p.y), weapon: G.p.weapon, wdur: G.p.wdur, mission: m, coffee: G.carry ? Math.round(G.carry.coffee) : null, day: G.day, score: G.score, meter: Math.round(G.meter), best: G.bestCombo, stats: G.stats, cachito: G.cachitoFound || 0, brave: G.braveDone || 0, scenes };
  saveGame();
}
function loadWorld() {
  const w = G.sv.world; if (!w || (w.v !== 2 && w.v !== 3)) return false;
  try {
    if (w.scenes) for (const id in w.scenes) { if (id !== 'street' && id !== 'castellana' && !INTERIORS[id]) continue; const sc = scene(id), st = w.scenes[id]; sc.brokenSids = st.broken.slice(); sc.props = sc.props.filter(pr => !st.broken.includes(pr.sid)); sc.picks = st.picks.map(pk => ({ id: pk.id, x: pk.x, y: pk.y, z: 0, vz: 0, t: 0, dur: pk.dur })).filter(pk => WEAPONS[pk.id] || /^[fcm]_/.test(pk.id)); }
    const sid = (w.sc === 'street' || w.sc === 'castellana' || INTERIORS[w.sc]) ? w.sc : 'street';
    G.sc = scene(sid); G.p.x = clamp(w.x || 3440, 10, G.sc.w - 10); G.p.y = clamp(w.y || 160, G.sc.top, G.sc.bot);
    G.camX = clamp(G.p.x - W / 2, 0, G.sc.w - W);
    if (w.weapon && WEAPONS[w.weapon]) { G.p.weapon = w.weapon; G.p.wdur = w.wdur || WEAPONS[w.weapon].dur; }
    G.day = w.day != null ? w.day : G.day; G.score = w.score || 0; G.meter = w.meter != null ? w.meter : 40; G.bestCombo = w.best || 0; G.cachitoFound = w.cachito || 0; G.braveDone = w.brave || 0;
    if (w.stats) Object.assign(G.stats, w.stats);
    if (w.mission && MISSIONS[w.mission.id] && !G.sv.missions[w.mission.id] && MISSIONS[w.mission.id].steps[w.mission.step]) {
      G.mission = { id: w.mission.id, step: w.mission.step, d: {} }; const st = curStep();
      beginStepV3(st, G.mission.d); const t0 = G.mission.d.timer; Object.assign(G.mission.d, w.mission.d || {}); G.mission.d.started = 0;
      // timed steps resume with the exact saved remaining time; an expired clock (<= 0) stays expired (the step fails as it
      // would have); missing / invalid data falls back to the step's own start value (or none, for boss timers not yet running)
      const tv = G.mission.d.timer; if (typeof tv !== 'number' || !isFinite(tv)) { if (t0 != null) G.mission.d.timer = t0; else delete G.mission.d.timer; }
      if (st.k === 'carry') G.carry = { coffee: w.coffee != null ? w.coffee : 100 };
      else if (st.k === 'find') beginStep();
      else if (st.k === 'collect' && !Object.values(G.scenes).some(sc => sc.picks.some(pk => pk.id === st.item))) dropItem(st.item, G.p.x + 20, G.p.y);
    }
    if (!G.sc.outdoor || sid === 'castellana') { G.distName = G.sc.name; G.distT = 2.5; }
    return true;
  } catch (e) { console.warn('save restore failed', e); G.mission = null; G.carry = null; return false; }
}
