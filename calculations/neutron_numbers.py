"""Numbers for 'The neutron as a medium probe'. Measured inputs: PDG 2026 and the papers named beside them."""
import json, math
import numpy as np
h=6.62607015e-34; hb=h/2/math.pi; e=1.602176634e-19; c=299792458.; muN=5.0507837393e-27
mn=939.5654219e6*e/c**2; g=9.80665
mu_n=-1.9130428; mu_p=2.7928473446
o={}
o['ratio']=mu_n/mu_p; o['ratio_off_pct']=100*abs(abs(o['ratio'])/(2/3)-1)
gn=2*abs(mu_n)*muN/h; gp=2*mu_p*muN/h
o['neutron_MHz_per_T']=gn/1e6; o['neutron_Hz_50uT']=gn*50e-6; o['proton_Hz_50uT']=gp*50e-6
Z=abs(mu_n)*muN; o['zeeman_neV_per_T']=Z/e*1e9; o['gravity_neV_per_m']=mn*g/e*1e9
o['levitate_T_per_m']=mn*g/Z; o['speed_stopped_by_1T_m_s']=math.sqrt(2*Z/mn)
o['v_4A_m_s']=h/(mn*4e-10)
# quantum bouncer: Airy zeros
from scipy.special import ai_zeros
a=-ai_zeros(6)[0]; z0=(hb**2/(2*mn**2*9.804925))**(1/3)
o['z0_um']=z0*1e6; E=mn*9.804925*z0*a/e*1e12; o['E1_peV'],o['E6_peV']=E[0],E[5]
o['nu16_Hz']=(E[5]-E[0])*1e-12*e/h
o['qbounce_g_sigma_2023']=(9.8120-9.8049)/0.0018
# 1. Medium leak: neutron top speed differs from light by delta in the CMB frame.
# E^2(1+2k)=p^2+m^2 => v_max/c=1-k ; lab c_JK = k*gamma^2*bJ*bK  (traceless part; trace is unobservable here)
beta=369.82e3/c; ra,dec=math.radians(167.942),math.radians(-6.944)
n=np.array([math.cos(dec)*math.cos(ra),math.cos(dec)*math.sin(ra),math.sin(dec)]); b=beta*n
# Smiciklas et al 2011 (arXiv 1106.0738), units 1e-29
d=np.array([4.8,-2.8,-1.2,1.4])*1e-29; s=np.array([4.4,3.4,1.4,1.7])*1e-29
t=np.array([2*b[1]*b[2],2*b[0]*b[2],2*b[0]*b[1],b[0]**2-b[1]**2])/(1-beta**2)
w=1/s**2; k=(w*t*d).sum()/(w*t*t).sum(); sk=(w*t*t).sum()**-.5
o['beta_cmb']=beta; o['dir']=n.tolist(); o['templates']=t.tolist()
o['delta_fit']=k; o['delta_sigma']=sk; o['chi2']=float((w*(d-k*t)**2).sum())
# 95% limit on |delta| (Gaussian, integrated numerically)
x=np.linspace(0,10*sk+abs(k),200001); from scipy.stats import norm
cdf=norm.cdf((x-k)/sk)-norm.cdf((-x-k)/sk); lim=float(np.interp(.95,cdf,x)); o['delta_95']=lim
o['tighter_than_1e-20']=1e-20/lim
# 2. What that does to the shielding scale M*
MP=1.22089e19; MPr=MP/math.sqrt(8*math.pi); al=1/137.036
leak=(4*math.pi*al/(6*math.pi**2))/4; o['unshielded_QED']=leak
o['leak_at_1e11']=leak*(1e11/MP)**2; o['excess_at_1e11']=o['leak_at_1e11']/lim
o['Mmax_QED_GeV']=MP*math.sqrt(lim/leak); o['Mmax_QED_old_1e-20']=MP*math.sqrt(1e-20/leak)
o['Mmax_PospelovShang_GeV']=MPr*math.pi*math.sqrt(lim); o['PS_leak_at_1e11']=1e22/(math.pi*MPr)**2
# 3. Spin compass: coupling b = eta*beta  (Brown 2010; Altarev 2009 free neutron)
o['eta_GeV']=3.7e-33/beta; o['free_neutron_b_Hz']=2*2e-20*e/h; o['brown_b_eV']=3.7e-24
o['free_over_bound']=2e-20/3.7e-24
o['home_eV_0.1Hz']=0.1*h/e/2; o['home_over_free']=o['home_eV_0.1Hz']/2e-20
# 4. Earth's spin turns the neutron wave (Sagnac), 8.8 cm^2 loop
o['sagnac_rad_max']=2*mn/hb*7.2921159e-5*8.8e-4
o['life_gap_s']=888.0-878.4; o['life_sigma']=(888.0-878.4)/math.hypot(2.0,.5)
o['tighter_rounded']=round(o['tighter_than_1e-20'],-1); o['excess_rounded']=round(o['excess_at_1e11'],-1)
json.dump(o,open('neutron_results.json','w'),indent=1)
for q,v in o.items(): print(q,v)
