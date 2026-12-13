/* Gold pen work, ruby seeds and the topi.
   The drawings themselves are in art.js. Nothing here needs changing to edit the invitation. */
(function (root) {
"use strict";

const params = new URLSearchParams(location.search);
const still = params.has("noanim") || matchMedia("(prefers-reduced-motion: reduce)").matches;
const dpr = () => Math.min(root.devicePixelRatio || 1, 2.5);
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

/* gold leaf: never one flat colour */
const LEAF = [[0, "#8b6624"], [.14, "#bb9042"], [.27, "#997230"], [.42, "#c9a55a"], [.56, "#926d2a"], [.72, "#bf984a"], [.86, "#a17a35"], [1, "#b88e43"]];
function gold(ctx, w, h) {
  const g = ctx.createLinearGradient(0, 0, w, h * .9 + w * .25);
  LEAF.forEach(s => g.addColorStop(s[0], s[1]));
  return g;
}

/* one light for the whole page; it wanders a little, and follows the scroll and the tilt of the phone */
const light = { x: -.55, y: -.62, z: .62, sx: 0, sy: 0 };
function moveLight(t) {
  const s = root.scrollY / 260;
  const x = -.42 + Math.sin(s * .9 + t * .00042) * .55 + light.sx, y = -.48 + Math.cos(s * 1.3 + t * .00031) * .42 + light.sy, z = .62;
  const l = Math.hypot(x, y, z); light.x = x / l; light.y = y / l; light.z = z / l;
}
if (root.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission !== "function")
  root.addEventListener("deviceorientation", e => {
    if (e.gamma == null) return;
    light.sx = clamp(e.gamma / 40, -1, 1) * .6; light.sy = clamp((e.beta - 45) / 40, -1, 1) * .5;
  });

/* ---------- unpacking ---------- */
const cache = {};
function pts(a) { const o = []; let x = 0, y = 0; for (let i = 0; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; o.push(x / 4, y / 4); } return o; }
function art(name) {
  if (cache[name]) return cache[name];
  const A = root.ART && root.ART[name]; if (!A) return null;
  const strokes = A.s.map(f => {
    const n = (f.length - 3) / 3, p = new Float32Array(n * 3); let x = 0, y = 0, w = 0;
    for (let i = 0; i < n; i++) { x += f[3 + i * 3]; y += f[4 + i * 3]; w += f[5 + i * 3]; p[i * 3] = x / 4; p[i * 3 + 1] = y / 4; p[i * 3 + 2] = w / 20; }
    return { a: f[0], d: f[1], tone: f[2], p, n };
  });
  let end = 1; strokes.forEach(s => { end = Math.max(end, s.a + s.d); });
  const over = [0, 0, 0, 0];                                         // how far the pen runs past the sheet: left, top, right, bottom
  strokes.forEach(s => { for (let i = 0; i < s.n; i++) { const x = s.p[i * 3], y = s.p[i * 3 + 1], h = s.p[i * 3 + 2] / 2 + 1; [h - x, h - y, x + h - A.w, y + h - A.h].forEach((v, j) => { if (v > over[j]) over[j] = Math.ceil(v); }); } });
  const fruits = A.f.map(f => ({ t: f.t, r: f.r, c: f.c, open: pts(f.o), gems: f.g.map(g => {
    const p = pts(g[0]), t = pts(g[1]), n = p.length / 2, N = []; let cx = 0, cy = 0;
    for (let i = 0; i < n; i++) { cx += p[i * 2] / n; cy += p[i * 2 + 1] / n; }
    for (let i = 0; i < n; i++) { const j = (i + 1) % n, mx = (p[i * 2] + p[j * 2]) / 2 - cx, my = (p[i * 2 + 1] + p[j * 2 + 1]) / 2 - cy, l = Math.hypot(mx, my) || 1, k = Math.hypot(.8, .62); N.push(mx / l * .8 / k, my / l * .8 / k, .62 / k); }
    return { p, t, n, N, cx, cy };
  }) }));
  return cache[name] = { w: A.w, h: A.h, over, strokes, end, fruits };
}

/* ---------- ruby seeds ---------- */
const RUBY = []; { const c0 = [58, 2, 18], c1 = [176, 16, 48], c2 = [255, 138, 158]; for (let i = 0; i < 48; i++) { const k = i / 47, a = k < .62 ? c0 : c1, b = k < .62 ? c1 : c2, f = k < .62 ? k / .62 : (k - .62) / .38; RUBY.push("rgb(" + a.map((v, j) => Math.round(v + (b[j] - v) * f)).join() + ")"); } }
function poly(ctx, p, i0, n) { ctx.moveTo(p[i0], p[i0 + 1]); for (let i = 1; i < n; i++) ctx.lineTo(p[i0 + i * 2], p[i0 + i * 2 + 1]); ctx.closePath(); }
function gem(ctx, g, grow, phase) {
  const L = light; ctx.save();
  if (grow < 1) { ctx.translate(g.cx, g.cy); ctx.scale(grow, grow); ctx.translate(-g.cx, -g.cy); }
  ctx.beginPath(); poly(ctx, g.p, 0, g.n); ctx.fillStyle = "#43031a"; ctx.fill();
  for (let i = 0; i < g.n; i++) {
    const j = (i + 1) % g.n, d = g.N[i * 3] * L.x + g.N[i * 3 + 1] * L.y + g.N[i * 3 + 2] * L.z, k = clamp(.36 + .64 * d + .10 * Math.sin(phase + i * 1.9 + L.x * 5), 0, 1);
    ctx.beginPath(); ctx.moveTo(g.p[i * 2], g.p[i * 2 + 1]); ctx.lineTo(g.p[j * 2], g.p[j * 2 + 1]); ctx.lineTo(g.t[j * 2], g.t[j * 2 + 1]); ctx.lineTo(g.t[i * 2], g.t[i * 2 + 1]); ctx.closePath();
    ctx.fillStyle = RUBY[Math.round(Math.pow(k, 1.45) * 47)]; ctx.fill();
  }
  const f = clamp(.50 + .22 * Math.sin(phase * 1.7 + L.x * 6 + L.y * 4), 0, 1);
  ctx.beginPath(); poly(ctx, g.t, 0, g.n); ctx.fillStyle = RUBY[Math.round((.34 + .34 * f) * 47)]; ctx.fill();
  let tx = 0, ty = 0; for (let i = 0; i < g.n; i++) { tx += g.t[i * 2] / g.n; ty += g.t[i * 2 + 1] / g.n; }
  ctx.beginPath(); const s = .30, ox = L.x * .17, oy = L.y * .17; let R = 0; for (let i = 0; i < g.n; i++) R = Math.max(R, Math.hypot(g.t[i * 2] - tx, g.t[i * 2 + 1] - ty));
  for (let i = 0; i < g.n; i++) { const x = tx + (g.t[i * 2] - tx) * s + ox * R * 2, y = ty + (g.t[i * 2 + 1] - ty) * s + oy * R * 2; i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
  ctx.closePath(); ctx.fillStyle = "rgba(255,214,220," + (.40 + .45 * f).toFixed(2) + ")"; ctx.fill(); ctx.restore();
}

/* ---------- a drawing on the page ---------- */
const plants = [];
class Plant {
  constructor(el) {
    this.el = el; this.A = art(el.dataset.art); if (!this.A) return;
    this.dur = +(el.dataset.dur || 4200); this.lit = Infinity; this.T = 0; this.on = false; this.seen = false; this.born = 0;
    el.style.aspectRatio = this.A.w + "/" + this.A.h;
    this.cv = document.createElement("canvas"); el.appendChild(this.cv); this.ctx = this.cv.getContext("2d");
    const [l, t, r, b] = this.A.over, pc = (v, of) => v / of * 100 + "%"; this.W = this.A.w + l + r; this.H = this.A.h + t + b;
    Object.assign(this.cv.style, { inset: "auto", left: pc(-l, this.A.w), top: pc(-t, this.A.h), width: pc(this.W, this.A.w), height: pc(this.H, this.A.h) });
    this.fr = this.A.fruits.map(f => {
      const c = document.createElement("canvas"), r = f.r * 1.02; c.className = "seeds"; el.appendChild(c);
      c.style.left = (f.c[0] - r) / this.A.w * 100 + "%"; c.style.top = (f.c[1] - r) / this.A.h * 100 + "%"; c.style.width = 2 * r / this.A.w * 100 + "%";
      return { f, c, ctx: c.getContext("2d"), r };
    });
    this.size(); plants.push(this);
  }
  size() {
    const w = this.el.clientWidth; if (!w || w === this.cssW) return; this.cssW = w;
    this.k = w * dpr() / this.A.w; this.cv.width = Math.round(this.W * this.k); this.cv.height = Math.round(this.H * this.k);
    this.fr.forEach(o => { o.c.width = o.c.height = Math.max(2, Math.round(2 * o.r * this.k)); });
    this.reset(); if (this.T) { const t = this.T; this.T = 0; this.paint(t); } this.seeds(performance.now());
  }
  reset() { const c = this.ctx; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, this.cv.width, this.cv.height); c.lineCap = c.lineJoin = "round"; c.strokeStyle = gold(c, this.cv.width, this.cv.height); c.setTransform(1, 0, 0, 1, this.A.over[0] * this.k, this.A.over[1] * this.k); this.i = 0; this.live = []; }
  paint(T) { // draw only what is new since the last call
    const S = this.A.strokes, c = this.ctx, k = this.k, thin = .42 * dpr(); this.T = T;
    while (this.i < S.length && S[this.i].a <= T) this.live.push({ s: S[this.i++], at: 0, x: 0, y: 0 });
    this.live = this.live.filter(o => {
      const s = o.s, p = s.p, f = clamp((T - s.a) / s.d, 0, 1) * (s.n - 1); let i = Math.floor(o.at); if (!o.at) { o.x = p[0]; o.y = p[1]; }
      c.globalAlpha = s.tone === 1 ? .78 : 1;
      while (i < f) {
        const u = Math.min(1, f - i), a = i * 3, b = Math.min(i + 1, s.n - 1) * 3, x = p[a] + (p[b] - p[a]) * u, y = p[a + 1] + (p[b + 1] - p[a + 1]) * u, w = p[a + 2] + (p[b + 2] - p[a + 2]) * (o.at > i ? u : u * .5);
        c.lineWidth = Math.max(thin, w * k); c.beginPath(); c.moveTo(o.x * k, o.y * k); c.lineTo(x * k, y * k); c.stroke(); o.x = x; o.y = y; i++;
      }
      o.at = f; return f < s.n - 1;
    });
    c.globalAlpha = 1;
  }
  seeds(now, fresh) {                                                // fresh: on a new canvas, because a wiped one prints as a white box
    const k = this.k; this.fr.forEach(o => {
      if (fresh) { const n = o.c.cloneNode(); o.c.replaceWith(n); o.c = n; o.ctx = n.getContext("2d"); }
      const c = o.ctx, f = o.f; if (!fresh) { c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, o.c.width, o.c.height); }
      const since = still ? 1e9 : (this.T - f.t) / this.A.end * this.dur; if (since <= 0) return;
      c.setTransform(k, 0, 0, k, -(f.c[0] - o.r) * k, -(f.c[1] - o.r) * k);
      c.globalAlpha = clamp(since / 500, 0, 1); c.beginPath(); poly(c, f.open, 0, f.open.length / 2); c.fillStyle = "#fdf3e1"; c.fill(); c.globalAlpha = 1;
      const age = this.full ? now - this.full + 1e4 : since;
      f.gems.forEach((g, i) => {
        const t = clamp((age - 260 - i * 26) / 420, 0, 1); if (t <= 0) return; const grow = 1 + 2.2 * Math.pow(t - 1, 3) + 1.2 * Math.pow(t - 1, 2);
        if (i < this.lit) gem(c, g, grow, i * 2.4 + now * .0011);
        else { c.beginPath(); poly(c, g.p, 0, g.n); c.fillStyle = "rgba(255,250,238," + t + ")"; c.fill(); c.lineWidth = 1; c.strokeStyle = "rgba(168,128,58," + .55 * t + ")"; c.stroke(); }
      });
    });
  }
  start() { if (this.on) return; this.on = true; this.born = performance.now(); if (still) { this.paint(this.A.end + 1); this.seeds(0); this.full = 1; } else wake(); }
  tick(now) {
    if (!this.on) return false; let busy = false;
    if (this.T < this.A.end) { const u = clamp((now - this.born) / this.dur, 0, 1); this.paint((u < 1 ? 1 - Math.pow(1 - u, 1.35) : 1) * this.A.end + (u === 1 ? 1 : 0)); busy = true; if (u === 1) this.full = now; }
    if (this.fr.length && this.seen) { this.seeds(now); busy = true; }
    return busy;
  }
  finish() { const now = performance.now(); this.on = true; if (this.T < this.A.end) this.paint(this.A.end + 1); this.full = this.full || now - 1e5; this.seeds(now, true); }
  light(n) { this.lit = n; if (this.k) this.seeds(performance.now()); }
}
let raf = 0, last = 0;
function wake() { if (!raf && !still && !document.hidden) raf = requestAnimationFrame(loop); }
function loop(now) {
  raf = 0; let busy = false; const drawing = plants.some(p => p.on && p.T < p.A.end);
  if (now - last > (drawing ? 10.5 : 40)) { last = now; moveLight(now); plants.forEach(p => { if (p.tick(now)) busy = true; }); } else busy = drawing || plants.some(p => p.seen && p.fr.length);
  if (busy) wake();
}
document.addEventListener("visibilitychange", wake);

/* ---------- the topi: crocheted from the middle outwards, a few stitches for each day that passes ---------- */
const ROUNDS = 31, PARTS = 8;                                        // every round has a whole number of stitches in each of the 8 parts, so the pattern closes
function isWhite(k, u, n) {                                          // round, place inside the part (-.5 … .5), stitches per part
  const d = Math.abs(u) * n, e = (.5 - Math.abs(u)) * n, half = Math.abs(Math.abs(u) - .25) * n;   // stitches from the middle, from the seam, from the quarter
  if (k < 3) return k === 1;
  if (k < 16) {                                                      // the eight-pointed star, with a gold heart in every point
    const star = (14.2 - k) * .60, heart = (10.4 - k) * .46;
    if (d < star) return !(k > 3 && d < heart);
    return k > 10 && e + Math.abs(k - 13) * .9 < 1.9;                // a small diamond between the points
  }
  if (k < 20) return k === 16 || k === 18 && d % 2 < 1;
  if (k < 29) { const q = half + Math.abs(k - 24) * .98; return (q > 2.9 && q < 4.25) || q < 1.45; }   // the diamonds of the ribbon
  return k === 29;
}
function topi(el, progress) {
  const cv = el.querySelector("canvas"), w = el.clientWidth; if (!w) return; const D = dpr(), n = Math.round(w * D); cv.width = cv.height = n;
  const c = cv.getContext("2d"), R = n * .455, dr = R / (ROUNDS + .9), TAU = Math.PI * 2; c.translate(n / 2, n / 2);
  const rings = []; let total = 0; for (let k = 0; k < ROUNDS; k++) { const r = (k + .95) * dr, per = k ? Math.max(1, Math.round(TAU * (k + .95) / (1.15 * PARTS))) : .5, m = PARTS * per; rings.push({ r, per, m, from: total }); total += m; }
  c.beginPath(); c.arc(0, 0, R * 1.012, 0, TAU); c.fillStyle = "rgba(170,132,62,.10)"; c.fill();
  const done = Math.round(progress * total); let tip = null;
  const whole = rings.filter(g => g.from + g.m <= done).pop();
  if (whole) { c.save(); c.shadowColor = "rgba(70,40,10,.38)"; c.shadowBlur = n * .022; c.shadowOffsetY = n * .010; c.beginPath(); c.arc(0, 0, whole.r, 0, TAU); c.fillStyle = "#a07a34"; c.fill(); c.restore(); }
  rings.forEach((g, k) => { for (let j = 0; j < g.m; j++) {
    const i = g.from + j, f = (j + (k % 2) * .5) / g.per, a = -Math.PI / 2 + f / PARTS * TAU, u = ((f + .5) % 1 + 1) % 1 - .5, on = i < done, L = TAU * g.r / g.m, rim = k === ROUNDS - 1, wh = !rim && isWhite(k, u, g.per);
    c.save(); c.rotate(a); c.translate(g.r, 0); c.rotate(Math.PI / 2 + .36); const lit = .5 + .5 * Math.cos(a + Math.PI * .75) * g.r / R > .55; c.globalAlpha = on ? 1 : .17;
    c.beginPath(); c.ellipse(0, 0, L * .54, dr * .48, 0, 0, TAU); c.fillStyle = rim ? (j % 4 < 2 ? "#6d0b20" : "#c9a253") : wh ? (lit ? "#fffdf4" : "#f1e9d6") : (lit ? "#c99f4a" : "#ab8136"); c.fill();
    if (on) { c.lineWidth = Math.max(.5, dr * .07); c.strokeStyle = wh ? "rgba(150,118,62,.5)" : "rgba(92,60,14,.6)"; c.stroke(); c.beginPath(); c.ellipse(-L * .10, -dr * .13, L * .30, dr * .13, 0, 0, TAU); c.fillStyle = wh ? "rgba(255,255,255,.9)" : "rgba(255,236,182,.6)"; c.fill(); }
    c.restore(); if (i === done) tip = [g.r * Math.cos(a), g.r * Math.sin(a)];
  } });
  const sh = c.createRadialGradient(-R * .32, -R * .36, R * .08, 0, 0, R * 1.02); sh.addColorStop(0, "rgba(255,250,232,.26)"); sh.addColorStop(.55, "rgba(255,250,232,0)"); sh.addColorStop(1, "rgba(62,34,6,.20)"); c.globalCompositeOperation = "source-atop"; c.beginPath(); c.arc(0, 0, R, 0, TAU); c.fillStyle = sh; c.fill(); c.globalCompositeOperation = "source-over";
  const hook = el.querySelector(".hook"); if (!hook) return;
  if (tip) { hook.style.left = 50 + tip[0] / n * 100 + "%"; hook.style.top = 50 + tip[1] / n * 100 + "%"; hook.removeAttribute("hidden"); } else hook.setAttribute("hidden", "");
}

/* ---------- start everything on the page ---------- */
function plantAll() { document.querySelectorAll("[data-art]").forEach(el => { if (!el.plant) { el.plant = new Plant(el); } }); }
let io = null;
function watch() {
  if (still) { plants.forEach(p => { p.seen = true; p.start(); }); return; }
  io = new IntersectionObserver(es => es.forEach(e => { const p = e.target.plant; p.seen = e.isIntersecting; if (e.isIntersecting) { if (e.intersectionRatio > .12 || e.intersectionRect.height > innerHeight * .25) p.start(); wake(); } }), { threshold: [0, .13, .3] });
  plants.forEach(p => io.observe(p.el));
}
let rz = 0; root.addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(() => { plants.forEach(p => p.size()); root.dispatchEvent(new Event("garden:resize")); wake(); }, 160); });

const finish = () => plants.forEach(p => p.finish());                // everything drawn at once, for printing
root.Garden = { plantAll, watch, topi, finish, still, plants, light };
})(window);
