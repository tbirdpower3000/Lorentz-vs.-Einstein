"""Fill page.part.html with numbers from results.json -> index.html"""
import json, math, os
d = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(d, 'results.json')))
def sci(v, n=1):
    e = int(math.floor(math.log10(abs(v)))); m = v / 10**e
    if round(m, n) >= 10: m /= 10; e += 1
    sup = str(e).translate(str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))
    return f'{m:.{n}f}×10{sup}'
good = {r['target']: r for r in R['sizing']['rows'] if r['scenario'].startswith('good')}
b = good['project benchmark eps']
g = {r['sens']: r for r in R['grain']['rows']}
ns = R['no_signal']['max_trace_distance']
rep = {
 '__GBEST__': f"{R['sizing']['G_best']:.1f}", '__HL30__': sci(b['N_heisenberg']), '__SQL30__': sci(b['N_sql']), '__SQ30__': sci(b['N_best_squeeze']),
 '__SAND__': f"{R['sand']['area_ratio']:,.0f}", '__GD__': f"{R['ghz_pairs']['diag']:.0f}", '__GO__': f"{R['ghz_pairs']['offdiag']:.0f}",
 '__NSG__': sci(ns['GHZ']), '__NSC__': sci(ns['cluster']), '__NSR__': sci(ns['random']), '__NSCOND__': f"{R['no_signal']['ghz_conditional_trace_distance']:.2f}",
 '__TFIT__': f"{R['sizing']['T_fit_robinson']*1e3:.1f}",
 '__GE__': sci(g['Yb+ today 3.9e-21']['electron_l']), '__GE30__': sci(g['benchmark 1e-30']['electron_l']), '__GN30__': sci(g['benchmark 1e-30']['nucleon_l']),
 '__EP__': sci(R['grain']['electron_at_lP']), '__M6__': sci(R['valentini']['M_for_1e6']),
 '__RESULTS__': json.dumps(R),
}
h = open(os.path.join(d, 'page.part.html')).read()
for k, v in rep.items(): h = h.replace(k, v)
assert '__' not in h.replace('__proto__', ''), [x for x in rep if x in h]
open(os.path.join(d, 'index.html'), 'w').write(h)
print({k: v for k, v in rep.items() if k != '__RESULTS__'})
