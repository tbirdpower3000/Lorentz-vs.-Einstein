"""Build index.html from template.html + wave_particle_results.json, and assert the page's quoted numbers."""
import json
r = json.load(open('wave_particle_results.json'))
b = r['bohm']; d = r['droplet']
assert abs(d['lambdaF_80Hz_mm_inviscid'] - 4.75) < 0.01
assert b['fraction_crossing_centre_line'] == 0
assert all(abs(x['rel_err']) < 2e-4 for x in r['soliton_de_broglie'])
assert abs(r['COW_phase_rad_A10cm2'] - 57) < 0.5
assert abs(r['attenuation_needed_OD'] - 8.2) < 0.05
assert abs(r['de_broglie'][3]['lambda_m'] - 14.5e-15) < 0.1e-15
data = {'bohm': b['plot'], 'sg': r['soliton_de_broglie'], 'ft': d['table']}
s = open('template.html').read().replace('__DATA__', json.dumps(data, separators=(',', ':')))
open('index.html', 'w').write(s); print('ok', len(s))
