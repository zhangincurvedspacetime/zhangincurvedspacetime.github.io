/* A spherical photon orbit of the Kerr black hole, a = 0.9M, at Boyer–Lindquist radius r = 2M.
   Constants of motion (E = 1) from Teo (2003), Gen. Rel. Grav. 35, 1909:
     Phi = -(r^3 - 3Mr^2 + a^2 r + a^2 M) / (a (r - M)),
     Q   = -r^3 (r^3 - 6Mr^2 + 9M^2 r - 4a^2 M) / (a^2 (r - M)^2),
   which make R(r) and R'(r) vanish. With u = cos(theta) = u+ cos(chi) and Mino time lambda,
     dchi/dlambda = a sqrt(u^2 + u-^2),
     dphi/dlambda = Phi/(1 - u^2) - a + a P/Delta,    dt/dlambda = a(Phi - a(1 - u^2)) + (r^2 + a^2) P/Delta,
   with P = r^2 + a^2 - a Phi. Drawn in Kerr–Schild-like Cartesian coordinates
   (sqrt(r^2 + a^2) sin(theta) cos(phi), sqrt(r^2 + a^2) sin(theta) sin(phi), r cos(theta)); the dark body is the horizon r = r+. */
(function () {
  "use strict";
  const canvas = document.getElementById("photon-orbit");
  if (!canvas) return;
  const M = 1, a = 0.9, r = 2.0;
  const rp = M + Math.sqrt(M * M - a * a);
  const Phi = -(r ** 3 - 3 * M * r * r + a * a * r + a * a * M) / (a * (r - M));
  const Q = -(r ** 3) * (r ** 3 - 6 * M * r * r + 9 * M * M * r - 4 * a * a * M) / (a * a * (r - M) ** 2);
  const A = Q + Phi * Phi - a * a, disc = Math.sqrt(A * A + 4 * a * a * Q);
  const up2 = (-A + disc) / (2 * a * a), um2 = (A + disc) / (2 * a * a), up = Math.sqrt(up2);
  const Delta = r * r - 2 * M * r + a * a, P = r * r + a * a - a * Phi, rho = Math.sqrt(r * r + a * a);

  /* integrate in chi (trapezoid, fine step), store t, x, y, z */
  const NOSC = 14, PER = 720, N = NOSC * PER;
  const T = new Float64Array(N + 1), X = new Float64Array(N + 1), Y = new Float64Array(N + 1), Z = new Float64Array(N + 1);
  const rates = chi => {
    const u = up * Math.cos(chi), dl = 1 / (a * Math.sqrt(u * u + um2));
    return [(Phi / (1 - u * u) - a + a * P / Delta) * dl, (a * (Phi - a * (1 - u * u)) + (r * r + a * a) * P / Delta) * dl];
  };
  let phi = 0, t = 0, prev = rates(0);
  const h = 2 * Math.PI / PER;
  for (let i = 0; i <= N; i++) {
    const chi = i * h;
    if (i > 0) { const cur = rates(chi); phi += 0.5 * h * (prev[0] + cur[0]); t += 0.5 * h * (prev[1] + cur[1]); prev = cur; }
    const u = up * Math.cos(chi), s = Math.sqrt(1 - u * u);
    T[i] = t; X[i] = rho * s * Math.cos(phi); Y[i] = rho * s * Math.sin(phi); Z[i] = r * u;
  }

  const INC = 62 * Math.PI / 180;           // viewing angle from the spin axis
  const ci = Math.cos(INC), si = Math.sin(INC);
  const reduceMotion = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  const ctx = canvas.getContext("2d");
  let W = 0, H = 0, S = 1, cx = 0, cy = 0, dpr = 1;

  function resize() {
    const rect = canvas.getBoundingClientRect();
    dpr = Math.min(2, window.devicePixelRatio || 1);
    W = rect.width; H = rect.height;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    S = Math.min(W, H) / 6.2; cx = W / 2; cy = H / 2 + 0.03 * H;
  }
  /* rotate the scene slowly about the spin axis, then tilt it towards the viewer */
  function project(x, y, z, rot) {
    const c = Math.cos(rot), s = Math.sin(rot);
    const xr = c * x - s * y, yr = s * x + c * y;
    return [cx + S * xr, cy - S * (z * si - yr * ci), yr * si + z * ci]; // third entry: depth towards the viewer
  }

  function drawHorizon(rot) {
    const re = Math.sqrt(rp * rp + a * a), rpol = rp;
    const ry = Math.sqrt((rpol * si) ** 2 + (re * ci) ** 2);
    const g = ctx.createRadialGradient(cx - 0.3 * S * re, cy - 0.35 * S * ry, 0.1 * S, cx, cy, S * re * 1.05);
    g.addColorStop(0, "#383838"); g.addColorStop(0.6, "#1c1c1c"); g.addColorStop(1, "#0b0b0b");
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.ellipse(cx, cy, S * re, S * ry, 0, 0, 2 * Math.PI); ctx.fill();
  }

  function segs(i0, i1, front, rot, style) {
    ctx.lineCap = "round";
    let p = project(X[i0], Y[i0], Z[i0], rot);
    for (let i = i0 + 1; i <= i1; i++) {
      const q = project(X[i], Y[i], Z[i], rot);
      const d = 0.5 * (p[2] + q[2]);
      if ((d >= 0) === front) {
        const st = style(i, d);
        if (st) { ctx.strokeStyle = st[0]; ctx.lineWidth = st[1]; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); ctx.stroke(); }
      }
      p = q;
    }
  }

  function draw(tnow) {
    const rot = 0.35;  // fixed viewing azimuth
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    /* spin axis */
    const top = project(0, 0, 2.95, rot), bot = project(0, 0, -2.95, rot);
    ctx.strokeStyle = "rgba(102,102,102,.55)"; ctx.lineWidth = 1; ctx.setLineDash([4, 5]);
    ctx.beginPath(); ctx.moveTo(bot[0], bot[1]); ctx.lineTo(top[0], top[1]); ctx.stroke(); ctx.setLineDash([]);
    /* sense of rotation: small arrowed arc around the top of the axis */
    ctx.strokeStyle = "rgba(102,102,102,.8)"; ctx.beginPath();
    const ax = top[0], ay = top[1] + 8, arx = 12, ary = 12 * ci + 1.5;
    ctx.ellipse(ax, ay, arx, ary, 0, 0.2 * Math.PI, 1.55 * Math.PI); ctx.stroke();
    const ex = ax + arx * Math.cos(1.55 * Math.PI), ey = ay + ary * Math.sin(1.55 * Math.PI);
    ctx.beginPath(); ctx.moveTo(ex + 5, ey - 2.5); ctx.lineTo(ex, ey); ctx.lineTo(ex + 4.5, ey + 3); ctx.stroke();

    /* index of the photon at coordinate time tnow (loop over the stored stretch) */
    const tl = tnow % T[N];
    let k = 0, lo = 0, hi = N;
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (T[mid] <= tl) lo = mid; else hi = mid; }
    k = lo;
    const TRAIL = 70 * M;
    const ghost = (i, d) => ["rgba(17,17,17," + (d >= 0 ? 0.16 : 0.07) + ")", 0.8];
    const trail = (i, d) => {
      const age = tl - T[i]; if (age < 0 || age > TRAIL) return null;
      const f = 1 - age / TRAIL, al = (d >= 0 ? 0.95 : 0.4) * f;
      return ["rgba(181,84,60," + al.toFixed(3) + ")", 0.6 + 1.8 * f];
    };
    const k0 = Math.max(0, k - PER * 3);
    segs(0, N, false, rot, ghost); segs(k0, k, false, rot, trail);
    drawHorizon(rot);
    segs(0, N, true, rot, ghost); segs(k0, k, true, rot, trail);
    const ph = project(X[k], Y[k], Z[k], rot);
    if (ph[2] >= 0 || Math.hypot(ph[0] - cx, ph[1] - cy) > S * 1.75) {
      ctx.fillStyle = "#b5543c"; ctx.beginPath(); ctx.arc(ph[0], ph[1], 3.2, 0, 2 * Math.PI); ctx.fill();
    }
  }

  resize();
  window.addEventListener("resize", () => { resize(); draw(reduceMotion ? T[N] * 0.4 : 60); });
  if (reduceMotion) { draw(T[N] * 0.4); return; }
  const SPEED = 16; // M per second
  let start = null, visible = true;
  draw(60);
  if ("IntersectionObserver" in window) new IntersectionObserver(es => { visible = es[0].isIntersecting; }).observe(canvas);
  function frame(ts) {
    if (start === null) start = ts;
    if (visible) draw((ts - start) / 1000 * SPEED + 60);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
