"""Propulsion scorecard: standard units plus proposed dimensionless figures of merit.
Run: python3 scorecard.py -> scorecard.json (the page's calculator uses the same formulas in JS).

Standard units: thrust per power (mN/kW), exhaust speed (km/s) and Isp (s), delta-v (km/s),
specific power (W/kg), mass ratio.
Proposed figures (all dimensionless):
  Pi    = F c / P                photon multiple: 1 = photon rocket; a closed box with no exhaust
                                 and nothing outside to push on must have Pi <= 1
  beta_e= v_e / c                exhaust rapidity: rapidity gained per e-fold of mass (exact)
  N     = atanh(dv/c) / beta_e   e-folds of mass needed (mass ratio = e^N), additive over stages
  eps   = energy released / rest energy of fuel; ceiling beta = sqrt(1-(1-eps)^2) ~ sqrt(2 eps)
  etaKE = 1/2 m_end dv^2 / jet energy = x^2/(e^x - 1), x = dv/v_e (nonrelativistic); max 0.648 at x = 1.594
  vP    = sqrt(2 alpha tau)      power-limited speed for specific power alpha over burn time tau
  M     = (Pi - 1) / eps_LV      medium-coupling number for a closed device that claims to push on the medium
  C     = 2 G |E| / (c^4 R)      warp compactness: > 1 means the bubble's energy exceeds a black hole of its size
"""
import json, math

c = 299_792_458.0; G = 6.67430e-11; g0 = 9.80665; yr = 3.15576e7; MeV_u = 931.494
eps_LV = 1e-17   # light-speed anisotropy bound, optical resonators 2009 (Eisele; Herrmann), ~1e-17

def Pi_exhaust(beta, eta=1.0):
    """F c / P_input for exhaust speed beta and jet efficiency eta (relativistic jet: p c / K)."""
    if beta >= 1: return eta
    gam = 1/math.sqrt(1-beta*beta)
    return eta * gam*beta/(gam-1)

def efolds(dv, ve):
    return math.atanh(dv/c)/(ve/c)

def etaKE(dv, ve):
    x = dv/ve
    return x*x/math.expm1(x) if x < 700 else 0.0

def vP(alpha, tau_yr=1.0):
    return math.sqrt(2*alpha*tau_yr*yr)

# ---- reference mission: LEO (300 km) to low Mars orbit (300 km), Hohmann, all propulsive ----
muS, muE, muM = 1.32712440018e20, 3.986004418e14, 4.282837e13
a1, a2 = 1.495978707e11, 2.279e11
at = (a1+a2)/2
vinf1 = math.sqrt(muS/a1)*(math.sqrt(2*a2/(a1+a2))-1)
vinf2 = math.sqrt(muS/a2)*(1-math.sqrt(2*a1/(a1+a2)))
rE, rM = 6.371e6+3e5, 3.3895e6+3e5
dv_dep = math.sqrt(vinf1**2+2*muE/rE)-math.sqrt(muE/rE)
dv_arr = math.sqrt(vinf2**2+2*muM/rM)-math.sqrt(muM/rM)
DV_MARS = dv_dep+dv_arr
DV_01C = 0.1*c

tech = []
def add(name, kind, F=None, P=None, ve=None, alpha=None, eps=None, Pi=None, note='', label='Measured'):
    r = dict(name=name, kind=kind, note=note, label=label)
    if Pi is None and F and P: Pi = F*c/P
    if Pi is None and ve: Pi = Pi_exhaust(ve/c)
    r['Pi'] = Pi
    r['mN_per_kW'] = Pi/c*1e6 if Pi else None
    if ve:
        r['ve_kms'] = ve/1e3; r['isp'] = ve/g0; r['beta_e'] = ve/c
        r['N_mars'] = efolds(DV_MARS, ve); r['N_01c'] = efolds(DV_01C, ve)
        r['log10R_01c'] = r['N_01c']/math.log(10)
        r['etaKE_mars'] = etaKE(DV_MARS, ve)
        if Pi: r['eta_jet'] = Pi/Pi_exhaust(ve/c)
    if alpha:
        r['alpha'] = alpha; r['vP_1yr_kms'] = vP(alpha)/1e3
    if eps:
        r['eps'] = eps; r['beta_ceiling'] = math.sqrt(1-(1-eps)**2)  # products keep rest mass m(1-eps), K = eps m c^2
    tech.append(r)

eps_H2O2 = 13.4e6/c**2   # H2/O2 lower heating value 13.4 MJ/kg of propellant
add('Chemical H2/O2 (RL10 class)', 'exhaust', ve=450*g0, eps=eps_H2O2,
    note='Pi counts jet power only; chemical energy limit gives at most ~5 km/s')
add('Nuclear thermal (DRACO goal)', 'exhaust', ve=900*g0, label='Model',
    note='exhaust set by reactor temperature (~2,700 K), not fuel energy; cancelled 2025')
add('Hall thruster SPT-140 (Psyche)', 'exhaust', F=0.280, P=4500, ve=1800*g0,
    note='280 mN at 4.5 kW max (Wikipedia; JPL quotes up to 240 mN)')
add('Gridded ion NEXT', 'exhaust', F=0.237, P=6900, ve=4170*g0,
    note='237 mN at 6.9 kW, Isp 4,170 s')
add('Nuclear electric (Kilopower 10 kWe + ion)', 'exhaust', F=0.237, P=6900, ve=4170*g0, alpha=10e3/1500,
    label='Model', note='10 kWe for 1,500 kg design mass = 6.7 W/kg; KRUSTY 1 kWe tested 2018')
add('Direct Fusion Drive (study)', 'exhaust', F=2.5e-3*1e3, P=1e6, ve=1e4*g0, eps=18.35/(1875.61+2808.39),
    label='Model', note='2.5 to 5 N/MW (NASA NIAC); fuel ceiling is D-He3')
add('Fusion electric (assumed 1 kW/kg goal)', 'exhaust', ve=1e5, alpha=1000, label='Model',
    note='specific power is an assumption, not a measured value')
add('Antimatter pion rocket', 'exhaust', ve=0.33*c, eps=1.0, label='Model',
    note='exhaust 0.33c assumed; eps = 1 counts annihilation of both halves')
add('Photon rocket', 'photon', Pi=1.0, ve=c, eps=1.0, label='Computed')
add('Solar sail (ideal mirror)', 'sail', Pi=2.0, label='Measured',
    note='P counts sunlight hitting the sail; IKAROS ~1.1 mN, ACS3 80 m2 at most 0.73 mN')
add('Laser sail (Starshot plan)', 'sail', Pi=2.0, label='Model',
    note='kinetic efficiency 21% at 1 g, 100 GW (warp_numbers.py)')
add('EmDrive, Eagleworks 2016 claim', 'closed', F=1.2e-3, P=1e3, label='Refuted',
    note='Dresden 2021: at least 1,000 times lower')
add('EmDrive, Dresden 2021 limit', 'closed', F=1.2e-6, P=1e3, label='Measured',
    note='upper limit; consistent with zero')
for r in tech:
    if r['kind'] == 'closed':
        r['M'] = (r['Pi']-1)/eps_LV

# ---- warp compactness ----
MJ = 1.89813e27
warp = [dict(name='Alcubierre R 100 m, wall 1 m', E_kg=7.481e29, R=100),
        dict(name='Alcubierre R 100 m, Planck-thin wall', E_kg=4.629e62, R=100),
        dict(name='Fuchs 2024 shell (outer R 20 m)', E_kg=4.49e27, R=20)]
for w in warp:
    w['C'] = 2*G*w['E_kg']/(c*c*w['R'])

out = dict(eps_LV=eps_LV, dv_mars_kms=DV_MARS/1e3, dv_dep_kms=dv_dep/1e3, dv_arr_kms=dv_arr/1e3,
           dv_01c_kms=DV_01C/1e3, etaKE_max=max(etaKE(x, 1.0) for x in [i/1000 for i in range(1, 5000)]),
           x_best=max(range(1, 5000), key=lambda i: etaKE(i/1000, 1.0))/1000, tech=tech, warp=warp)
json.dump(out, open('scorecard.json', 'w'), indent=1)
print(f"Mars dv {DV_MARS/1e3:.2f} km/s (dep {dv_dep/1e3:.2f}, arr {dv_arr/1e3:.2f}); etaKE max {out['etaKE_max']:.4f} at x {out['x_best']}")
for r in tech:
    print(f"{r['name'][:42]:42s} Pi={r['Pi']:.4g} mN/kW={r['mN_per_kW']:.4g}",
          *(f"{k}={r[k]:.4g}" for k in ('ve_kms','beta_e','N_mars','N_01c','log10R_01c','etaKE_mars','eta_jet','vP_1yr_kms','eps','beta_ceiling','M') if k in r))
for w in warp: print(w['name'], f"C={w['C']:.3g}")
