"""Numbers for the 'Upgrading the medium from published research' page.
Every figure on the page comes from this script's output (upgrade_results.json)."""
import json, math
hbar=1.054571817e-34; c=2.99792458e8; G=6.67430e-11; GeV=1.602176634e-10  # J
lP=math.sqrt(hbar*G/c**3)                 # Planck length, m
MP_GeV=math.sqrt(hbar*c/G)*c**2/GeV       # Planck energy, GeV (1.22e19)
out={'lP_m':lP,'MP_GeV':MP_GeV}

# 1. Sakharov induced gravity: 1/G = str(k1) Lambda^2 / (2 pi)  (natural units, Visser 2002 eqs 21,29)
#    k1 per field from Visser Table 1: minimal real scalar +1/6, Weyl spinor -1/6, massless vector (with ghosts) -2/3.
#    str = sum over bosons minus sum over fermions.
def strk1(n_scalar, n_vector, n_weyl): return n_scalar*(1/6) + n_vector*(-2/3) - n_weyl*(-1/6)
sm=[('Standard Model (45 Weyl fermions)',4,12,45),('Standard Model + 3 right-handed neutrinos',4,12,48)]
rows=[]
for name,s,v,f in sm:
    k=strk1(s,v,f)
    ratio=math.sqrt(2*math.pi/k)          # Lambda / M_P
    ell=lP/ratio                          # cutoff length hbar c / Lambda
    rows.append(dict(name=name,bosons=s*(1/6)+v*(-2/3),fermions=f/6,str_k1=k,Lambda_over_MP=ratio,cutoff_m=ell))
out['sakharov']=rows
out['grain_light_only_m']=9.3e-28; out['grain_matter_felt_m']=1.8e-36   # project grain page (PR 8)

# 2. Vacuum energy from the same cutoff: rho = str(I) Lambda^4/(64 pi^2) (Visser eq 30). SM d.o.f.: bosons 4+24=28, fermions 90.
strI=28-90
for r in rows:
    Lam_J=r['Lambda_over_MP']*MP_GeV*GeV
    rho=abs(strI)*Lam_J**4/(64*math.pi**2)/(hbar*c)**3   # J/m^3
    r['vacuum_J_m3']=rho; r['vacuum_over_observed']=rho/5.25e-10
out['strI']=strI; out['observed_dark_energy_J_m3']=5.25e-10

# 3. Einstein-aether bounds (2026)
a1_90=7.2e-5; a1_68=4.4e-5          # Vaglio et al 2026, arXiv 2605.01436: alpha1 > -7.2e-5 (90%)
out['ae']=dict(c13_max=1e-15, alpha1_90=a1_90, c14_max_90=a1_90/4, c14_max_68=a1_68/4,
               GN_shift_max=1/(1-a1_90/8)-1, alpha2_max=1e-7)
# G_N = G/(1 - c14/2) (Vaglio eq 22, c_a = c14)

# 4. Lorentz-violation leak into matter (Collins et al 2004): dc/c ~ xi/4, xi ~ g^2/(6 pi^2)
alpha_em=1/137.036; alpha_s=0.118
leak={k:(4*math.pi*a/(6*math.pi**2))/4 for k,a in [('QED',alpha_em),('QCD',alpha_s)]}
out['collins_dc_over_c']=leak
# Horava protection: suppression (M*/M_P)^2 with 1e11 < M* < 1e15 GeV (Herrero-Valea 2023 eqs 29,118)
out['horava']={str(M):(M/MP_GeV)**2 for M in (1e11,1e15)}
out['horava_times_qed']={str(M):(M/MP_GeV)**2*leak['QED'] for M in (1e11,1e15)}

# 5. Khronometric (Horava low-energy) BBN: G_cosmo/G_N ~ 1 + 3 lambda'/2, |.|<1/8 -> lambda' < ~0.08 ; review quotes 0..0.1
out['khronon_lambda_max_bbn']=(1/8)/(3/2)

# 6. River with twist (Hamilton & Lisle, Doran): Kerr river velocity beta = sqrt(2GMr)/R (Q=0), twist zeta = a * int_r^inf beta/R^2 dr
#    far field zeta -> (2/3) a sqrt(2 r_g) r^(-3/2) in units G=c=1 ; evaluate for Earth at GP-B radius
M_e=5.972e24; J_e=5.86e33; r_gpb=6.371e6+642e3
a_m=J_e/(M_e*c)                         # a = J/(Mc), metres
rg=G*M_e/c**2
def zeta(r, n=200000):
    # substitute x = r/u^2 (u in (0,1]) to map [r, inf) to a finite interval; midpoint rule
    tot=0.0
    for i in range(n):
        u=(i+0.5)/n; x=r/u**2; dx=2*r/u**3
        tot+=math.sqrt(2*rg*x)/math.sqrt(x*x+a_m*a_m)/(x*x+a_m*a_m)*dx/n
    return a_m*tot
z_num=zeta(r_gpb); z_far=(2/3)*a_m*math.sqrt(2*rg)*r_gpb**-1.5
out['river']=dict(a_earth_m=a_m, rg_earth_m=rg, beta_gpb=math.sqrt(2*rg/r_gpb), zeta_gpb_rad=z_num, zeta_far_rad=z_far,
                  far_field_check=z_num/z_far)
# Lense-Thirring orbit-averaged gyro precession, polar orbit: GJ/(2 c^2 r^3)
lt=G*J_e/(2*c**2*r_gpb**3)*3.15576e7*(180/math.pi)*3.6e6
out['gpb_lt_mas_yr']=lt; out['gpb_measured']= '37.2 +/- 7.2 mas/yr'

json.dump(out,open('upgrade_results.json','w'),indent=1)
for k,v in out.items(): print(k, v)
