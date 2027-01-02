#!/usr/bin/env python3
"""Turn an ON/OFF thrust-stand log into a thrust with an honest error bar.
Method: drop the first `settle` seconds of every block (the device and the stand are still moving), take each block's mean,
then for every ON block subtract the average of the OFF blocks on either side (this removes slow drift: heating, creep).
Thrust = mean of those differences; error = standard deviation / sqrt(number of ON blocks).
Also prints the scorecard numbers if you give the input power: Pi = F c / P and mN/kW.
Usage: python3 analyze_stand.py stand_x.csv --settle 6 --power 15
Rule found in testing: settle must be about 7 ringing time constants, or the step response biases the result."""
import argparse, csv, math, statistics as st
g0 = 9.80665; c = 299_792_458.0

def blocks(rows, settle):
    out, cur, state, t_start = [], [], None, None
    for t, g, s in rows:
        if s != state:
            if cur: out.append((state, cur))
            cur, state, t_start = [], s, t
        if t - t_start >= settle: cur.append(g)
    if cur: out.append((state, cur))
    return [(s, st.fmean(v)) for s, v in out if v]

def analyse(rows, settle=3.0, power=None):
    b = blocks(rows, settle); diffs = []
    for i in range(1, len(b)-1):
        if b[i][0] == 1 and b[i-1][0] == 0 and b[i+1][0] == 0:
            diffs.append(b[i][1] - (b[i-1][1] + b[i+1][1])/2)
    n = len(diffs); m = st.fmean(diffs); se = st.stdev(diffs)/math.sqrt(n) if n > 1 else float('nan')
    r = dict(n=n, grams=m, grams_se=se, mN=m*g0, mN_se=se*g0)
    if power:
        F = abs(m)*g0*1e-3; r.update(Pi=F*c/power, mN_per_kW=F/power*1e6)
    return r

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('--settle', type=float, default=6)
    ap.add_argument('--power', type=float, default=None); a = ap.parse_args()
    rows = [(float(r['t_s']), float(r['grams']), int(r['state'])) for r in csv.DictReader(open(a.csv))]
    r = analyse(rows, a.settle, a.power)
    print(f"{r['n']} ON blocks: thrust {r['mN']:.4f} ± {r['mN_se']:.4f} mN ({r['grams']:.4f} ± {r['grams_se']:.4f} g)")
    if a.power: print(f"Pi = F c/P = {r['Pi']:.3g}   thrust per power = {r['mN_per_kW']:.3g} mN/kW")
    if r['n'] > 1 and abs(r['mN']) < 2*r['mN_se']: print('Consistent with zero (less than 2 standard errors).')
