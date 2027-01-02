"""Waves and particles in the medium: every number on the page comes from here.
Run: python3 wave_particle_numbers.py  -> wave_particle_results.json
Needs numpy and scipy only.
"""
import json, math
import numpy as np
from scipy.optimize import brentq, curve_fit

h = 6.62607015e-34; hbar = h/(2*math.pi); c = 299792458.0
amu = 1.66053906660e-27; me = 9.1093837015e-31; mn = 1.67492749804e-27
e = 1.602176634e-19; g = 9.80665
R = {}

# ---------- A. Laser double slit at home ----------
lam = 650e-9
for name, d, L in [("pair of slits 0.25 mm apart, wall 3 m", 0.25e-3, 3.0),
                   ("CD-style 0.1 mm slits, wall 2 m", 0.1e-3, 2.0)]:
    R.setdefault("laser_fringes", []).append(
        {"case": name, "d_m": d, "L_m": L, "fringe_spacing_mm": lam*L/d*1e3})
hair = 70e-6; L = 3.0
R["hair_central_gap_mm"] = 2*lam*L/hair*1e3        # Babinet: dark-to-dark central lobe
P = 5e-3
rate = P/(h*c/lam)
R["laser_5mW_photons_per_s"] = rate
R["laser_5mW_photon_spacing_m"] = c/rate
# one-at-a-time: fewer than one photon in flight over 3 m path
rate_one = c/3.0
R["one_photon_in_3m_rate_per_s"] = rate_one
R["one_photon_power_W"] = rate_one*h*c/lam
R["attenuation_needed_OD"] = math.log10(P/(rate_one*h*c/lam))

# ---------- B. de Broglie wavelengths ----------
def lam_rel_electron(V):
    pc = math.sqrt((e*V)**2 + 2*e*V*me*c**2)
    return h*c/pc
dB = []
dB.append({"thing": "electron, 50 kV (Tonomura 1989)", "lambda_m": lam_rel_electron(50e3)})
dB.append({"thing": "neutron, COW 1975", "lambda_m": 1.445e-10, "speed_m_s": h/(mn*1.445e-10)})
dB.append({"thing": "C60 buckyball, 220 m/s (Arndt 1999)", "lambda_m": h/(720*amu*220)})
m172 = 172000*amu
dB.append({"thing": "Na cluster 172 kDa, 160 m/s (Pedalino 2026)", "lambda_m": h/(m172*160)})
dB.append({"thing": "baseball 145 g, 40 m/s", "lambda_m": h/(0.145*40)})
R["de_broglie"] = dB
dgr = 133e-9
R["Na_talbot_length_m"] = dgr**2/(h/(m172*160))
R["Na_lambda_range_fm_at_143_197kDa"] = [h/(143000*amu*160)*1e15, h/(197000*amu*160)*1e15]
R["macroscopicity_mu"] = 15.5
R["mu_time_years"] = 10**15.5/3.156e7
R["mass_ratio_Na_vs_C60"] = 172000/720

# ---------- C. Pilot-wave (de Broglie-Bohm) double slit ----------
# units: hbar = m = 1. Two Gaussian slits at +-a, width s. Free evolution exact.
a, s = 5.0, 0.7
def psi_and_grad(x, t):
    st = s*(1+1j*t/(2*s**2))
    out = 0; dout = 0
    for x0 in (-a, a):
        g_ = np.exp(-(x-x0)**2/(4*s*st))/np.sqrt(st)
        out = out + g_
        dout = dout + g_*(-(x-x0)/(2*s*st))
    return out, dout
def vel(x, t):
    p, dp = psi_and_grad(x, t)
    return np.imag(dp/p)
rng = np.random.default_rng(1)
N = 20000
# sample initial |psi|^2 exactly: pick slit, then Gaussian of sd s
x = np.where(rng.random(N) < 0.5, -a, a) + rng.normal(0, s, N)
T = 40.0; nst = 4000; dt = T/nst
keep_idx = np.argsort(x)[::N//60]
traj = [x[keep_idx].copy()]; times = [0.0]
crossed = np.zeros(N, bool); sign0 = np.sign(x)
for i in range(nst):
    t = i*dt
    k1 = vel(x, t); k2 = vel(x+dt/2*k1, t+dt/2); k3 = vel(x+dt/2*k2, t+dt/2); k4 = vel(x+dt*k3, t+dt)
    x = x + dt/6*(k1+2*k2+2*k3+k4)
    crossed |= np.sign(x) != sign0
    if (i+1) % 40 == 0:
        traj.append(x[keep_idx].copy()); times.append((i+1)*dt)
# equivariance check: histogram vs |psi|^2 at T
edges = np.linspace(-60, 60, 241); centres = (edges[1:]+edges[:-1])/2
hist, _ = np.histogram(x, edges, density=True)
p, _ = psi_and_grad(centres, T); rho = np.abs(p)**2; rho /= rho.sum()*(edges[1]-edges[0])
cdf_h = np.cumsum(hist)*(edges[1]-edges[0]); cdf_r = np.cumsum(rho)*(edges[1]-edges[0])
R["bohm"] = {"slit_sep": 2*a, "slit_width_sd": s, "T": T, "N": N,
             "KS_distance_hist_vs_psi2": float(np.max(np.abs(cdf_h-cdf_r))),
             "KS_expected_noise_~1/sqrt(N)": 1/math.sqrt(N),
             "fraction_crossing_centre_line": float(crossed.mean())}
# far-field fringe spacing: peaks of |psi|^2 at T vs 2*pi*T/(2a)  (lambda L / d with hbar=m=1, "lambda L"->2 pi t)
xx = np.linspace(-40, 40, 8001); pp, _ = psi_and_grad(xx, T); r2 = np.abs(pp)**2
pk = xx[1:-1][(r2[1:-1] > r2[:-2]) & (r2[1:-1] > r2[2:]) & (r2[1:-1] > 0.05*r2.max())]
tau = T/(2*s**2)
R["bohm"]["fringe_spacing_exact_gaussian"] = 2*math.pi*s**2*(1+tau**2)/(tau*a)
R["bohm"]["fringe_peaks_found"] = int(len(pk))
R["bohm"]["fringe_spacing_predicted_2pi_t_over_d"] = 2*math.pi*T/(2*a)
R["bohm"]["plot"] = {"t": times, "x": np.array(traj).T.round(3).tolist(),
                     "screen_x": centres.round(2).tolist(), "screen_hist": hist.round(5).tolist(),
                     "screen_psi2": rho.round(5).tolist()}
# which-path: marker overlap -> visibility = |<m1|m2>| ; D = sqrt(1-V^2)
R["which_path"] = [{"D": D, "V": math.sqrt(1-D**2)} for D in (0, 0.5, 0.8, 0.95, 1.0)]
# Heisenberg-microscope kick for the laser double slit (d=0.25 mm): resolving needs probe lambda_p < d,
# kick ~ h/lambda_p > h/d ; fringe angle lambda/d ; kick angle (h/d)/(h/lambda) = lambda/d : same size.
R["which_path_kick_angle_vs_fringe_angle"] = 1.0

# ---------- D. Walking-droplet bath ----------
sig, rho_o, hdep = 0.0206, 950.0, 7.4e-3
def faraday_lambda(f_drive):
    w = 2*math.pi*f_drive/2         # subharmonic response
    F = lambda k: (g*k + sig*k**3/rho_o)*math.tanh(k*hdep) - w**2
    k = brentq(F, 10, 1e5); return 2*math.pi/k
R["droplet"] = {"oil": "20 cSt silicone, rho 950 kg/m3, sigma 0.0206 N/m, depth 7.4 mm",
                "lambdaF_80Hz_mm_inviscid": faraday_lambda(80)*1e3,
                "lambdaF_80Hz_mm_measured_Pucci": 4.75,
                "amplitude_mm_at_4.2g_80Hz": 4.2*g/(2*math.pi*80)**2*1e3,
                "bounce_period_ms": 2/80*1e3,
                "table": [{"f_Hz": f, "lambdaF_mm": round(faraday_lambda(f)*1e3, 2),
                           "amp_mm_at_4g": round(4*g/(2*math.pi*f)**2*1e3, 3)} for f in (40, 50, 60, 70, 80, 100)],
                "oil_volume_mL_16cm_bath": math.pi*0.08**2*hdep*1e6,
                "memory_gain_vs_gamma_ratio": [{"gamma_over_gammaF": r, "relative_memory_1_over_1-r": round(1/(1-r))}
                                               for r in (0.9, 0.95, 0.99, 0.998)]}

# ---------- E. A moving clock in a Lorentz medium has a de Broglie wave ----------
# sine-Gordon breather boosted to v: phi = 4 atan[ (sqrt(1-w^2)/w) sin(w*gam*(t - v x)) / cosh(sqrt(1-w^2)*gam*(x - v t)) ]
# Prediction: spatial phase wave number k = gam*w*v  (de Broglie, with hbar_eff = E0/w)
def breather(x, t, w, v):
    gm = 1/math.sqrt(1-v*v); q = math.sqrt(1-w*w)
    return 4*np.arctan(q/w*np.sin(w*gm*(t-v*x))/np.cosh(q*gm*(x-v*t)))
res = []
for w, v in [(0.9, 0.3), (0.9, 0.6), (0.95, 0.6), (0.9, 0.8)]:
    gm = 1/math.sqrt(1-v*v)
    dx = 0.02; X = np.arange(-120, 120, dx); dtt = 0.01
    ph_prev = breather(X, -dtt, w, v); ph = breather(X, 0.0, w, v)
    tend = 40.0; n = int(tend/dtt)
    for i in range(n):
        lap = (np.roll(ph, 1)-2*ph+np.roll(ph, -1))/dx**2
        nxt = 2*ph - ph_prev + dtt**2*(lap - np.sin(ph))
        ph_prev, ph = ph, nxt
    t = n*dtt
    q = math.sqrt(1-w*w)
    def model(xv, k, x0, th, wq):
        return 4*np.arctan(q/w*np.sin(th - k*xv)/np.cosh(wq*(xv-x0)))
    sel = np.abs(X - v*t) < 4/(q*gm)
    p0 = [gm*w*v*1.05, v*t, w*gm*t, q*gm]
    popt, _ = curve_fit(model, X[sel], ph[sel], p0=p0, maxfev=20000)
    # tick rate at the centre: predicted w/gam (time-dilated)
    res.append({"w": w, "v": v, "gamma": gm, "k_fit": popt[0], "k_pred_gamma_w_v": gm*w*v,
                "rel_err": popt[0]/(gm*w*v)-1, "phase_velocity_pred_1_over_v": 1/v,
                "lambda_fit": 2*math.pi/popt[0], "E0": 16*q, "hbar_eff_E0_over_w": 16*q/w,
                "p": 16*q*gm*v, "h_over_p_with_hbar_eff": 2*math.pi*(16*q/w)/(16*q*gm*v)})
R["soliton_de_broglie"] = res
# electron Compton clock
R["electron_compton_f_Hz"] = me*c**2/h
R["electron_compton_omega"] = me*c**2/hbar

# ---------- F. Gravity bends matter waves (COW) ----------
lamn = 1.445e-10
for A_cm2 in (10.0,):
    A = A_cm2*1e-4
    R["COW_phase_rad_A10cm2"] = 2*math.pi*g*mn**2*lamn*A/h**2
R["COW_note"] = "phase = 2 pi g m^2 lambda A sin(alpha)/h^2 ; A=10 cm^2 is an illustrative area"
# One refraction law for every wave in a weak static field (isotropic gauge):
#   d ln k / d Phi = -(1/v^2 + 1/c^2)  ->  slow matter g/v^2 per metre, light 2g/c^2 per metre
vn = h/(mn*lamn)
R["index_slope_per_m"] = {"neutron_2738ms": g*(1/vn**2 + 1/c**2), "Na_cluster_160ms": g*(1/160**2+1/c**2),
                          "light": 2*g/c**2, "neutron_newtonian_part_g_over_v2": g/vn**2}

# ---------- G. Can matter-wave interferometers see the grain? ----------
for lname, l in [("matter-felt grain limit 1.8e-36 m", 1.8e-36), ("Planck length 1.616e-35 m", 1.616e-35)]:
    k = 2*math.pi/(h/(m172*160))
    frac = (k*l)**2/8
    total_phase = k*0.983*2
    R.setdefault("grain_matter_wave", []).append({"grain": lname, "k_per_m": k, "fractional_shift": frac,
                                                  "phase_shift_rad_over_2m": frac*total_phase})

# ---------- H. Propulsion numbers ----------
R["laser_push_N_per_W"] = 1/c
R["laser_push_1kW_N"] = 1e3/c
json.dump(R, open("wave_particle_results.json", "w"), indent=1)
pr = {k: v for k, v in R.items() if k not in ("bohm",)}
print(json.dumps(pr, indent=1)[:6000])
print({k: v for k, v in R["bohm"].items() if k != "plot"})
