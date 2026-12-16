const GS = require('../glidesim-core.js'); const fs = require('fs');
const b = fs.readFileSync(process.argv[2]); const t = GS.parseSTL(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
const fr = GS.autoFrame(t); const p = GS.toBody(t, fr); const g = GS.extract(p);
for (const s of g.stations) console.log(s.y.toFixed(3), s.secs.map(q => `[x ${q.xle.toFixed(3)}-${q.xte.toFixed(3)} c ${q.c.toFixed(3)} tc ${q.tc.toFixed(3)} inc ${(q.inc*57.3).toFixed(2)}]`).join(' '));
