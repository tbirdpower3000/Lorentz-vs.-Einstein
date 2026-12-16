"""Fill template.html with simulation results -> index.html.
Usage: python build_page.py results1.json [results2.json ...]
Adds: omega_max (grain cutoff), validity flags, fitted temperature."""
import json, sys, math
import numpy as np
from scipy.optimize import minimize_scalar

runs = []
for f in sys.argv[1:]:
    runs += json.load(open(f))

def omega_max(Lam, vsup=1.5):
    k = np.linspace(0, 20 * Lam, 400001)
    return float(np.max(vsup * k - np.sqrt(k ** 2 + k ** 4 / Lam ** 2)))

def thermal(w, T):
    return 1 / (np.exp(w / T) - 1)

for r in runs:
    wm = omega_max(r['Lam'])
    r['omega_max'] = wm
    w = np.array(r['omega']); b = np.array(r['beta2'])
    a = np.array(r['alpha2'])
    unit = np.abs(a - b - 1) < 0.01
    r['valid'] = [bool(u and wi < wm) for u, wi in zip(unit, w)]
    sel = (w <= wm / 2) & unit
    if r['Lam'] == 10:
        sel = unit
    ws, bs = w[sel], b[sel]
    res = minimize_scalar(lambda T: np.sum((np.log(bs) - np.log(thermal(ws, T))) ** 2), bounds=(0.01, 1), method='bounded')
    r['T_fit'] = float(res.x)
    r['fit_points'] = int(sel.sum())
    ratio = b[np.array(r['valid'])] / thermal(w[np.array(r['valid'])], r['T_pred'])
    r['max_err'] = float(np.max(np.abs(ratio - 1))) if len(ratio) else None
    r['norm_err'] = float(np.max(np.abs(np.array(r['norm_total']) - 1)))
    r['ab_err'] = float(np.max(np.abs((a - b - 1)[np.array(r['valid'])])))
    print(f"kappa={r['kappa']} Lam={r['Lam']}: omega_max={wm:.3f}  T_fit={r['T_fit']:.4f} vs {r['T_pred']:.4f} "
          f"({100*r['T_fit']/r['T_pred']:.1f}%, {r['fit_points']} pts)  max_err(valid)={r['max_err']}  "
          f"norm_err={r['norm_err']:.1e}  ab_err={r['ab_err']:.1e}  minutes={r['seconds']/60:.0f}")

main = next(r for r in runs if r['kappa'] == 1 and r['Lam'] == 10)
k05 = next((r for r in runs if r['kappa'] == 0.5), None)
by = {r['Lam']: r for r in runs if r['kappa'] == 1}

s = open('template.html').read()
rep = {
    '__NCHECK__': '10',
    '__MAXERR__': f"{100*main['max_err']:.1f}%",
    '__NGRID__': '8,192',
    '__NORMERR__': f"{max(r['norm_err'] for r in runs):.0e}".replace('e-0', '×10⁻').replace('e-', '×10⁻'),
    '__ABERR__': f"{main['ab_err']:.0e}".replace('e-0', '×10⁻').replace('e-', '×10⁻'),
    '__TFIT1__': f"{main['T_fit']:.4f}",
    '__TFIT05__': f"{k05['T_fit']:.4f}" if k05 else 'n/a',
    '__G10__': f"{100*abs(main['T_fit']/main['T_pred']-1):.1f}%",
    '__G4__': f"{100*by[4]['T_fit']/by[4]['T_pred']:.1f}%",
    '__G2__': f"{100*by[2]['T_fit']/by[2]['T_pred']:.0f}%",
    '__WM2__': f"{by[2]['omega_max']:.2f}", '__WM4__': f"{by[4]['omega_max']:.2f}", '__WM10__': f"{by[10]['omega_max']:.2f}",
    '__MINUTES__': f"{round(np.mean([r['seconds'] for r in runs])/60)}",
}
for k, v in rep.items():
    s = s.replace(k, v)
s = s.replace('/*DATA*/null', json.dumps(runs, separators=(',', ':')))
assert '__' not in s.split('<script>')[0].replace('__cc', ''), [l for l in s.splitlines() if '__' in l][:5]
open('index.html', 'w').write(s)
json.dump(runs, open('hawking_results.json', 'w'), indent=1)
print('wrote index.html')
