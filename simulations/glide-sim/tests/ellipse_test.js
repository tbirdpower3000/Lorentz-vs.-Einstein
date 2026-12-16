// Direct geometry (no STL): elliptic planform, flat plate, straight quarter-chord line -> e should be ~1
const GS = require('../glidesim-core.js');
function geoEllipse(half, c0, n) {
  const strips = [];
  for (let i = 0; i <= n; i++) {
    const y = half * Math.sin(0.5 * Math.PI * i / n), c = c0 * Math.sqrt(Math.max(1 - (y / half) ** 2, 1e-6));
    const xn = [], zc = []; for (let k = 0; k <= 40; k++) { xn.push(k / 40); zc.push(0); }
    strips.push({ y, s: { xle: 0.25 * (c0 - c), xte: 0.25 * (c0 - c) + c, zle: 0, zte: 0, c, inc: 0, tc: 0.1, xn, zc, coef: [0, 0, 0, 0] }, aL0: 0 });
  }
  return { surfaces: [{ name: 'wing', strips, yTip: half, yRootClean: 0 }], body: null, finWetted: 0 };
}
for (const [AR, ns] of [[6, 20], [6, 40], [10, 30]]) {
  const half = 0.6, c0 = 4 * 2 * half / (Math.PI * AR);
  const geo = geoEllipse(half, c0, 200);
  const r = GS.analyse(geo, { mass: 1, nSpan: ns, nChord: 6, ctrl: null });
  const p = r.polar.find(q => q.CL >= 0.5);
  const helm = 2 * Math.PI * AR / (2 + Math.sqrt(AR * AR + 4));
  console.log(`ellipse AR ${r.ref.AR.toFixed(2)} ns ${ns}: CLa ${r.CLa.toFixed(3)} (Helmbold ${helm.toFixed(3)}, lifting line ${(2 * Math.PI / (1 + 2 / AR)).toFixed(3)})  e ${(p.CL ** 2 / (Math.PI * r.ref.AR * p.CDi)).toFixed(4)}`);
}
