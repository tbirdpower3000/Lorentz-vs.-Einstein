"""Einstein-aether ("flow law") numbers for the project.
1) sympy: with c13 = 0 (forced by GW170817) the preferred-frame PPN
   parameters reduce to alpha1 = -4 c14 and Oost et al. 2018 Eq. 3.21.
2) allowed c14 range from Solar System and pulsar alpha1 limits.
3) Sgr A* shadow: exact Schwarzschild at c14 = 0; our own series estimate
   from the far-field metric (Zhang et al. 2020 Eq. 5.1); their full numerical
   result (Table VI). Compare with EHT precision.
4) aether-wind push: derive the alpha1 acceleration from the PPN Lagrangian,
   check momentum conservation, and put numbers on it.
5) speed of the extra spin-0 gravity wave allowed by the bounds.
Writes aether_results.json."""
import json, numpy as np, sympy as sp
from scipy.optimize import minimize_scalar

out = {}
# ---------- 1) PPN parameters at c13 = 0 ----------
c1, c2, c3, c4 = sp.symbols('c1 c2 c3 c4', real=True)
a1 = -8*(c3**2 + c1*c4)/(2*c1 - c1**2 + c3**2)
a2 = a1/2 - (c1 + 2*c3 - c4)*(2*c1 + 3*c2 + c3 + c4)/((c1 + c2 + c3)*(2 - c1 - c4))
c14 = sp.Symbol('c14', positive=True)
sub = {c3: -c1, c4: c14 - c1}
a1s = sp.simplify(a1.subs(sub)); a2s = sp.simplify(a2.subs(sub))
oost = c14*(c14 + 2*c2*c14 - c2)/(c2*(2 - c14))
chk1 = sp.simplify(a1s + 4*c14) == 0
chk2 = sp.simplify(a2s - oost) == 0
cT2 = 1/(1 - (c1 + c3)); chk3 = sp.simplify(cT2.subs(sub) - 1) == 0
print('alpha1 =', a1s, chk1, '| alpha2 matches Oost 3.21:', chk2, '| cT=1:', chk3)
out['checks'] = dict(alpha1_is_minus4c14=bool(chk1), alpha2_matches=bool(chk2), cT_is_1=bool(chk3))

# ---------- 2) allowed c14 ----------
c14_solar = 1e-4/4                       # |alpha1| <= 1e-4
a1_mu, a1_sig = -1.111e-5, 0.674e-5      # Gupta et al 2021 joint binary + triple
c14_pulsar_2sig = (abs(a1_mu) + 2*a1_sig)/4
out['c14_max_solar'] = c14_solar; out['c14_max_pulsar_2sigma'] = c14_pulsar_2sig
print('c14 max: solar %.2e  pulsar 2sigma %.2e' % (c14_solar, c14_pulsar_2sig))

# ---------- 3) shadow ----------
theta_g = 50.35/(2*3*np.sqrt(3))          # project GR value -> GM/(c^2 D) in uas
def shadow_b(F):                           # b = min over r of r/sqrt(F), units GM/c^2
    r = minimize_scalar(lambda r: -(r**2/F(r)), bounds=(2.2, 5), method='bounded')  # photon sphere = max of F/r^2
    rr = minimize_scalar(lambda r: r/np.sqrt(F(r)), bounds=(2.2, 6), method='bounded').x
    return rr, rr/np.sqrt(F(rr))
r0, b0 = shadow_b(lambda r: 1 - 2/r)
print('Schwarzschild r_ph %.6f b %.6f (exact 3, %.6f)' % (r0, b0, 3*np.sqrt(3)))
# far-field series (Zhang 2020 Eq 5.1 with F1 = -1, u = r_g/r, r_g = 2GM):
# F = 1 - u - (c14/48) u^3   (sign of F1^3 = -1)
series = []
for c in [2e-7, 1e-6, c14_pulsar_2sig, c14_solar]:
    r1, b1 = shadow_b(lambda r, c=c: 1 - 2/r - (c/48)*(2/r)**3)
    series.append(dict(c14=c, frac=(b1 - b0)/b0, analytic=c/108))
    print('series c14 %.1e: db/b %.3e (analytic c14/108 = %.3e)' % (c, (b1-b0)/b0, c/108))
out['series'] = series
# Zhang et al 2020 Table VI full numerical (Delta b_ph / r_g), GR b/r_g = 3sqrt3/2
zhang = [dict(c14=2e-5, c2=2.01e-5, db=-1.7e-7), dict(c14=5e-7, c2=7e-7, db=-3.2e-9),
         dict(c14=2e-7, c2=9e-7, db=-4.2e-10), dict(c14=2e-7, c2=9e-5, db=-1.1e-9)]
for z in zhang:
    z['frac'] = z['db']/(3*np.sqrt(3)/2); z['uas'] = 50.35*z['frac']
out['zhang'] = zhang
worst = max(abs(z['frac']) for z in zhang)
eht_ring_err = 2.3                          # uas, EHT 2022 ring 51.8 +- 2.3
out['worst_frac'] = worst; out['worst_uas'] = 50.35*worst
out['eht_ratio'] = eht_ring_err/(50.35*worst)
out['scalar_medium_uas'] = 2*2*np.e*theta_g
print('worst |db/b| %.2e -> %.2e uas; EHT error / shift = %.1e' % (worst, 50.35*worst, out['eht_ratio']))
print('scalar medium check %.2f uas' % out['scalar_medium_uas'])

# ---------- 4) aether-wind push from the PPN Lagrangian ----------
t = sp.Symbol('t'); G, M, m, al = sp.symbols('G M m alpha1', positive=True)
wx, wy = sp.symbols('w_x w_y', real=True)
x1, y1, x2, y2 = [sp.Function(n)(t) for n in ('x1', 'y1', 'x2', 'y2')]
v1 = sp.Matrix([x1.diff(t), y1.diff(t)]); v2 = sp.Matrix([x2.diff(t), y2.diff(t)])
w = sp.Matrix([wx, wy]); r = sp.sqrt((x2-x1)**2 + (y2-y1)**2)
L1 = -(al/2)*G*M*m/r*((w + v1).dot(w + v2))          # alpha1 part (c = 1)
P = [sp.diff(L1, q.diff(t)) for q in (x1, y1, x2, y2)]
F = [sp.diff(L1, q) for q in (x1, y1, x2, y2)]
# translation invariance: total dL/dx = 0  ->  total momentum conserved
trans = sp.simplify(F[0] + F[2]), sp.simplify(F[1] + F[3])
print('sum of forces from alpha1 term (x, y):', trans)
out['momentum_conserved'] = bool(trans == (0, 0))
# test body: body 1 at rest at origin, body 2 at (r,0) moving with (0, v): circular orbit point
R, V = sp.symbols('R V', positive=True)
EL = [sp.diff(P[i], t) - F[i] for i in (2, 3)]     # = -m * delta a
state = {x1: 0, y1: 0}
EL = [e.subs({x1.diff(t, 2): 0, y1.diff(t, 2): 0, x1.diff(t): 0, y1.diff(t): 0}).subs(state).doit() for e in EL]
vals = {x2: R, y2: 0, x2.diff(t): 0, y2.diff(t): V}
da = [sp.simplify(-e.subs(vals)/m) for e in EL]
print('delta a at (R,0), v = (0,V):', da)
# expected: -(alpha1/2)(GM/R^2)[w (n.v) - (w.v + w^2) n]  -> x: +(alpha1/2)GM/R^2 (w_y V + w^2), y: 0
GMe, Re, ve = 3.986e14, 6.778e6, 7.67e3; cc = 2.998e8; wcmb = 369.8e3
def push(a1, gm, rr, v): return 0.5*a1*gm/rr**2*wcmb*v/cc**2
out['push'] = dict(LEO_solar=push(1e-4, GMe, Re, ve), LEO_pulsar=push(4*c14_pulsar_2sig, GMe, Re, ve),
                   Earth_orbit_pulsar=push(4*c14_pulsar_2sig, 1.327e20, 1.496e11, 29.78e3),
                   lab_1kg_10cm=push(4*c14_pulsar_2sig, 6.674e-11*1, 0.1, 1.0))
print('push:', out['push'])

# ---------- 5) spin-0 wave speed ----------
def cS(c14v, c2v): return np.sqrt(c2v*(2 - c14v)/(c14v*(2 + 3*c2v)))
out['cS'] = dict(c14_2e7_c2_0095=cS(2e-7, 0.095), c14_2e5_c2_2p01e5=cS(2e-5, 2.01e-5))
print('spin-0 speed /c:', out['cS'])
json.dump(out, open('aether_results.json', 'w'), indent=1, default=float)
