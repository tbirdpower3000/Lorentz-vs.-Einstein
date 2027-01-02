"""Numbers for the 'Periodic table of particles' page.
Measured values come from the Particle Data Group 2026 database (pip install pdg==2026.0).
Run: python3 particle_numbers.py  -> particle_results.json"""
import json, math, sqlite3, os, pdg
db = sqlite3.connect(os.path.join(os.path.dirname(pdg.__file__), 'pdg.sqlite'))
def val(pid):
    r = db.execute("select value,error_positive,error_negative,unit_text,display_value_text,limit_type,confidence_level,display_power_of_ten "
      "from pdgdata where pdgid=? and edition='2026' and in_summary_table=1 order by sort limit 1", (pid,)).fetchone()
    return dict(zip('v ep em unit text lim cl pow'.split(), r))
h, hbar, c, e = 6.62607015e-34, 1.054571817e-34, 299792458.0, 1.602176634e-19   # SI, CODATA
U = {'eV': 1, 'MeV': 1e6, 'GeV': 1e9, 'keV': 1e3}
VEV = 246.22e9            # Higgs field strength, eV (from the Fermi constant)
ids = dict(u='Q002M', d='Q001M', s='Q003M', c='Q004M', b='Q005M', t='Q007TP', e='S003M', mu='S004M', tau='S035M',
           W='S043M', Z='S044M', H='S126M')
out = {'particles': {}, 'pdg': {}}
m = {}
for k, pid in ids.items():
    x = val(pid); E = x['v'] * U[x['unit']]; m[k] = E
    out['particles'][k] = dict(pdgid=pid, value=x['v'], err=x['ep'], text=x['text'], unit=x['unit'], eV=E,
        hum_Hz=E * e / h, reduced_compton_m=hbar * c / (E * e), higgs_coupling=(math.sqrt(2) * E / VEV if k not in 'WZH' else None))
for k, pid in dict(t_width='Q007W', W_width='S043W', Z_width='S044W', H_width='S126W').items():
    x = val(pid); out[k] = dict(text=x['text'], unit=x['unit'], lifetime_s=hbar / (x['v'] * U[x['unit']] * e))
for k, pid in dict(tau_life='S035T', mu_life='S004T', e_life='S003T', nu_mass='S066MAE', dm21='S067DM3', dm32='S067DM1',
                   photon_mass='S000M', graviton_mass='G033M', n_life='S017T').items():
    try: out['pdg'][k] = val(pid)
    except Exception as ex: out['pdg'][k] = str(ex)
# neutrinos: lightest possible heaviest mass (normal order)
d21, d32 = 7.60e-5, 2.445e-3
out['nu_heaviest_min_eV'] = math.sqrt(d21 + d32)
out['top_over_nu_min'] = m['t'] / out['nu_heaviest_min_eV']
out['top_over_electron'] = m['t'] / m['e']
# proton: bare quark masses against the whole
mp = val('S016M')['v']
out['proton_MeV'] = mp; out['uud_MeV'] = (2 * m['u'] + m['d']) / 1e6; out['quark_share_pct'] = 100 * out['uud_MeV'] / mp
# Koide
def koide(a, b, c_): return (a + b + c_) / (math.sqrt(a) + math.sqrt(b) + math.sqrt(c_)) ** 2
dt = val('S035M')['ep'] * 1e6
out['koide_leptons'] = [koide(m['e'], m['mu'], m['tau'] + s * dt) for s in (-1, 0, 1)]
out['koide_up'] = koide(m['u'], m['c'], m['t']); out['koide_down'] = koide(m['d'], m['s'], m['b'])
out['steps'] = {k: m[a] / m[b] for k, a, b in [('mu/e','mu','e'),('tau/mu','tau','mu'),('c/u','c','u'),('t/c','t','c'),('s/d','s','d'),('b/s','b','s')]}
# khronon ripple speed for c13=0 (Jacobson-Mattingly spin-0 mode), in units of c
def s0(c14, c2): return math.sqrt(c2 * (2 - c14) / (c14 * (2 + 3 * c2)))
out['khronon_speed_at_both_limits_c'] = s0(1.8e-5, 0.095)
out['khronon_speed_c2_eq_c14'] = s0(1.8e-5, 1.8e-5)
# graviton mass limit as a wavelength
mg = out['pdg']['graviton_mass']; out['graviton_reduced_compton_km'] = hbar * c / (1.76e-23 * e) / 1e3
out['count_all_states'] = 6*3*2 + 6*2 + 8 + 2 + 1 + 1 + 1
out['nu_through_body_per_s_per_cm2'] = 6.5e10   # solar flux, standard value, about
# baryons for the three-quark mixer
bar = dict(p='S016M', n='S017M', Lambda='S018M', SigmaP='S019M', SigmaM='S020M', Xi0='S023M', XiM='S022M', OmegaM='S024M')
for k, p in bar.items():
    x = val(p); d = db.execute("select description from pdgid where pdgid=?", (p,)).fetchone()[0]; out.setdefault('baryons', {})[k] = [d, x['v'], x['unit']]
json.dump(out, open('particle_results.json', 'w'), indent=1); print(json.dumps(out, indent=1))
