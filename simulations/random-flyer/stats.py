"""Statistics for the random flyer: reads results.json (random_flyer.mjs), writes stats.json for the page.
   python3 stats.py [results.json] [stats.json]
Home odds with Wilson 95% intervals, percentiles, histograms, Spearman rank correlations with bootstrap intervals,
first-order variance shares (binned correlation ratio, an estimate of the first-order Sobol index), conditional odds,
convergence, what-ifs computed from the same runs, and landing-spot spread (covariance ellipses)."""
import json, sys, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from scipy import stats as st

src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'results.json')
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'stats.json')
D = json.load(open(src))
KEYS = [k for k in D['unknowns'] if k != 'gust']
rng = np.random.default_rng(D['seed'])

def wilson(k, n, z=1.959964):
    if n == 0: return [0, 0, 0]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [100 * p, 100 * max(0, c - h), 100 * min(1, c + h)]

def pct(a):
    a = np.asarray(a, float)
    if a.size == 0: return None
    q = np.percentile(a, [5, 25, 50, 75, 95])
    return dict(n=int(a.size), mean=float(a.mean()), sd=float(a.std(ddof=1)) if a.size > 1 else 0.0, p5=q[0], p25=q[1], p50=q[2], p75=q[3], p95=q[4], min=float(a.min()), max=float(a.max()))

def hist(a, edges):
    c, e = np.histogram(np.clip(a, edges[0], edges[-1] - 1e-9), bins=edges); return dict(edges=[float(x) for x in e], counts=[int(x) for x in c])

def spearman_boot(x, y, B=1000):
    if np.ptp(y) == 0 or np.ptp(x) == 0: return dict(rho=0.0, lo=0.0, hi=0.0, p=1.0)
    r, p = st.spearmanr(x, y); n = len(x); bs = []
    rx, ry = st.rankdata(x), st.rankdata(y)
    for _ in range(B):
        i = rng.integers(0, n, n); a, b = rx[i], ry[i]
        if np.ptp(a) and np.ptp(b): bs.append(np.corrcoef(a, b)[0, 1])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return dict(rho=float(r), lo=float(lo), hi=float(hi), p=float(p))

def eta2(x, y, bins=20):
    """share of the variance of y explained by x alone (binned by quantile): first-order sensitivity"""
    if np.var(y) == 0: return 0.0
    q = np.quantile(x, np.linspace(0, 1, bins + 1)); idx = np.clip(np.searchsorted(q, x, side='right') - 1, 0, bins - 1)
    means = np.array([y[idx == b].mean() for b in range(bins) if np.any(idx == b)]); w = np.array([np.sum(idx == b) for b in range(bins) if np.any(idx == b)])
    # remove the part expected from noise alone ((bins-1)/n of the variance) so a useless input reads about 0
    raw = np.sum(w * (means - y.mean()) ** 2) / np.sum((y - y.mean()) ** 2)
    return float(max(0.0, raw - (bins - 1) / len(y)))

def ellipse(e, n):
    if len(e) < 3: return None
    P = np.vstack([e, n]); m = P.mean(1); C = np.cov(P); w, v = np.linalg.eigh(C)
    ang = math.degrees(math.atan2(v[1, 1], v[0, 1]))
    return dict(ce=float(m[0]), cn=float(m[1]), a1=float(math.sqrt(max(w[1], 0))), a2=float(math.sqrt(max(w[0], 0))), angDeg=ang)

out = dict(seed=D['seed'], n=D['n'], geoVrCommit=D['geoVrCommit'], unknowns=D['unknowns'], seasons={})
for s in ('winter', 'summer'):
    R = D[s]['runs']; N = len(R)
    X = {k: np.array([r['p'][k] for r in R]) for k in KEYS}
    home = np.array([r['home'] for r in R]); gh = np.array([r['glideHome'] for r in R])
    short = np.array([r['glideShortKm'] for r in R]); reach = np.array([r['reachKm'] for r in R])
    short0 = np.where(gh, 0.0, short); margin = reach - short0
    over = np.array([(r['overHomeM'] or 0) / 1000 for r in R]); drift = np.array([r['driftKm'] for r in R])
    land = np.array([[r['land']['e'], r['land']['n']] for r in R]); landD = np.hypot(land[:, 0], land[:, 1])
    ge = np.array([[r['glideEnd']['e'], r['glideEnd']['n']] for r in R]); mach = np.array([r['maxMach'] for r in R])
    batt = X['battFrac']
    S = dict(N=N)
    S['home'] = wilson(int(home.sum()), N); S['glideHome'] = wilson(int(gh.sum()), N)
    S['motorHome'] = wilson(int((home & ~gh).sum()), N); S['short'] = wilson(int((~home).sum()), N)
    S['mcErrorPct'] = 100 * math.sqrt(S['home'][0] / 100 * (1 - S['home'][0] / 100) / N)
    S['drift'] = pct(drift); S['glideShort'] = pct(short0); S['glideShortIfNotGlideHome'] = pct(short[~gh]); S['reach'] = pct(reach)
    S['margin'] = pct(margin); S['overHome'] = pct(over[gh]); S['landMissKm'] = pct(landD[~home]); S['maxMach'] = pct(mach)
    S['hist'] = dict(glideShort=hist(short0, list(range(0, 161, 5))), drift=hist(drift, list(range(0, 261, 10))), margin=hist(np.clip(margin, -150, 50), list(range(-150, 51, 5))),
                     overHome=hist(over[gh], list(range(0, 31, 1))) if gh.any() else None)
    # what matters most: three views
    metric = margin  # km of battery reach to spare at the end of the glide (negative = short)
    S['spearman'] = {k: spearman_boot(X[k], metric) for k in KEYS}
    S['spearmanGlide'] = {k: spearman_boot(X[k], -short0) for k in KEYS}
    S['eta2'] = {k: eta2(X[k], metric) for k in KEYS}
    S['eta2Sum'] = float(sum(S['eta2'].values()))
    S['spearmanOver'] = {k: spearman_boot(X[k], over) for k in KEYS}
    S['eta2Over'] = {k: eta2(X[k], over) for k in KEYS}
    sw = D[s]['swing']; base = D[s]['base']; b0 = base['reachKm'] - (0 if base['glideHome'] else base['glideShortKm'])
    S['base'] = dict(home=base['home'], glideHome=base['glideHome'], glideShortKm=base['glideShortKm'], reachKm=base['reachKm'], marginKm=b0, driftKm=base['driftKm'], overHomeKm=(base['overHomeM'] or 0) / 1000)
    S['tornado'] = {k: dict(lo=sw[k]['lo']['reachKm'] - sw[k]['lo']['glideShortKm'] * (sw[k]['lo']['glideShortKm'] > 0.2), hi=sw[k]['hi']['reachKm'] - sw[k]['hi']['glideShortKm'] * (sw[k]['hi']['glideShortKm'] > 0.2)) for k in sw}
    # conditional odds: home by wind-strength fifth, and by battery left
    def by(x, edges):
        rows = []
        for a, b in zip(edges[:-1], edges[1:]):
            m = (x >= a) & (x < b); rows.append(dict(lo=float(a), hi=float(b), n=int(m.sum()), home=wilson(int(home[m].sum()), int(m.sum()))))
        return rows
    S['byWind'] = by(X['windK'], [0, 0.7, 0.85, 1.0, 1.15, 1.3, 1.6, 9])
    S['byBattery'] = by(batt, [0.6, 0.7, 0.8, 0.9, 1.0001])
    S['byGlide'] = by(X['glideRatio'], [11, 12, 13, 14, 15.31])
    # convergence of the home odds as runs are added (in run order)
    cs = np.cumsum(home); pts = [n for n in [50, 100, 200, 400, 700, 1000, 1500, 2000, 3000, 4000, 5000, N] if n <= N]
    S['convergence'] = [dict(n=int(n), home=wilson(int(cs[n - 1]), int(n))) for n in sorted(set(pts))]
    # what-ifs from the same runs
    heated = short0 <= reach / batt * 1.0 + 0.2   # battery kept warm: full 50 Wh (reach scales with energy)
    calm = X['windK'] <= 1.0; good = X['glideRatio'] >= 14.5
    S['whatIf'] = {
        'asIs': S['home'],
        'heatedBattery': wilson(int(heated.sum()), N),
        'calmerThanTypicalDay': wilson(int(home[calm].sum()), int(calm.sum())),
        'calmDayAndHeatedBattery': wilson(int(heated[calm].sum()), int(calm.sum())),
        'glideRatioAsSimulated': wilson(int(home[good].sum()), int(good.sum())),
        'doubleBattery100Wh': wilson(int((short0 <= 2 * reach + 0.2).sum()), N),
    }
    # landing spots: failures, and where the glide ended
    fail = ~home
    S['landFail'] = ellipse(land[fail, 0], land[fail, 1]); S['glideEndAll'] = ellipse(ge[~gh, 0], ge[~gh, 1]) if (~gh).sum() > 2 else None
    keep = rng.permutation(N)[:2000]
    S['points'] = [[round(float(land[i, 0]), 2), round(float(land[i, 1]), 2), round(float(ge[i, 0]), 2), round(float(ge[i, 1]), 2), int(home[i]), int(gh[i])] for i in keep]
    S['correlationOfInputs'] = float(np.max(np.abs(np.corrcoef(np.vstack([X[k] for k in KEYS])) - np.eye(len(KEYS)))))
    out['seasons'][s] = S
    print(s, 'home %.1f%% [%.1f, %.1f]' % tuple(S['home']), 'glide home %.1f%%' % S['glideHome'][0], 'heated %.1f%%' % S['whatIf']['heatedBattery'][0],
          'top eta2', sorted(S['eta2'].items(), key=lambda kv: -kv[1])[:3])
json.dump(out, open(dst, 'w'), default=float)
print('wrote', dst)
