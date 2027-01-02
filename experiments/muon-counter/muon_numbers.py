#!/usr/bin/env python3
"""Every number on the Pi muon counter page comes from this script.

Run:  python3 muon_numbers.py            (prints a report, writes muon_numbers.json)

Inputs that are measurements (dated sources) and inputs that are assumptions
are kept apart below so a later run can swap an assumption for measured data.
"""
import json, math
import numpy as np

rng = np.random.default_rng(20261218)

# ---------- measured / published inputs ----------
I0_VERT = 70.0          # vertical muon intensity, /m^2/s/sr (PDG round figure, sea level, >1 GeV)
CW_COINC_HZ = 0.315     # CosmicWatch v3X, two stacked 5x5x1 cm, full sky (arXiv 2508.12111v2)
CW_SINGLE_HZ = 2.423    # one v3X alone (quoted by EFY article; includes radioactivity)
CW_DEAD_S = 400e-6      # v3X dead time per event
BETA = -0.15e-2         # barometric coefficient per hPa (project value; GMDN range -0.10..-0.16 %/hPa)
SID_H = 23.9344696      # sidereal day, hours
ANTISID_H = 1 / (2 / 24 - 1 / SID_H)  # anti-sidereal period: f = 2 f_solar - f_sidereal

# ---------- assumptions (replace with measurements) ----------
GM_LEN_CM = 9.0         # J305 sensitive length (tube is ~10.7 cm overall)
GM_DIA_CM = 1.0         # J305 diameter
GM_EFF = 0.90           # chance a crossing muon makes a Geiger pulse (wall + gas); measure it
GM_SINGLE_CPM = 20.0    # background singles per tube (ESPHome quotes ~12 CPM; indoors varies)
SIGMA_P_HPA = 7.0       # day-to-day spread of station pressure, winter New York (assumption)
WINDOW_S = 100e-6       # software coincidence window on the Pi (generous: GPIO timing jitter)

out = {}

# 1. Flux check: horizontal detector, integrate I0 cos^2 * cos over the sky
flux_cm2_min = I0_VERT * math.pi / 2 * 60 / 1e4
out["flux_horizontal_cm2_min"] = round(flux_cm2_min, 3)

# 2. Monte Carlo: two horizontal J305 tubes, parallel, one above the other
def gm_pair_rate(sep_cm, n=2_000_000):
    """Coincidence rate (per min) for two parallel horizontal cylinders,
    axis along x, centres at z=0 and z=sep. Muons from cos^2 sky."""
    # sample directions: intensity cos^2(theta), flux through horizontal plane adds cos
    # -> pdf in u=cos(theta) ~ u^3  => u = U^(1/4)
    u = rng.random(n) ** 0.25
    s = np.sqrt(1 - u * u)
    phi = rng.random(n) * 2 * math.pi
    dx, dy, dz = s * np.cos(phi), s * np.sin(phi), -u
    # launch plane z = sep (top tube height) large enough to cover everything
    half = 8.0 + sep_cm * 3
    x0 = (rng.random(n) - 0.5) * 2 * half
    y0 = (rng.random(n) - 0.5) * 2 * half
    area_cm2 = (2 * half) ** 2
    def hits(zc):
        # distance in the y-z plane from the line to the axis (y=0,z=zc), cylinder along x
        # parametrise point = (x0,y0,sep) + t*(dx,dy,dz)
        py, pz = y0, sep_cm - zc
        # minimise (py+t dy)^2+(pz+t dz)^2
        den = dy * dy + dz * dz
        t = -(py * dy + pz * dz) / den
        dmin2 = (py + t * dy) ** 2 + (pz + t * dz) ** 2
        xc = x0 + t * dx
        return (dmin2 < (GM_DIA_CM / 2) ** 2) & (np.abs(xc) < GM_LEN_CM / 2)
    both = hits(sep_cm) & hits(0.0)
    frac = both.mean()
    rate = flux_cm2_min * area_cm2 * frac * GM_EFF ** 2
    single = flux_cm2_min * area_cm2 * hits(0.0).mean() * GM_EFF
    return rate, single

gm = {}
for sep in (1.2, 2.0, 5.0):
    r, single = gm_pair_rate(sep)
    gm[str(sep)] = round(r, 3)
out["gm_coinc_per_min_by_sep_cm"] = gm
out["gm_muon_singles_per_min"] = round(single, 2)
gm_rate = gm["1.2"]  # tubes touching (1 cm tubes, 2 mm gap)

# Same Monte Carlo idea for 10 cm separation of CosmicWatch is on the experiments page; here use measured.
cw_rate = CW_COINC_HZ * 60
out["cw_coinc_per_min"] = round(cw_rate, 1)
out["cw_per_day"] = round(cw_rate * 1440)
out["gm_per_day"] = round(gm_rate * 1440)

# 3. Accidental coincidences
gm_s = GM_SINGLE_CPM / 60
acc_gm = 2 * gm_s * gm_s * WINDOW_S
out["gm_accidental_per_day"] = round(acc_gm * 86400, 2)
cw_s = CW_SINGLE_HZ
acc_cw = 2 * cw_s * cw_s * 2.3e-6
out["cw_accidental_per_day"] = round(acc_cw * 86400, 1)

# 4. Pressure coefficient: how long to measure beta to +-0.02 %/hPa (1 sigma)
def days_for_beta(rate_per_min, target=0.02e-2, sig_p=SIGMA_P_HPA):
    # weighted LS slope: sigma_beta = 1/(sig_p*sqrt(N))
    N = (1 / (sig_p * target)) ** 2
    return N, N / (rate_per_min * 1440)
N_beta, d_cw = days_for_beta(cw_rate)
_, d_gm = days_for_beta(gm_rate)
out["beta_counts_needed"] = round(N_beta)
out["beta_days_cw"] = round(d_cw, 1)
out["beta_days_gm"] = round(d_gm, 1)
out["storm_30hPa_percent"] = round(-BETA * 30 * 100, 2)
# hours to see a 30 hPa swing at 5 sigma (need two bins of n each: diff 4.5% with sigma sqrt(2/n))
eff = -BETA * 30
n_bin = 2 * (5 / eff) ** 2
out["storm_counts_per_bin_5sigma"] = round(n_bin)
out["storm_hours_per_bin_cw"] = round(n_bin / cw_rate / 60, 1)
out["storm_hours_per_bin_gm"] = round(n_bin / gm_rate / 60, 1)

# 5. Daily-wave searches. Amplitude A of 1+A cos(wt) from N counts: sigma_A = sqrt(2/N)
def days_for_amp(A, rate_per_min, nsig=5):
    N = 2 * (nsig / A) ** 2
    return N, N / (rate_per_min * 1440)
waves = {
    "solar_diurnal_2e-3": 2e-3,   # surface muon solar diurnal, order 0.1-0.3% (assumed mid value)
    "sidereal_5e-4": 5e-4,        # galactic sidereal anisotropy seen at tens-of-GeV, order 1e-4..1e-3
}
# Naive "cosmic rays at rest in the CMB frame" Compton-Getting dipole (gamma=2.7 spectral index)
v_cmb = 369.82e3
A_cg = (2.7 + 2) * v_cmb / 299792458
waves["naive_cmb_compton_getting"] = A_cg
out["cmb_compton_getting_amp"] = round(A_cg, 5)
wav = {}
for k, A in waves.items():
    N, d_cw = days_for_amp(A, cw_rate)
    _, d_gm = days_for_amp(A, gm_rate)
    wav[k] = {"A": A, "counts": round(N), "days_cw": round(d_cw, 1), "years_gm": round(d_gm / 365.25, 1)}
out["wave_searches"] = wav
out["antisidereal_h"] = round(ANTISID_H, 4)
# sidereal and solar waves drift apart by one full cycle per year
out["solar_sidereal_separation_days"] = 365.25

# 6. Precision of one hourly and one daily point (1/sqrt(N)), for storms and Forbush decreases
out["hour_pct_cw"] = round(100 / math.sqrt(cw_rate * 60), 2)
out["hour_pct_gm"] = round(100 / math.sqrt(gm_rate * 60), 2)
out["day_pct_cw"] = round(100 / math.sqrt(cw_rate * 1440), 2)
out["day_pct_gm"] = round(100 / math.sqrt(gm_rate * 1440), 2)
# a 3% Forbush drop (day bins): significance against the day before
out["forbush3_sigma_cw"] = round(0.03 / math.sqrt(2 / (cw_rate * 1440)), 1)
out["forbush3_sigma_gm"] = round(0.03 / math.sqrt(2 / (gm_rate * 1440)), 1)
# days per bin for the Geiger pair to see the same 3% drop at the CosmicWatch's one-day significance
n35 = 2 * (out["forbush3_sigma_cw"] / 0.03) ** 2
out["forbush3_days_per_bin_gm"] = round(n35 / (gm_rate * 1440), 1)

# 7. Dead-time loss on CosmicWatch singles
out["cw_deadtime_fraction"] = round(CW_SINGLE_HZ * CW_DEAD_S, 4)

# 8. Lorentz-violation scale comparison (project's locked hypothesis: sidereal < ~1e-30 is
#    the size modern clock/cavity bounds reach in some SME coefficients).
out["best_amp_1yr_cw_1sigma"] = round(math.sqrt(2 / (cw_rate * 1440 * 365.25)), 6)

if __name__ == "__main__":
    print(json.dumps(out, indent=2))
    with open(__file__.replace("muon_numbers.py", "muon_numbers.json"), "w") as f:
        json.dump(out, f, indent=2)
