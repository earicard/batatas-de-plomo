// ===== TOUCH CONTROLS + RESPONSIVE LAYOUT =====
const IS_TOUCH = ('ontouchstart' in window) || (navigator.maxTouchPoints > 0) || (window.matchMedia && matchMedia('(pointer: coarse)').matches);
function touchOn() { const m = G.sv.touch || 'auto'; return m === 'on' || (m === 'auto' && IS_TOUCH); }
function initTouch() {
  const T = document.getElementById('touch');
  T.innerHTML = `<div id="stick"><div id="knob"></div></div>
  <div id="btns">
    <button data-a="special" class="b sp">L<small data-k="t_special"></small></button><button data-a="act" class="b">E<small data-k="t_act"></small></button><button data-a="drop" class="b">Q<small data-k="t_drop"></small></button>
    <button data-a="punch" class="b big">J<small data-k="t_punch"></small></button><button data-a="kick" class="b big">K<small data-k="t_kick"></small></button><button data-a="jump" class="b big">⤒<small data-k="t_jump"></small></button>
  </div>
  <div id="tops"><button data-a="map" class="b sm" data-k="t_map"></button><button data-a="run" class="b sm">⇧</button><button data-a="pause" class="b sm">II</button></div>`;
  relabelTouch();
  T.querySelectorAll('button').forEach(b => {
    const a = b.dataset.a;
    const dn = e => { e.preventDefault(); AU.init(); if (!IN.t[a]) inFire(a); IN.t[a] = true; b.classList.add('on'); try { b.setPointerCapture(e.pointerId); } catch (_) { } };
    const up = e => { e.preventDefault(); IN.t[a] = false; b.classList.remove('on'); };
    b.addEventListener('pointerdown', dn); b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up); b.addEventListener('lostpointercapture', up);
  });
  const st = document.getElementById('stick'), kn = document.getElementById('knob'); let id = null, ox = 0, oy = 0;
  const setDir = (dx, dy) => {
    const dirs = { left: dx < -14, right: dx > 14, up: dy < -14, down: dy > 14 };
    for (const d in dirs) { if (dirs[d] && !IN.t[d]) inFire(d); IN.t[d] = dirs[d]; }
    IN.t.runStick = Math.abs(dx) > 44;
    const m = Math.min(1, 46 / Math.max(1, Math.hypot(dx, dy))); kn.style.transform = `translate(${dx * m}px,${dy * m}px)`;
  };
  st.addEventListener('pointerdown', e => { e.preventDefault(); AU.init(); id = e.pointerId; const r = st.getBoundingClientRect(); ox = r.left + r.width / 2; oy = r.top + r.height / 2; try { st.setPointerCapture(id); } catch (_) { } setDir(e.clientX - ox, e.clientY - oy); });
  st.addEventListener('pointermove', e => { if (e.pointerId !== id) return; e.preventDefault(); setDir(e.clientX - ox, e.clientY - oy); });
  const rel = e => { if (e.pointerId !== id) return; id = null; setDir(0, 0); IN.t.runStick = false; };
  st.addEventListener('pointerup', rel); st.addEventListener('pointercancel', rel);
  document.addEventListener('touchmove', e => e.preventDefault(), { passive: false });
  document.addEventListener('gesturestart', e => e.preventDefault());
  applyTouch();
}
window.relabelTouch = function relabelTouch() { document.querySelectorAll('#touch [data-k]').forEach(el => { el.textContent = T(el.dataset.k); }); };
function applyTouch() { document.body.classList.toggle('touch', touchOn()); resize(); }
function resize() {
  const vw = window.innerWidth, vh = window.innerHeight, t = touchOn(), portrait = vh > vw * 1.1;
  document.body.classList.toggle('portrait', portrait);
  let avH = vh, avW = vw; if (t && portrait) avH = vh - Math.min(260, vh * 0.42);
  let s = Math.min(avW / W, avH / H); if (!t && s >= 2) s = Math.floor(s);
  CV.style.width = Math.floor(W * s) + 'px'; CV.style.height = Math.floor(H * s) + 'px';
  CV.style.top = (t && portrait) ? Math.max(0, Math.floor((avH - H * s) / 2)) + 'px' : Math.floor((vh - H * s) / 2) + 'px';
  CV.style.left = Math.floor((vw - W * s) / 2) + 'px';
}
window.addEventListener('load', boot);
