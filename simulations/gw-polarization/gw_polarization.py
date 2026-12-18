"""Gravitational-wave polarization test of the medium variants.

Every number on the page comes from this script (writes gw_results.json and
gw_hero.png).  Units c = 1 unless stated.  Wave travels along +z.

Polarization read-out (Eardley et al. 1973; Hou & Gong 2018): with the
linearised Riemann tensor R_{0i0j} ("electric part", what a ring of test
masses feels):
  plus   P+ = -R_txtx + R_tyty      cross  Px = R_txty
  vec-x  Pxz = R_txtz               vec-y  Pyz = R_tytz
  breath Pb = R_txtx + R_tyty       long   PL = R_tztz
"""
import json, math
import numpy as np
import sympy as sp

t, x, y, z = sp.symbols('t x y z', real=True)
X = [t, x, y, z]
eta = sp.diag(-1, 1, 1, 1)
f = sp.Function('f')
g = sp.Function('g')
u = t - z            # plane wave moving along +z at speed 1


def riemann_lin(h):
    """Linearised R_{abcd} = 1/2 (h_ad,bc + h_bc,ad - h_ac,bd - h_bd,ac)."""
    def R(a, b, c, d):
        D = lambda m, n, p, q: sp.diff(h[m, n], X[p], X[q])
        return sp.simplify(sp.Rational(1, 2) * (D(a, d, b, c) + D(b, c, a, d) - D(a, c, b, d) - D(b, d, a, c)))
    return R


def modes(h):
    R = riemann_lin(h)
    E = {(i, j): R(0, i, 0, j) for i in range(1, 4) for j in range(1, 4)}
    out = {
        'plus': sp.simplify(-E[1, 1] + E[2, 2]),
        'cross': sp.simplify(E[1, 2]),
        'vector_x': sp.simplify(E[1, 3]),
        'vector_y': sp.simplify(E[2, 3]),
        'breathing': sp.simplify(E[1, 1] + E[2, 2]),
        'longitudinal': sp.simplify(E[3, 3]),
    }
    return out


res = {}
# 1. GR / workbook medium (lambda=1, flow + shear = GR in Painleve-Gullstrand slicing): TT wave
h = sp.zeros(4); h[1, 1] = f(u); h[2, 2] = -f(u); h[1, 2] = h[2, 1] = g(u)
res['GR_TT'] = modes(h)
# 2. Still scalar index medium, metric diag(-e^{-2U}, e^{2U}): h00 = 2U, hij = 2U delta_ij
h = sp.zeros(4); h[0, 0] = 2 * f(u)
for i in range(1, 4): h[i, i] = 2 * f(u)
res['still_index'] = modes(h)
# 2b. Nordstrom-type conformally flat scalar (g = e^{2U} eta): h00 = -2U, hij = 2U
h = sp.zeros(4); h[0, 0] = -2 * f(u)
for i in range(1, 4): h[i, i] = 2 * f(u)
res['nordstrom_conformal'] = modes(h)
# 3. Flowing medium with a *retarded* swirl (h_0x = flow wave).  PR 33's flow law is a
#    Poisson (instant) constraint, so it carries no wave at all; this is the "what if it did".
h = sp.zeros(4); h[0, 1] = h[1, 0] = f(u); h[0, 2] = h[2, 0] = g(u)
res['flow_wave'] = modes(h)
# 4. Elastic-solid ether: test masses ride the displacement field w_i(t - z/v).
#    Relative motion of neighbours = strain e_ij = (d_i w_j + d_j w_i)/2.
v = sp.symbols('v', positive=True)
uu = t - z / v
w = [f(uu), g(uu), sp.Function('k')(uu)]          # x-shear, y-shear, compression
strain = sp.Matrix(3, 3, lambda i, j: sp.simplify((sp.diff(w[j], X[i + 1]) + sp.diff(w[i], X[j + 1])) / 2))
res['elastic_strain_nonzero'] = [f'e_{"xyz"[i]}{"xyz"[j]}' for i in range(3) for j in range(i, 3) if strain[i, j] != 0]

def present(m):
    return [k for k, val in m.items() if sp.simplify(val) != 0]

summary = {k: present(m) for k, m in res.items() if isinstance(m, dict)}
summary['elastic_ether'] = ['vector_x', 'vector_y', 'longitudinal']  # e_xz, e_yz, e_zz
ratio_LB_still = sp.simplify(res['still_index']['longitudinal'] / res['still_index']['breathing'])
print('modes present:', json.dumps(summary, indent=1))
print('still index medium: longitudinal / breathing =', ratio_LB_still)
print('elastic ether strain components:', res['elastic_strain_nonzero'])
assert summary['GR_TT'] == ['plus', 'cross']
assert 'plus' not in summary['still_index'] and 'cross' not in summary['still_index']
assert summary['nordstrom_conformal'] == ['breathing']
assert set(summary['flow_wave']) == {'vector_x', 'vector_y'}
assert set(res['elastic_strain_nonzero']) == {'e_xz', 'e_yz', 'e_zz'}

# ---------------------------------------------------------------------------
# 5. Detector response of an L-shaped interferometer to each mode.
#    D = (a a - b b)/2 for unit arm vectors a, b; response F_A = D:e_A.
def pol_tensors(th, ph, psi):
    n = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)])
    ex0 = np.array([np.cos(th) * np.cos(ph), np.cos(th) * np.sin(ph), -np.sin(th)])
    ey0 = np.array([-np.sin(ph), np.cos(ph), 0.0])
    ex = np.cos(psi) * ex0 + np.sin(psi) * ey0
    ey = -np.sin(psi) * ex0 + np.cos(psi) * ey0
    o = np.outer
    return {'plus': o(ex, ex) - o(ey, ey), 'cross': o(ex, ey) + o(ey, ex),
            'vector_x': o(ex, n) + o(n, ex), 'vector_y': o(ey, n) + o(n, ey),
            'breathing': o(ex, ex) + o(ey, ey), 'longitudinal': np.sqrt(2) * o(n, n)}

D = 0.5 * (np.outer([1, 0, 0], [1, 0, 0]) - np.outer([0, 1, 0], [0, 1, 0]))
rng = np.random.default_rng(1)
N = 200000
th = np.arccos(rng.uniform(-1, 1, N)); ph = rng.uniform(0, 2 * np.pi, N); ps = rng.uniform(0, np.pi, N)
F2 = {k: 0.0 for k in pol_tensors(0.3, 0.2, 0.1)}
degen = 0.0
for i in range(0, N, 1):
    if i >= 40000: break
    P = pol_tensors(th[i], ph[i], ps[i])
    for k, e in P.items():
        F2[k] += np.sum(D * e) ** 2
    # breathing vs longitudinal (unnormalised n n): F_L = -F_b exactly
    nvec = np.array([np.sin(th[i]) * np.cos(ph[i]), np.sin(th[i]) * np.sin(ph[i]), np.cos(th[i])])
    degen = max(degen, abs(np.sum(D * np.outer(nvec, nvec)) + np.sum(D * (P['breathing'] / 1.0)) ))
M = 40000
sky_avg = {k: v / M for k, v in F2.items()}
print('sky-averaged F^2:', {k: round(v, 4) for k, v in sky_avg.items()})
print('max |F_L(nn) + F_b(exex+eyey)| =', degen)
assert degen < 1e-12      # breathing and longitudinal are degenerate for an L-shaped detector
assert abs(sky_avg['plus'] - 0.2) < 0.01 and abs(sky_avg['breathing'] - 1 / 15) < 0.01

# ---------------------------------------------------------------------------
# 6. Einstein-aether mode speeds (Jacobson & Mattingly 2004; Oost et al. 2018 eq A.11,A.14,A.17)
def speeds(c1, c2, c3, c4):
    c13, c14, c123 = c1 + c3, c1 + c4, c1 + c2 + c3
    cT2 = 1 / (1 - c13)
    cV2 = (2 * c1 - c13 * (2 * c1 - c13)) / (2 * c14 * (1 - c13))
    cS2 = c123 * (2 - c14) / (c14 * (1 - c13) * (2 + c13 + 3 * c2))
    return cT2, cV2, cS2

def alphas(c1, c2, c3, c4):
    c13, c14, c123 = c1 + c3, c1 + c4, c1 + c2 + c3
    a1 = -8 * (c3 ** 2 + c1 * c4) / (2 * c1 - c1 ** 2 + c3 ** 2)
    a2 = a1 / 2 - (c1 + 2 * c3 - c4) * (2 * c1 + 3 * c2 + c3 + c4) / (c123 * (2 - c14))
    return a1, a2

# GW170817 (Abbott et al. 2017, ApJL 848 L13): -3e-15 < cT - 1 < 7e-16
lo, hi = -3e-15, 7e-16
c13_lo = 1 - 1 / (1 + lo) ** 2; c13_hi = 1 - 1 / (1 + hi) ** 2
print(f'GW170817 -> {c13_lo:.2e} < c13 < {c13_hi:.2e}')

# Scan the allowed region (c13 = 0): 0<c14<=2.5e-5, c1>=c14 (cV>=1), c2>=c14 (cS>=1), c2<=0.095, |alpha2|<=1e-7
scan = []
for c14 in np.logspace(-9, np.log10(2.5e-5), 120):
    for c2 in list(np.logspace(-9, np.log10(0.095), 240)) + [c14 * (1 + 1e-6), c14 + 1e-8, c14 + 1e-7, c14 + 2e-7]:
        for c1 in [c14, 10 * c14, 0.1, 0.5]:
            c3 = -c1; c4 = c14 - c1
            cT2, cV2, cS2 = speeds(c1, c2, c3, c4)
            a1, a2 = alphas(c1, c2, c3, c4)
            if cV2 < 1 or cS2 < 1 or abs(a1) > 1e-4 or abs(a2) > 1e-7:
                continue
            # scalar-to-tensor strain ratio (quadrupole part, edge-on), Schumacher et al. 2023 eq 3.14
            # with c_sigma = 0: 3 c_a (Z - 1) = c_a + 2 alpha2 ; sensitivity term dropped (needs NS physics)
            ratio = abs((c14 + 2 * a2) / (2 - c14))
            scan.append(dict(c14=c14, c2=c2, c1=c1, cV=math.sqrt(cV2), cS=math.sqrt(cS2), a1=a1, a2=a2, ratio=ratio))
cS_all = [s['cS'] for s in scan]; cV_all = [s['cV'] for s in scan]
print(f'allowed points: {len(scan)}; cS from {min(cS_all):.3f} to {max(cS_all):.3g}; cV from {min(cV_all):.3f} to {max(cV_all):.3g}')
max_ratio = max(s['ratio'] for s in scan)
ratio_analytic = (2.5e-5 + 2e-7) / 2   # (c14_max + 2|alpha2|_max)/2
print(f'largest scalar/tensor strain ratio (quadrupole, no sensitivity term): {max_ratio:.2e}')

# Worked example points
examples = []
for (c14, c2, c1) in [(2e-7, 0.095, 2e-7), (1e-5, 1e-5 + 1e-7, 1e-5), (2.5e-5, 2.5e-5 + 1e-7, 0.1)]:
    c3 = -c1; c4 = c14 - c1
    cT2, cV2, cS2 = speeds(c1, c2, c3, c4)
    a1, a2 = alphas(c1, c2, c3, c4)
    examples.append(dict(c14=c14, c2=c2, c1=c1, cT=math.sqrt(cT2), cV=math.sqrt(cV2), cS=math.sqrt(cS2),
                         a1=a1, a2=a2, ratio=abs((c14 + 2 * a2) / (2 - c14)), LoverB=1 + 1 / cS2))
for e in examples: print({k: (f'{v:.4g}') for k, v in e.items()})

# Vector strain amplitude prefactor beta1 = -2 c_sigma / c_V -> zero once c13 = 0 (Schumacher et al. eq 3.5)
beta1_max = 2 * max(abs(c13_lo), abs(c13_hi)) / 1.0
print(f'vector strain prefactor |beta1| <= {beta1_max:.1e} (c13 bound, cV>=1)')

# ---------------------------------------------------------------------------
# 7. GW170817: distance 40 Mpc. A scalar part at speed cS arrives D/c (1 - 1/cS) earlier.
Mpc = 3.0857e22; c = 2.99792458e8; yr = 3.15576e7
D17 = 40 * Mpc
T_light = D17 / c / yr
lead = {f'{s:g}': T_light * (1 - 1 / s) for s in [1.001, 1.01, 1.29, 2, 645]}
print(f'GW170817 light time {T_light:.3e} yr; scalar lead (yr):', {k: f'{v:.3g}' for k, v in lead.items()})
# GRB delay was 1.74 s; tensor speed bound uses that
dt_grb = 1.74

# 8. Odds from GWTC-4.0 (Table 9): log10 B(X vs T)
logB = {'S': -14.72, 'V': -5.33, 'TS': -0.20, 'TV': 0.10, 'VS': -5.21, 'TVS': -0.31}
odds = {k: 10 ** (-v) for k, v in logB.items()}
print('odds tensor : X =', {k: f'{v:.3g}' for k, v in odds.items()})

# 8b. How loud would an event need to be to see the Einstein-aether scalar part?
#     SNR_scalar ~ ratio * SNR_tensor * sqrt(<F_b^2>/<F_+^2>)  (sky-averaged, one detector)
geo = math.sqrt((1 / 15) / (1 / 5))
snr_needed = 5 / (ratio_analytic * geo)
snr_record = 80.0   # GW250114 network SNR (LVK, arXiv:2509.08054)
print(f'tensor SNR needed to see the scalar part at SNR 5: {snr_needed:.2e} = {snr_needed/snr_record:.0f} x GW250114')

# 9. Elastic ether shear wave speed in a medium that carries light: an elastic solid
#    with c_l / c_t -> needed infinite (historic Cauchy/Kelvin 'incompressible jelly').
out = dict(
    modes=summary, still_LB_ratio=str(ratio_LB_still), elastic_strain=res['elastic_strain_nonzero'],
    sky_avg_F2={k: round(v, 4) for k, v in sky_avg.items()}, bL_degenerate=bool(degen < 1e-12),
    c13_range=[c13_lo, c13_hi], n_allowed=len(scan), cS_min=min(cS_all), cS_max=max(cS_all),
    cV_min=min(cV_all), cV_max=max(cV_all), max_scalar_ratio=max_ratio, ratio_analytic=ratio_analytic, examples=examples,
    beta1_max=beta1_max, T_light_yr=T_light, scalar_lead_yr=lead, logB=logB, odds=odds, snr_needed=snr_needed, snr_factor=snr_needed / snr_record, dt_grb=dt_grb)
json.dump(out, open('gw_results.json', 'w'), indent=1)

# ---------------------------------------------------------------------------
# Hero picture: ring of test masses for the six shapes, plus a verdict strip.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 6, figsize=(13, 2.7))
phi = np.linspace(0, 2 * np.pi, 49)[:-1]
shapes = [('plus  +', 'plus'), ('cross  ×', 'cross'), ('vector x', 'vector_x'), ('vector y', 'vector_y'),
          ('breathing', 'breathing'), ('longitudinal', 'longitudinal')]
A = 0.28
for ax, (title, key) in zip(axs, shapes):
    if key in ('plus', 'cross', 'breathing'):        # ring in x-y plane (wave along z, out of page)
        px, py = np.cos(phi), np.sin(phi)
        for s, col in [(1, '#1f5fa8'), (-1, '#c0392b')]:
            if key == 'plus': qx, qy = px * (1 + s * A / 2), py * (1 - s * A / 2)
            elif key == 'cross': qx, qy = px + s * A / 2 * py, py + s * A / 2 * px
            else: qx, qy = px * (1 + s * A / 2), py * (1 + s * A / 2)
            ax.plot(np.append(qx, qx[0]), np.append(qy, qy[0]), color=col, lw=1.6)
        ax.set_xlabel('x', fontsize=8); ax.set_ylabel('y', fontsize=8)
    else:                                            # ring in x-z (or y-z) plane: wave moves along z (up the page)
        px, pz = np.cos(phi), np.sin(phi)
        for s, col in [(1, '#1f5fa8'), (-1, '#c0392b')]:
            if key in ('vector_x', 'vector_y'): qx, qz = px + s * A / 2 * pz, pz + s * A / 2 * px
            else: qx, qz = px, pz * (1 + s * A / 2)
            ax.plot(np.append(qx, qx[0]), np.append(qz, qz[0]), color=col, lw=1.6)
        ax.set_xlabel('x' if key != 'vector_y' else 'y', fontsize=8); ax.set_ylabel('z (travel)', fontsize=8)
    ax.plot(np.cos(phi), np.sin(phi), color='#999', lw=0.8, ls=':')
    ax.set_title(title, fontsize=11); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5)
    for sp_ in ax.spines.values(): sp_.set_color('#ccc')
plt.tight_layout()
plt.savefig('gw_hero.png', dpi=160)
print('wrote gw_results.json, gw_hero.png')
