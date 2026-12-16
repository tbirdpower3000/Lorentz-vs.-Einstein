"""
Analogue black hole, part A: derive the acoustic metric from fluid equations.

Checks (sympy, symbolic, exact):
  A1  Linearising continuity + Bernoulli (irrotational, barotropic, inviscid)
      gives Visser's perturbation equation.
  A2  That equation is exactly the curved-spacetime wave equation
      (1/sqrt(-g)) d_mu( sqrt(-g) g^{mu nu} d_nu phi ) = 0
      for g = (rho/c) [ -(c^2 - v^2) dt^2 - 2 v.dx dt + dx.dx ]   (3+1 D,
      fully general rho(t,x), c(t,x), v(t,x)).
  A3  With c constant and v = -sqrt(2GM/r) (radial inflow), the acoustic
      line element is (rho/c) times Schwarzschild in Painleve-Gullstrand form:
      horizon at r = 2GM/c^2, surface gravity kappa = c^3/(4GM).
  A4  Where the analogy breaks: the steady fluid needs rho ~ r^(-3/2)
      (continuity), so the conformal factor rho/c is NOT constant, and the
      flow needs an external body force (Bernoulli fails without one).
      Null rays (horizon, kappa, shadow) do not feel a conformal factor;
      wave amplitudes in 3+1 D do.

Run:  python acoustic_metric_verify.py      (needs sympy)
"""
import sympy as sp

t, x, y, z = sp.symbols('t x y z', real=True)
X = (t, x, y, z)
sp_ = (x, y, z)

rho = sp.Function('rho', positive=True)(*X)
c = sp.Function('c', positive=True)(*X)
v = [sp.Function(f'v{i}', real=True)(*X) for i in range(3)]
phi = sp.Function('phi')(*X)          # perturbation of velocity potential
checks = []

def ok(name, cond):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name)

# ---- A1: linearise -------------------------------------------------------
# Background obeys continuity; perturbation: psi = psi0 + eps*phi, rho = rho0 + eps*rho1
# Bernoulli: d_t psi + (grad psi)^2/2 + h(rho) = 0, dh/drho = c^2/rho
#  => rho1 = -(rho/c^2)(d_t phi + v.grad phi)
Dphi = sp.diff(phi, t) + sum(v[i]*sp.diff(phi, sp_[i]) for i in range(3))
rho1 = -(rho/c**2)*Dphi
# linearised continuity: d_t rho1 + div( rho1 v + rho grad phi ) = 0
lin_cont = sp.diff(rho1, t) + sum(sp.diff(rho1*v[i] + rho*sp.diff(phi, sp_[i]), sp_[i]) for i in range(3))
# Visser (1998) eq: d_t[ rho/c^2 Dphi ] + div[ rho/c^2 v Dphi - rho grad phi ] = 0
visser = sp.diff(rho/c**2*Dphi, t) + sum(sp.diff(rho/c**2*v[i]*Dphi - rho*sp.diff(phi, sp_[i]), sp_[i]) for i in range(3))
ok('A1 linearised continuity+Bernoulli = Visser perturbation equation', sp.simplify(lin_cont + visser) == 0)

# ---- A2: metric form ---------------------------------------------------------
v2 = sum(vi**2 for vi in v)
g = sp.zeros(4, 4)
g[0, 0] = -(c**2 - v2)
for i in range(3):
    g[0, i+1] = g[i+1, 0] = -v[i]
    g[i+1, i+1] = 1
g = (rho/c)*g
ginv = sp.simplify(g.inv())
detg = sp.simplify(g.det())
ok('A2a det g = -rho^4/c^2  (sqrt(-g) = rho^2/c)', sp.simplify(detg + rho**4/c**2) == 0)
sqrtg = rho**2/c
box = sum(sp.diff(sqrtg*sum(ginv[m, n]*sp.diff(phi, X[n]) for n in range(4)), X[m]) for m in range(4))
# expect sqrt(-g) * box_phi = -(visser eq)
ok('A2b sqrt(-g) Box(phi) = -(Visser equation), any rho, c, v', sp.simplify(sp.expand(box + visser)) == 0)
# inverse metric in closed form
ginv_expect = sp.zeros(4, 4)
ginv_expect[0, 0] = -1
for i in range(3):
    ginv_expect[0, i+1] = ginv_expect[i+1, 0] = -v[i]
    for j in range(3):
        ginv_expect[i+1, j+1] = c**2*(1 if i == j else 0) - v[i]*v[j]
ginv_expect = ginv_expect/(rho*c)
ok('A2c g^{mu nu} = (1/(rho c)) [[-1, -v],[-v, c^2 I - v v]]', sp.simplify(ginv - ginv_expect) == sp.zeros(4, 4))

# ---- A3: radial inflow at constant c = Painleve-Gullstrand ------------------------
r, G, M, cc = sp.symbols('r G M c', positive=True)
vr = -sp.sqrt(2*G*M/r)
# acoustic line element, radial + time part (angular part r^2 dOmega^2 identical)
g_tt = -(cc**2 - vr**2); g_tr = -vr; g_rr = 1
# PG Schwarzschild (units where coordinate speed is c):  -(c^2-2GM/r)dt^2 + 2 sqrt(2GM/r) dt dr + dr^2
pg_tt = -(cc**2 - 2*G*M/r); pg_tr = sp.sqrt(2*G*M/r); pg_rr = 1
ok('A3a acoustic metric with v=-sqrt(2GM/r) = PG Schwarzschild (times rho/c)',
   sp.simplify(g_tt - pg_tt) == 0 and sp.simplify(g_tr - pg_tr) == 0 and g_rr == pg_rr)
rh = sp.solve(sp.Eq(-vr, cc), r)[0]
ok('A3b horizon where |v| = c: r_h = 2GM/c^2', sp.simplify(rh - 2*G*M/cc**2) == 0)
kappa = sp.simplify(sp.diff(cc - (-vr), r).subs(r, rh) * cc / cc)   # kappa = d(c - |v|)/dr at horizon (times c for proper units)
kappa = sp.simplify((sp.diff(-vr, r)*(-1)).subs(r, rh))  # |d|v|/dr|
ok('A3c surface gravity |d|v|/dr| at horizon = c^3/(4GM)', sp.simplify(kappa - cc**3/(4*G*M)) == 0)

# ---- A4: where the analogy breaks ---------------------------------------------------
# steady continuity: rho v r^2 = const  =>  rho ~ r^-3/2
rho_r = r**sp.Rational(-3, 2)
ok('A4a steady continuity d(rho v r^2)/dr = 0 needs rho ~ r^(-3/2)', sp.simplify(sp.diff(rho_r*vr*r**2, r)) == 0)
# Bernoulli with no external force: h(rho) + v^2/2 = const, dh/dr = (c^2/rho) drho/dr
dh_dr_needed = -sp.diff(vr**2/2, r)               # = -GM/r^2 ... sign check below
dh_dr_actual = cc**2/rho_r*sp.diff(rho_r, r)       # = -3c^2/(2r)
c2_needed = sp.simplify(dh_dr_needed/(sp.diff(rho_r, r)/rho_r))
ok('A4b without an outside force Bernoulli would need c^2 = -(2/3)GM/r < 0 (impossible)',
   sp.simplify(c2_needed + sp.Rational(2, 3)*G*M/r) == 0)
Phi_ext = sp.simplify(-(vr**2/2) - cc**2*sp.log(rho_r))  # h = c^2 ln rho (+const) for constant c
print('   external potential needed (up to a constant):', Phi_ext)
ok('A4c conformal factor rho/c ~ r^(-3/2): not constant, so 3+1 wave amplitudes differ from GR',
   sp.simplify(sp.diff(rho_r/cc, r)) != 0)

# Hawking temperature per unit surface gravity
hbar, kB = 1.054571817e-34, 1.380649e-23
print(f'   T_H / kappa = hbar/(2 pi k_B) = {hbar/(2*sp.pi.evalf()*kB):.4e} K s')
print(f'\n{sum(1 for _, p in checks if p)}/{len(checks)} checks pass')
