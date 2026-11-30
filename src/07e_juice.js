// ===== 07e_juice — optional combat feedback (experimental builds only) =====
// G.juice is on only when manifest.milestone.juice is set (Arcade Transformation Preview 2+); F3 toggles it in game.
// Presentation only: sparks, speed lines, impact rings, dust, render-only recoil, layered impact sound, per-attack hitstop
// and camera shake. Damage, hitboxes, knockback velocities, attack timing and input buffering are untouched.
// Cartoon and non-graphic: stars, rings, puffs and comic words — never blood.
const JUICE = {
  // per attack pose: hitstop (s), shake, extra sound layer [name, vol], comic-word chance, effect kind
  punch: { stop: 0.06, shake: 1.5, snd: ['blip', 0.25], word: 0.12, fx: 'jab' },
  punch2: { stop: 0.09, shake: 2.6, snd: ['punch', 0.45], word: 0.3, fx: 'cross' },
  kick: { stop: 0.1, shake: 3, snd: ['land', 0.7], word: 0.35, fx: 'kick' },
  _: { stop: 0, shake: 0, snd: null, word: 0, fx: 'gen' },
};
// art contact heights above the ground (game px) for the V7 attacks; the effect is placed at min(art height, target's upper body)
const JUICE_CONTACT = { punch: 50, punch2: 52, kick: 43 };
const JUICE_WORDS = ['¡PAF!', '¡PUM!', '¡TAS!', '¡ZAS!', '¡PLAF!', '¡BUM!'];
function juiceOn() { return !!G.juice; }
// called by hitEnt after the normal hit logic (dir = direction the target is pushed)
function juiceHit(e, A, src, dir) {
  if (!juiceOn() || !src || src.kind !== 'ricardo') return;
  const J = JUICE[A.pose] || JUICE._, hh = (e.boss ? 52 : headH(e) - 4), ch = Math.min(JUICE_CONTACT[A.pose] || hh * 0.7, hh * (A.pose === 'kick' ? 0.55 : 0.82));
  const x = e.x - dir * 3, y = e.y, z = e.z + ch;
  e.recoilT = 0.14; e.recoilDir = dir;
  if (J.fx === 'jab' || J.fx === 'cross') {
    const big = J.fx === 'cross';
    spawnPart(x, y, z, { type: 'burst', life: big ? 0.2 : 0.14, sz: big ? 11 : 7, rot: Math.random(), abs: 1 });
    for (let i = 0; i < (big ? 4 : 3); i++) spawnPart(x - dir * rr(6, 14), y, z + rr(-4, 4), { type: 'streak', vx: dir * rr(160, 260), life: rr(0.1, 0.18), sz: ri(5, 10), col: '#ffffff', abs: 1 });
    if (big) for (let i = 0; i < 6; i++) { const a = rr(-0.9, 0.9); spawnPart(x, y, z, { vx: dir * Math.cos(a) * rr(80, 170), vz: Math.sin(a) * rr(80, 170), life: rr(0.18, 0.3), col: pick(['#ffe040', '#ffffff', '#ffb040']), sz: 2, abs: 1, type: 'star' }); }
  } else if (J.fx === 'kick') {
    spawnPart(x, y, z, { type: 'burst', life: 0.22, sz: 12, rot: Math.random(), abs: 1 });
    spawnPart(e.x, e.y, 0, { type: 'oval', life: 0.35, sz: 22 });
    dust(e.x - dir * 4, e.y); dust(e.x + dir * 6, e.y);
    for (let i = 0; i < 5; i++) spawnPart(x, y, z, { type: 'star', vx: dir * rr(40, 150), vz: rr(40, 160), life: rr(0.25, 0.4), col: pick(['#ffe040', '#ffffff']), sz: 2, grav: 1 });
  } else spawnPart(x, y, z, { type: 'burst', life: 0.12, sz: 6, rot: Math.random(), abs: 1 });
  if (J.snd) AU.sfx(J.snd[0], J.snd[1]);
  if (J.word && chance(J.word)) addFloat(e.x + rr(-6, 6), e.y - z - 10, pick(JUICE_WORDS), pick(['#ffe040', '#ff8030', '#40e0ff']), 1);
  if (J.stop) G.juiceFreeze = Math.max(G.juiceFreeze || 0, J.stop);
  if (J.shake) G.juiceShake = Math.max(G.juiceShake || 0, J.shake);
}
// after doHits set the default hitstop/shake: apply the per-attack values (presentation timing only)
function juiceAfterHits() { if (!juiceOn()) return; if (G.juiceFreeze) { G.freeze = G.juiceFreeze; G.juiceFreeze = 0; } if (G.juiceShake) { G.shake = Math.max(G.shake, G.juiceShake); G.juiceShake = 0; } }
// per frame: recoil decay, dust trails behind knocked-back targets
function juiceUpdate(dt) {
  if (!juiceOn() || !G.sc) return;
  for (const e of G.sc.ents) {
    if (e.recoilT > 0) e.recoilT = Math.max(0, e.recoilT - dt);
    if (e.kind !== 'ricardo' && Math.abs(e.vx) > 70 && e.z <= 0.5 && (e.st === 'hurt' || e.st === 'fall' || e.st === 'ko')) { e._dustT = (e._dustT || 0) - dt; if (e._dustT <= 0) { e._dustT = 0.05; spawnPart(e.x - Math.sign(e.vx) * 4, e.y, 1, { vx: -e.vx * 0.15, vz: rr(8, 30), life: 0.35, col: '#d8d0c0', sz: 2 }); } }
  }
}
// render-only recoil offset (px) used by drawEntity
function juiceOffset(e) { return juiceOn() && e.recoilT > 0 ? Math.round(e.recoilDir * 3 * (e.recoilT / 0.14)) : 0; }
// extra particle types (drawParts calls this for unknown types; returns true when drawn)
function juiceDrawPart(q, x, y, a) {
  if (q.type === 'burst') {   // cartoon starburst: radial spikes
    const r = q.sz * (0.6 + q.t / q.life * 0.8), n = 8;
    g.fillStyle = `rgba(255,240,140,${a})`;
    for (let i = 0; i < n; i++) { const an = (i / n + (q.rot || 0)) * Math.PI * 2, len = i % 2 ? r * 0.55 : r; for (let s = 2; s < len; s += 1) g.fillRect(Math.round(x + Math.cos(an) * s), Math.round(y + Math.sin(an) * s), 1, 1); }
    g.fillStyle = `rgba(255,255,255,${a})`; g.fillRect(x - 2, y - 2, 5, 5); return true;
  }
  if (q.type === 'streak') { g.fillStyle = `rgba(255,255,255,${a * 0.9})`; g.fillRect(Math.round(x - (q.vx > 0 ? q.sz : 0)), y, q.sz, 1); return true; }
  if (q.type === 'star') { g.fillStyle = q.col; g.fillRect(x, y - 1, 1, 3); g.fillRect(x - 1, y, 3, 1); return true; }
  if (q.type === 'oval') { const r = q.sz * (0.4 + q.t / q.life); g.fillStyle = `rgba(255,250,220,${a * 0.8})`; for (let i = 0; i < 36; i++) { const an = i / 36 * Math.PI * 2; g.fillRect(Math.round(x + Math.cos(an) * r), Math.round(q.y + Math.sin(an) * r * 0.25), 2, 1); } return true; }
  return false;
}
window.addEventListener('keydown', ev => {
  if (ev.code === 'F3' && AM().milestone && G.mode === 'play') { G.juice = !G.juice; announce(tr('EFECTOS DE GOLPE|HIT EFFECTS') + ': ' + (G.juice ? 'ON' : 'OFF'), '#ffe040'); ev.preventDefault(); }
});
