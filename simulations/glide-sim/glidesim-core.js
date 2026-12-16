/* glidesim-core.js — STL glide test simulator, shared core (browser + node).
 * Pipeline: STL -> body frame (x aft, y right, z up, metres) -> spanwise slices ->
 * wing / tail strips -> vortex-lattice (horseshoe) model -> trimmed glide polar.
 * Every formula is in plain JS so the page and the node test harness run the same code.
 */
(function (root) {
  'use strict';
  const GS = {};
  const PI = Math.PI, D2R = PI / 180;

  // ------------------------------------------------------------------ STL
  GS.parseSTL = function (buf) {
    const dv = new DataView(buf);
    if (buf.byteLength >= 84) {
      const n = dv.getUint32(80, true);
      if (84 + 50 * n === buf.byteLength) {
        const t = new Float32Array(n * 9);
        for (let i = 0; i < n; i++) {
          const o = 84 + 50 * i + 12;
          for (let k = 0; k < 9; k++) t[i * 9 + k] = dv.getFloat32(o + 4 * k, true);
        }
        return t;
      }
    }
    const txt = new TextDecoder().decode(new Uint8Array(buf));
    const re = /vertex\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)/g;
    const v = []; let m;
    while ((m = re.exec(txt))) v.push(+m[1], +m[2], +m[3]);
    if (!v.length || v.length % 9) throw new Error('Not a readable STL file');
    return Float32Array.from(v);
  };
  GS.merge = function (list) {
    let n = 0; list.forEach(a => n += a.length);
    const out = new Float32Array(n); let o = 0;
    list.forEach(a => { out.set(a, o); o += a.length; });
    return out;
  };
  GS.bbox = function (t) {
    const lo = [1e30, 1e30, 1e30], hi = [-1e30, -1e30, -1e30];
    for (let i = 0; i < t.length; i += 3) for (let k = 0; k < 3; k++) {
      const v = t[i + k]; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v;
    }
    return { lo, hi, ext: [hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]] };
  };

  // ---------------------------------------------------------------- frame
  // frame = {span:0|1|2, up:0|1|2, chord:0|1|2, noseSign:±1, upSign:±1, unit:metres per file unit, scale}
  GS.guessUnit = function (maxExt) {
    if (maxExt > 30) return 0.001;      // millimetres (a 30 mm+ model in metres would be a 30 m aircraft)
    if (maxExt > 6) return 0.0254;      // inches (6-30 units)
    return 1;                           // metres
  };
  GS.autoFrame = function (t) {
    const b = GS.bbox(t), e = b.ext;
    const idx = [0, 1, 2].sort((a, c) => e[c] - e[a]);
    const f = { span: idx[0], chord: idx[1], up: idx[2], noseSign: 1, upSign: 1,
      unit: GS.guessUnit(e[idx[0]]), scale: 1 };
    // nose: airfoils are blunt in front and thin behind -> max thickness lies nearer the leading edge.
    // up: positive camber (mean line above chord) is on the upper side.
    const probe = GS.toBody(t, f);
    const half = GS.bbox(probe).hi[1];
    let votesNose = 0, votesUp = 0;
    for (const fr of [0.45, 0.55, 0.65, 0.75]) {
      const cl = GS.clusters(GS.slice(probe, fr * half), half * 0.04);
      if (!cl.length) continue;
      const big = cl.reduce((a, c) => (c.x1 - c.x0 > a.x1 - a.x0 ? c : a));
      const s = GS.section(big);
      if (!s) continue;
      votesNose += s.xtmax < 0.5 ? 1 : -1;                 // max thickness in the forward half if x points aft
      votesUp += s.campMean >= 0 ? 1 : -1;
    }
    if (votesNose < 0) f.noseSign = -1;
    if (votesUp < 0) f.upSign = -1;
    return f;
  };
  // returns Float64Array of triangle vertices in body axes, metres, x aft from the nose, y centred, z up
  GS.toBody = function (t, f) {
    const s = f.unit * (f.scale || 1);
    const n = t.length, out = new Float64Array(n);
    for (let i = 0; i < n; i += 3) {
      out[i] = -f.noseSign * t[i + f.chord] * s;   // noseSign +1: file axis points toward the nose
      out[i + 1] = t[i + f.span] * s;
      out[i + 2] = f.upSign * t[i + f.up] * s;
    }
    const b = GS.bbox(out);
    const cx = b.lo[0], cy = 0.5 * (b.lo[1] + b.hi[1]);
    for (let i = 0; i < n; i += 3) { out[i] -= cx; out[i + 1] -= cy; }
    return out;
  };

  // ---------------------------------------------------------------- slicing
  // segments where the plane y = y0 cuts the triangles: [x1,z1,x2,z2,...]
  GS.slice = function (p, y0) {
    const seg = [];
    for (let i = 0; i < p.length; i += 9) {
      const ya = p[i + 1] - y0, yb = p[i + 4] - y0, yc = p[i + 7] - y0;
      if ((ya > 0 && yb > 0 && yc > 0) || (ya < 0 && yb < 0 && yc < 0)) continue;
      const pts = [];
      const ed = [[0, 3, ya, yb], [3, 6, yb, yc], [6, 0, yc, ya]];
      for (const [a, c, da, dc] of ed) {
        if ((da > 0) === (dc > 0) && da !== 0 && dc !== 0) continue;
        if (da === dc) continue;
        const u = da / (da - dc);
        pts.push(p[i + a] + u * (p[i + c] - p[i + a]), p[i + a + 2] + u * (p[i + c + 2] - p[i + a + 2]));
      }
      if (pts.length >= 4) seg.push(pts[0], pts[1], pts[2], pts[3]);
    }
    return seg;
  };
  // group segments into separate bodies along x (gap > g)
  GS.clusters = function (seg, g) {
    const iv = [];
    for (let i = 0; i < seg.length; i += 4) iv.push([Math.min(seg[i], seg[i + 2]), Math.max(seg[i], seg[i + 2]), i]);
    iv.sort((a, b) => a[0] - b[0]);
    const out = [];
    for (const v of iv) {
      const c = out[out.length - 1];
      if (c && v[0] <= c.x1 + g) { c.x1 = Math.max(c.x1, v[1]); c.idx.push(v[2]); }
      else out.push({ x0: v[0], x1: v[1], idx: [v[2]], seg });
    }
    return out;
  };
  // airfoil-like description of one cluster: envelope upper/lower, chord line, camber, thickness
  GS.section = function (cl) {
    const seg = cl.seg, M = 40;
    const x0 = cl.x0, x1 = cl.x1, L = x1 - x0;
    if (L <= 0) return null;
    const up = new Float64Array(M + 1).fill(-1e30), lo = new Float64Array(M + 1).fill(1e30);
    const xs = []; for (let k = 0; k <= M; k++) xs.push(x0 + L * 0.5 * (1 - Math.cos(PI * k / M)));
    let zLE = 0, nLE = 0, zTE = 0, nTE = 0, zmin = 1e30, zmax = -1e30;
    for (const i of cl.idx) {
      const xa = seg[i], za = seg[i + 1], xb = seg[i + 2], zb = seg[i + 3];
      zmin = Math.min(zmin, za, zb); zmax = Math.max(zmax, za, zb);
      for (const [x, z] of [[xa, za], [xb, zb]]) {
        if (x < x0 + 0.004 * L) { zLE += z; nLE++; }
        if (x > x1 - 0.004 * L) { zTE += z; nTE++; }
      }
      const lx = Math.min(xa, xb), hx = Math.max(xa, xb);
      for (let k = 0; k <= M; k++) {
        const x = xs[k];
        if (x < lx || x > hx) continue;
        const z = hx > lx ? za + (zb - za) * (x - xa) / (xb - xa) : Math.max(za, zb);
        const z2 = hx > lx ? z : Math.min(za, zb);
        if (z > up[k]) up[k] = z; if (z2 < lo[k]) lo[k] = z2;
      }
    }
    for (let k = 0; k <= M; k++) {            // fill empty samples from neighbours
      if (up[k] < -1e29) { up[k] = k ? up[k - 1] : zmax; lo[k] = k ? lo[k - 1] : zmin; }
    }
    zLE = nLE ? zLE / nLE : 0.5 * (up[0] + lo[0]);
    zTE = nTE ? zTE / nTE : 0.5 * (up[M] + lo[M]);
    const inc = Math.atan2(zLE - zTE, L);     // + = leading edge higher = nose-up incidence
    const c = Math.hypot(L, zTE - zLE);
    // camber and thickness measured from the chord line, per unit chord
    const xn = [], zc = []; let tmax = 0, xt = 0, campSum = 0;
    for (let k = 0; k <= M; k++) {
      const u = (xs[k] - x0) / L;
      const zchord = zLE + (zTE - zLE) * u;
      const th = up[k] - lo[k];
      if (th > tmax) { tmax = th; xt = u; }
      xn.push(u); zc.push((0.5 * (up[k] + lo[k]) - zchord) / c);
      campSum += zc[k];
    }
    // least-squares fit zc(u) = sum a_k sin(k pi u), k = 1..4 (ends pinned at 0): removes mesh facet noise
    const K = 4, AtA = Array.from({ length: K }, () => new Array(K).fill(0)), Atb = new Array(K).fill(0);
    for (let k = 1; k < M; k++) {
      const w = (xn[k + 1] - xn[k - 1]) * 0.5, phi = [];
      for (let a = 0; a < K; a++) phi.push(Math.sin((a + 1) * PI * xn[k]));
      for (let a = 0; a < K; a++) { Atb[a] += w * phi[a] * zc[k]; for (let bb = 0; bb < K; bb++) AtA[a][bb] += w * phi[a] * phi[bb]; }
    }
    const coef = solveSmall(AtA, Atb);
    const zfit = xn.map(u => coef.reduce((s, a, i) => s + a * Math.sin((i + 1) * PI * u), 0));
    return { xle: x0, xte: x1, zle: zLE, zte: zTE, c, inc, tc: tmax / c, xtmax: xt,
      xn, zc: zfit, zraw: zc, coef, campMean: campSum / (M + 1), height: zmax - zmin, zmin, zmax };
  };

  function solveSmall(A, b) {
    const n = b.length, M = A.map((r, i) => r.concat([b[i]]));
    for (let k = 0; k < n; k++) {
      let p = k; for (let i = k + 1; i < n; i++) if (Math.abs(M[i][k]) > Math.abs(M[p][k])) p = i;
      [M[k], M[p]] = [M[p], M[k]];
      if (Math.abs(M[k][k]) < 1e-14) return new Array(n).fill(0);
      for (let i = 0; i < n; i++) if (i !== k) { const f = M[i][k] / M[k][k]; for (let j = k; j <= n; j++) M[i][j] -= f * M[k][j]; }
    }
    return M.map((r, i) => r[n] / r[i]);
  }
  // thin-airfoil theory on the measured mean line: zero-lift angle and cm about c/4
  GS.thinAirfoil = function (xn, zc) {
    // dz/dx at Glauert angles by finite difference on the sampled line
    const N = 200; let a0 = 0, A1 = 0, A2 = 0;
    const interp = (u) => {
      let k = 1; while (k < xn.length - 1 && xn[k] < u) k++;
      const t = (u - xn[k - 1]) / ((xn[k] - xn[k - 1]) || 1);
      return zc[k - 1] + t * (zc[k] - zc[k - 1]);
    };
    for (let i = 0; i < N; i++) {
      const th = PI * (i + 0.5) / N, u = 0.5 * (1 - Math.cos(th)), h = 1e-3;
      const s = (interp(Math.min(u + h, 1)) - interp(Math.max(u - h, 0))) / (Math.min(u + h, 1) - Math.max(u - h, 0));
      const dth = PI / N;
      a0 += s * (Math.cos(th) - 1) * dth;
      A1 += s * Math.cos(th) * dth; A2 += s * Math.cos(2 * th) * dth;
    }
    const aL0 = -a0 / PI;                   // alpha_L0 = -(1/pi) * integral dz/dx (cos th - 1) dth
    A1 *= 2 / PI; A2 *= 2 / PI;
    return { aL0, cm4: PI / 4 * (A2 - A1) };
  };

  // ---------------------------------------------------------------- geometry extraction
  GS.extract = function (p, opt) {
    opt = opt || {};
    const b = GS.bbox(p), half = Math.min(-b.lo[1], b.hi[1]);
    const asym = Math.abs(b.hi[1] + b.lo[1]) / (b.hi[1] - b.lo[1]);
    const N = opt.nStations || 72, gap = opt.gap || 0.03 * half;
    const ys = []; for (let i = 0; i < N; i++) ys.push(half * (i + 0.5) / N);
    const st = ys.map(y => {
      const cls = GS.clusters(GS.slice(p, y), gap).filter(c => c.idx.length >= 3);
      return { y, secs: cls.map(GS.section).filter(Boolean) };
    });
    // main wing: largest-chord section at 60% half span, tracked by x-overlap
    const tracks = [];
    const seed = Math.floor(0.6 * N);
    const pick = (secs, ref) => {
      let best = null, bo = 0;
      for (const s of secs) {
        const ov = Math.min(s.xte, ref.xte) - Math.max(s.xle, ref.xle);
        if (ov > bo) { bo = ov; best = s; }
      }
      return best;
    };
    const used = st.map(() => new Set());
    function track(i0, s0) {
      const tr = new Array(N).fill(null); tr[i0] = s0; used[i0].add(s0);
      for (const dir of [-1, 1]) {
        let ref = s0;
        for (let i = i0 + dir; i >= 0 && i < N; i += dir) {
          const s = pick(st[i].secs.filter(q => !used[i].has(q)), ref);
          if (!s) break;
          tr[i] = s; used[i].add(s); ref = s;
        }
      }
      return tr;
    }
    const seedSecs = st[seed].secs.slice().sort((a, c) => c.c - a.c);
    if (!seedSecs.length) throw new Error('No wing found at 60% of the half span: check the span axis');
    tracks.push({ name: 'wing', tr: track(seed, seedSecs[0]) });
    // other horizontal surfaces (tail, canard): any section left over at 40-80% of their own run
    for (let pass = 0; pass < 2; pass++) {
      let found = null;
      for (let i = Math.floor(0.15 * N); i < N && !found; i++)
        for (const s of st[i].secs) if (!used[i].has(s) && s.tc < 0.25 && s.c > 0.03 * half) { found = [i, s]; break; }
      if (!found) break;
      const tr = track(found[0], found[1]);
      const n = tr.filter(Boolean).length;
      if (n >= 4) tracks.push({ name: 'tail', tr }); else break;
    }
    // clean each track: find body-contaminated root stations and tip-fin stations by jumps
    const surfaces = [], notes = [];
    for (const T of tracks) {
      const idx = T.tr.map((s, i) => s ? i : -1).filter(i => i >= 0);
      const mid = idx[Math.floor(idx.length * 0.6)];
      const smooth = (i, j, k) => {      // is station k consistent with the line through stations i, j?
        const a = T.tr[i], b2 = T.tr[j], s = T.tr[k];
        const ex = (q) => q(a) + (q(b2) - q(a)) * (st[k].y - st[i].y) / (st[j].y - st[i].y);
        const cpred = ex(q => q.c), tpred = ex(q => q.tc * q.c), lpred = ex(q => q.xle);
        return Math.abs(s.c - cpred) < 0.12 * cpred && Math.abs(s.tc * s.c - tpred) < 0.45 * tpred + 0.004 * cpred
          && Math.abs(s.xle - lpred) < 0.08 * cpred && s.tc < 0.3;
      };
      // walk inboard and outboard from the seed; a station must continue the line through the last two
      // good stations. One or two odd stations (a hinge gap, a rib) are skipped; two misses in a row end the panel.
      const good = [mid];
      for (const dir of [-1, 1]) {
        const g = [mid];
        let k = mid + dir, miss = 0;
        while (k >= 0 && k < N && T.tr[k] && miss < 2) {
          let pass;
          if (g.length >= 2) pass = smooth(g[g.length - 2], g[g.length - 1], k);
          else pass = smoothPair(k, g[g.length - 1]);
          if (pass) { g.push(k); miss = 0; } else miss++;
          k += dir;
        }
        g.slice(1).forEach(q => good.push(q));
      }
      good.sort((a, c) => a - c);
      function smoothPair(k, j) { const s = T.tr[k], r = T.tr[j]; return Math.abs(s.c - r.c) < 0.12 * r.c && s.tc < 0.3; }
      const k0 = good[0], k1 = good[good.length - 1];
      const clean = [];
      for (const k of good) clean.push({ y: st[k].y, s: T.tr[k] });
      if (clean.length < 3) continue;
      const yRootClean = clean[0].y - 0.5 * half / N;
      const yTip = clean[clean.length - 1].y + 0.5 * half / N;
      // extend straight to the centreline through the body (standard practice: wing area includes the part inside the body)
      const s0 = clean[0], s1 = clean[Math.min(3, clean.length - 1)];
      const lin = (q) => q(s0.s) + (q(s1.s) - q(s0.s)) * (0 - s0.y) / (s1.y - s0.y);
      const rootSec = Object.assign({}, s0.s, { xle: lin(q => q.xle), xte: lin(q => q.xte), zle: lin(q => q.zle), zte: lin(q => q.zte) });
      rootSec.c = Math.hypot(rootSec.xte - rootSec.xle, rootSec.zte - rootSec.zle);
      rootSec.inc = Math.atan2(rootSec.zle - rootSec.zte, rootSec.xte - rootSec.xle);
      const strips = [{ y: 0, s: rootSec, extrap: true }].concat(clean.map(q => ({ y: q.y, s: q.s })));
      strips.push({ y: yTip, s: (function () {
        const a = clean[clean.length - 2].s, c2 = clean[clean.length - 1].s, ya = clean[clean.length - 2].y, yb = clean[clean.length - 1].y;
        const q = (f) => f(c2) + (f(c2) - f(a)) * (yTip - yb) / (yb - ya);
        const r = Object.assign({}, c2, { xle: q(s => s.xle), xte: q(s => s.xte), zle: q(s => s.zle), zte: q(s => s.zte) });
        r.c = Math.hypot(r.xte - r.xle, r.zte - r.zle); r.inc = Math.atan2(r.zle - r.zte, r.xte - r.xle); return r;
      })(), extrap: true });
      strips.forEach(q => { const ta = GS.thinAirfoil(q.s.xn, q.s.zc); q.aL0 = ta.aL0; q.cm4 = ta.cm4; });
      surfaces.push({ name: T.name, strips, yRootClean, yTip, yLast: clean[clean.length - 1].y });
      if (T.name === 'wing') {
        if (yTip < 0.97 * half) notes.push(`Wing panel ends at ${(yTip * 1000).toFixed(0)} mm; parts beyond it (winglets, tip fins) are counted as drag only.`);
        if (yRootClean > 0.03 * half) notes.push(`Body found out to ${(yRootClean * 1000).toFixed(0)} mm from the centreline; the wing is carried straight through it (standard practice).`);
      }
    }
    if (asym > 0.02) notes.push('Model is not left/right symmetric (more than 2%). Only the right half is analysed.');
    // body: the centre section
    const c0 = st[0].secs.slice().sort((a, c) => c.c - a.c)[0];
    let body = null;
    const wing = surfaces.find(s => s.name === 'wing');
    if (c0 && wing && wing.yRootClean > 0.02 * half) {
      const L = c0.xte - c0.xle, h = c0.height, w = 2 * wing.yRootClean;
      body = { L, h, w, x0: c0.xle };
    }
    // tip fins: everything outboard of the wing tip
    let finArea = 0;
    if (wing) {
      for (let i = 0; i < p.length; i += 9) {
        const cy = (p[i + 1] + p[i + 4] + p[i + 7]) / 3;
        if (Math.abs(cy) <= wing.yLast) continue;
        const ux = p[i + 3] - p[i], uy = p[i + 4] - p[i + 1], uz = p[i + 5] - p[i + 2];
        const vx = p[i + 6] - p[i], vy = p[i + 7] - p[i + 1], vz = p[i + 8] - p[i + 2];
        const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
        const A = 0.5 * Math.hypot(nx, ny, nz);
        if (A > 0 && Math.abs(ny) / (2 * A) > 0.6) finArea += A;
      }
      // finArea = area of all side-facing faces outboard of the last wing slice = wetted area of both fins
      // (both faces each), less the two wing tip end caps (airfoil area ~ 0.685 t c)
      const ts = wing.strips[wing.strips.length - 2].s;
      finArea = Math.max(0, finArea - 2 * 0.685 * ts.tc * ts.c * ts.c);
    }
    return { half, b: 2 * half, surfaces, body, finWetted: finArea, notes, stations: st };
  };

  // ---------------------------------------------------------------- reference values
  GS.reference = function (wing) {
    let S = 0, cc = 0, xm = 0;
    const s = wing.strips;
    for (let i = 0; i < s.length - 1; i++) {
      const dy = s[i + 1].y - s[i].y, ca = s[i].s.c, cb = s[i + 1].s.c;
      const xa = s[i].s.xle, xb = s[i + 1].s.xle;
      S += 0.5 * (ca + cb) * dy;
      cc += (ca * ca + ca * cb + cb * cb) / 3 * dy;
      xm += (xa * ca + xb * cb) / 2 * dy;  // c-weighted LE position
    }
    S *= 2; cc *= 2; xm *= 2;
    const cbar = cc / S, b = 2 * s[s.length - 1].y;
    return { S, b, AR: b * b / S, cbar, xLEmac: xm / S };
  };

  // ---------------------------------------------------------------- vortex lattice
  function interpStrip(strips, y) {
    let k = 1; while (k < strips.length - 1 && strips[k].y < y) k++;
    const a = strips[k - 1], c = strips[k];
    const t = (y - a.y) / ((c.y - a.y) || 1);
    const L = (f) => f(a) + t * (f(c) - f(a));
    const xle = L(q => q.s.xle), xte = L(q => q.s.xte), zle = L(q => q.s.zle), zte = L(q => q.s.zte);
    // camber slope at chord fraction u: blend the two measured lines
    const ca = a.s, cb = c.s;
    const slope = (u) => {
      const sl = (sec) => sec.coef.reduce((s, a, i) => s + a * (i + 1) * PI * Math.cos((i + 1) * PI * u), 0);
      return sl(ca) + t * (sl(cb) - sl(ca));
    };
    return { xle, xte, zle, zte, slope, aL0: L(q => q.aL0), tc: L(q => q.s.tc) };
  }
  // Build a full-span lattice for all surfaces. ctrl = {surface:'wing', y0, y1 (fraction of half span), hinge (chord frac)}
  GS.lattice = function (geo, opt) {
    opt = opt || {};
    const ns = opt.nSpan || 20, nc = opt.nChord || 8;
    const pans = []; const strips = [];
    for (const surf of geo.surfaces) {
      const yT = surf.strips[surf.strips.length - 1].y;
      const nsS = surf.name === 'wing' ? ns : Math.max(6, Math.round(ns * 0.5));
      // half-cosine spacing: finer at the tip
      const yb = []; for (let i = 0; i <= nsS; i++) yb.push(yT * Math.sin(0.5 * PI * i / nsS));
      for (const side of [1, -1]) {
        for (let i = 0; i < nsS; i++) {
          const ya = yb[i], yc = yb[i + 1];
          const A = interpStrip(surf.strips, ya), C = interpStrip(surf.strips, yc), Mm = interpStrip(surf.strips, 0.5 * (ya + yc));
          const strip = { surf: surf.name, side, ya: side * ya, yb: side * yc, ym: side * 0.5 * (ya + yc),
            c: Math.hypot(Mm.xte - Mm.xle, Mm.zte - Mm.zle), tc: Mm.tc, panels: [], xle: Mm.xle, aL0: Mm.aL0 };
          const ctl = opt.ctrl && opt.ctrl.surface === surf.name && 0.5 * (ya + yc) >= opt.ctrl.y0 * yT && 0.5 * (ya + yc) <= opt.ctrl.y1 * yT;
          for (let j = 0; j < nc; j++) {
            const u0 = j / nc, u1 = (j + 1) / nc;
            const P = (S, u, y) => [S.xle + u * (S.xte - S.xle), side * y, S.zle + u * (S.zte - S.zle)];
            // corners: 1/4 line of the panel carries the bound vortex, 3/4 point is the control point
            const uq = u0 + 0.25 * (u1 - u0), u3 = u0 + 0.75 * (u1 - u0);
            const a = P(A, uq, ya), c = P(C, uq, yc);
            const cp = P(Mm, u3, 0.5 * (ya + yc));
            // local chord direction (with incidence) and spanwise direction
            const cdir = norm([Mm.xte - Mm.xle, 0, Mm.zte - Mm.zle]);
            const sdir = norm(sub(P(C, u3, yc), P(A, u3, ya)));
            const isFlap = ctl && u3 > opt.ctrl.hinge;
            const camb = Math.atan(Mm.slope(u3));
            const pan = { a: side > 0 ? a : c, b: side > 0 ? c : a, cp, cdir, sdir: side > 0 ? sdir : scale(sdir, -1), camb, isFlap,
              area: Math.abs(yc - ya) * (u1 - u0) * strip.c, strip: strips.length };
            strip.panels.push(pans.length); pans.push(pan);
          }
          strips.push(strip);
        }
      }
    }
    // normals and AIC
    const n = pans.length;
    // induced-velocity vectors (unit strength) of every horseshoe at every control point
    const V = new Array(n);
    for (let i = 0; i < n; i++) { V[i] = []; for (let j = 0; j < n; j++) V[i].push(horseshoe(pans[i].cp, pans[j].a, pans[j].b)); }
    return { pans, strips, V, nc };
  };
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
  function scale(a, s) { return [a[0] * s, a[1] * s, a[2] * s]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function norm(a) { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  GS._vec = { sub, add, scale, dot, cross, norm };
  // velocity at P from a finite vortex segment A->B of unit strength (Biot-Savart, Katz & Plotkin 10.115)
  function segment(P, A, B) {
    const r1 = sub(P, A), r2 = sub(P, B), r0 = sub(B, A);
    const c = cross(r1, r2), c2 = dot(c, c);
    const l1 = Math.hypot(...r1), l2 = Math.hypot(...r2);
    if (c2 < 1e-14 || l1 < 1e-9 || l2 < 1e-9) return [0, 0, 0];
    const k = (dot(r0, r1) / l1 - dot(r0, r2) / l2) / (4 * PI * c2);
    return scale(c, k);
  }
  // horseshoe: trailing leg from far aft (+x) to A, bound A->B, B to far aft
  function horseshoe(P, A, B) {
    const far = 1e4;
    const Af = [A[0] + far, A[1], A[2]], Bf = [B[0] + far, B[1], B[2]];
    return add(add(segment(P, Af, A), segment(P, A, B)), segment(P, B, Bf));
  }
  GS._horseshoe = horseshoe;

  function solve(A, bvec, n) {   // Gaussian elimination with partial pivoting
    const M = Float64Array.from(A), x = Float64Array.from(bvec);
    for (let k = 0; k < n; k++) {
      let p = k, mx = Math.abs(M[k * n + k]);
      for (let i = k + 1; i < n; i++) { const v = Math.abs(M[i * n + k]); if (v > mx) { mx = v; p = i; } }
      if (p !== k) { for (let j = 0; j < n; j++) { const t = M[k * n + j]; M[k * n + j] = M[p * n + j]; M[p * n + j] = t; } const t = x[k]; x[k] = x[p]; x[p] = t; }
      const d = M[k * n + k];
      for (let i = k + 1; i < n; i++) {
        const f = M[i * n + k] / d; if (!f) continue;
        for (let j = k; j < n; j++) M[i * n + j] -= f * M[k * n + j];
        x[i] -= f * x[k];
      }
    }
    for (let k = n - 1; k >= 0; k--) { let s = x[k]; for (let j = k + 1; j < n; j++) s -= M[k * n + j] * x[j]; x[k] = s / M[k * n + k]; }
    return x;
  }

  // one VLM solve at angle of attack alpha (rad) and control deflection delta (rad, + = trailing edge down)
  GS.solveCase = function (lat, alpha, delta) {
    const { pans, V } = lat, n = pans.length;
    const Vinf = [Math.cos(alpha), 0, Math.sin(alpha)];
    const N = pans.map(p => {
      // panel normal: rotate the up-normal of the chord plane nose-down by the camber slope (+flap)
      const up = norm(cross(p.sdir, p.cdir));          // sdir x cdir: points up for x aft, y right
      const t = p.camb - (p.isFlap ? delta : 0);   // + delta = trailing edge down = surface slopes down
      // tilt about the spanwise axis: chord direction rotated so the surface slopes down by t
      const c2 = add(scale(p.cdir, Math.cos(t)), scale(up, -Math.sin(t)));
      return norm(cross(p.sdir, c2));
    });
    const A = new Float64Array(n * n), rhs = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) A[i * n + j] = dot(V[i][j], N[i]);
      rhs[i] = -dot(Vinf, N[i]);
    }
    const G = solve(A, rhs, n);
    return { G, alpha, delta, Vinf };
  };
  // forces from circulation (rho = 1, V = 1). Returns CL, Cm about xref, CDi (Trefftz), strip cl
  GS.forces = function (lat, G, alpha, ref, xref, zref) {
    const { pans, strips } = lat;
    const Vinf = [Math.cos(alpha), 0, Math.sin(alpha)];
    const liftDir = [-Math.sin(alpha), 0, Math.cos(alpha)];
    let L = 0, My = 0;
    const r0 = [xref, 0, zref || 0];
    pans.forEach((p, i) => {
      const l = sub(p.b, p.a);
      const F = scale(cross(Vinf, l), G[i]);           // Kutta-Joukowski, rho = V = 1
      const mid = scale(add(p.a, p.b), 0.5);
      L += dot(F, liftDir);
      My += cross(sub(mid, r0), F)[1];
    });
    // strip circulation and Trefftz-plane induced drag
    const sg = strips.map(s => s.panels.reduce((a, k) => a + G[k], 0));
    const pts = strips.map(s => {        // trailing-edge points of strip edges in the y-z plane
      const pa = pans[s.panels[0]];
      return { ya: pa.a[1], za: pa.a[2], yb: pa.b[1], zb: pa.b[2] };
    });
    let Di = 0;
    for (let i = 0; i < strips.length; i++) {
      const P = pts[i], ym = 0.5 * (P.ya + P.yb), zm = 0.5 * (P.za + P.zb);
      const dy = P.yb - P.ya, dz = P.zb - P.za, ds = Math.hypot(dy, dz);
      const nrm = [-dz / ds, dy / ds];   // in-plane normal of the strip (points up for dy>0)
      let wn = 0;
      for (let j = 0; j < strips.length; j++) {
        const Q = pts[j];
        // trailing vortex pair of strip j: +G at its 'a' edge, -G at its 'b' edge (2D point vortices)
        for (const [yy, zz, s] of [[Q.ya, Q.za, -sg[j]], [Q.yb, Q.zb, sg[j]]]) {
          const ry = ym - yy, rz = zm - zz, r2 = ry * ry + rz * rz;
          if (r2 < 1e-12) continue;
          // velocity from a 2D vortex aligned with +x, strength s: (v,w) = s/(2pi r^2) * (-rz, ry)
          const v = -s * rz / (2 * PI * r2), w = s * ry / (2 * PI * r2);
          wn += v * nrm[0] + w * nrm[1];
        }
      }
      Di += -0.5 * sg[i] * wn * ds;
    }
    const q = 0.5;
    const cls = strips.map((s, i) => 2 * sg[i] / s.c);
    return { CL: L / (q * ref.S), Cm: My / (q * ref.S * ref.cbar), CDi: Di / (q * ref.S), cls, sg };
  };

  // ---------------------------------------------------------------- atmosphere & viscous drag
  GS.isa = function (h, dT) {
    const g = 9.80665, R = 287.053;
    const T0 = 288.15 + (dT || 0);
    let T, p;
    if (h < 11000) { T = T0 - 0.0065 * h; p = 101325 * Math.pow((288.15 - 0.0065 * h) / 288.15, g / (0.0065 * R)); }
    else { const p11 = 22632.06; T = T0 - 71.5; p = p11 * Math.exp(-g * (h - 11000) / (R * 216.65)); }
    const rho = p / (R * T), mu = 1.458e-6 * Math.pow(T, 1.5) / (T + 110.4);
    return { T, p, rho, mu, nu: mu / rho };
  };
  // section profile drag at low Reynolds number. Generic model fitted (fit_cd.py) to NeuralFoil polars of six
  // 9-12 % airfoils (this glider's own section, SD7037, MH45, NACA 0010, NACA 2412, E387), Re 50k-800k:
  // rms error 14 %. The drag bucket centre follows the camber through the thin-airfoil zero-angle lift cl0.
  // cd = (a0 + a1/sqrt(Re))*FF(t/c)*rough + b0 (2e5/Re)^b1 (cl - clm)^2 + c0 max(0, cl - clm - d)^3,  clm = k cl0 + m
  GS.CD = { a0: 0.00006, a1: 4.48126, b0: 0.01551, b1: 0.18969, k: 0.77155, m: 0.1707, c0: 0.00769, d: 0.22175 };
  GS.cdProfile = function (cl, Re, tc, rough, cl0, clmOverride) {
    const P = GS.CD, R = Math.max(Re, 2e4);
    const ff = (1 + 2 * tc + 60 * Math.pow(tc, 4)) / (1 + 0.2 + 60 * 1e-4);
    const clm = clmOverride != null ? clmOverride : P.k * (cl0 || 0) + P.m;
    const dcl = cl - clm, over = Math.max(0, dcl - P.d);
    return (P.a0 + P.a1 / Math.sqrt(R)) * ff * (rough || 1) + P.b0 * Math.pow(2e5 / R, P.b1) * dcl * dcl + P.c0 * over * over * over;
  };
  // section maximum lift, NeuralFoil on the glider's 10 % reflexed section, Re 60k-500k (within 0.02)
  GS.clmaxAuto = (Re) => Math.min(1.35, Math.max(0.7, 1.02 + 0.235 * Math.log10(Math.max(Re, 2e4) / 1e5)));
  GS.cfTurb = (Re) => 0.455 / Math.pow(Math.log10(Math.max(Re, 1e4)), 2.58);

  // ---------------------------------------------------------------- full analysis
  // cfg: {mass kg, xcg m (from nose), alt m, dT K, clmax, rough, ctrl{y0,y1,hinge,maxDeg}, extraCDA m^2}
  GS.analyse = function (geo, cfg) {
    const wing = geo.surfaces.find(s => s.name === 'wing');
    const ref = GS.reference(wing);
    const lat = GS.lattice(geo, { nSpan: cfg.nSpan || 20, nChord: cfg.nChord || 8, ctrl: cfg.ctrl });
    const da = 2 * D2R, dd = 2 * D2R;
    const c0 = GS.solveCase(lat, 0, 0), ca = GS.solveCase(lat, da, 0), cd = GS.solveCase(lat, 0, dd);
    const Gα = c0.G.map((g, i) => (ca.G[i] - g) / da), Gδ = c0.G.map((g, i) => (cd.G[i] - g) / dd);
    const xr = ref.xLEmac + 0.25 * ref.cbar;
    const f0 = GS.forces(lat, c0.G, 0, ref, xr), fa = GS.forces(lat, ca.G, da, ref, xr), fd = GS.forces(lat, cd.G, 0, ref, xr);
    const CL0 = f0.CL, CLa = (fa.CL - f0.CL) / da, CLd = (fd.CL - f0.CL) / dd;
    let Cm0 = f0.Cm, Cma = (fa.Cm - f0.Cm) / da, Cmd = (fd.Cm - f0.Cm) / dd;
    // body: Gilruth-White / Raymer fuselage pitching-moment slope, per radian, destabilising
    let dCmaBody = 0, bodyCDA = 0, bodyWet = 0;
    const atm = GS.isa(cfg.alt || 0, cfg.dT || 0);
    if (geo.body) {
      const B = geo.body, xq = Math.min(0.65, Math.max(0.1, (xr - B.x0) / B.L));   // chart covers 10-65 %          // quarter-MAC position as fraction of body length
      const Kf = Math.max(0.002, 0.0052 - 0.0243 * xq + 0.1233 * xq * xq); // quadratic through Raymer fig. 16.14 (Gilruth-White) read at 10/30/60 %
      dCmaBody = Kf * B.w * B.w * B.L / (ref.cbar * ref.S) * (180 / PI);
      const dmean = 0.5 * (B.w + B.h), f = B.L / dmean;
      bodyWet = PI * dmean * B.L * Math.pow(1 - 2 / f, 2 / 3) * (1 + 1 / (f * f));
      bodyCDA = { wet: bodyWet, ff: 1 + 60 / Math.pow(f, 3) + f / 400 };
    }
    Cma += dCmaBody;
    const xnp = xr - Cma / CLa * ref.cbar;
    const W = cfg.mass * 9.80665;
    const xcg = cfg.xcg != null ? cfg.xcg : xnp - 0.08 * ref.cbar;
    const SM = (xnp - xcg) / ref.cbar;
    // moments about the CG: Cm_cg = Cm_ref + CL (xcg - xref)/cbar
    const shift = (xcg - xr) / ref.cbar;
    const clmaxFix = cfg.clmax || null, clmaxScale = cfg.clmaxScale || 1, rough = cfg.rough || 1, maxD = (cfg.ctrl && cfg.ctrl.maxDeg != null ? cfg.ctrl.maxDeg : 15) * D2R;
    // section zero-lift-drag lift coefficient: reflexed/cambered mean line shifts the drag bucket
    const pts = [];
    const untrimmed = Math.abs(Cmd) < 1e-6 && Math.abs(CLd) < 1e-6;
    const finCDA = (geo.finWetted || 0);
    for (let CLt = 0.05; CLt <= 1.6; CLt += 0.01) {
      // solve [CLa CLd; Cma+CLa*shift  Cmd+CLd*shift] [a d] = [CLt-CL0, -(Cm0+CL0*shift)]
      const a11 = CLa, a12 = CLd, a21 = Cma + CLa * shift, a22 = Cmd + CLd * shift;
      const b1 = CLt - CL0, b2 = -(Cm0 + CL0 * shift);
      const det = a11 * a22 - a12 * a21;
      let al, de;
      if (untrimmed) { al = b1 / a11; de = 0; }      // no control surface: polar at the CL asked, moment not balanced
      else { if (Math.abs(det) < 1e-9) break; al = (b1 * a22 - a12 * b2) / det; de = (a11 * b2 - a21 * b1) / det; }
      const G = c0.G.map((g, i) => g + al * Gα[i] + de * Gδ[i]);
      const F = GS.forces(lat, G, al, ref, xr);
      // speed from lift = weight cos(gamma); iterate gamma
      let gam = 0, V = 0, CD = 0, CDp = 0, CDb = 0, CDf = 0, maxRatio = 0, Reroot = 0, Retip = 0;
      for (let it = 0; it < 4; it++) {
        V = Math.sqrt(2 * W * Math.cos(gam) / (atm.rho * ref.S * F.CL));
        CDp = 0; maxRatio = 0;
        lat.strips.forEach((s, i) => {
          const Re = V * s.c / atm.nu;
          const w = Math.abs(s.yb - s.ya) * s.c;
          CDp += GS.cdProfile(F.cls[i], Re, s.tc, rough, -2 * PI * s.aL0, cfg.clmDrag) * w;
          const ratio = F.cls[i] / ((clmaxFix || GS.clmaxAuto(Re)) * clmaxScale); if (s.surf === 'wing' && ratio > maxRatio) maxRatio = ratio;
        });
        CDp /= ref.S;
        CDb = 0;
        if (geo.body) { const ReL = V * geo.body.L / atm.nu; CDb = GS.cfTurb(ReL) * bodyCDA.ff * bodyCDA.wet / ref.S; }
        CDf = finCDA ? GS.cfTurb(V * 0.1 / atm.nu) * 1.1 * finCDA / ref.S : 0;
        CD = (F.CDi + CDp + CDb + CDf) * 1.05 + (cfg.extraCDA || 0) / ref.S;   // +5% interference and gaps
        gam = Math.atan(CD / F.CL);
      }
      const ws = lat.strips.filter(s => s.surf === 'wing');
      Reroot = V * Math.max(...ws.map(s => s.c)) / atm.nu; Retip = V * Math.min(...ws.map(s => s.c)) / atm.nu;
      const ok = Math.abs(de) <= maxD;
      pts.push({ CL: F.CL, alpha: al / D2R, delta: de / D2R, V, sink: V * Math.sin(gam), LD: F.CL / CD, CD, CDi: F.CDi, CDp, CDb, CDf,
        gamma: gam / D2R, stallRatio: maxRatio, Reroot, Retip, trimOK: ok, cls: F.cls });
      if (maxRatio > 1.0) break;
    }
    const flyable = pts.filter(p => p.stallRatio <= 1 && p.trimOK);
    const best = flyable.reduce((a, p) => (!a || p.LD > a.LD ? p : a), null);
    const minSink = flyable.reduce((a, p) => (!a || p.sink < a.sink ? p : a), null);
    const stall = pts.length ? pts.filter(p => p.stallRatio <= 1).slice(-1)[0] : null;
    // efficiency factor from the induced drag at moderate CL
    const mid = pts.find(p => p.CL >= 0.5) || pts[pts.length - 1];
    const e = mid ? mid.CL * mid.CL / (PI * ref.AR * mid.CDi) : NaN;
    return { ref, lat, atm, CL0, CLa, CLd, Cm0, Cma, Cmd, dCmaBody, xref: xr, xnp, xcg, SM, W,
      wingLoading: cfg.mass / ref.S, e, untrimmed, polar: pts, best, minSink, stall, bodyWet, finWetted: finCDA,
      cgForSM: (sm) => xnp - sm * ref.cbar };
  };

  // convenience: everything from triangles
  GS.run = function (tris, frame, cfg) {
    const p = GS.toBody(tris, frame);
    const geo = GS.extract(p, cfg.extract);
    return { p, geo, res: GS.analyse(geo, cfg) };
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = GS; else root.GS = GS;
})(typeof self !== 'undefined' ? self : this);
