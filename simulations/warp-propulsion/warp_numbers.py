"""Future propulsion survey: every number on the page comes from this script.
Run: python3 warp_numbers.py  -> warp_results.json
Sources for inputs are listed on the page (verified Dec 2026)."""
import json, math
import numpy as np
from scipy.integrate import quad

c = 299_792_458.0
G = 6.67430e-11
g0 = 9.80665
lP = 1.616255e-35
Msun = 1.98892e30
MJ = 1.89813e27
ly = 9.4607e15
out = {}

# ---- 1. Alcubierre bubble energy (Eulerian energy density, Alcubierre 1994) ----
# u = -(c^4/8piG) beta^2 (rho^2 / 4 r^2) f'(r)^2 ; angular integral of sin^2 = 8pi/3
# => E = -(c^4 beta^2 / 12 G) * Int r^2 f'^2 dr
def alc_energy(R, Delta, beta=1.0):
    s = 2.0 / Delta  # wall thickness ~ 2/sigma for sigma R >> 1 (Pfenning-Ford definition)
    t = math.tanh(s * R)
    def fp(r):
        return s * (1/np.cosh(s*(r+R))**2 - 1/np.cosh(s*(r-R))**2) / (2*t)
    lo, hi = max(0, R - 40/s), R + 40/s
    I, _ = quad(lambda r: r*r*fp(r)**2, lo, hi, points=[R], limit=400)
    E = -(c**4) * beta**2 * I / (12*G)
    approx = -(c**4) * beta**2 * R**2 / (18*G*Delta)   # thin-wall closed form
    return E, approx

alc = []
for R, D, label in [(100, 1.0, "R 100 m, wall 1 m"),
                    (100, 2.9e-28, "R 100 m, wall = quadratic grain bound 2.9e-28 m"),
                    (100, 100*lP, "R 100 m, wall 100 Planck lengths (Pfenning-Ford)")]:
    E, Ea = alc_energy(R, D) if D > 1e-20 else (None, -(c**4)*R**2/(18*G*D))
    E = E if E is not None else Ea
    alc.append(dict(label=label, R=R, wall=D, E_J=E, thin_wall_J=Ea,
                    kg=E/c**2, Msun=E/c**2/Msun))
out['alcubierre'] = alc
# check integral vs closed form for the 1 m wall
out['alc_check_ratio'] = alc[0]['E_J']/alc[0]['thin_wall_J']
out['observable_universe_baryons_kg'] = 1.5e53  # order of magnitude, standard estimate

# ---- 2. Published warp energies (converted) ----
FH_J = 9.25e43
out['published'] = {
    'fell_heisenberg_2021_J': FH_J, 'fell_heisenberg_kg': FH_J/c**2,
    'fell_heisenberg_MJ': FH_J/c**2/MJ, 'fell_heisenberg_frac_sun': FH_J/(Msun*c**2),
    'fuchs_2024_kg': 4.49e27, 'fuchs_MJ': 4.49e27/MJ, 'fuchs_Msun': 4.49e27/Msun,
    'van_den_broeck_Msun_max': 3, 'white_2012_kg': 700,
}

# ---- 3. Wormhole throat: exotic-mass scale ~ c^2 b / G (order of magnitude) ----
out['wormhole'] = [dict(throat_m=b, kg=c*c*b/G, MJ=c*c*b/G/MJ) for b in (1.0, 10.0, 1000.0)]

# ---- 4. Rocket tiers: relativistic rocket eq. v/c = tanh((ve/c) ln R) ----
tiers = [("Chemical (H2/O2)", 450*g0), ("Nuclear thermal (DRACO goal >800 s)", 900*g0),
         ("Hall thruster (SPT-140 on Psyche)", 1800*g0), ("Fusion drive (DFD study)", 10000*g0)]
QDHe3 = 18.35; mDHe3 = 1875.61 + 2808.39
eps = QDHe3/mDHe3
tiers.append(("Ideal D-He3 fusion, all energy to exhaust", c*math.sqrt(1-1/(1+eps)**2)))
tiers.append(("Antimatter pion rocket (assumed ve 0.33c)", 0.33*c))
tiers.append(("Photon rocket (ve = c)", c))
rk = []
for name, ve in tiers:
    b = ve/c
    dv10 = c*math.tanh(b*math.log(10))
    log10R_01c = math.atanh(0.1)/b/math.log(10)
    rk.append(dict(name=name, ve=ve, isp=ve/g0, dv_massratio10_kms=dv10/1e3,
                   log10_massratio_for_0p1c=log10R_01c))
out['rockets'] = rk
out['DHe3_eps'] = eps

# ---- 5. Breakthrough Starshot round numbers ----
P = 100e9; m = 1e-3; beta = 0.2; lam = 1.064e-6; Darr = 1000.0; Dsail = 4.0
F = 2*P/c; a = F/m
t = beta*c/a; d = 0.5*a*t*t
gam = 1/math.sqrt(1-beta**2)
KE = (gam-1)*m*c*c
Lfoc = Darr*Dsail/(2.44*lam)
out['starshot'] = dict(F_N=F, a=a, a_g=a/g0, t_s=t, d_m=d, KE_J=KE, laser_J=P*t,
                       eff=KE/(P*t), focus_m=Lfoc, d_over_focus=d/Lfoc,
                       years_proxima=4.2465/beta, years_alphacen=4.37/beta,
                       m_for_focus_kg=(2*P/c)/((beta*c)**2/(2*Lfoc)))

# ---- 6. Reactionless drive energy check ----
photon = 1/c  # N per W
emd = 1.2e-3/1e3
out['reactionless'] = dict(photon_uN_per_kW=photon*1e9, emdrive_claim_uN_per_kW=emd*1e9,
                           emdrive_over_photon=emd/photon, breakeven_speed_kms=1/emd/1e3,
                           dresden_limit_uN_per_kW=emd*1e9/1000)

# ---- 7. Sails ----
S = 1361.0
out['sail'] = dict(p_absorb=S/c, p_reflect=2*S/c, acs3_area=80, acs3_force_mN=2*S/c*80*1e3)

# ---- 8. Antimatter energy ----
out['antimatter'] = dict(J_per_g_pair=2e-3*c*c, kt_TNT=2e-3*c*c/4.184e12)

# ---- 9. Medium tie: wall thinner than any allowed grain? ----
out['grain'] = dict(linear_bound_m=2e-36, quadratic_bound_m=2.9e-28, PF_wall_m=100*lP)

json.dump(out, open('warp_results.json', 'w'), indent=1)
for k, v in out.items():
    print(k, json.dumps(v, indent=None)[:600])
