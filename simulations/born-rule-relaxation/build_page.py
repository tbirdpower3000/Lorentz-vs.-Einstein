"""Assemble index.html from head.part + style.part + body.part and the results.
Usage: python build_page.py full_K2.json full_K3.json ... signal_results.json"""
import json, sys, math
import numpy as np

import glob
relax = []
for f in sys.argv[1:-1]:
    relax += json.load(open(f))
relax.sort(key=lambda r: r['M'])
# extra random-phase seeds: seed_K*_s*.json (no control runs)
for r in relax:
    taus = [r['tau']]
    for f in sorted(glob.glob(f"results/seed_K{int(round(math.sqrt(r['M'])))}_s*.json")):
        taus += [x['tau'] for x in json.load(open(f))]
    r['taus'] = taus
    r['tau_seed1'] = r['tau']
    r['tau'] = float(np.exp(np.mean(np.log(taus))))
sig = json.load(open(sys.argv[-1]))

M = np.array([r['M'] for r in relax], float)
tau = np.array([r['tau'] for r in relax], float)
slope, icpt = np.polyfit(np.log(M), np.log(tau), 1)
r16 = next(r for r in relax if r['M'] == 16)
hbar, me = 1.054571817e-34, 9.1093837015e-31
ell = 1e-9 / math.pi
tunit = me * ell ** 2 / hbar

a0, b0 = np.array(sig['s1.0']['a']), np.array(sig['s1.0']['b'])
a6, b6 = np.array(sig['s0.6']['a']), np.array(sig['s0.6']['b'])
eqmax = float(np.max(np.abs(b0 - a0)))
d6 = b6 - a6
i6 = int(np.argmax(np.abs(d6)))
qdiff = max(abs(u - v) for u, v in zip(sig['quantum_a'], sig['quantum_b']))

for r in relax:
    print(f"M={r['M']:2d} taus={[round(x,2) for x in r['taus']]} gmean={r['tau']:.3f} H0={r['H'][0]:.3f} Hend={r['H'][-1]:.4f} control max={max(r['H_control']):.4f} floor={r['floor']:.4f} min={r['seconds']/60:.0f}")
print(f'slope {slope:.3f}; tau16 {r16["tau"]:.3f}; tunit {tunit:.3e} s; signal {abs(d6[i6]):.4f} vs eq {eqmax:.4f} -> x{abs(d6[i6])/eqmax:.0f}')

def sci(v):
    e = int(math.floor(math.log10(abs(v)))); m = v / 10 ** e
    sup = str(e).translate(str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))
    return f'{m:.1f}×10{sup}'

slope_s = f'{slope:.2f}'.replace('-', '−')
if abs(slope + 1) < 0.25:
    note = 'Our exponent agrees with that law within the scatter between random waves of the same size.'
else:
    note = f'Our exponent differs from −1. Likely causes: only four random waves per size, coarse 16 × 16 cells, and a fit window that ends at the noise floor; the spread between waves of the same size is large. More runs are needed to settle it.'
rep = {
    '__SLOPE__': slope_s, '__SLOPENOTE__': note,
    '__TAU16__': f"τ = {r16['tau']:.2f}", '__HALF16__': f"{r16['tau']*math.log(2):.1f}",
    '__SIGX__': f'{abs(d6[i6])/eqmax:.0f}',
    '__CTRLMAX__': f"{max(max(r['H_control']) for r in relax):.4f}",
    '__FLOOR__': f"{relax[0]['floor']:.4f}", '__NPART__': f"{relax[0]['N']:,}",
    '__TUNIT__': sci(tunit), '__TREAL__': sci(tunit * r16['tau']),
    '__QDIFF__': sci(qdiff), '__EQMAX__': f'{eqmax:.4f}',
    '__NEQMAX__': f'{abs(d6[i6]):.2f}', '__NEQBASE__': f'{a6[i6]:.2f}', '__NEQT__': f"{sig['t'][i6]:.1f}",
    '__MIN__': f"{round(np.mean([r['seconds'] for r in relax])/60)}",
}
body = open('body.part').read()
for k, v in rep.items():
    body = body.replace(k, v)
slim = [dict(M=r['M'], tau=r['tau'], tmin=min(r['taus']), tmaxs=max(r['taus']), t=[round(x, 3) for x in r['t']], H=[round(x, 5) for x in r['H']],
             H_control=[round(x, 5) for x in r['H_control']]) for r in relax]
ssl = dict(t=[round(x, 3) for x in sig['t']], **{k: {kk: [round(x, 4) for x in vv] for kk, vv in sig[k].items()} for k in ['s1.0', 's0.6']})
body = body.replace('/*RELAX*/null', json.dumps(slim, separators=(',', ':'))).replace('/*SIGNAL*/null', json.dumps(ssl, separators=(',', ':')))
pre_script = body.split('<script>')[0]
assert '__' not in pre_script, [l for l in pre_script.splitlines() if '__' in l][:3]
open('index.html', 'w').write(open('head.part').read() + open('style.part').read() + '</head>\n' + body)
print('wrote index.html')
