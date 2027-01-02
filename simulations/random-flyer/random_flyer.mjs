// The random flyer: GEO-VR's balloon-drop mission (hab/mission.js, unchanged) run thousands of times with seeded random
// changes to the things we don't know exactly. Idea from GEO-VR's random wearer (scripts/random-wearer.cjs): a seeded
// random number maker (mulberry32), so the same seed gives the same runs and any bad case can be replayed.
//   node random_flyer.mjs [--n 4000] [--seed 20261216] [--out results.json]
// Every range below is an ASSUMPTION, labelled with why; a measurement replaces it later.
import { run } from './hab/mission.js';
import { PRESETS, windAt } from './hab/winds.js';
import { gliderOf, cruise } from './hab/glider.js';
import { Worker, isMainThread, parentPort, workerData } from 'worker_threads';
import fs from 'fs'; import os from 'os'; import { fileURLToPath } from 'url';

const D2R = Math.PI / 180;
export function rng(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const gauss = (r) => { let u = 0; while (u === 0) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

// The unknowns: nominal value, how it is drawn, and why (shown on the page).
export const UNKNOWNS = {
  windK:   { nom: 1, unit: 'x preset', draw: (r) => Math.exp(0.3 * gauss(r)), lo: Math.exp(-0.3 * 1.2816), hi: Math.exp(0.3 * 1.2816), why: 'Day-to-day wind strength vs the typical profile: log-normal, 1 sigma = 30% (assumed; real launch-day forecasts replace it)' },
  windDir: { nom: 0, unit: 'deg', draw: (r) => 25 * gauss(r), lo: -32, hi: 32, why: 'Whole wind profile turned left or right of due east-west: 1 sigma = 25 deg (assumed)' },
  veer:    { nom: 0, unit: 'deg', draw: (r) => 30 * gauss(r), lo: -38, hi: 38, why: 'Wind direction turning with height (ground to 30 km), linear: 1 sigma = 30 deg (assumed). Turning the whole profile alone changes nothing but the map; turning with height does' },
  gust:    { nom: 0, unit: 'm/s', draw: () => 3, lo: 0, hi: 3, why: 'Random wind added at each height row, east and north separately: 1 sigma = 3 m/s (assumed)' },
  massKg:  { nom: 1.668, unit: 'kg', draw: (r) => clamp(1.668 + 0.04 * gauss(r), 1.55, 1.814), lo: 1.668 - 0.051, hi: 1.668 + 0.051, why: 'Built mass: planned 1,668 g; printed-part density spread gives about +-75 g (taken as 2 sigma); capped at the 1,814 g (4 lb) limit' },
  glideRatio: { nom: 13, unit: '', draw: (r) => 11 + 4.3 * r(), lo: 11.43, hi: 14.87, why: 'Best glide ratio at sea level, flat between 11 and 15.3: from below the design guess (12) up to the STL glide simulator\'s smooth-skin 15.3' },
  dragArea: { nom: 0.008, unit: 'm2', draw: (r) => 0.008 * Math.exp(0.2 * gauss(r)), lo: 0.008 * Math.exp(-0.2 * 1.2816), hi: 0.008 * Math.exp(0.2 * 1.2816), why: 'Zero-lift drag area: 1 sigma = 20% around the design 0.008 m2 (rough print, bay hatches)' },
  releaseM: { nom: 28000, unit: 'm', draw: (r) => Math.min(28000, 29000 + 2000 * gauss(r) - 300), lo: 25140, hi: 28000, why: 'Release planned at 28 km, but the balloon bursts at about 29 km +-2 km (maker data); an early burst forces release about 300 m lower' },
  climb:   { nom: 5, unit: 'm/s', draw: (r) => clamp(5 + 0.6 * gauss(r), 3.5, 6.5), lo: 4.23, hi: 5.77, why: 'Balloon climb rate: 5 m/s planned, 1 sigma = 0.6 m/s (fill accuracy); slower climb = more time drifting' },
  battFrac: { nom: 1, unit: 'of 50 Wh', draw: (r) => 0.6 + 0.4 * r(), lo: 0.64, hi: 0.96, why: 'Battery left after the cold climb (about -55 C): flat 60% to 100% of 50 Wh unless the pack is heated (assumed)' },
  eta:     { nom: 0.45, unit: '', draw: (r) => clamp(0.45 + 0.06 * gauss(r), 0.3, 0.6), lo: 0.373, hi: 0.527, why: 'Motor + propeller efficiency: 45% design, 1 sigma = 0.06 (prop not chosen yet)' },
};
export const KEYS = Object.keys(UNKNOWNS);

const baseSpec = JSON.parse(fs.readFileSync(new URL('./hab/hab-glider.json', import.meta.url)));
function specWith(p) {
  const s = JSON.parse(JSON.stringify(baseSpec));
  s.figures.massTakeoff.value = p.massKg; s.figures.dragArea.value = p.dragArea;
  s.otherFigures.glideRatio = { value: p.glideRatio, unit: '' };
  return s;
}
// the season's typical profile, made stronger or weaker, turned, and with random wind at each row
function windWith(season, p, r) {
  const rows = PRESETS[season].rows;
  return { rows: rows.map((w) => { const a = (p.windDir + p.veer * w.h / 30000) * D2R, c = Math.cos(a), s = Math.sin(a); const e = w.e * p.windK, n = w.n * p.windK; const ge = r ? p.gust * gauss(r) : 0, gn = r ? p.gust * gauss(r) : 0;
    return { h: w.h, e: e * c - n * s + ge, n: e * s + n * c + gn }; }) };
}
export function fly(season, p, r) {
  const spec = specWith(p), wind = windWith(season, p, r);
  const m = run({ spec, wind, releaseM: p.releaseM, batteryWh: 50 * p.battFrac, climbRate: p.climb, eta: p.eta });
  const gd = Math.hypot(m.glideEnd.e, m.glideEnd.n);
  // the motor's reach from the glide's end (same sums as mission.js), so "margin" = reach - distance still to go
  const gl = gliderOf(spec), w = windAt(wind, 300), u = gd > 1 ? { x: -m.glideEnd.e / gd, y: -m.glideEnd.n / gd } : { x: 0, y: 0 };
  const head = -(w.e * u.x + w.n * u.y), c = cruise(gl, 300, head, p.eta);
  const reach = c ? 0.8 * 50 * p.battFrac * 3600 / c.J : 0;
  return { home: m.finalDist <= 200, glideHome: m.overHomeM !== null, overHomeM: m.overHomeM, driftKm: Math.hypot(m.ascent.e, m.ascent.n) / 1e3,
    glideShortKm: gd / 1e3, reachKm: reach / 1e3, marginKm: (gd <= 200 ? Infinity : (reach - gd) / 1e3), land: { e: m.final.e / 1e3, n: m.final.n / 1e3 },
    glideEnd: { e: m.glideEnd.e / 1e3, n: m.glideEnd.n / 1e3 }, maxMach: m.maxMach };
}
const nominal = () => Object.fromEntries(KEYS.map((k) => [k, k === 'gust' ? 0 : UNKNOWNS[k].nom]));
function batch(season, seed, i0, i1) {
  const out = [];
  for (let i = i0; i < i1; i++) { const r = rng(seed ^ Math.imul(i + 1, 0x9e3779b1) ^ (season === 'winter' ? 0 : 0x5bd1e995));
    const p = Object.fromEntries(KEYS.map((k) => [k, UNKNOWNS[k].draw(r)])); out.push({ i, p, ...fly(season, p, r) }); }
  return out;
}

if (!isMainThread) { parentPort.postMessage(batch(workerData.season, workerData.seed, workerData.i0, workerData.i1)); }
else if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
  const N = +arg('n', 4000), SEED = +arg('seed', 20261216) >>> 0, OUT = arg('out', new URL('./results.json', import.meta.url).pathname);
  const T = Math.max(1, os.cpus().length), t0 = Date.now(), res = {};
  for (const season of ['winter', 'summer']) {
    const parts = await Promise.all(Array.from({ length: T }, (_, j) => new Promise((ok, no) => {
      const i0 = Math.floor(j * N / T), i1 = Math.floor((j + 1) * N / T);
      const w = new Worker(fileURLToPath(import.meta.url), { workerData: { season, seed: SEED, i0, i1 } }); w.on('message', ok); w.on('error', no); })));
    const runs = parts.flat();
    // one-at-a-time swings (tornado): each unknown at its 10% and 90% value, the rest nominal, no random gusts
    const base = fly(season, nominal(), null), swing = {};
    for (const k of KEYS.filter((k) => k !== 'gust')) { const lo = fly(season, { ...nominal(), [k]: UNKNOWNS[k].lo }, null), hi = fly(season, { ...nominal(), [k]: UNKNOWNS[k].hi }, null);
      swing[k] = { lo: { glideShortKm: lo.glideShortKm, reachKm: lo.reachKm }, hi: { glideShortKm: hi.glideShortKm, reachKm: hi.reachKm } }; }
    res[season] = { base, swing, runs };
    console.log(season, runs.length, 'runs', ((Date.now() - t0) / 1e3).toFixed(0) + ' s');
  }
  fs.writeFileSync(OUT, JSON.stringify({ seed: SEED, n: N, made: new Date().toISOString(), geoVrCommit: 'ca45271', unknowns: Object.fromEntries(KEYS.map((k) => [k, { nom: UNKNOWNS[k].nom, unit: UNKNOWNS[k].unit, lo: UNKNOWNS[k].lo, hi: UNKNOWNS[k].hi, why: UNKNOWNS[k].why }])), ...res }));
  console.log('wrote', OUT);
}
