"""Assemble index.html from head.part + style.part + body.part and aether_results.json."""
import json, math
d = json.load(open('aether_results.json'))
def sci(x):
    e = math.floor(math.log10(abs(x))); m = x/10**e
    sup = str(e).replace('-', '⁻').translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))
    return f'{m:.1f} × 10{sup}'
def w(x):  # log bar width, 1e-7 .. 10
    return f'{max(2, (math.log10(x) + 7) / 8 * 100):.1f}'
rows = ''.join(f"<tr><td class='n'>{sci(z['c14'])}</td><td class='n'>{sci(z['c2'])}</td><td class='n'>{sci(z['frac'])}</td><td class='n'>{sci(z['uas'])} µas</td></tr>" for z in d['zhang'])
p = d['push']
rep = {'__W_EHT__': w(2.3), '__W_SCAL__': w(d['scalar_medium_uas'] - 50.35), '__W_AE__': w(d['worst_uas']),
       '__W_AE2__': w(d['worst_uas'] * d['c14_max_pulsar_2sigma'] / 2e-5), '__ZROWS__': rows,
       '__P_LEO_S__': sci(p['LEO_solar']), '__P_LEO_P__': sci(p['LEO_pulsar']),
       '__P_EARTH__': sci(p['Earth_orbit_pulsar']), '__P_LAB__': sci(p['lab_1kg_10cm'])}
body = open('body.part').read()
for k, v in rep.items(): body = body.replace(k, v)
assert '__' not in body.replace('__proto__', ''), [l for l in body.split('\n') if '__' in l][:3]
open('index.html', 'w').write(open('head.part').read() + open('style.part').read() + body)
print('ok', len(body))
