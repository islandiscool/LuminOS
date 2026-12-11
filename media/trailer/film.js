// LuminOS — cinematic trailer timeline. Deterministic: window.__frame(t) draws the frame at t seconds.
(() => {
const $ = id => document.getElementById(id);
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const sg = (t, a, b) => cl((t - a) / (b - a));
const lerp = (a, b, p) => a + (b - a) * p;
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const eo = x => 1 - Math.pow(1 - x, 3);
const eo5 = x => 1 - Math.pow(1 - x, 5);
const ei = x => x * x * x;
const sine = x => -(Math.cos(Math.PI * x) - 1) / 2;
// damped spring 0→1 (overshoot), for "jelly" UI motion
const spr = (x, k = 9, z = 0.42) => x <= 0 ? 0 : 1 - Math.exp(-z * k * x) * Math.cos(k * Math.sqrt(1 - z * z) * x);
const win = (t, a, b, fi = .4, fo = .4) => sg(t, a, a + fi) * (1 - sg(t, b - fo, b));
const op = (el, v) => { el.style.opacity = v.toFixed(4); };
const tf = (el, v) => { el.style.transform = v; };
// keyframe track: [[t,{k:v}],...] eased between keys
function track(t, keys, ease = eio) {
  if (t <= keys[0][0]) return { ...keys[0][1] };
  for (let i = 0; i < keys.length - 1; i++) {
    const [ta, a] = keys[i], [tb, b] = keys[i + 1];
    if (t <= tb) { const p = ease(sg(t, ta, tb)); const o = {}; for (const k in a) o[k] = lerp(a[k], b[k] ?? a[k], p); return o; }
  }
  return { ...keys[keys.length - 1][1] };
}

// ---------- build dynamic DOM ----------
const DOCK = ['files', 'firefox', 'mail', 'messages', 'calendar', 'photos', 'music', 'notes', 'store', 'terminal', 'vscode', 'spotify', 'settings'];
const dock = $('dock');
DOCK.forEach(n => { const d = document.createElement('div'); d.className = 'd'; d.innerHTML = `<img src="assets/ic/${n}.svg"><i></i>`; dock.appendChild(d); });
const dockEls = [...dock.children];
for (let i = 0; i < 14; i++) { const b = document.createElement('i'); $('iwave').appendChild(b); }
for (let i = 0; i < 26; i++) { const b = document.createElement('i'); $('lwave').appendChild(b); }
for (let i = 0; i < 25; i++) { const k = document.createElement('div'); k.className = 'tk'; k.style.left = (i * 4) + '%'; $('rtl').insertBefore(k, $('rhd')); }
// finale rays (spectrum fan from the spark)
const SPEC = ['#ff5a7a', '#ff9a4d', '#ffd84d', '#6be36b', '#4dc3ff', '#6d6bff', '#b06bff'];
const NS = 'http://www.w3.org/2000/svg';
SPEC.forEach((c, i) => { const p = document.createElementNS(NS, 'path'); p.setAttribute('fill', c); p.setAttribute('opacity', '0.0'); p.style.mixBlendMode = 'screen'; $('rays').appendChild(p); });
const rays = [...$('rays').children];
SPEC.forEach(c => { const b = document.createElement('i'); b.style.background = `linear-gradient(90deg, ${c}, ${c}00)`; $('fbeams').appendChild(b); });
const beams = [...$('fbeams').children];
// wordmark letters
const wm = $('fwm'); const WM = 'LuminOS'; wm.innerHTML = [...WM].map(c => `<span style="display:inline-block">${c}</span>`).join('');
const wmL = [...wm.children];
// grain
const gc = $('grain').getContext('2d'); const gid = gc.createImageData(512, 512);
function grain(seed) {
  let s = (seed * 2654435761) >>> 0; const d = gid.data;
  for (let i = 0; i < d.length; i += 4) { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; const v = (s >>> 0) & 255; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255; }
  gc.putImageData(gid, 0, 0);
}

// ---------- 3D shots ----------
const LIDOPEN = 108;
const S3 = [
  { t0: 0, t1: 10, fov: 22, cam: [[-5.6, 0.5, 4.6, 0, 0.12, 0.25], [-3.1, 0.95, 5.7, 0, 0.25, 0]],
    lid: () => 0, screen: () => ({ type: 'none' }), led: t => 0.25 + 0.55 * sine((Math.sin(t * 1.6) + 1) / 2) * sg(t, 2, 4),
    key: t => 16 * eio(sg(t, 0.8, 7)), rim: t => 70 * eio(sg(t, 0, 4)) },
  { t0: 10, t1: 13.2, fov: 30, cam: [[1.05, 0.13, 2.05, 0, 0.06, 1.1], [0.55, 0.15, 1.8, 0, 0.06, 1.1]],
    lid: t => 1.6 * eio(sg(t, 12.4, 13.2)), screen: () => ({ type: 'none' }), led: t => 0.35 + 0.6 * sine((Math.sin(t * 1.6) + 1) / 2),
    key: () => 10, rim: () => 70, bloom: 1.2 },
  { t0: 13.2, t1: 20.6, fov: 24, cam: [[0, 0.85, 6.6, 0, 0.55, -0.4], [0, 1.45, 4.5, 0, 0.98, -0.95]],
    lid: t => 1.6 + (LIDOPEN - 1.6) * eio(sg(t, 13.3, 18.9)), screen: t => ({ type: 'ignite', p: sg(t, 16.4, 22.2) }),
    led: () => 0.9, kb: t => eio(sg(t, 17.2, 19.5)), key: t => 16 - 8 * sg(t, 15, 19), rim: () => 70, bloom: 1.0 },
  { t0: 20.6, t1: 23.2, fov: 26, cam: [[0, 1.45, 3.6, 0, 1.06, -1.25], [0, 1.15, -0.2, 0, 1.12, -1.43]],
    lid: () => LIDOPEN, screen: t => ({ type: 'ignite', p: sg(t, 16.4, 22.2) }), led: () => 0.9, kb: () => 1, key: () => 8, rim: () => 70, bloom: 1.1 },
  // the close: desktop on screen, lid comes down, camera drifts back into the dark
  { t0: 147, t1: 155.5, fov: 24, cam: [[0, 1.55, 4.0, 0, 0.92, -0.95], [-2.6, 1.15, 6.9, 0, 0.35, 0]],
    lid: t => LIDOPEN * (1 - eio(sg(t, 149.2, 154.2))), screen: t => ({ type: 'desk', p: 1 - eio(sg(t, 150.5, 153.6)) }),
    led: t => 0.9 * sg(t, 154, 154.6), kb: t => 1 - sg(t, 150.5, 153), key: t => 10 * (1 - sg(t, 154, 156)), rim: t => 70 * (1 - 0.6 * sg(t, 154, 156)), bloom: 1.0 },
];
function shot3(t) { for (const s of S3) if (t >= s.t0 && t < s.t1 + (s === S3[3] ? 0 : 0.0001)) return s; return null; }

// ---------- stage camera (the floating screen) ----------
// p = point of the screen to centre, s = scale, rx/ry = tilt (deg), dz depth push
function stageCam(c) {
  const tx = -(c.px - 960) * c.s, ty = -(c.py - 540) * c.s;
  tf($('screen'), `translate(${tx.toFixed(2)}px,${ty.toFixed(2)}px) rotateX(${c.rx.toFixed(3)}deg) rotateY(${c.ry.toFixed(3)}deg) scale(${c.s.toFixed(4)})`);
}
const CAM = [ // the stage camera through acts II–III
  [26.5, { px: 960, py: 540, s: 0.72, rx: 6, ry: -14 }],
  [33.0, { px: 960, py: 540, s: 0.74, rx: 4, ry: -6 }],
  [36.5, { px: 960, py: 540, s: 0.80, rx: 2, ry: 5 }],
  [40.0, { px: 960, py: 540, s: 0.86, rx: 1, ry: 9 }],
  [44.0, { px: 960, py: 480, s: 1.02, rx: 0, ry: 2 }],
  [47.5, { px: 960, py: 540, s: 1.00, rx: 0, ry: 0 }],
  [50.0, { px: 960, py: 540, s: 0.70, rx: 6, ry: -12 }],
  [55.5, { px: 960, py: 600, s: 0.92, rx: 3, ry: -3 }],
  [58.5, { px: 960, py: 990, s: 1.55, rx: 8, ry: 0 }],
  [61.0, { px: 960, py: 540, s: 0.86, rx: 2, ry: 8 }],
  [66.0, { px: 900, py: 520, s: 1.10, rx: 0, ry: 3 }],
  [70.0, { px: 960, py: 300, s: 1.05, rx: 0, ry: 0 }],
  [71.5, { px: 960, py: 90, s: 2.35, rx: 0, ry: 0 }],
  [78.0, { px: 960, py: 95, s: 2.20, rx: 0, ry: -2 }],
  [80.0, { px: 960, py: 540, s: 0.82, rx: 4, ry: -10 }],
  [85.0, { px: 1000, py: 560, s: 0.98, rx: 1, ry: -3 }],
  [89.5, { px: 1150, py: 820, s: 1.35, rx: 0, ry: 0 }],
  [91.0, { px: 960, py: 540, s: 0.80, rx: 3, ry: 9 }],
  [96.0, { px: 960, py: 560, s: 1.12, rx: 0, ry: 2 }],
  [100.5, { px: 960, py: 600, s: 1.18, rx: 0, ry: 0 }],
  [101.5, { px: 960, py: 540, s: 0.84, rx: 3, ry: -9 }],
  [106.0, { px: 960, py: 500, s: 1.20, rx: 0, ry: -2 }],
  [110.5, { px: 960, py: 540, s: 1.10, rx: 0, ry: 0 }],
  [111.5, { px: 1500, py: 260, s: 1.45, rx: 0, ry: 6 }],
  [113.6, { px: 1500, py: 260, s: 1.45, rx: 0, ry: 6 }],
  [116.0, { px: 960, py: 540, s: 0.88, rx: 2, ry: -4 }],
  [119.0, { px: 960, py: 540, s: 0.92, rx: 0, ry: 0 }],
  [120.0, { px: 1100, py: 520, s: 0.80, rx: 3, ry: -10 }],
  [124.0, { px: 900, py: 300, s: 1.30, rx: 0, ry: -2 }],
  [128.5, { px: 900, py: 260, s: 1.38, rx: 0, ry: 0 }],
  [129.5, { px: 960, py: 540, s: 0.84, rx: 4, ry: 10 }],
  [136.5, { px: 960, py: 640, s: 1.02, rx: 0, ry: 0 }],
];
const CAM_OK = t => t >= 26.5 && t < 137;

// ---------- the timeline ----------
let lastT = -1;
window.__frame = function (t) {
  lastT = t;
  const f = Math.round(t * 24);
  grain(f + 1);
  $('grain').style.transform = `translate(${(f * 37) % 100 - 50}px,${(f * 61) % 100 - 50}px)`;
  // letterbox 2.39:1
  const lb = 138; $('lb1').style.height = lb + 'px'; $('lb2').style.height = lb + 'px';

  // ---- ACT I: the machine (3D) ----
  const s3 = (t < 23.2) ? shot3(t) : (t >= 147 && t < 155.5 ? S3[4] : null);
  const gl = $('gl');
  if (s3 && window.LAP) { gl.style.opacity = 1; window.LAP.render(t, s3); } else gl.style.opacity = 0;

  // master fade from black at the open; black between acts
  let blk = 1 - sg(t, 0.4, 3.2);
  blk = Math.max(blk, sg(t, 154.6, 155.5) * (1 - sg(t, 155.6, 156.2)));
  blk = Math.max(blk, sg(t, 174.5, 177));
  op($('blk'), blk);
  // the push into the screen: white flash, then the title card
  op($('flash'), Math.max(sg(t, 22.4, 23.2) * (1 - sg(t, 23.2, 23.9)), 0.85 * sg(t, 136.6, 137) * (1 - sg(t, 137, 137.5))));

  // "Not this one."
  const c1 = win(t, 23.6, 26.6, 0.5, 0.5); op($('c1'), c1);
  tf($('c1').firstElementChild, `scale(${1.08 - 0.08 * eo(sg(t, 23.6, 26.6))})`);
  $('c1').firstElementChild.style.filter = `blur(${(6 * (1 - eo(sg(t, 23.6, 24.6)))).toFixed(2)}px)`;

  // ---- ACT II–III: the stage ----
  const stOn = t >= 26.4 && t < 137.1;
  op($('stage'), stOn ? win(t, 26.4, 137.1, 0.8, 0.01) : 0);
  if (stOn) {
    stageCam(track(t, CAM));
    op($('beams'), 0.6 + 0.4 * Math.sin(t * 0.4));
    tf($('beams'), `rotate(${(Math.sin(t * 0.13) * 6).toFixed(2)}deg)`);
    // depth-of-field rack when the screen floats
    const c = track(t, CAM); op($('dof'), cl((1 - c.s) * 2.2));
  }

  // GRUB 26.5–33
  op($('grub'), win(t, 26.5, 33.2, 0.6, 0.35));
  $('gbar').style.width = (100 * eio(sg(t, 28.5, 32.6))) + '%';
  op($('gsel'), 0.75 + 0.25 * Math.sin(t * 5));
  // Plymouth 33–40
  op($('plym'), win(t, 33.0, 40.4, 0.5, 0.5));
  const pl = $('plym').querySelector('.lg');
  op(pl, eo(sg(t, 33.6, 35.6)));
  tf(pl, `translateY(${(30 * (1 - eo(sg(t, 33.6, 36)))).toFixed(1)}px) scale(${0.94 + 0.06 * eo(sg(t, 33.6, 36.5))})`);
  pl.style.filter = `drop-shadow(0 0 ${(40 + 30 * Math.sin(t * 2.2) * sg(t, 36, 37)).toFixed(0)}px rgba(139,92,246,${(0.55 * sg(t, 35.8, 36.6)).toFixed(2)}))`;
  $('pbar').style.width = (100 * eio(sg(t, 34.5, 39.6))) + '%';

  // Lock 40–50
  op($('lock'), win(t, 40.0, 50.6, 0.6, 0.01));
  tf($('lwp'), `scale(${1.12 - 0.08 * eo(sg(t, 40, 50))}) translateX(${(-20 * sg(t, 40, 50)).toFixed(1)}px)`);
  const dots = $('lock').querySelectorAll('.pw b');
  dots.forEach((d, i) => op(d, sg(t, 43.1 + i * 0.24, 43.16 + i * 0.24)));
  op($('pwh'), 1 - sg(t, 43.0, 43.1));
  const unlock = eio(sg(t, 44.8, 46.2));
  op($('lui'), 1 - unlock); tf($('lui'), `translateY(${(-60 * unlock).toFixed(1)}px)`);
  $('lwp').style.filter = `blur(${(14 * unlock).toFixed(1)}px) brightness(${1 - 0.3 * unlock})`;
  const gr = win(t, 46.0, 49.6, 0.9, 0.9); op($('greet'), gr);
  $('greet').style.filter = `blur(${(10 * (1 - eo(sg(t, 46, 47.2)))).toFixed(1)}px)`;
  tf($('greet'), `scale(${0.96 + 0.06 * sg(t, 46, 49.6)})`);

  // Desktop 50–137
  const dk = t >= 49.6 && t < 137.1; op($('desk'), dk ? sg(t, 49.6, 50.6) : 0);
  if (dk) desktop(t);

  // ---- montage 137–147 ----
  montage(t);
  // ---- finale 155.5–177 ----
  finale(t);

  // light leaks on big moments
  op($('leak'), 0.5 * win(t, 21, 24, 1.2, 1) + 0.35 * win(t, 50, 54, 1, 2) + 0.4 * win(t, 158, 166, 2, 3));
  op($('vig'), 1);
};

function desktop(t) {
  const L = t - 50;
  // wallpaper drift + parallax
  tf($('dwp'), `scale(${1.08 - 0.05 * eo(sg(t, 50, 60))}) translate(${(Math.sin(t * 0.1) * 14).toFixed(1)}px,${(Math.cos(t * 0.08) * 8).toFixed(1)}px)`);
  // top bar slides down
  const tb = eo5(sg(t, 51.0, 52.0)); tf($('top'), `translateY(${(-40 * (1 - tb)).toFixed(1)}px)`); op($('top'), tb);
  // dock rises, icons pop in one by one
  const dr = spr(sg(t, 51.4, 53.4) * 1.6, 7, 0.5);
  tf($('dock'), `translateX(-50%) translateY(${(140 * (1 - dr)).toFixed(1)}px)`);
  // cursor over the dock 55.5–59.5: magnification wave
  const cur = $('cur');
  let cx = -100, cy = -100, cop = 0;
  if (t >= 54.8 && t < 60.5) {
    const p = sine(sg(t, 55.4, 59.6)); cx = lerp(560, 1380, p); cy = 1010 - 6 * Math.sin(p * 9); cop = win(t, 54.8, 60.5, 0.4, 0.4);
  }
  dockEls.forEach((d, i) => {
    const pop = spr(sg(t, 52.0 + i * 0.07, 52.9 + i * 0.07) * 1.4, 10, 0.38);
    const r = d.getBoundingClientRect(); const dc = r.left + r.width / 2;
    // magnification uses screen-space coords; convert cursor (screen coords) into the stage space roughly: we compute in local layout
    const lx = 960 - (DOCK.length * 76) / 2 + i * 76 + 33 + 15;
    const m = cop > 0 ? 1 + 0.62 * Math.exp(-Math.pow((cx - lx) / 95, 2)) * cop : 1;
    tf(d, `scale(${(pop * m).toFixed(4)}) translateY(${(-(m - 1) * 10).toFixed(1)}px)`);
    op(d.querySelector('i'), [0, 1, 2, 8].includes(i) ? sg(t, 53.5, 54) : 0);
  });
  // cursor (stage space)
  let cpos = cursorPath(t); if (cop > 0) { cpos = { x: cx, y: cy, o: cop }; }
  op(cur, cpos.o); tf(cur, `translate(${cpos.x.toFixed(1)}px,${cpos.y.toFixed(1)}px)`);

  // dashboard window opens 56–… as context (light)
  const wd = $('wdash');
  const wdo = win(t, 59.0, 61.2, 0.9, 0.5) ; op(wd, wdo * 0.0);

  // ---- Liquid Glass 60–70 ----
  const g = $('glass'); const go = win(t, 60.6, 70.2, 0.8, 0.6);
  op(g, go); const gs = spr(sg(t, 60.6, 62.4) * 1.5, 8, 0.45);
  tf(g, `translateY(${(60 * (1 - gs)).toFixed(1)}px) scale(${(0.9 + 0.1 * gs).toFixed(4)})`);
  // slider drag 63.2–66.4: 40% → 88%, with a jelly stretch on the knob
  const sp = eio(sg(t, 63.2, 66.2)); const val = lerp(40, 88, sp);
  const vel = Math.abs(eio(sg(t + 0.04, 63.2, 66.2)) - eio(sg(t - 0.04, 63.2, 66.2))) * 12;
  $('gfill').style.width = val + '%'; $('gknob').style.left = val + '%';
  tf($('gknob'), `scaleX(${(1 + vel * 0.9).toFixed(3)}) scaleY(${(1 - vel * 0.35).toFixed(3)})`);
  $('gpct').textContent = Math.round(val) + '%';
  const blur = lerp(8, 30, sp); const clear = eio(sg(t, 67.4, 68.2));
  $('gbd').style.backdropFilter = `blur(${lerp(blur, 3, clear).toFixed(1)}px) saturate(${(1.4 + 0.5 * sp).toFixed(2)}) brightness(${(1.05 + 0.1 * sp).toFixed(2)})`;
  $('gbd').style.background = `rgba(255,255,255,${(lerp(0.10, 0.22, sp) * (1 - 0.6 * clear)).toFixed(3)})`;
  $('sfro').style.background = `rgba(255,255,255,${(0.95 * (1 - clear)).toFixed(2)})`; $('sfro').style.color = clear > .5 ? '#fff' : '#2a2640';
  $('sclr').style.background = `rgba(255,255,255,${(0.95 * clear).toFixed(2)})`; $('sclr').style.color = clear > .5 ? '#2a2640' : '#fff';
  // the panel drifts so you can see the light bend
  g.style.left = (560 + 60 * Math.sin((t - 60) * 0.35)) + 'px';

  // ---- Dynamic Island 70–79.5 ----
  const isl = $('isl'); op(isl, win(t, 70.2, 79.6, 0.3, 0.5));
  // states: pill → music (wide) → timer → call
  const I = track(t, [[70.6, { w: 150, h: 42 }], [71.6, { w: 620, h: 84 }], [74.4, { w: 620, h: 84 }], [75.2, { w: 360, h: 70 }], [76.7, { w: 360, h: 70 }], [77.5, { w: 660, h: 92 }]], x => spr(x * 1.3, 8, 0.5));
  isl.style.width = I.w + 'px'; isl.style.marginLeft = (-I.w / 2) + 'px'; isl.style.height = I.h + 'px'; isl.style.borderRadius = (I.h / 2) + 'px';
  op($('ip1'), win(t, 71.4, 74.7, 0.4, 0.3)); op($('ip2'), win(t, 75.0, 77.0, 0.3, 0.3)); op($('ip3'), win(t, 77.3, 79.6, 0.4, 0.3));
  [...$('iwave').children].forEach((b, i) => { b.style.height = (8 + 26 * Math.abs(Math.sin(t * 7 + i * 0.9) * Math.sin(t * 3.1 + i * 0.4))).toFixed(1) + 'px'; });
  const secs = 299 - Math.floor(sg(t, 75, 77) * 2); $('itime').textContent = `04:${String(secs % 60).padStart(2, '0')}`;

  // ---- Store install 80–90 ----
  const ws = $('wstore'); const wso = win(t, 80.0, 90.4, 0.7, 0.5); op(ws, wso);
  const wsp = spr(sg(t, 80, 81.6) * 1.4, 8, 0.55);
  tf(ws, `translateY(${(50 * (1 - wsp)).toFixed(1)}px) scale(${(0.94 + 0.06 * wsp).toFixed(4)})`);
  const ins = $('inst'); ins.style.left = '1080px'; ins.style.top = '640px';
  const io = win(t, 82.2, 90.4, 0.5, 0.5); op(ins, io);
  tf(ins, `translateY(${(30 * (1 - eo(sg(t, 82.2, 83)))).toFixed(1)}px)`);
  const pr = eio(sg(t, 83.0, 86.4)); ins.querySelector('.ring').style.setProperty('--p', (pr * 100).toFixed(1) + '%');
  const done = t >= 86.5;
  $('iring').style.display = done ? 'none' : 'block'; $('iopen').style.display = done ? 'block' : 'none';
  $('istat').textContent = done ? 'Installed · verified by Luma Guard' : `Installing… ${Math.round(pr * 100)}%`;
  tf($('iopen'), `scale(${done ? spr(sg(t, 86.5, 87.4) * 1.4, 10, 0.4).toFixed(3) : 0})`);
  const sk = $('skip'); sk.style.left = '1080px'; sk.style.top = '780px';
  op(sk, win(t, 87.6, 90.4, 0.4, 0.4)); tf(sk, `translateY(${(30 * (1 - spr(sg(t, 87.6, 88.6) * 1.3, 9, 0.5))).toFixed(1)}px)`);

  // ---- Lumix 90.6–101 ----
  const lx = $('lumix'); op(lx, win(t, 90.6, 101.2, 0.6, 0.5));
  const ls = spr(sg(t, 90.6, 92) * 1.4, 8, 0.5);
  tf(lx, `scale(${(0.86 + 0.14 * ls).toFixed(4)})`);
  const orbP = 1 + 0.06 * Math.sin(t * 3) + 0.1 * win(t, 92, 95, 0.3, 0.3) * Math.sin(t * 11);
  tf($('orb'), `scale(${orbP.toFixed(4)}) rotate(${(t * 40) % 360}deg)`);
  const listening = win(t, 92, 95.2, 0.2, 0.3);
  [...$('lwave').children].forEach((b, i) => { b.style.height = (6 + 50 * listening * Math.abs(Math.sin(t * 9 + i * 0.7) * Math.cos(t * 4 + i * 0.3))).toFixed(1) + 'px'; });
  const Q = 'Why is my laptop running hot?'; const qn = Math.floor(sg(t, 92.2, 94.8) * Q.length);
  $('lq').textContent = Q.slice(0, qn) + (t < 95.2 && t > 92 && (Math.floor(t * 3) % 2 === 0) ? '|' : '');
  op($('la'), eo(sg(t, 95.6, 96.6))); tf($('la'), `translateY(${(16 * (1 - eo(sg(t, 95.6, 96.6)))).toFixed(1)}px)`);
  op($('lbtn'), eo(sg(t, 97.4, 98.2)));

  // ---- Luma Guard 101.4–111 ----
  const gd = $('guard'); op(gd, win(t, 101.4, 111.2, 0.6, 0.5));
  tf(gd, `scale(${(0.9 + 0.1 * spr(sg(t, 101.4, 102.8) * 1.4, 8, 0.5)).toFixed(4)})`);
  const sc = eo(sg(t, 103.2, 106.8)); const score = Math.round(96 * sc);
  $('gscore').textContent = score;
  const col = score < 50 ? '#ff9a3c' : score < 80 ? '#f2c73a' : '#20a464';
  $('gr').style.setProperty('--p', (sc * 96) + '%'); $('gr').style.setProperty('--c', col); $('gscore').style.color = '#17152b';
  [...$('gchecks').children].forEach((c, i) => op(c, eo(sg(t, 104 + i * 0.6, 104.4 + i * 0.6))));
  op($('gverdict'), eo(sg(t, 107.2, 107.8))); tf($('gverdict'), `scale(${(0.9 + 0.1 * spr(sg(t, 107.2, 108) * 1.3, 10, 0.4)).toFixed(3)})`);

  // ---- Dark mode 111.4–119 ----
  const wdl = $('wdash'), wdd = $('wdashd');
  const dshow = win(t, 111.2, 119.4, 0.6, 0.5);
  op(wdl, dshow); op(wdd, dshow);
  op($('cc'), win(t, 111.6, 115.4, 0.4, 0.6)); tf($('cc'), `translateY(${(-20 * (1 - eo(sg(t, 111.6, 112.2)))).toFixed(1)}px)`);
  const tg = eio(sg(t, 112.9, 113.2));
  $('dtg').style.background = `rgba(${Math.round(lerp(255, 109, tg))},${Math.round(lerp(255, 94, tg))},${Math.round(lerp(255, 252, tg))},${lerp(0.25, 1, tg).toFixed(2)})`;
  $('dtk').style.left = lerp(3, 25, tg) + 'px';
  // circular reveal centred on the toggle
  const R = 2400 * ei(sg(t, 113.2, 114.9)) + (t > 113.2 ? 6 : 0);
  const ox = 1823, oy = 244;
  const wpd = $('dwpd'); op(wpd, t > 113.2 && t < 137 ? 1 : 0);
  wpd.style.clipPath = `circle(${R}px at ${ox + 40}px ${oy + 40}px)`;
  wdd.style.clipPath = `circle(${R}px at ${ox - 310}px ${oy - 150}px)`;
  $('top').style.background = `rgba(${Math.round(lerp(22, 8, sg(R, 0, 1700)))},18,40,${lerp(0.5, 0.7, sg(R, 0, 1700))})`;

  // ---- Phone 119.6–129 ----
  const ph = $('phone'); const pho = win(t, 119.6, 129.3, 0.7, 0.5); op(ph, pho);
  tf(ph, `translateX(${(500 * (1 - eo5(sg(t, 119.6, 121.0)))).toFixed(1)}px) rotate(${(8 * (1 - eo5(sg(t, 119.6, 121.0)))).toFixed(2)}deg)`);
  op($('pcall'), win(t, 121.6, 124.2, 0.4, 0.3)); tf($('pcall'), `translateY(${(-40 * (1 - spr(sg(t, 121.6, 122.6) * 1.3, 9, 0.5))).toFixed(1)}px)`);
  op($('pmsg'), win(t, 124.4, 129.3, 0.4, 0.5)); tf($('pmsg'), `translateY(${(-40 * (1 - spr(sg(t, 124.4, 125.4) * 1.3, 9, 0.5))).toFixed(1)}px)`);
  const RP = "Yes! I'll bring dessert."; const rn = Math.floor(sg(t, 125.6, 127.2) * RP.length);
  $('prp').textContent = rn ? RP.slice(0, rn) : 'Reply…'; $('prp').style.color = rn ? '#17152b' : '#9a97b5';
  const fl = sg(t, 127.6, 128.5); const fe = eio(fl);
  $('flyer').style.left = lerp(940, 1530, fe) + 'px'; $('flyer').style.top = (lerp(170, 420, fe) - 140 * Math.sin(Math.PI * fe)) + 'px';
  op($('flyer'), fl > 0 && fl < 1 ? 1 : 0);
  // a bubble lands on the phone
  // ---- Rewind 129.5–137 ----
  const rw = $('rw'); op(rw, win(t, 129.8, 137.1, 0.6, 0.3)); tf(rw, `translateY(${(40 * (1 - eo(sg(t, 129.8, 130.6)))).toFixed(1)}px)`);
  const scrub = eio(sg(t, 131.0, 134.6));
  $('rhd').style.left = (96 - 70 * scrub) + '%';
  const when = scrub < 0.05 ? 'Now' : scrub < 0.35 ? 'Today, 4:52 PM' : scrub < 0.7 ? 'Today, 11:08 AM' : 'Yesterday, 6:14 PM';
  $('rwhen').textContent = when;
  const sv = Math.abs(eio(sg(t + 0.05, 131, 134.6)) - eio(sg(t - 0.05, 131, 134.6)));
  op($('streak'), cl(sv * 14) * win(t, 130.5, 135, 0.2, 0.2));
  tf($('streak'), `translateX(${((t * 900) % 42).toFixed(1)}px)`);
  // windows rewinding past: store, dashboard flash by
  if (t > 130.5 && t < 137) {
    const k = Math.floor(scrub * 7);
    op(ws, k === 2 || k === 5 ? 0.9 : (t > 134.8 ? eo(sg(t, 134.8, 135.6)) : 0));
    op(wdd, k === 1 || k === 4 ? 0.85 : 0); op(wdl, k === 3 || k === 6 ? 0.85 : 0);
    if (t > 134.8) tf(ws, `scale(${(0.96 + 0.04 * spr(sg(t, 134.8, 135.8) * 1.3, 9, 0.5)).toFixed(4)})`);
  }
}

// cursor path for UI interactions (stage coords)
function cursorPath(t) {
  const K = [
    [62.4, { x: 900, y: 700, o: 0 }], [62.8, { x: 860, y: 680, o: 1 }], [63.15, { x: 912, y: 637, o: 1 }],
    [66.2, { x: 1296, y: 637, o: 1 }], [66.8, { x: 1296, y: 637, o: 1 }], [67.3, { x: 820, y: 595, o: 1 }], [68.6, { x: 820, y: 595, o: 1 }], [69.4, { x: 1000, y: 760, o: 0 }],
    [82.0, { x: 1300, y: 900, o: 0 }], [82.4, { x: 1300, y: 900, o: 1 }], [86.8, { x: 1300, y: 900, o: 1 }], [87.3, { x: 1430, y: 685, o: 1 }], [89.8, { x: 1430, y: 685, o: 1 }], [90.2, { x: 1430, y: 685, o: 0 }],
    [111.8, { x: 1300, y: 500, o: 0 }], [112.1, { x: 1300, y: 500, o: 1 }], [112.85, { x: 1820, y: 248, o: 1 }], [115.4, { x: 1820, y: 248, o: 1 }], [115.8, { x: 1820, y: 248, o: 0 }],
    [121.8, { x: 700, y: 400, o: 0 }], [122.0, { x: 700, y: 400, o: 1 }], [123.4, { x: 948, y: 128, o: 1 }], [124.0, { x: 948, y: 128, o: 1 }], [124.3, { x: 948, y: 128, o: 0 }],
    [130.4, { x: 1500, y: 960, o: 0 }], [130.6, { x: 1580, y: 940, o: 1 }], [131.0, { x: 1578, y: 912, o: 1 }], [134.6, { x: 698, y: 912, o: 1 }], [135.6, { x: 698, y: 912, o: 1 }], [136.0, { x: 698, y: 912, o: 0 }],
  ];
  if (t < K[0][0] || t > K[K.length - 1][0]) return { x: -100, y: -100, o: 0 };
  return track(t, K, sine);
}

function montage(t) {
  const M = [
    { a: 137.0, b: 139.4, w: 'PRIVATE.', s: 'No tracking. No ads. No one watching.', img: 'assets/win-sec.png' },
    { a: 139.4, b: 141.8, w: 'FAST.', s: 'Lite mode for older machines.', img: 'assets/win-store.png' },
    { a: 141.8, b: 144.2, w: 'BEAUTIFUL.', s: 'Liquid Glass, everywhere.', img: 'assets/wall2.png' },
    { a: 144.2, b: 147.0, w: 'YOURS.', s: 'Free and open source.', img: 'assets/wall.png' },
  ];
  const on = t >= 137 && t < 147; op($('mont'), on ? 1 : 0); if (!on) return;
  const m = M.find(x => t >= x.a && t < x.b) || M[3];
  const p = sg(t, m.a, m.b);
  $('mpic').style.backgroundImage = `url(${m.img})`;
  tf($('mpic'), `scale(${(1.25 - 0.15 * p).toFixed(4)}) rotate(${(-2 + 4 * p).toFixed(2)}deg)`);
  $('mw').textContent = m.w; $('msm').textContent = m.s;
  const wi = eo5(sg(t, m.a, m.a + 0.35));
  tf($('mw'), `scale(${(1.35 - 0.35 * wi + 0.04 * p).toFixed(4)})`); $('mw').style.letterSpacing = (-8 + 18 * (1 - wi) + 6 * p) + 'px';
  $('mw').style.filter = `blur(${(14 * (1 - wi)).toFixed(1)}px)`;
  op($('mw'), wi * (1 - sg(t, m.b - 0.15, m.b)));
  op($('msm'), eo(sg(t, m.a + 0.35, m.a + 0.8)) * (1 - sg(t, m.b - 0.2, m.b)));
  op($('flash'), Math.max(+$('flash').style.opacity || 0, 0.55 * (1 - sg(t, m.a, m.a + 0.18))));
  if (t > 146.4) op($('mont'), 1 - sg(t, 146.4, 147));
}

function finale(t) {
  const on = t >= 155.5; op($('fin'), on ? 1 : 0); if (!on) return;
  // hands rise from below, the spark ignites between them, light pours out as a spectrum
  const hr = eo5(sg(t, 156.2, 159.4));
  $('pL').setAttribute('transform', `translate(${(-30 * (1 - hr)).toFixed(1)} ${(120 * (1 - hr)).toFixed(1)})`);
  $('pR').setAttribute('transform', `translate(${(30 * (1 - hr)).toFixed(1)} ${(120 * (1 - hr)).toFixed(1)})`);
  $('pL').setAttribute('opacity', hr.toFixed(3)); $('pR').setAttribute('opacity', hr.toFixed(3));
  const ig = sg(t, 158.6, 159.4); const k = 56 * (spr(ig * 1.2, 9, 0.35)) + 3 * Math.sin(t * 2.4) * sg(t, 160, 161);
  $('spk').setAttribute('transform', `translate(256 226) rotate(${(45 * (1 - eo(ig))).toFixed(1)}) scale(${Math.max(0.001, k).toFixed(3)})`);
  $('fgl').setAttribute('opacity', (0.85 * eo(sg(t, 158.8, 160)) + 0.15 * Math.sin(t * 2)).toFixed(3));
  $('fgl').setAttribute('r', (120 + 30 * eo(sg(t, 158.8, 161))).toFixed(1));
  // flash on ignition
  op($('flash'), 0.22 * sg(t, 158.9, 159.1) * (1 - sg(t, 159.1, 159.9)));
  // spectrum fan
  const fan = eo(sg(t, 159.2, 162.5));
  rays.forEach((r, i) => {
    const a0 = -90 + (i - 3) * 13 * fan - 5, a1 = a0 + 10; const len = 900 * fan;
    const p = (a) => [256 + len * Math.cos(a * Math.PI / 180), 226 + len * Math.sin(a * Math.PI / 180)];
    const [x0, y0] = p(a0), [x1, y1] = p(a1);
    r.setAttribute('d', `M256 226 L${x0.toFixed(1)} ${y0.toFixed(1)} L${x1.toFixed(1)} ${y1.toFixed(1)} Z`);
    r.setAttribute('opacity', (0.28 * fan * (1 - 0.6 * sg(t, 164, 168))).toFixed(3));
  });
  $('rays').setAttribute('opacity', '1');
  // horizontal spectrum beams sweeping out behind the wordmark
  beams.forEach((b, i) => {
    const a = (i - 3) * 2.4 * eo(sg(t, 160, 163)) - 180 * (i % 2);
    b.style.transform = `rotate(${a}deg) scaleX(${eo(sg(t, 159.6 + i * 0.05, 162)).toFixed(3)})`;
    op(b, 0.16 * win(t, 159.6, 170, 1.2, 4));
  });
  // wordmark: letters resolve from blur, tracking tightens
  wmL.forEach((s, i) => {
    const p = eo5(sg(t, 161.4 + i * 0.09, 162.6 + i * 0.09));
    op(s, p); s.style.filter = `blur(${(16 * (1 - p)).toFixed(1)}px)`; tf(s, `translateY(${(26 * (1 - p)).toFixed(1)}px)`);
  });
  wm.style.letterSpacing = (0.06 - 0.08 * eo(sg(t, 161.4, 166))).toFixed(4) + 'em';
  op($('ftl'), eo(sg(t, 164.0, 165.4))); tf($('ftl'), `translateY(${(14 * (1 - eo(sg(t, 164, 165.4)))).toFixed(1)}px)`);
  op($('fft'), eo(sg(t, 167.2, 168.6)) * 0.9);
  // slow push on the whole finale
  tf($('fin'), `scale(${(1.04 - 0.04 * eo(sg(t, 155.5, 177))).toFixed(4)})`);
}

window.__ready = () => {
  const imgs = [...document.images];
  return imgs.every(i => i.complete && i.naturalWidth > 0) && document.fonts.status === 'loaded' && window.LAP && window.LAP_ready && window.LAP_ready();
};
window.__DUR = 177;
})();
