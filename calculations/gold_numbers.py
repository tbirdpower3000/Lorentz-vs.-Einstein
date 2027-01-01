"""Numbers for 'Gold and the quantum fields'. Run: python3 gold_numbers.py -> gold_results.json
Masses: top quark from PDG 2026; isotopes from AME2020 atomic masses (u). Everything else from CODATA constants."""
import json, math
import numpy as np
h,hb,c,e,kB,G=6.62607015e-34,1.054571817e-34,299792458.0,1.602176634e-19,1.380649e-23,6.6743e-11
me=9.1093837e-31; eps0=8.8541878128e-12; U=931.49410242e-3  # GeV per u
GeV=1e9*e; hbc=hb*c/e*1e6  # eV nm*1e-3.. (see use)
o={}
mt=172.60; tau_t=hb/(1.42*GeV)
iso={'Au-197':196.96656879,'Re-185':184.9529545,'Re-187':186.9557501,'W-184':183.9509309,'W-186':185.9543628,'Os-186':185.9538350,'Os-187':186.9557474}
o['isotopes_GeV']={k:v*U for k,v in iso.items()}
o['gold_over_top']=iso['Au-197']*U/mt
o['nearest']=min(iso,key=lambda k:abs(iso[k]*U-mt)); o['nearest_pct']=100*(iso[o['nearest']]*U/mt-1)
R=6.38e-15   # gold charge-density radius (Woods-Saxon), m
o['top_lifetime_s']=tau_t; o['light_cross_gold_s']=2*R/c; o['cross_in_top_lifetimes']=2*R/c/tau_t
o['top_yukawa']=math.sqrt(2)*mt/246.22
# --- RHIC, 100 GeV per nucleon per beam
mN=iso['Au-197']*U/197; g=100/mN; b=math.sqrt(1-1/g**2)
o['gamma']=g; o['short_of_c_km_s']=(1-b)*c/1e3; o['pancake_fm']=2*R/g*1e15; o['sphere_fm']=2*R*1e15
o['total_TeV']=200*197/1e3; o['total_uJ']=200*197*GeV*1e6
o['top_pair_threshold_GeV']=2*mt; o['threshold_over_RHIC']=2*mt/200
o['LHC_PbPb_top_pairs_made']=3.6e-6*1.9e9   # 3.6 microbarn x 1.9 per nanobarn
o['T_QGP_K']=3.40e12; o['T_over_sun']=3.40e12/1.57e7; o['Tc_K']=156.5e6*e/kB
Ze=79*e
E1=g*Ze/(4*math.pi*eps0*R**2); B=2*b*E1/c          # two nuclei just touching, midpoint
Bc=me**2*c**2/(e*hb); o['B_T']=B; o['B_crit_T']=Bc; o['B_over_Bc']=B/Bc; o['field_time_s']=R/(g*c)
o['eB_over_mpi2']=e*B*hb*c**2/(0.13957*GeV)**2
o['schwarzschild_m_of_collision']=2*G*200*197*GeV/c**4; o['planck_len']=math.sqrt(hb*G/c**3)
# --- gold foil 1909-11: closest approach of a 7.7 MeV alpha
k=e/(4*math.pi*eps0); o['alpha_closest_fm']=2*79*k/7.7e6*1e15; o['v_1s_over_c']=79/137.035999
# --- Casimir: ideal and real gold, sphere (R=95.65 um) over plate, 300 K, proximity approximation
def ideal(z,Rs): return math.pi**3*hb*c*Rs/(360*z**3)
osc=[(3.05,.75,7.091),(4.15,1.85,41.46),(5.4,1.0,2.700),(8.5,7.0,154.7),(13.5,6.0,44.55),(21.5,9.0,309.6)]
def eps(x,model):  # x in eV, imaginary frequency
    wp,ga=8.9,.0357
    d=wp**2/(x*(x+ga)) if model=='drude' else wp**2/x**2
    return 1+d+sum(f/(w*w+x*x+gg*x) for w,gg,f in osc)
yn,yw=np.polynomial.laguerre.laggauss(60)
def real(z,Rs,model,T=300.):
    s=0; x1=2*math.pi*kB*T/e
    for n in range(0,int(14*hb*c/(2*z*e)/x1*2)+20):
        xi=n*x1; q0=xi*e/(hb*c)
        # q = q0 + y/(2z); E/A = kT/(2pi) sum' int q dq ln(1-r^2 e^{-2qz})
        q=q0+yn/(2*z)
        if n==0:
            rtm=np.ones_like(q)
            if model=='drude': rte=np.zeros_like(q)
            else:
                K=np.sqrt(q*q+(8.9*e/(hb*c))**2); rte=(q-K)/(q+K)
        else:
            ep=eps(xi,model); K=np.sqrt(q*q+(ep-1)*q0*q0); rtm=(ep*q-K)/(ep*q+K); rte=(q-K)/(q+K)
        f=q*(np.log1p(-rtm**2*np.exp(-2*q*z))+np.log1p(-rte**2*np.exp(-2*q*z)))
        s+=(.5 if n==0 else 1)*np.sum(yw*np.exp(yn)*f)/(2*z)
    return -2*math.pi*Rs*kB*T/(2*math.pi)*s
Rs=191.3e-6/2; o['casimir']=[]
for z in (62,80,100,150,200,300,500,1000,2000):
    Z=z*1e-9; d,p,i=real(Z,Rs,'drude'),real(Z,Rs,'plasma'),ideal(Z,Rs)
    o['casimir'].append(dict(nm=z,ideal_pN=i*1e12,drude_pN=d*1e12,plasma_pN=p*1e12,ideal_plate_Pa=math.pi**2*hb*c/(240*Z**4)))
# --- gold contact on a bench
G0=2*e*e/h; o['G0_S']=G0; o['R0_ohm']=1/G0; o['step_mV']=97.3*47000*G0; o['steps_mV']=[97.3*47000*G0*n for n in range(1,6)]
EF=5.53; kF=math.sqrt(2*me*EF*e)/hb; o['fermi_wavelength_nm']=2*math.pi/kF*1e9
o['wire_mass_g']=19.3*math.pi*.025**2*1.5*2
o['bond_energy_heat_laser_vs_top']=172.60e9/2.3   # green photon to top quark rest energy
o['nambu_partner_GeV']=math.sqrt(4*mt**2-125.13**2)
o['DCE_photon_eV']=h*5.5e9/e; o['lamb_eV']=h*1057e6/e
b2=(369.82e3/c)**2; o['cmb_beta2']=b2; o['naive_g_shift']=b2*1.15965218e-3; o['naive_shift_over_1e-12']=o['naive_g_shift']/1e-12; o['casimir_1pct_over_beta2']=.01/b2
o['cyclotron_5.3T_eV']=hb*e*5.3/me/e
o['zeropoint_note_eV_62nm']=hb*c/62e-9/e
json.dump(o,open('gold_results.json','w'),indent=1); print(json.dumps(o,indent=1))
