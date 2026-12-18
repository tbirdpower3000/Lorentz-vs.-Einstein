#!/usr/bin/env python3
"""Check that analyze_muons.fit recovers known answers from fake data.

Fake CosmicWatch-like run: 18.9 counts/min, beta = -0.15 %/hPa, weather pressure
(random walk, about 7 hPa spread), a 0.20 % solar-day wave, no sidereal wave.
Run lengths: 20 days (pressure only) and 400 days (waves).
"""
import math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_muons import fit, SOLAR_H

def fake(days, rate_min=18.9, beta=-0.0015, solar=0.002, seed=1):
    rng = np.random.default_rng(seed)
    h = np.arange(days * 24) + 490_000.0          # unix hours (~2025)
    # pressure: smoothed random walk, then scaled to 7 hPa spread
    walk = np.cumsum(rng.normal(0, 1, len(h)))
    k = np.ones(36) / 36
    p = np.convolve(walk - np.convolve(walk, np.ones(24*10)/(24*10), "same"), k, "same")
    p = 1013 + 7 * (p - p.mean()) / p.std()
    mu = rate_min * 60 * np.exp(beta * (p - p.mean()) + solar * np.cos(2 * math.pi * h / SOLAR_H - 1.0))
    return h, rng.poisson(mu).astype(float), p

ok = True
h, n, p = fake(20)
r = fit(h, n, p)
b, e = r["beta"]
print(f"20 days : beta {b*100:+.3f} +- {e*100:.3f} %/hPa (true -0.150)")
ok &= abs(b + 0.0015) < 3 * e and e < 0.0003

h, n, p = fake(400, seed=2)
r = fit(h, n, p)
for lab in ("solar", "sidereal", "anti"):
    a, s, ph = r[lab]
    print(f"400 days: {lab:9s} {a*100:.3f} +- {s*100:.3f} %   ({a/s:.1f} sigma)")
a, s, _ = r["solar"]; ok &= abs(a - 0.002) < 3 * s
a, s, _ = r["sidereal"]; ok &= a < 4 * s
print("chi2/dof", round(r["chi2_per_dof"], 3))
ok &= 0.9 < r["chi2_per_dof"] < 1.1
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
