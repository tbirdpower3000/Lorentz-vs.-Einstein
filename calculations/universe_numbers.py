"""Numbers for the 'Picture of the universe' page. Every figure on the page comes from here
or is quoted (with source) from an earlier project page. Run: python3 universe_numbers.py"""
import math, json
c=299792458.0; G=6.67430e-11; hbar=1.054571817e-34; Msun=1.98847e30; pc=3.0856775814913673e16
lP=math.sqrt(hbar*G/c**3); mp_GeV=0.93827208816
out={}
# Layer 4: why c is a limit
E=6800.0                     # LHC Run 3 beam energy per proton, GeV
g=E/mp_GeV; b=math.sqrt(1-1/g**2)
out['lhc_gamma']=g; out['lhc_beta']=b; out['lhc_1_minus_beta']=1-b
out['lhc_shortfall_m_per_s']=(1-b)*c
# energy to go from 0.9c to 0.99c to 0.999c (per kg, in units of mc^2)
out['gamma_09_099_0999']=[1/math.sqrt(1-x*x) for x in (0.9,0.99,0.999)]
# muon: tau 2.197 us, made at 15 km, gamma 10
tau=2.1969811e-6; L=15e3; gm=10; bm=math.sqrt(1-1/gm**2)
t=L/(bm*c); out['muon_survive_gamma10']=math.exp(-t/(gm*tau)); out['muon_survive_no_dilation']=math.exp(-t/tau)
# light clock / contraction
out['inv_gamma_09']=math.sqrt(1-0.81)
# Layer 5 gravity: GPS (from gravity page), light bending at the Sun, shadows
R_sun=6.957e8; out['sun_bend_arcsec']=4*G*Msun/(c**2*R_sun)*206264.806
for name,M,Dpc in [('keck',4.0e6,8150.0),('gravity',4.297e6,8277.0)]:
    th=G*M*Msun/c**2/(Dpc*pc)*206264.806e6   # microarcsec
    out['thg_'+name]=th
    out['shadow_GR_'+name]=2*math.sqrt(27)*th
    out['shadow_scalar_'+name]=4*math.e*th
out['shadow_ratio']=4*math.e/(2*math.sqrt(27))
# Layer 6 cosmos
H0=67.4e3/(1e6*pc); OL=0.685
rho_c=3*H0**2/(8*math.pi*G); out['rho_crit_J_m3']=rho_c*c**2; out['rho_L_J_m3']=OL*rho_c*c**2
out['hubble_radius_Gly']=c/H0/(9.4607304725808e15*1e9)
vcmb=369.82e3; bc=vcmb/c; out['beta_cmb']=bc; out['cmb_offset_ns_15p3km']=bc*15.3e3/c*1e9
out['gamma_cmb_minus1']=1/math.sqrt(1-bc*bc)-1
# Layer 1 grain: matter-felt bound vs Planck length
out['l_P']=lP; out['matter_grain_over_lP']=1.8e-36/lP; out['light_grain_over_lP']=9.3e-28/lP
# Layer 2: Bell + sensing
out['tsirelson']=2*math.sqrt(2)
for N in (1e3,1e6): out[f'sqrtN_gain_{int(N)}']=math.sqrt(N)
# Layer 3: fields / vacuum
out['proton_quark_mass_share']=(2*2.16+4.70)/1e3/mp_GeV   # current-quark masses (MeV->GeV), PDG
out['EW_over_measured']=2.48e45/out['rho_L_J_m3']
# Propulsion: photon rocket mass ratio to reach beta
out['photon_rocket_R_09']=math.sqrt(1.9/0.1); out['photon_rocket_R_099']=math.sqrt(1.99/0.01)
for k,v in out.items(): print(f'{k:28s}', v)
json.dump(out,open(__file__.replace('universe_numbers.py','numbers.json'),'w'),indent=1)
