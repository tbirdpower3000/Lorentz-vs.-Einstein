#!/usr/bin/env python3
"""Analyse a muon_logger.py data folder: pressure coefficient and daily waves.

  python3 analyze_muons.py ~/muon-data            (prints a report, writes hourly.csv)
  python3 analyze_muons.py ~/muon-data --kind M   (CosmicWatch rows instead of Geiger coincidences)

Model fitted to the hourly counts n_i (Poisson weights):
    n_i = N0 * exp( beta*(P_i - P0) + a_s cos ws t + b_s sin ws t
                                     + a_d cos wd t + b_d sin wd t
                                     + a_x cos wx t + b_x sin wx t )
  ws = solar day (24 h), wd = sidereal day (23.9345 h), wx = anti-sidereal (24.0659 h)
The anti-sidereal wave has no physical source. If it comes out as big as the
sidereal one, the "sidereal" signal is a season-times-solar artifact, not the sky.
Only numpy is needed.
"""
import argparse, glob, math, os, sys
import numpy as np

SOLAR_H, SID_H = 24.0, 23.9344696
ANTI_H = 1 / (2 / SOLAR_H - 1 / SID_H)

def load(folder, kind):
    ev, env = [], []
    for f in sorted(glob.glob(os.path.join(folder, "events-*.csv"))):
        for line in open(f):
            p = line.split(",", 2)
            if p[0].isdigit() and p[1].strip() in (kind, "D"):
                ev.append((int(p[0]), p[1].strip()))
    for f in sorted(glob.glob(os.path.join(folder, "env-*.csv"))):
        for line in open(f):
            p = line.strip().split(",")
            if p[0].isdigit():
                env.append((int(p[0]), float(p[1]), float(p[2])))
    return ev, env

def hourly(ev, env, kind):
    t = np.array([e[0] for e in ev if e[1] == kind], dtype=np.int64)
    d = np.array([e[0] for e in ev if e[1] == "D"], dtype=np.int64)
    if len(t) == 0:
        sys.exit(f"no '{kind}' events found")
    h0 = t.min() // 3_600_000_000_000
    h1 = t.max() // 3_600_000_000_000
    edges = (np.arange(h0, h1 + 2) * 3_600_000_000_000)
    n, _ = np.histogram(t, edges)
    nd, _ = np.histogram(d, edges)
    hours = edges[:-1] / 3.6e12  # unix hours (bin start)
    if env:
        et = np.array([e[0] for e in env]) / 3.6e12
        ep = np.array([e[1] for e in env])
        P = np.interp(hours + 0.5, et, ep)
    else:
        P = np.full(len(hours), np.nan)
    # drop the partial first and last hours
    return hours[1:-1], n[1:-1].astype(float), nd[1:-1].astype(float), P[1:-1]

def fit(hours, n, P, use_pressure=True):
    """Poisson log-linear fit by iteratively re-weighted least squares. Returns dict with values and 1-sigma."""
    t = hours  # hours since 1970 UTC
    cols, names = [np.ones_like(t)], ["lnN0"]
    if use_pressure and np.all(np.isfinite(P)):
        cols.append(P - P.mean()); names.append("beta")
    # solar wave after 3 days; sidereal and anti-sidereal only once they can be told apart
    # from the solar wave (they drift one full cycle a year relative to it): 300+ days
    waves = ("solar",) * (len(t) >= 72) + ("sidereal", "anti") * (len(t) >= 300 * 24)
    PER = {"solar": SOLAR_H, "sidereal": SID_H, "anti": ANTI_H}
    for lab, per in ((l, PER[l]) for l in waves):
        w = 2 * math.pi / per
        cols += [np.cos(w * t), np.sin(w * t)]; names += [lab + "_c", lab + "_s"]
    X = np.column_stack(cols)
    beta = np.zeros(X.shape[1]); beta[0] = math.log(max(n.mean(), 1e-9))
    for _ in range(30):
        mu = np.exp(X @ beta)
        z = X @ beta + (n - mu) / mu
        W = mu
        A = X.T @ (X * W[:, None])
        new = np.linalg.solve(A, X.T @ (W * z))
        if np.max(np.abs(new - beta)) < 1e-10:
            beta = new; break
        beta = new
    cov = np.linalg.inv(A)
    err = np.sqrt(np.diag(cov))
    r = {k: (v, e) for k, v, e in zip(names, beta, err)}
    for lab in waves:
        c, s = r[lab + "_c"][0], r[lab + "_s"][0]
        amp = math.hypot(c, s)
        sig = math.sqrt(0.5 * (r[lab + "_c"][1] ** 2 + r[lab + "_s"][1] ** 2))
        # phase = hour of maximum (local solar or sidereal), in hours of that cycle
        per = {"solar": SOLAR_H, "sidereal": SID_H, "anti": ANTI_H}[lab]
        r[lab] = (amp, sig, (math.atan2(s, c) / (2 * math.pi) * per) % per)
    mu = np.exp(X @ beta)
    r["chi2_per_dof"] = float(np.sum((n - mu) ** 2 / mu) / (len(n) - X.shape[1]))
    r["N"] = float(n.sum()); r["hours"] = len(n)
    return r

def report(r, nd=None):
    days = r["hours"] / 24
    print(f"{r['N']:.0f} counts in {r['hours']} hours ({days:.1f} days), mean {r['N']/r['hours']:.1f}/h")
    if nd is not None:
        print(f"delayed-window (accidental) counts: {nd.sum():.0f} -> {nd.sum()/max(r['N'],1)*100:.3f}% of the signal")
    if "beta" in r:
        b, e = r["beta"]
        print(f"pressure coefficient beta = {b*100:+.3f} +- {e*100:.3f} %/hPa   (expected about -0.15)")
    if "solar" not in r:
        print("under 3 days of data: daily waves not fitted yet")
    for lab, name in (("solar", "solar-day wave"), ("sidereal", "sidereal wave"), ("anti", "anti-sidereal (fake-signal check)")):
        if lab not in r:
            continue
        a, s, ph = r[lab]
        print(f"{name:34s} amplitude {a*100:.3f} +- {s*100:.3f} %  ({a/s:.1f} sigma), max at {ph:.1f} h")
    if "solar" in r and "sidereal" not in r:
        print("note: under 300 days the sidereal wave is not fitted: it cannot yet be told apart from the solar one")
    print(f"chi2 per degree of freedom {r['chi2_per_dof']:.2f} (about 1 means only counting noise is left)")

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--kind", default="C", help="C (Geiger coincidences) or M (CosmicWatch rows)")
    ap.add_argument("--no-pressure", action="store_true")
    a = ap.parse_args(argv)
    ev, env = load(os.path.expanduser(a.folder), a.kind)
    hours, n, nd, P = hourly(ev, env, a.kind)
    np.savetxt(os.path.join(os.path.expanduser(a.folder), "hourly.csv"),
               np.column_stack([hours, n, nd, P]), delimiter=",",
               header="unix_hour,counts,delayed_counts,p_hpa", comments="", fmt=["%.0f", "%.0f", "%.0f", "%.3f"])
    r = fit(hours, n, P, not a.no_pressure)
    report(r, nd)

if __name__ == "__main__":
    main()
