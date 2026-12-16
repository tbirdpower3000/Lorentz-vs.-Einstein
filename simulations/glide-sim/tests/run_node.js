// usage: node run_node.js file.stl [mass_kg] [scale]  -> JSON summary
const GS = require('../glidesim-core.js'); const fs = require('fs');
const f = process.argv[2], mass = +(process.argv[3] || 1), scale = +(process.argv[4] || 1);
const b = fs.readFileSync(f); const t = GS.parseSTL(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
const fr = GS.autoFrame(t); fr.scale = scale;
const t0 = Date.now();
const ctrl = process.env.CTRL ? JSON.parse(process.env.CTRL) : { surface: 'wing', y0: 0.3, y1: 0.95, hinge: 0.78, maxDeg: 20 };
const cfg = { mass, alt: 0, clmax: 1.0, ctrl, xcg: process.env.XCG ? +process.env.XCG : undefined };
const { geo, res } = GS.run(t, fr, cfg);
const r = res;
const out = { frame: fr, ms: Date.now() - t0, surfaces: geo.surfaces.map(s => ({ name: s.name, n: s.strips.length, yRoot: s.yRootClean, yTip: s.yTip,
  root: { c: s.strips[0].s.c, xle: s.strips[0].s.xle, incDeg: s.strips[1].s.inc * 57.2958, tc: s.strips[1].s.tc, aL0deg: s.strips[1].aL0 * 57.2958 },
  tip: { c: s.strips.at(-1).s.c, xle: s.strips.at(-1).s.xle, incDeg: s.strips.at(-2).s.inc * 57.2958 } })),
  body: geo.body, finWet: geo.finWetted, notes: geo.notes,
  ref: r.ref, CL0: r.CL0, CLa: r.CLa, CLd: r.CLd, Cm0: r.Cm0, Cma: r.Cma, Cmd: r.Cmd, dCmaBody: r.dCmaBody, xnp: r.xnp, xref: r.xref, xcg: r.xcg, SM: r.SM, e: r.e,
  best: r.best && (({ cls, ...p }) => p)(r.best), minSink: r.minSink && (({ cls, ...p }) => p)(r.minSink), stall: r.stall && (({ cls, ...p }) => p)(r.stall),
  panels: r.lat.pans.length, untrimmed: r.untrimmed, cdiAt05: (r.polar.find(p=>p.CL>=0.5)||{}).CDi };
console.log(JSON.stringify(out, (k, v) => typeof v === 'number' ? +v.toPrecision(5) : v, 1));
