"""Check analyze_stand.py on fake logs: a known thrust under drift and noise must come back inside its error bar,
and a zero-thrust run must read zero."""
import random, math
from analyze_stand import analyse
def fake(thrust_g, cycles=20, on=10, off=10, sps=10, noise=0.01, drift=0.002, seed=1):
    rnd = random.Random(seed); rows = []; t = 0.0
    for k in range(2*cycles+1):
        s = k % 2; dur = on if s else off
        for i in range(int(dur*sps)):
            settle = 1-math.exp(-i/sps/0.8)          # stand rings and settles, tau 0.8 s
            g = drift*t + (thrust_g*settle if s else thrust_g*math.exp(-i/sps/0.8)*(k > 0)) + rnd.gauss(0, noise)
            rows.append((t, g, s)); t += 1/sps
    return rows
ok = True
for true in (0.0, -0.05, -2.0):                       # lifter mounted upside down reads negative on the cell
    hits = 0
    for seed in range(50):
        r = analyse(fake(true, on=15, off=15, seed=seed), settle=6)
        hits += abs(r['grams']-true) < 2*r['grams_se']
    print(f'true {true:+.3f} g: inside 2 SE in {hits}/50 runs; last {r["grams"]:+.4f} ± {r["grams_se"]:.4f} g')
    ok &= hits >= 42
r = analyse(fake(-1.0, on=15, off=15), settle=6, power=15)
print(f"scorecard on 1 g at 15 W: Pi {r['Pi']:.3g} (expect {1e-3*9.80665*299792458/15:.3g})")
ok &= abs(r['Pi']/(1e-3*9.80665*299792458/15)-1) < 0.02
print('PASS' if ok else 'FAIL')
