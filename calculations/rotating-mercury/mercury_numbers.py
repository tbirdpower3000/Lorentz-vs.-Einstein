"""Rotating mercury vs physics: every number on the page comes from here.
Run: python3 mercury_numbers.py  -> mercury_results.json
"""
import json, math
from scipy import integrate

G=6.67430e-11; c=2.99792458e8; g=9.80665
mu0=4e-7*math.pi; e=1.602176634e-19; me=9.1093837e-31
YR=365.25*86400; MAS=math.pi/180/3600/1000; ARCSEC=math.pi/180/3600
# mercury (liquid, 20-25 C)
rho=13534.0; sigma=1.04e6; eta=1.53e-3; nu=eta/rho; chi_Hg=-2.84e-5
out={}

# ---------- 1. frame dragging (gravitomagnetic Biot-Savart: mu0/4pi -> 2G/c^2, current -> rho*v)
def omega_axis_cyl(R,h,w,d_from_center,rho=rho):
    """frame-dragging rate on the axis of a solid spinning cylinder, distance d from its centre"""
    f=lambda r,z: rho*w*r*r*r/((r*r+(d_from_center-z)**2)**1.5)
    val,_=integrate.dblquad(f,-h/2,h/2,0,R)
    return (2*G/c**2)*2*math.pi*val
# analytic check: rotating thin shell, centre = (4/3) G M w /(c^2 R)
def omega_shell_numeric(M,R,w):
    s=M/(4*math.pi*R*R)
    f=lambda th: s*w*R*math.sin(th)*R*(R*math.sin(th))**2/R**3
    v,_=integrate.quad(f,0,math.pi)
    return (2*G/c**2)*2*math.pi*v
Mt,Rt,wt=1000.0,1.0,100.0
out['check_shell']={'numeric':omega_shell_numeric(Mt,Rt,wt),'analytic':4/3*G*Mt*wt/(c**2*Rt)}
# check vs Earth / GP-B (polar-orbit average = G J /(2 c^2 r^3))
J_E=5.86e33; r_gpb=6378e3+642e3
gpb=G*J_E/(2*c**2*r_gpb**3)/MAS*YR
out['check_gpb']={'predicted_mas_yr':gpb,'GR_quoted':39.2,'measured':'37.2 +/- 7.2'}

rotors={
 'bench': dict(R=0.20,h=0.10,rpm=2400),
 'big':   dict(R=1.0,h=1.0,rpm=2865),   # rim ~300 m/s
 'LZT_mirror': dict(R=3.0,h=0.0015,rpm=60/8.5),  # 3 t quoted; 1.5 mm layer gives ~0.57 t of Hg in the layer
}
res={}
for k,p in rotors.items():
    R,h=p['R'],p['h']; w=p['rpm']*2*math.pi/60
    M=rho*math.pi*R*R*h; J=0.5*M*R*R*w; v=w*R
    Om0=omega_axis_cyl(R,h,w,0.0)
    Om1=omega_axis_cyl(R,h,w,h/2+0.01)
    KE=0.5*J*w
    res[k]=dict(R=R,h=h,rpm=p['rpm'],omega=w,rim_speed=v,mass_kg=M,J=J,
        rim_pressure_MPa=0.5*rho*v*v/1e6, KE_J=KE, KE_g_TNT=KE/4184,
        Omega_LT_centre=Om0, Omega_LT_1cm_above=Om1,
        ratio_to_earth_rotation=Om0/7.292115e-5,
        potential_GM_c2R=G*M/(c*c*R), swirl_speed_at_rim=Om0*R,
        gyro_turn_per_year_mas=Om0*YR/MAS)
out['rotors']=res
# size needed for Omega = 1e-12 rad/s (good ring laser, long average) at rim speed v
# Omega_centre ~ k*G*rho*v*R/c^2 ; get k from the 'big' (h=2R?) use a cube-ish cylinder h=R
k_geom=omega_axis_cyl(1.0,1.0,1.0,0.0,rho=1.0)/(G*1.0*1.0*1.0/c**2)
out['k_geom_h_eq_R']=k_geom
for v in (100,300):
    out[f'R_needed_1e-12_v{v}']=1e-12*c**2/(k_geom*G*rho*v)
out['R_needed_GPB_level_v300']=5.71e-15*c**2/(k_geom*G*rho*300)
# Earth for comparison
out['earth_drag_surface_eq']=G*J_E/(c**2*6.371e6**3)

# counter-rotating pair (the "Bell" story): net J=0, field at centre cancels
p=rotors['bench']; w=p['rpm']*2*math.pi/60
a=omega_axis_cyl(0.2,0.05,w,0.025)+omega_axis_cyl(0.2,0.05,-w,-0.025)
out['counter_rotating_centre']=a

# ---------- 2. electromagnetic side
B=1.0; R=0.2; w=2400*2*math.pi/60; U=w*R
out['em']=dict(
 faraday_emf_V=0.5*B*w*R*R,
 Rm=mu0*sigma*U*R,
 Hartmann=B*R*math.sqrt(sigma/eta),
 Reynolds=U*R/nu,
 magnetic_braking_time_s=rho/(sigma*B*B),
 barnett_equiv_field_T=w*me*2/(2*e),   # omega/gamma_e with g=2: B=2m w/(g e) -> m w / e
 barnett_magnetisation_T=abs(chi_Hg)*w*me/e,
 london_moment_T=2*me*w/e,
 stewart_tolman_emf_V=me*(w*R/1.0)*R/e,   # decel from rim speed in 1 s over path ~R
 photon_rocket_uN_per_kW=1e3/c*1e6)
# ---------- 3. real uses
wl=2*math.pi/8.5
out['liquid_mirror']=dict(LZT_focal_m=g/(2*wl*wl), LZT_f_if_8p5rpm=g/(2*(8.5*2*math.pi/60)**2), LZT_period_for_f9=2*math.pi/math.sqrt(g/18.0),
   ILMT_period_s_for_f8=2*math.pi/math.sqrt(g/(2*8.0)),
   home_turntable_33rpm_focal_m=g/(2*(33.33*2*math.pi/60)**2),
   home_45rpm=g/(2*(45*2*math.pi/60)**2))
lat=math.radians(40.9); wE=7.292115e-5
out['bucket_earth_rotation_dh_1m_wide_m']=(wE*math.sin(lat))**2*0.5**2/(2*g)
# ion thruster mercury vs xenon (same beam power, same voltage): v=sqrt(2qV/m)
amu=1.66053907e-27
for name,m in (('Hg',200.59),('Xe',131.29)):
    v=math.sqrt(2*e*1000/(m*amu)); out[f'{name}_exhaust_1kV_m_s']=v
    out[f'{name}_thrust_per_kW_beam_mN']=2*1000/v*1e3
# ---------- 4. safety
T=293.15; p_Hg=0.170  # Pa at 20 C
sat=p_Hg*0.20059/(8.314*T)*1e6   # mg/m3
out['safety']=dict(sat_mg_m3_20C=sat, x_over_TLV=sat/0.025, x_over_OSHA_ceiling=sat/0.1)
# ---------- 5. planet Mercury
GMs=1.32712440018e20; a=5.7909e10; ecc=0.20563; P=87.969*86400
per_orbit=6*math.pi*GMs/(c*c*a*(1-ecc**2))
orbits=100*365.25*86400/P
J_sun=1.92e41
lt=2*G*J_sun/(c*c*a**3*(1-ecc**2)**1.5)  # node rate rad/s
out['planet']=dict(GR_arcsec_cy=per_orbit*orbits/ARCSEC,
  sun_LT_mas_cy=lt*100*YR/MAS,
  spin_period_d=58.646, orbit_d=87.969,
  solar_day_d=1/(1/58.646-1/87.969),
  spin_rate=2*math.pi/(58.646*86400))
json.dump(out,open('mercury_results.json','w'),indent=1)
print(json.dumps(out,indent=1))

# ================= DEEPER (Dec 18, part 2) =================
deep={}
# vapour pressure from Wikipedia table (1 Pa @315 K, 10 Pa @350 K), Clausius-Clapeyron
LR=math.log(10)/(1/315-1/350)
deep['vp_check_20C_Pa']=math.exp(-LR*(1/293.15-1/315))
# relativity inside the atom: 1s electron speed ~ Z alpha c (Bohr estimate)
Z=80; alpha=1/137.035999
b=Z*alpha; gam=1/math.sqrt(1-b*b)
deep['relativity']=dict(beta_1s=b, gamma=gam, radius_shrink_pct=(1-1/gam)*100,
   melt_nonrel_K=355, melt_rel_K=250, melt_exp_K=234.32, shift_K=105)
# ionisation energy kJ/mol -> eV
deep['ion_eV_Hg']=1007.1e3/6.02214076e23/e
# rocket: 1000 kg, dv 5 km/s, Hg ion 1 kV vs chemical Isp 450 s
vHg=math.sqrt(2*e*1000/(200.59*amu)); vch=450*g
deep['rocket']=dict(Isp_Hg_1kV_s=vHg/g, Isp_Xe_1kV_s=math.sqrt(2*e*1000/(131.29*amu))/g,
   prop_frac_Hg=1-math.exp(-5000/vHg), prop_frac_chem=1-math.exp(-5000/vch))
# EDM picture: separation 7.4e-30 e.cm; scale Hg atom (r~1.5e-10 m) up to Earth radius
sep=7.4e-32; deep['edm']=dict(limit_e_cm=7.4e-30, sep_m=sep, earth_scaled_sep_m=sep*6.371e6/1.5e-10, theta_QCD=1.5e-10)
# alpha drift bound extrapolated linearly over 13.8 Gyr
deep['alpha']=dict(bound_per_yr=1.7e-17, central=1.4e-17, over_universe=1.7e-17*13.8e9)
# Hg/Cs comagnetometer: neutron preferred-frame spin coupling vs neutron mass
deep['sidereal']=dict(b_perp_n_GeV=3.7e-31, frac_of_mn=3.7e-31/0.93957, b_perp_p_GeV=4e-30)
# DSAC: 4 ns in 20 days -> fractional; distance error at c
deep['dsac']=dict(frac_20d=4e-9/(20*86400), range_error_m=4e-9*c, drift_per_day=3e-16)
# superconductivity isotope effect Tc ~ M^-1/2, Tc(natural ~200.59)=4.15 K
deep['sc']=dict(Tc=4.15, Tc_198=4.15*math.sqrt(200.59/198), Tc_204=4.15*math.sqrt(200.59/204))
out['deep']=deep
json.dump(out,open('mercury_results.json','w'),indent=1)
print(json.dumps(deep,indent=1))
