"""Practical propulsion builds: every number on the page comes from here.
Run: python3 build_numbers.py -> build_results.json
Scorecard units follow ../warp-propulsion/scorecard.py:
  Pi = F c / P (photon multiple), mN/kW, exhaust speed v_e, jet efficiency eta = F v_e / (2 P).
For air-breathers the fair yardstick is the ideal actuator disc (momentum theory):
  P_min = F^1.5 / sqrt(2 rho A), figure of merit FM = P_min / P (a good small propeller ~0.5-0.6, assumed).
Labels: 'verified' = from a source read Dec 2026; 'assumed' = typical value, the stand will replace it.
"""
import json, math
c = 299_792_458.0; g0 = 9.80665; e = 1.602176634e-19; u = 1.66053907e-27
rho_air = 1.20; mu_ion = 2.0e-4          # positive-ion mobility in air, m^2/(V s) (same value as high-voltage page)
out = {}

def score(F, P, ve=None):
    r = dict(F_N=F, P_W=P, Pi=F*c/P, mN_per_kW=F/P*1e6)
    if ve:
        r['ve_kms'] = ve/1e3; r['isp_s'] = ve/g0; r['eta_jet'] = F*ve/(2*P)
    return r

def disc(F, A, P, FM_prop=0.5):
    Pmin = F**1.5/math.sqrt(2*rho_air*A)
    vjet = math.sqrt(F/(rho_air*A))          # fully developed slipstream speed (2 x induced)
    Fprop = (FM_prop*P)**(2/3)*(2*rho_air*A)**(1/3)
    return dict(Pmin_W=Pmin, FM=Pmin/P, vjet_ms=vjet, F_prop_same_P_A_N=Fprop, prop_ratio=Fprop/F)

# ---------- 1. ion-wind lifter (assumed typical build) ----------
side, d, V, I = 0.20, 0.04, 30e3, 0.5e-3
A = math.sqrt(3)/4*side**2
F = I*d/mu_ion; P = I*V
L = score(F, P); L.update(disc(F, A, P)); L.update(side_m=side, gap_m=d, V=V, I=I, area_m2=A,
     grams=F/g0*1e3, FP_formula_NkW=d/(mu_ion*V)*1e3, frame_g=3.0)
# thrust/power at low voltage (why MIT quotes 110 N/kW): F/P = d/(mu V)
L['FP_at_kV'] = {kV: d/(mu_ion*kV*1e3)*1e3 for kV in (2, 5, 10, 20, 30, 40)}
out['lifter'] = L

# ---------- 2. DBD plasma actuator strip (assumed literature-typical) ----------
span = 0.10; Fm = 0.020; Pm = 100.0       # 20 mN per metre at 100 W per metre (assumed)
D = score(Fm*span, Pm*span); D.update(span_m=span, F_per_m=Fm, P_per_m=Pm, grams=Fm*span/g0*1e3)
out['dbd'] = D

# ---------- 3. electrospray (cone-jet) demo ----------
Ves, Ies = 2000.0, 200e-9
m_emi = (111.17+86.81)*u                  # EMI+ BF4- pair mass (ion mode emits EMI+ and EMI-BF4 clusters; monomer used)
qm_ion = e/((111.17)*u)                   # EMI+ cation alone
ES = {}
for name, qm in (('ion mode (EMI+)', qm_ion), ('droplet mode (q/m = 1e4 C/kg, assumed)', 1e4)):
    ve = math.sqrt(2*Ves*qm); F = Ies*ve/qm
    ES[name] = score(F, Ies*Ves, ve)
out['electrospray'] = dict(V=Ves, I=Ies, modes=ES, shunt_V_10M=Ies*10e6)

# ---------- 4. light-pressure torsion balance ----------
Isun = 1000.0; vane = 0.04; arm = 0.05; Dwall = 2.0
Fsun = 2*Isun*vane**2/c                    # perfect mirror, normal incidence
Fblk = Isun*vane**2/c
def kappa_wire(dia, Lw, G):                # torsion constant pi G r^4 / (2 L)
    return math.pi*G*(dia/2)**4/(2*Lw)
G_W = 161e9
kap = kappa_wire(25e-6, 0.30, G_W)
mvane = 0.10e-3; mrod = 0.15e-3; Lrod = 0.12
Irot = 2*mvane*arm**2 + mrod*Lrod**2/12
T = 2*math.pi*math.sqrt(Irot/kap)
th = Fsun*arm/kap
spot = 2*th*Dwall
spot_res = 0.5e-3
Fmin = kap*(spot_res/(2*Dwall))/arm
out['sail_balance'] = dict(I_sun=Isun, vane_m=vane, F_mirror_N=Fsun, F_black_N=Fblk, kappa=kap, I_rot=Irot,
     period_s=T, theta_rad=th, spot_move_m=spot, F_min_N=Fmin, Pi=2.0,
     acs3_F_N=2*1361*80/c)   # ACS3 80 m2 at 1 AU, ideal mirror

# ---------- 5. Faraday disc motor and the null test ----------
Rd, B, Id = 0.05, 0.30, 10.0
torque = Id*B*Rd**2/2
emf_rpm = (2*math.pi/60)*B*Rd**2/2
lead_force = Id*0.10*50e-6                 # 10 A in a 10 cm lead across Earth's 50 uT
out['faraday'] = dict(R=Rd, B=B, I=Id, torque_Nm=torque, emf_V_per_rpm=emf_rpm, emf_3000=emf_rpm*3000,
     lift_g_on_1cm_dia_spool=torque/0.005/g0*1e3, lead_artifact_N=lead_force)

# ---------- 6. magnetorquer and reaction wheel ----------
N, Ic, side_c = 200, 0.10, 0.08
mdip = N*Ic*side_c**2
Bh, Btot, Bleo = 21e-6, 52e-6, 30e-6       # northeastern-US horizontal/total field (approx), LEO ~30 uT
wire_len = N*4*side_c; R30 = 0.3386*wire_len  # 30 AWG ohm/m
box_m = 0.05
Ibox = box_m*(side_c**2+side_c**2)/12
Tswing = 2*math.pi*math.sqrt(Ibox/(mdip*Bh))
gond_m, gond_s = 2.0, 0.20
Ig = gond_m*(2*gond_s**2)/12
tau = mdip*Btot; alpha = tau/Ig; t90 = 2*math.sqrt((math.pi/2)/alpha)
mw, rw, rpm = 0.100, 0.04, 3000
Iw = mw*rw**2; h = Iw*rpm*2*math.pi/60
cub_I = 1.33*(0.1**2+0.1**2)/12
out['attitude'] = dict(m_dipole=mdip, R_coil=R30, P_coil=Ic**2*R30, tau_ground=tau, swing_period_s=Tswing,
     I_gondola=Ig, alpha_gondola=alpha, t90_magnetorquer_s=t90, wheel_I=Iw, wheel_h=h, gondola_dw=h/Ig,
     cubesat_I=cub_I, tau_leo=mdip*Bleo)

# ---------- tier 2 (verified specs) ----------
# EO-1 PPT: 90-860 uN s impulse bit, Isp 650-1400 s, 12-70 W at 1 Hz (NASA TM-2000-210340 abstract)
ppt = {}
for lab, J, isp, P in (('low (12 W)', 90e-6, 650, 12), ('high (70 W)', 860e-6, 1400, 70)):
    ppt[lab] = score(J*1.0, P, isp*g0)
out['ppt'] = ppt
out['hall_bht200'] = score(0.013, 200, 1390*g0)        # Busek page
nano = score(350e-6, 45, 2500*g0)                      # ENPULSION NANO R3 datasheet 2026
m0 = 4.0; mp = 0.215
nano['dv_3U_4kg_ms'] = 2500*g0*math.log(m0/(m0-mp)); nano['total_impulse_Ns'] = 5300
nano['burn_days'] = 5300/350e-6/86400
out['nano_r3'] = nano
out['ppt_capacitor_J'] = 0.5*40e-6*2000**2

# ---------- the stands ----------
cell_FS = 0.100; mVV = 1.0; Vex = 5.0; noise = 50e-9   # 1 mV/V assumed (not listed), HX711 ~50 nV rms at gain 128, 10 SPS
res_g = cell_FS*1e3*noise/(mVV*1e-3*Vex)
out['load_cell'] = dict(full_scale_g=cell_FS*1e3, electronic_noise_g=res_g, practical_res_g=0.01,
     practical_res_N=0.01e-3*g0, penny_N=2.5e-3*g0, nickel_N=5.0e-3*g0,
     cost=dict(TAL221_100g=14.50, HX711_sparkfun=4.95, cell_1kg_adafruit=3.95))
# home bound on a closed box: Pi_max = F_res c / P
for P in (10, 100, 1000):
    out['load_cell'][f'Pi_bound_{P}W'] = 0.1e-3*c/P
out['emdrive_claim_Pi'] = 1.2e-3*c/1e3
out['load_cell']['Pi_bound_100W_100cycles'] = 10e-6*c/100
# averaging: N on/off cycles, sigma_mean = sigma/sqrt(N)
out['load_cell']['cycles_for_10uN'] = (0.1e-3/10e-6)**2

# torsion impulse pendulum for a PPT (university): theta_max = J arm / (I w0)
Ip, kp, armp = 0.05, 0.05, 0.30
w0 = math.sqrt(kp/Ip)
out['impulse_pendulum'] = dict(I=Ip, kappa=kp, arm=armp, period_s=2*math.pi/w0,
     theta_90uNs=90e-6*armp/(Ip*w0), spot_mm_at_2m_90uNs=2*90e-6*armp/(Ip*w0)*2*1e3)

json.dump(out, open('build_results.json', 'w'), indent=1)
def p(k, v): print(f'{k:44s} {v}')
p('lifter F (N), g, P (W)', (round(L['F_N'],4), round(L['grams'],2), L['P_W']))
p('lifter N/kW, Pi, FM, vjet, prop ratio', (round(L['mN_per_kW']/1e3,2), f"{L['Pi']:.3g}", round(L['FM'],4), round(L['vjet_ms'],2), round(L['prop_ratio'],1)))
p('lifter F/P by kV (N/kW)', {k: round(v,1) for k, v in L['FP_at_kV'].items()})
p('dbd F mN, N/kW, Pi', (D['F_N']*1e3, D['mN_per_kW']/1e3, f"{D['Pi']:.3g}"))
for k, v in ES.items(): p('electrospray '+k, (f"F {v['F_N']*1e9:.1f} nN", f"ve {v['ve_kms']:.2f} km/s", f"mN/kW {v['mN_per_kW']:.1f}", f"Pi {v['Pi']:.0f}", f"eta {v['eta_jet']:.2f}"))
s = out['sail_balance']; p('sail F mirror/black, kappa, T, theta, spot, Fmin', (f"{s['F_mirror_N']:.3g}", f"{s['F_black_N']:.3g}", f"{s['kappa']:.3g}", round(s['period_s'],1), f"{s['theta_rad']:.3g}", f"{s['spot_move_m']*1e3:.1f} mm", f"{s['F_min_N']:.2g}", f"ACS3 {s['acs3_F_N']*1e3:.2f} mN"))
f = out['faraday']; p('faraday torque, emf/rpm, emf3000, lift g, lead artifact', (f['torque_Nm'], f"{f['emf_V_per_rpm']*1e6:.1f} uV", round(f['emf_3000']*1e3,1), round(f['lift_g_on_1cm_dia_spool'],1), f['lead_artifact_N']))
a = out['attitude']; p('attitude', {k: (f'{v:.3g}') for k, v in a.items()})
for k, v in ppt.items(): p('ppt '+k, (f"{v['mN_per_kW']:.1f} mN/kW", f"Pi {v['Pi']:.0f}", f"ve {v['ve_kms']:.2f}", f"eta {v['eta_jet']:.3f}"))
hb = out['hall_bht200']; p('BHT-200', (f"{hb['mN_per_kW']:.0f} mN/kW", f"Pi {hb['Pi']:.0f}", f"ve {hb['ve_kms']:.2f}", f"eta {hb['eta_jet']:.3f}"))
p('NANO R3', (f"{nano['mN_per_kW']:.2f} mN/kW", f"Pi {nano['Pi']:.0f}", f"ve {nano['ve_kms']:.2f}", f"eta {nano['eta_jet']:.3f}", f"dv {nano['dv_3U_4kg_ms']:.0f} m/s", f"burn {nano['burn_days']:.0f} d"))
p('PPT cap J', out['ppt_capacitor_J'])
lc = out['load_cell']; p('load cell', {k: (f'{v:.3g}' if isinstance(v, float) else v) for k, v in lc.items() if k != 'cost'})
p('emdrive claim Pi', out['emdrive_claim_Pi'])
p('impulse pendulum', {k: f'{v:.3g}' for k, v in out['impulse_pendulum'].items()})
