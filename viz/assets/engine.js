/* Study Lab 3D engine: a small orthographic 3D renderer on <canvas>,
   a player for system design scenes, and a player for DSA traces. No dependencies. */
(function () {
  "use strict";
  const V = (window.Viz = window.Viz || {});

  // ---------- colors ----------
  const TONES = {
    base: ["#17204d", "#7d93ff"], ok: ["#0f3b33", "#38d39f"], down: ["#46121c", "#ff5d6c"],
    hot: ["#4a3311", "#ffb347"], new: ["#0f3550", "#5cc8ff"], dim: ["#141a33", "#3a4579"],
    purple: ["#2c1f5c", "#b79bff"], amber: ["#43320f", "#ffc65c"], teal: ["#0f3a3c", "#4fe0d2"],
    pink: ["#4a1636", "#ff7ac6"], cloud: ["#1a2350", "#9fb0ff"], gray: ["#1c2036", "#8a96c9"],
    sel: ["#1d3bb8", "#c9d2ff"], water: ["#0e2a4a", "#3f7fd6"], land: ["#1f3d23", "#69d36f"]
  };
  V.TONES = TONES;
  function hex(h) { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
  function shade(h, f, a) { const [r, g, b] = hex(h); return `rgba(${Math.min(255, r * f) | 0},${Math.min(255, g * f) | 0},${Math.min(255, b * f) | 0},${a == null ? 1 : a})`; }

  // ---------- renderer ----------
  class Scene {
    constructor(canvas, yaw) {
      this.c = canvas; this.ctx = canvas.getContext("2d");
      this.defYaw = yaw == null ? -0.78 : yaw; this.yaw = this.defYaw; this.pitch = 0.62; this.zoom = 1; this.panY = 0;
      this.model = { prims: [], lines: [], texts: [], zones: [], packets: [] };
      this.bounds = [0, 0, 4, 4, 2];
      this._bind(); this.resize();
      window.addEventListener("resize", () => this.resize());
    }
    _bind() {
      let drag = null, pinch = null;
      const pts = new Map();
      this.c.addEventListener("pointerdown", (e) => { this.c.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); drag = [e.clientX, e.clientY, this.yaw, this.pitch]; this.c.style.cursor = "grabbing"; });
      this.c.addEventListener("pointermove", (e) => {
        if (!pts.has(e.pointerId)) return;
        pts.set(e.pointerId, [e.clientX, e.clientY]);
        if (pts.size === 2) {
          const [a, b] = [...pts.values()]; const d = Math.hypot(a[0] - b[0], a[1] - b[1]);
          if (pinch) this.zoom = Math.max(0.4, Math.min(3, pinch[1] * d / pinch[0])); else pinch = [d, this.zoom];
          return;
        }
        if (drag) { this.yaw = drag[2] + (e.clientX - drag[0]) * 0.008; this.pitch = Math.max(0.2, Math.min(1.35, drag[3] + (e.clientY - drag[1]) * 0.006)); }
      });
      const up = (e) => { pts.delete(e.pointerId); if (pts.size < 2) pinch = null; if (!pts.size) { drag = null; this.c.style.cursor = "grab"; } };
      this.c.addEventListener("pointerup", up); this.c.addEventListener("pointercancel", up);
      this.c.addEventListener("wheel", (e) => { e.preventDefault(); this.zoom = Math.max(0.4, Math.min(3, this.zoom * (e.deltaY < 0 ? 1.1 : 0.9))); }, { passive: false });
      this.c.addEventListener("dblclick", () => { this.yaw = this.defYaw; this.pitch = 0.62; this.zoom = 1; });
    }
    resize() {
      const r = this.c.getBoundingClientRect(), d = window.devicePixelRatio || 1;
      this.W = r.width; this.H = r.height; this.c.width = r.width * d; this.c.height = r.height * d;
      this.ctx.setTransform(d, 0, 0, d, 0, 0);
    }
    setModel(m, bounds) { this.model = Object.assign({ prims: [], lines: [], texts: [], zones: [], packets: [] }, m); if (bounds) this.bounds = bounds; }
    _fit() {
      const key = [this.yaw, this.pitch, this.W, this.H, this.zoom, this.bounds.join(",")].join("|");
      if (this._fitKey === key) return this._fitVal;
      const [x0, y0, x1, y1, zmax] = this.bounds, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
      const cs = Math.cos(this.yaw), sn = Math.sin(this.yaw), sp = Math.sin(this.pitch), cp = Math.cos(this.pitch);
      let a = Infinity, b = -Infinity, c = Infinity, d = -Infinity;
      for (const [x, y] of [[x0 - 0.9, y0 - 0.9], [x1 + 0.9, y0 - 0.9], [x0 - 0.9, y1 + 0.9], [x1 + 0.9, y1 + 0.9]])
        for (const z of [0, zmax + 1.2]) {
          const dx = x - cx, dy = y - cy, xr = dx * cs - dy * sn, yr = dx * sn + dy * cs, sy = yr * sp - z * cp;
          a = Math.min(a, xr); b = Math.max(b, xr); c = Math.min(c, sy); d = Math.max(d, sy);
        }
      const S = Math.min((this.W - 24) / (b - a), (this.H - 56) / (d - c)) * this.zoom;
      this._fitKey = key; this._fitVal = [S, cx, cy, -(a + b) / 2 * S, -(c + d) / 2 * S + 14];
      return this._fitVal;
    }
    P(x, y, z) {
      const [S, cx, cy, ox, oy] = this._fit();
      const dx = x - cx, dy = y - cy, cs = Math.cos(this.yaw), sn = Math.sin(this.yaw);
      const xr = dx * cs - dy * sn, yr = dx * sn + dy * cs, sp = Math.sin(this.pitch), cp = Math.cos(this.pitch);
      return [this.W / 2 + xr * S + ox, this.H / 2 + (yr * sp - z * cp) * S + oy + this.panY, yr * cp + z * sp, S];
    }
    _nview(nx, ny, nz) { const cs = Math.cos(this.yaw), sn = Math.sin(this.yaw); const xr = nx * cs - ny * sn, yr = nx * sn + ny * cs; return [xr, yr * Math.cos(this.pitch) + nz * Math.sin(this.pitch)]; }
    _faces(p, out) {
      const tone = TONES[p.tone] || TONES.base, alpha = p.alpha == null ? 1 : p.alpha;
      const add = (pts3, n) => {
        const [nxr, vis] = this._nview(n[0], n[1], n[2]); if (vis <= 0.001) return;
        const pr = pts3.map((q) => this.P(q[0], q[1], q[2]));
        const depth = pr.reduce((s, q) => s + q[2], 0) / pr.length;
        const f = n[2] > 0.5 ? 1.25 : 0.7 + 0.35 * nxr;
        out.push({ pts: pr, depth, fill: shade(tone[0], f, 0.92 * alpha), stroke: shade(tone[1], n[2] > 0.5 ? 1 : 0.8, alpha), glow: p.glow });
      };
      if (p.kind === "box") {
        const x0 = p.x - p.w / 2, x1 = p.x + p.w / 2, y0 = p.y - p.d / 2, y1 = p.y + p.d / 2, z0 = p.z, z1 = p.z + p.h;
        add([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], [0, 0, 1]);
        add([[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]], [0, 1, 0]);
        add([[x0, y0, z0], [x0, y0, z1], [x1, y0, z1], [x1, y0, z0]], [0, -1, 0]);
        add([[x1, y0, z0], [x1, y0, z1], [x1, y1, z1], [x1, y1, z0]], [1, 0, 0]);
        add([[x0, y0, z0], [x0, y1, z0], [x0, y1, z1], [x0, y0, z1]], [-1, 0, 0]);
      } else if (p.kind === "prism") {
        const n = p.n || 12, top = [], z0 = p.z, z1 = p.z + p.h;
        for (let i = 0; i < n; i++) {
          const a0 = (i / n) * Math.PI * 2, a1 = ((i + 1) / n) * Math.PI * 2, am = (a0 + a1) / 2;
          top.push([p.x + Math.cos(a0) * p.r, p.y + Math.sin(a0) * p.r, z1]);
          add([[p.x + Math.cos(a0) * p.r, p.y + Math.sin(a0) * p.r, z0], [p.x + Math.cos(a1) * p.r, p.y + Math.sin(a1) * p.r, z0],
               [p.x + Math.cos(a1) * p.r, p.y + Math.sin(a1) * p.r, z1], [p.x + Math.cos(a0) * p.r, p.y + Math.sin(a0) * p.r, z1]], [Math.cos(am), Math.sin(am), 0]);
        }
        add(top, [0, 0, 1]);
      }
    }
    draw(t) {
      const g = this.ctx, m = this.model; g.clearRect(0, 0, this.W, this.H);
      // ground grid
      const [x0, y0, x1, y1] = this.bounds;
      g.lineWidth = 1; g.strokeStyle = "rgba(79,107,255,0.10)";
      for (let x = Math.floor(x0 - 2); x <= x1 + 2; x++) { const a = this.P(x, y0 - 2, 0), b = this.P(x, y1 + 2, 0); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
      for (let y = Math.floor(y0 - 2); y <= y1 + 2; y++) { const a = this.P(x0 - 2, y, 0), b = this.P(x1 + 2, y, 0); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
      // zones
      for (const z of m.zones) {
        const c = [[z.x0, z.y0], [z.x1, z.y0], [z.x1, z.y1], [z.x0, z.y1]].map((q) => this.P(q[0], q[1], 0.01));
        const tone = TONES[z.tone] || TONES.gray;
        g.beginPath(); c.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath();
        g.fillStyle = shade(tone[0], 1, 0.35); g.fill(); g.setLineDash([6, 5]); g.strokeStyle = shade(tone[1], 1, 0.8); g.stroke(); g.setLineDash([]);
        const l = this.P(z.x0 + 0.15, z.y0 + 0.15, 0.02); this._text(z.label, l[0] + 4, l[1] - 4, 11, tone[1], "left", true);
      }
      // ground lines (links)
      for (const ln of m.lines.filter((l) => !l.air)) this._line(ln, t);
      // solids
      const faces = []; for (const p of m.prims) this._faces(p, faces);
      faces.sort((a, b) => a.depth - b.depth);
      for (const f of faces) {
        g.beginPath(); f.pts.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath();
        g.fillStyle = f.fill; g.fill(); g.lineWidth = 1.2; g.strokeStyle = f.stroke;
        if (f.glow) { g.shadowColor = f.stroke; g.shadowBlur = 12; }
        g.stroke(); g.shadowBlur = 0;
      }
      for (const ln of m.lines.filter((l) => l.air)) this._line(ln, t);
      // texts
      for (const tx of m.texts) {
        const p = this.P(tx.x, tx.y, tx.z);
        if (tx.chip) this._chip(tx.text, p[0], p[1], tx.tone, tx.sub);
        else this._text(tx.text, p[0] + (tx.dx || 0), p[1] + (tx.dy || 0), tx.size || 12, tx.color || "#c9d2ff", tx.align || "center", tx.bold, tx.sub);
      }
      // packets
      for (const pk of m.packets) {
        const a = pk.a, b = pk.b, k = pk.k, z = 0.7 + Math.sin(Math.PI * k) * 0.6;
        const p = this.P(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, z);
        const tone = TONES[pk.tone] || TONES.new;
        g.beginPath(); g.arc(p[0], p[1], 6, 0, Math.PI * 2); g.fillStyle = tone[1]; g.shadowColor = tone[1]; g.shadowBlur = 16; g.fill(); g.shadowBlur = 0;
        if (pk.label) this._chip(pk.label, p[0], p[1] - 16, pk.tone || "new");
      }
    }
    _line(ln, t) {
      const g = this.ctx, a = this.P(ln.a[0], ln.a[1], ln.a[2] || 0.03), b = this.P(ln.b[0], ln.b[1], ln.b[2] || 0.03);
      const tone = TONES[ln.tone] || TONES.base;
      g.lineWidth = ln.w || 1.4; g.strokeStyle = shade(tone[1], 1, ln.alpha == null ? 0.75 : ln.alpha);
      if (ln.dash !== false) { g.setLineDash([6, 6]); g.lineDashOffset = -((t || 0) / 40) % 12; }
      g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); g.setLineDash([]);
      if (ln.arrow) {
        const ang = Math.atan2(b[1] - a[1], b[0] - a[0]), L = 9, bx = b[0] - Math.cos(ang) * (ln.inset || 0), by = b[1] - Math.sin(ang) * (ln.inset || 0);
        g.beginPath(); g.moveTo(bx, by); g.lineTo(bx - L * Math.cos(ang - 0.4), by - L * Math.sin(ang - 0.4)); g.lineTo(bx - L * Math.cos(ang + 0.4), by - L * Math.sin(ang + 0.4)); g.closePath();
        g.fillStyle = shade(tone[1], 1, 0.95); g.fill();
      }
      if (ln.label) { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; this._text(ln.label, m[0], m[1] - 6, 10.5, tone[1], "center"); }
    }
    _text(s, x, y, size, color, align, bold, sub) {
      const g = this.ctx; g.font = `${bold ? "700 " : ""}${size}px "JetBrains Mono",Menlo,monospace`; g.textAlign = align || "center"; g.textBaseline = "alphabetic";
      g.fillStyle = "rgba(11,16,32,0.75)"; const w = g.measureText(s).width; const ox = align === "left" ? 0 : align === "right" ? -w : -w / 2;
      g.fillRect(x + ox - 3, y - size, w + 6, size + 4 + (sub ? size + 2 : 0));
      g.fillStyle = color; g.fillText(s, x, y);
      if (sub) { g.font = `${size - 1}px "JetBrains Mono",Menlo,monospace`; g.fillStyle = "#8a96c9"; g.fillText(sub, x, y + size + 1); }
    }
    _chip(s, x, y, toneName, sub) {
      const g = this.ctx, tone = TONES[toneName] || TONES.sel; g.font = '700 11px "JetBrains Mono",Menlo,monospace';
      const w = Math.max(g.measureText(s).width, sub ? (g.font = '10.5px "JetBrains Mono",Menlo,monospace', g.measureText(sub).width) : 0) + 14;
      const h = sub ? 32 : 18; g.fillStyle = shade(tone[0], 1.4, 0.95); g.strokeStyle = tone[1]; g.lineWidth = 1;
      g.fillRect(x - w / 2, y - h, w, h); g.strokeRect(x - w / 2, y - h, w, h);
      g.textAlign = "center"; g.fillStyle = "#ffffff"; g.font = '700 11px "JetBrains Mono",Menlo,monospace'; g.fillText(s, x, y - h + 13);
      if (sub) { g.font = '10.5px "JetBrains Mono",Menlo,monospace'; g.fillStyle = "#c9d2ff"; g.fillText(sub, x, y - 6); }
    }
  }
  V.Scene = Scene;

  // ---------- design node shapes ----------
  const B = (x, y, z, w, d, h, tone, o) => Object.assign({ kind: "box", x, y, z, w, d, h, tone }, o);
  const C = (x, y, z, r, h, tone, o) => Object.assign({ kind: "prism", x, y, z, r, h, tone }, o);
  const SHAPES = {
    client: (x, y, t) => [B(x, y, 0, 1.3, 0.9, 0.08, t), B(x, y - 0.42, 0.08, 1.3, 0.06, 0.85, t)],
    user: (x, y, t) => [C(x, y, 0, 0.28, 0.6, t), B(x, y, 0.65, 0.32, 0.32, 0.32, t)],
    server: (x, y, t) => [B(x, y, 0, 1, 1, 0.26, t), B(x, y, 0.32, 1, 1, 0.26, t), B(x, y, 0.64, 1, 1, 0.26, t)],
    db: (x, y, t) => [C(x, y, 0, 0.55, 0.26, t), C(x, y, 0.32, 0.55, 0.26, t), C(x, y, 0.64, 0.55, 0.26, t)],
    cache: (x, y, t) => [B(x, y, 0, 1.1, 1.1, 0.4, t || "amber")],
    lb: (x, y, t) => [B(x, y, 0, 1.4, 0.9, 0.38, t), B(x + 0.45, y - 0.3, 0.38, 0.07, 0.07, 0.55, t)],
    gateway: (x, y, t) => [B(x - 0.45, y, 0, 0.35, 0.9, 0.9, t), B(x + 0.45, y, 0, 0.35, 0.9, 0.9, t), B(x, y, 0.9, 1.25, 0.9, 0.22, t)],
    queue: (x, y, t) => [0, 1, 2, 3].map((i) => B(x - 0.75 + i * 0.5, y, 0, 0.42, 0.6, 0.42, t || "teal")),
    stream: (x, y, t) => [0, 1, 2, 3, 4, 5].map((i) => B(x - 0.9 + i * 0.36, y, 0, 0.3, 0.7, 0.25 + i * 0.07, t || "teal")),
    cloud: (x, y, t) => [C(x - 0.45, y, 0, 0.5, 0.45, t || "cloud"), C(x + 0.4, y + 0.1, 0, 0.55, 0.6, t || "cloud"), C(x, y - 0.35, 0, 0.45, 0.8, t || "cloud")],
    cdn: (x, y, t) => [C(x, y, 0, 0.6, 0.2, t), C(x, y, 0.2, 0.42, 0.25, t), C(x, y, 0.45, 0.22, 0.3, t)],
    service: (x, y, t) => [B(x, y, 0, 0.95, 0.95, 0.95, t)],
    pod: (x, y, t) => [B(x, y, 0, 0.7, 0.7, 0.7, t || "teal")],
    storage: (x, y, t) => [C(x, y, 0, 0.45, 0.2, t, { n: 16 }), C(x, y, 0.2, 0.55, 0.55, t, { n: 16 })],
    llm: (x, y, t) => [B(x, y, 0, 1.1, 1.1, 0.5, t || "purple"), B(x, y, 0.5, 0.7, 0.7, 0.45, t || "purple")],
    vector: (x, y, t) => { const o = []; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) o.push(B(x - 0.4 + i * 0.4, y - 0.4 + j * 0.4, 0, 0.3, 0.3, 0.2 + ((i * 7 + j * 3) % 5) * 0.12, t || "purple")); return o; },
    fn: (x, y, t) => [B(x, y, 0, 0.7, 0.7, 0.5, t || "amber")],
    lock: (x, y, t) => [B(x, y, 0, 0.7, 0.5, 0.5, t || "pink"), B(x, y, 0.5, 0.4, 0.12, 0.3, t || "pink")],
    monitor: (x, y, t) => [B(x, y, 0, 0.5, 0.5, 0.1, t), B(x, y, 0.1, 0.1, 0.1, 0.4, t), B(x, y, 0.5, 1.2, 0.08, 0.7, t)],
    disk: (x, y, t) => [B(x, y, 0, 1, 0.7, 0.2, t), B(x, y, 0.25, 1, 0.7, 0.2, t)],
    region: (x, y, t) => [B(x, y, 0, 0.4, 0.4, 0.4, t)],
  };
  V.SHAPES = SHAPES;
  const TOP = { client: 0.95, user: 1.0, server: 0.95, db: 0.95, cache: 0.45, lb: 0.95, gateway: 1.15, queue: 0.45, stream: 0.7, cloud: 0.85, cdn: 0.8,
    service: 0.95, pod: 0.7, storage: 0.8, llm: 0.95, vector: 0.75, fn: 0.5, lock: 0.85, monitor: 1.2, disk: 0.45, region: 0.4 };
  const STATUS_TONE = { ok: "ok", down: "down", hot: "hot", new: "new", dim: "dim", active: "sel" };

  // ---------- shared UI helpers ----------
  const $ = (s, r) => (r || document).querySelector(s);
  function controls(api) {
    const speeds = [0.5, 1, 2]; let si = 1;
    $("#spd").onclick = () => { si = (si + 1) % 3; api.speed(speeds[si]); $("#spd").textContent = speeds[si] + "×"; };
    $("#prev").onclick = () => api.go(-1); $("#next").onclick = () => api.go(1);
    $("#play").onclick = () => { const p = api.toggle(); $("#play").textContent = p ? "PAUSE" : "PLAY"; };
    $("#reset").onclick = () => { api.reset(); $("#play").textContent = "PLAY"; };
    document.addEventListener("keydown", (e) => { if (e.key === "ArrowRight") api.go(1); if (e.key === "ArrowLeft") api.go(-1); if (e.key === " ") { e.preventDefault(); $("#play").click(); } });
  }
  function esc(s) { return String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c])); }

  // ---------- design player ----------
  V.design = function (D) {
    const scene = new Scene($("#cv")); const nodes = {};
    D.nodes.forEach(([id, type, x, y, label, sub]) => (nodes[id] = { id, type, x, y, label, sub }));
    const xs = D.nodes.map((n) => n[2]), ys = D.nodes.map((n) => n[3]);
    scene.setModel({}, [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys), 2]);
    let step = 0, playing = false, speed = 1, t0 = performance.now(), view = "3d", panel = "details";
    const stateAt = (i) => { const st = {}; for (let k = 0; k <= i; k++) Object.assign(st, D.steps[k].st || {}); return st; };
    const dur = (i) => ((D.steps[i].p || []).length * 1100 + 1600) / speed;
    function build(now) {
      const st = stateAt(step), prims = [], texts = [], lines = [], packets = [];
      const hidden = (id) => st[id] && st[id][0] === "hidden";
      (D.zones || []).forEach(() => {});
      for (const n of Object.values(nodes)) {
        if (hidden(n.id)) continue;
        const s = st[n.id] || [], tone = STATUS_TONE[s[0]] || n.tone, sh = SHAPES[n.type] || SHAPES.service;
        sh(n.x, n.y, tone).forEach((p) => { if (s[0] === "dim") p.alpha = 0.35; if (s[0] && s[0] !== "dim") p.glow = true; prims.push(p); });
        texts.push({ x: n.x, y: n.y, z: (TOP[n.type] || 1) + 0.25, text: n.label, sub: n.sub, bold: true, dy: -6 });
        if (s[1]) texts.push({ x: n.x, y: n.y, z: (TOP[n.type] || 1) + 1.1, text: s[1], chip: true, tone: STATUS_TONE[s[0]] || "sel" });
      }
      for (const l of D.links || []) {
        const [a, b, lab, tone] = l; if (hidden(a) || hidden(b) || !nodes[a] || !nodes[b]) continue;
        lines.push({ a: [nodes[a].x, nodes[a].y], b: [nodes[b].x, nodes[b].y], label: lab, tone });
      }
      const ps = D.steps[step].p || [], el = (now - t0) * speed;
      ps.forEach(([a, b, lab, tone], i) => {
        if (!nodes[a] || !nodes[b]) return;
        const k = Math.max(0, Math.min(1, (el - i * 1100) / 1000));
        if (el >= i * 1100) packets.push({ a: [nodes[a].x, nodes[a].y], b: [nodes[b].x, nodes[b].y], k, label: lab, tone: tone || "new" });
      });
      scene.setModel({ prims, texts, lines, packets, zones: D.zones || [] });
    }
    function seq() {
      const used = []; D.steps.forEach((s) => (s.p || []).forEach(([a, b]) => { [a, b].forEach((x) => { if (!used.includes(x)) used.push(x); }); }));
      const order = D.nodes.map((n) => n[0]).filter((id) => used.includes(id));
      const colW = 130, rowH = 34, left = 20; let rows = [];
      D.steps.forEach((s, i) => { rows.push({ head: `${i + 1}. ${s.t}`, cur: i === step, past: i <= step }); (s.p || []).forEach((p) => rows.push({ p, cur: i === step, past: i <= step })); });
      const W = left * 2 + colW * order.length, H = 60 + rows.length * rowH + 20;
      let svg = `<svg width="${Math.max(W, 320)}" height="${H}" xmlns="http://www.w3.org/2000/svg" font-family="JetBrains Mono,Menlo,monospace">`;
      order.forEach((id, i) => { const x = left + colW * i + colW / 2; svg += `<rect x="${x - 56}" y="10" width="112" height="28" fill="#17204d" stroke="#7d93ff"/><text x="${x}" y="29" fill="#c9d2ff" font-size="11" text-anchor="middle" font-weight="700">${esc(nodes[id].label)}</text><line x1="${x}" y1="38" x2="${x}" y2="${H - 10}" stroke="#3a4a8f" stroke-dasharray="4 4"/>`; });
      rows.forEach((r, i) => {
        const y = 60 + i * rowH;
        if (r.head) { svg += `<text x="${left}" y="${y + 12}" fill="${r.cur ? "#7d93ff" : r.past ? "#8a96c9" : "#3a4579"}" font-size="11.5" font-weight="700">${esc(r.head)}</text>`; return; }
        const [a, b, lab] = r.p, xa = left + colW * order.indexOf(a) + colW / 2, xb = left + colW * order.indexOf(b) + colW / 2, col = r.cur ? "#5cc8ff" : r.past ? "#7d93ff" : "#2a345f";
        if (a === b) { svg += `<path d="M${xa} ${y} h30 v14 h-30" fill="none" stroke="${col}" stroke-width="1.6"/><text x="${xa + 36}" y="${y + 11}" fill="${col}" font-size="10.5">${esc(lab || "")}</text>`; return; }
        const dir = xb > xa ? 1 : -1;
        svg += `<line x1="${xa}" y1="${y + 10}" x2="${xb - dir * 6}" y2="${y + 10}" stroke="${col}" stroke-width="1.6"/><path d="M${xb} ${y + 10} l${-dir * 8} -4 v8 z" fill="${col}"/><text x="${(xa + xb) / 2}" y="${y + 4}" fill="${col}" font-size="10.5" text-anchor="middle">${esc(lab || "")}</text>`;
      });
      $("#seq").innerHTML = svg + "</svg>";
    }
    function details() {
      const s = D.steps[step];
      if (panel === "details") {
        $("#pb").innerHTML = `<div class="kicker">Step ${step + 1} of ${D.steps.length}</div><div class="title">${esc(s.t)}</div><div class="sub">${esc(s.s || "")}</div><div class="body">${esc(s.x || "")}</div>`;
        $("#pbtn").textContent = "‹ Overview";
      } else {
        const c = D.concept || {};
        $("#pb").innerHTML = `<dl class="facts"><dt>What</dt><dd>${esc(c.what || "")}</dd><dt>When / trade-off</dt><dd>${esc(c.trade || "")}</dd><dt>Say it in an interview</dt><dd>${esc(c.line || "")}</dd></dl><div class="kicker" style="margin-top:14px">Steps</div><ul class="steps-list">${D.steps.map((x, i) => `<li data-i="${i}" class="${i === step ? "cur" : ""}">${i + 1}. ${esc(x.t)}</li>`).join("")}</ul>`;
        document.querySelectorAll(".steps-list li").forEach((li) => (li.onclick = () => { setStep(+li.dataset.i); }));
        $("#pbtn").textContent = "Details ›";
      }
      if (view === "seq") seq();
    }
    function setStep(i) { step = (i + D.steps.length) % D.steps.length; t0 = performance.now(); details(); }
    $("#pbtn").onclick = () => { panel = panel === "details" ? "overview" : "details"; details(); };
    document.querySelectorAll("[data-view]").forEach((b) => (b.onclick = () => {
      view = b.dataset.view; document.querySelectorAll("[data-view]").forEach((x) => x.classList.toggle("on", x === b));
      $("#cv").style.display = view === "3d" ? "block" : "none"; $("#seq").style.display = view === "seq" ? "block" : "none"; $(".hint").style.display = view === "3d" ? "" : "none";
      if (view === "3d") scene.resize(); else seq();
    }));
    controls({ speed: (s) => (speed = s), go: (d) => setStep(step + d), toggle: () => { playing = !playing; t0 = performance.now(); return playing; }, reset: () => { playing = false; setStep(0); } });
    function loop(now) {
      if (playing && now - t0 > dur(step)) setStep(step + 1);
      if (view === "3d") { build(now); scene.draw(now); }
      requestAnimationFrame(loop);
    }
    details(); requestAnimationFrame(loop);
  };

  // ---------- DSA player ----------
  V.dsa = function (D, tracer) {
    const scene = new Scene($("#cv"), -0.32);
    const frames = []; const emit = (f) => frames.push(JSON.parse(JSON.stringify(f)));
    tracer(emit);
    let i = 0, playing = false, speed = 1, t0 = performance.now();
    $("#code").innerHTML = D.code.map((l, k) => `<div data-l="${k + 1}">${esc(l) || " "}</div>`).join("");
    function geometry(f) {
      const prims = [], texts = [], lines = []; let maxX = 4, maxY = 2, maxZ = 2;
      // rows of cells
      (f.rows || []).forEach((r, ri) => {
        const y = ri * 2.2;
        texts.push({ x: -1.1, y, z: 0.2, text: r.name || "", align: "right", color: "#8a96c9", size: 11 });
        r.vals.forEach((v, k) => {
          const x = k * 1.25, tone = (r.hl && r.hl[k]) || (r.dim && r.dim.includes(k) ? "dim" : "base");
          const h = r.bars ? Math.max(0.15, v * 0.35) : 0.5; maxZ = Math.max(maxZ, h + 1);
          prims.push(B(x, y, 0, 1, 1, h, tone, { glow: tone !== "base" && tone !== "dim", alpha: tone === "dim" ? 0.4 : 1 }));
          texts.push({ x, y, z: h + 0.05, text: v === null ? "·" : String(v), bold: true, size: 13 });
          if (!r.noIndex) texts.push({ x, y: y + 0.75, z: 0, text: String(k), color: "#5f6aa0", size: 10 });
          maxX = Math.max(maxX, x);
        });
        Object.entries(r.ptr || {}).forEach(([name, k], pi) => {
          if (k == null || k < 0 || k > r.vals.length) return;
          const x = k * 1.25, h = r.bars ? Math.max(0.15, r.vals[k] * 0.35 || 0.15) : 0.5;
          texts.push({ x, y, z: h + 1.0 + pi * 0.55, text: name, chip: true, tone: ["new", "hot", "ok", "pink", "purple"][pi % 5] });
        });
        maxY = Math.max(maxY, y);
      });
      // towers (stacks / heaps shown as columns)
      const baseX = (f.rows && f.rows.length ? maxX + 2.2 : 0);
      Object.entries(f.towers || {}).forEach(([name, vals], ti) => {
        const x = baseX + ti * 2.2;
        prims.push(B(x, 0, 0, 1.3, 1.3, 0.06, "gray"));
        vals.forEach((v, k) => { prims.push(B(x, 0, 0.06 + k * 0.55, 1, 1, 0.5, k === vals.length - 1 ? "new" : "base", { glow: k === vals.length - 1 })); texts.push({ x: x + 0.65, y: 0, z: 0.35 + k * 0.55, text: String(v), align: "left", bold: true }); });
        texts.push({ x, y: 1.0, z: 0, text: name, color: "#8a96c9", size: 11 });
        maxZ = Math.max(maxZ, vals.length * 0.55 + 1); maxX = Math.max(maxX, x);
      });
      // tree (floating nodes)
      if (f.tree) {
        const T = f.tree, pos = {}; let idx = 0, depthMax = 0;
        (function walk(id, d) { if (id == null || !T.nodes[id]) return; walk(T.nodes[id].l, d + 1); pos[id] = [idx++ * 1.3, d]; depthMax = Math.max(depthMax, d); walk(T.nodes[id].r, d + 1); })(T.root, 0);
        const zOf = (d) => (depthMax - d) * 1.4 + 0.3, tx = baseX + (f.rows && f.rows.length ? 0 : 0);
        for (const [id, n] of Object.entries(T.nodes)) {
          if (!pos[id]) continue;
          for (const c of [n.l, n.r]) if (c != null && pos[c]) lines.push({ a: [tx + pos[id][0], 0, zOf(pos[id][1]) + 0.2], b: [tx + pos[c][0], 0, zOf(pos[c][1]) + 0.45], air: true, dash: false, tone: "base", alpha: 0.9 });
        }
        for (const [id, n] of Object.entries(T.nodes)) {
          if (!pos[id]) continue;
          const tone = (T.hl && T.hl[id]) || "base", z = zOf(pos[id][1]);
          prims.push(C(tx + pos[id][0], 0, z, 0.42, 0.4, tone, { glow: tone !== "base" }));
          texts.push({ x: tx + pos[id][0], y: 0, z: z + 0.45, text: String(n.v), bold: true, size: 13 });
          if (T.notes && T.notes[id]) texts.push({ x: tx + pos[id][0], y: 0, z: z - 0.15, text: T.notes[id], size: 10, color: "#ffb347", dy: 14 });
        }
        maxX = Math.max(maxX, tx + idx * 1.3); maxZ = Math.max(maxZ, depthMax * 1.4 + 1.5);
      }
      // linked list
      if (f.list) {
        const L = f.list, x0 = 0, y = (f.rows || []).length * 2.2;
        L.order.forEach((id, k) => {
          const n = L.nodes[id], x = x0 + k * 1.9, tone = (L.hl && L.hl[id]) || "base";
          prims.push(B(x, y, 0, 1, 1, 0.5, tone, { glow: tone !== "base" }));
          texts.push({ x, y, z: 0.55, text: String(n.v), bold: true, size: 13 });
          if (n.next != null) { const j = L.order.indexOf(n.next); if (j >= 0) lines.push({ a: [x + (j > k ? 0.5 : -0.5), y + (j > k ? 0 : 0.25), 0.25], b: [x0 + j * 1.9 + (j > k ? -0.5 : 0.5), y + (j > k ? 0 : 0.25), 0.25], arrow: true, dash: false, air: true, tone: "base", alpha: 0.9 }); }
          else texts.push({ x: x + 0.85, y, z: 0.25, text: "∅", color: "#5f6aa0" });
          maxX = Math.max(maxX, x + 1);
        });
        Object.entries(L.ptr || {}).forEach(([name, id], pi) => {
          const k = id == null ? -1 : L.order.indexOf(id); const x = k < 0 ? x0 - 1.6 : x0 + k * 1.9;
          texts.push({ x, y, z: 1.4 + pi * 0.55, text: name + (k < 0 ? "=None" : ""), chip: true, tone: ["new", "hot", "ok", "pink"][pi % 4] });
        });
        maxY = Math.max(maxY, y);
      }
      // grid
      if (f.grid) {
        f.grid.forEach((row, r) => row.forEach((v, c) => {
          const key = r + "," + c, tone = (f.ghl && f.ghl[key]) || (v === "1" || v === 1 ? "land" : v === 2 ? "hot" : "water");
          const h = v === "1" || v === 1 || v === 2 ? 0.6 : 0.12;
          prims.push(B(c * 1.1, r * 1.1, 0, 1, 1, h, tone, { glow: !!(f.ghl && f.ghl[key]) }));
          if (f.glabels && f.glabels[key]) texts.push({ x: c * 1.1, y: r * 1.1, z: h + 0.05, text: f.glabels[key], bold: true });
        }));
        maxX = Math.max(maxX, f.grid[0].length * 1.1); maxY = Math.max(maxY, f.grid.length * 1.1);
      }
      // graph
      if (f.graph) {
        const G = f.graph, P = {}; G.nodes.forEach((n) => (P[n.id] = n));
        G.edges.forEach(([a, b, tone, dir]) => lines.push({ a: [P[a].x, P[a].y, 0.3], b: [P[b].x, P[b].y, 0.3], arrow: dir !== false, inset: 22, dash: false, air: true, tone: tone || "base", alpha: 0.9 }));
        G.nodes.forEach((n) => { const tone = (G.hl && G.hl[n.id]) || "base"; prims.push(C(n.x, n.y, 0, 0.45, 0.5, tone, { glow: tone !== "base" })); texts.push({ x: n.x, y: n.y, z: 0.55, text: String(n.label != null ? n.label : n.id), bold: true, size: 13 }); if (G.notes && G.notes[n.id] != null) texts.push({ x: n.x, y: n.y, z: 1.3, text: String(G.notes[n.id]), chip: true, tone: "gray" }); maxX = Math.max(maxX, n.x); maxY = Math.max(maxY, n.y); });
      }
      // intervals
      (f.intervals || []).forEach((iv, k) => {
        const w = Math.max(0.2, (iv.e - iv.s) * 0.6), x = iv.s * 0.6 + w / 2, y = k * 1.0, tone = iv.tone || "base";
        prims.push(B(x, y, 0, w, 0.7, 0.4, tone, { glow: tone !== "base" && tone !== "dim", alpha: tone === "dim" ? 0.4 : 1 }));
        texts.push({ x, y, z: 0.45, text: `[${iv.s},${iv.e}]`, bold: true, size: 11.5 });
        maxX = Math.max(maxX, iv.e * 0.6); maxY = Math.max(maxY, y);
      });
      (f.labels || []).forEach((t) => texts.push(t));
      return { prims, texts, lines, bounds: [-1, -0.5, maxX, maxY, Math.min(maxZ, 6)] };
    }
    function show() {
      const f = frames[i], g = geometry(f);
      scene.setModel({ prims: g.prims, texts: g.texts, lines: g.lines }, g.bounds);
      $("#pb").innerHTML = `<div class="kicker">Step ${i + 1} of ${frames.length}</div><div class="title">${esc(f.title || D.pattern)}</div><div class="body">${esc(f.msg || "")}</div>` +
        `<div class="vars">${Object.entries(f.vars || {}).map(([k, v]) => `<span><b>${esc(k)}</b>${esc(typeof v === "string" ? v : JSON.stringify(v))}</span>`).join("")}</div>`;
      document.querySelectorAll("#code div").forEach((d) => d.classList.toggle("cur", +d.dataset.l === f.line));
      const cur = $("#code div.cur"), box = $("#code"); if (cur) { const top = cur.offsetTop - box.offsetTop; if (top < box.scrollTop || top > box.scrollTop + box.clientHeight - 24) box.scrollTop = top - 40; }
    }
    function setI(k) { i = Math.max(0, Math.min(frames.length - 1, k)); t0 = performance.now(); show(); }
    controls({ speed: (s) => (speed = s), go: (d) => setI(i + d), toggle: () => { playing = !playing; if (i === frames.length - 1) setI(0); t0 = performance.now(); return playing; }, reset: () => { playing = false; setI(0); } });
    function loop(now) {
      if (playing && now - t0 > 1500 / speed) { if (i < frames.length - 1) setI(i + 1); else { playing = false; $("#play").textContent = "PLAY"; } }
      scene.draw(now); requestAnimationFrame(loop);
    }
    show(); requestAnimationFrame(loop);
  };
})();
