"""Checks for the "Lagrangian starter workbook" page.

Every derivation on the page is re-done here with sympy. Run:  python3 lagrangian_workbook_verify.py
Each check prints PASS or raises an AssertionError.
"""
import sympy as sp
from sympy.calculus.euler import euler_equations

t, x, y, z = sp.symbols('t x y z', real=True)
m, g, c, G, M, k = sp.symbols('m g c G M k', positive=True)
ok = lambda name: print('PASS', name)

# ---------- Step 1: thrown ball, L = T - V ----------
h = sp.Function('h')(t)
L1 = sp.Rational(1, 2)*m*h.diff(t)**2 - m*g*h
eq1 = euler_equations(L1, h, t)[0]
assert sp.simplify(sp.solve(eq1, h.diff(t, 2))[0] + g) == 0
ok('step 1: Euler-Lagrange of 1/2 m hdot^2 - m g h gives hddot = -g')

# Action along the true path vs. a bent path (fixed endpoints)
T_, v0, eps = sp.symbols('T v0 epsilon', real=True)
htrue = v0*t - g*t**2/2
bend = sp.sin(sp.pi*t/T_)
S = lambda path: sp.integrate((sp.Rational(1, 2)*m*path.diff(t)**2 - m*g*path), (t, 0, T_))
dS = sp.simplify(S(htrue + eps*bend) - S(htrue))
assert sp.simplify(dS - m*sp.pi**2*eps**2/(4*T_)) == 0
ok('step 1: S(true + eps*sin) - S(true) = m pi^2 eps^2/(4T) > 0 (true path is the minimum)')

# ---------- Step 2: free relativistic particle ----------
X = sp.Function('X')(t)
v = sp.symbols('v', real=True)
L2 = -m*c**2*sp.sqrt(1 - v**2/c**2)
p = sp.diff(L2, v)
gam = 1/sp.sqrt(1 - v**2/c**2)
assert sp.simplify(p - gam*m*v) == 0
H = sp.simplify(p*v - L2)
assert sp.simplify(H - gam*m*c**2) == 0
low = sp.series(L2, v, 0, 5).removeO()
assert sp.simplify(low - (-m*c**2 + m*v**2/2 + m*v**4/(8*c**2))) == 0
ok('step 2: p = gamma m v, H = gamma m c^2, L ~ -mc^2 + 1/2 m v^2 + m v^4/(8c^2)')

# E^2 = p^2 c^2 + m^2 c^4
assert sp.simplify(H**2 - (p**2*c**2 + m**2*c**4)) == 0
ok('step 2: E^2 = p^2 c^2 + m^2 c^4')

# ---------- Step 3: Noether: energy conserved when L has no explicit t ----------
q = sp.Function('q')(t)
V = sp.Function('V')
L3 = sp.Rational(1, 2)*m*q.diff(t)**2 - V(q)
E3 = q.diff(t)*sp.diff(L3, q.diff(t)) - L3
eom = sp.solve(euler_equations(L3, q, t)[0], q.diff(t, 2))[0]
dE = sp.diff(E3, t).subs(q.diff(t, 2), eom)
assert sp.simplify(dE) == 0
ok('step 3: dE/dt = 0 on the equation of motion (Noether, time shift)')

# ---------- Step 4: field on a string, then the relativistic medium ----------
rho, Tn = sp.symbols('rho T', positive=True)
phi = sp.Function('phi')(t, x)
L4 = sp.Rational(1, 2)*rho*phi.diff(t)**2 - sp.Rational(1, 2)*Tn*phi.diff(x)**2
eq4 = euler_equations(L4, phi, [t, x])[0]
assert sp.simplify(eq4.lhs - (-rho*phi.diff(t, 2) + Tn*phi.diff(x, 2))) == 0
ok('step 4: string Lagrangian gives rho phi_tt = T phi_xx, wave speed sqrt(T/rho)')

# sine-Gordon medium (units c=1 for the field, mass scale mu)
mu = sp.symbols('mu', positive=True)
L4b = sp.Rational(1, 2)*phi.diff(t)**2 - sp.Rational(1, 2)*phi.diff(x)**2 - mu**2*(1 - sp.cos(phi))
eq4b = euler_equations(L4b, phi, [t, x])[0]
assert sp.simplify(eq4b.lhs - (-phi.diff(t, 2) + phi.diff(x, 2) - mu**2*sp.sin(phi))) == 0
ok('step 4: sine-Gordon Lagrangian gives phi_tt - phi_xx + mu^2 sin(phi) = 0')

# moving kink solves it, and its width shrinks by 1/gamma
u = sp.symbols('u', positive=True)
gk = 1/sp.sqrt(1 - u**2)
kink = 4*sp.atan(sp.exp(mu*gk*(x - u*t)))
res = sp.simplify(-kink.diff(t, 2) + kink.diff(x, 2) - mu**2*sp.sin(kink))
assert sp.simplify(res.rewrite(sp.exp)) == 0 or abs(float(res.subs({mu: 1.3, u: 0.6, x: 0.4, t: 0.2}))) < 1e-12
ok('step 4: moving kink 4 atan(exp(mu gamma (x - u t))) solves sine-Gordon (width / gamma)')

# Noether current for time and space shifts: stress-energy, conserved on shell
Lf = L4b
pt, px = phi.diff(t), phi.diff(x)
T00 = pt*sp.diff(Lf, pt) - Lf                 # energy density
T01 = pt*sp.diff(Lf, px)                      # energy flux = -phi_t phi_x
cons = sp.diff(T00, t) + sp.diff(T01, x)
sol_tt = sp.solve(eq4b, phi.diff(t, 2))[0]
assert sp.simplify(cons.subs(phi.diff(t, 2), sol_tt)) == 0
ok('step 4: d_t(energy density) + d_x(energy flux) = 0 on shell')
assert sp.simplify(T00 - (pt**2/2 + px**2/2 + mu**2*(1 - sp.cos(phi)))) == 0

# kink rest energy = 8 mu (field units)
s = sp.symbols('s', real=True)
k0 = 4*sp.atan(sp.exp(mu*s))
dens = sp.simplify(k0.diff(s)**2/2 + mu**2*(1 - sp.cos(k0)))
E0 = sp.integrate(sp.simplify(dens.rewrite(sp.exp)), (s, -sp.oo, sp.oo))
assert sp.simplify(E0 - 8*mu) == 0
ok('step 4: kink rest energy = 8 mu (so E0 = 8 sqrt(T V) in string units)')

# ---------- Step 5: Maxwell from -1/4 F^2 ----------
e0, mu0 = sp.symbols('epsilon_0 mu_0', positive=True)
Vp = sp.Function('Vp')(t, x, y, z)
Ax, Ay, Az = [sp.Function(n)(t, x, y, z) for n in ('Ax', 'Ay', 'Az')]
A = sp.Matrix([Ax, Ay, Az])
coords = (x, y, z)
grad = lambda f: sp.Matrix([f.diff(cc) for cc in coords])
curl = lambda F: sp.Matrix([F[2].diff(y) - F[1].diff(z), F[0].diff(z) - F[2].diff(x), F[1].diff(x) - F[0].diff(y)])
div = lambda F: sum(F[i].diff(coords[i]) for i in range(3))
E = -grad(Vp) - A.diff(t)
B = curl(A)
rq = sp.Function('rho_q')(t, x, y, z)
J = sp.Matrix([sp.Function(n)(t, x, y, z) for n in ('Jx', 'Jy', 'Jz')])
L5 = e0/2*E.dot(E) - B.dot(B)/(2*mu0) - rq*Vp + J.dot(A)
eqs = euler_equations(L5, [Vp, Ax, Ay, Az], [t, x, y, z])
gauss = eqs[0].lhs
assert sp.simplify(gauss - (e0*div(E) - rq)) == 0 or sp.simplify(gauss + (e0*div(E) - rq)) == 0
amp = sp.Matrix([eqs[i].lhs for i in (1, 2, 3)])
target = curl(B)/mu0 - e0*E.diff(t) - J
assert sp.simplify(amp - target) == sp.zeros(3, 1) or sp.simplify(amp + target) == sp.zeros(3, 1)
ok('step 5: L = eps0 E^2/2 - B^2/(2 mu0) - rho V + J.A gives Gauss and Ampere-Maxwell laws')

# ---------- Step 6: gravity as the medium's index (scalar sector) ----------
Ufn = sp.Function('U')(x, y, z)
rm = sp.Function('rho_m')(x, y, z)
L6 = -(c**4/(8*sp.pi*G))*(grad(Ufn).dot(grad(Ufn))) - rm*c**2*sp.exp(-Ufn)
eq6 = euler_equations(L6, Ufn, [x, y, z])[0]
lap = sum(Ufn.diff(cc, 2) for cc in coords)
assert sp.simplify(eq6.lhs - ((c**4/(4*sp.pi*G))*lap + rm*c**2*sp.exp(-Ufn))) == 0
ok('step 6: field Lagrangian gives lap U = -(4 pi G/c^2) rho e^{-U} (source = redshifted energy)')

r = sp.symbols('r', positive=True)
Uout = G*M/(r*c**2)
assert sp.simplify(sp.diff(r**2*sp.diff(Uout, r), r)) == 0
ok('step 6: outside the mass U = GM/(r c^2) solves Laplace exactly')

# particle in the exponential metric: L = -m c sqrt(e^{-2U} c^2 - e^{2U} v^2)
Us = sp.symbols('U', positive=True)
Lp = -m*c*sp.sqrt(sp.exp(-2*Us)*c**2 - sp.exp(2*Us)*v**2)
lp = sp.series(sp.series(Lp, v, 0, 3).removeO(), Us, 0, 2).removeO()
Phi = -G*M/r
lp_sub = sp.expand(lp.subs(Us, -Phi/c**2))
target6 = -m*c**2 + m*v**2/2 - m*Phi
assert sp.simplify(sp.expand(lp_sub - target6) .subs(v, 0)) == 0
lead_v2 = sp.limit(sp.diff(lp, v, 2), Us, 0)
assert sp.simplify(lead_v2 - m) == 0
ok('step 6: slow particle, weak field: L ~ -mc^2 + 1/2 m v^2 - m Phi (Newton)')

# light: refractive index n = e^{2U}; first-order deflection 4GM/(c^2 b)
b = sp.symbols('b', positive=True)
xx = sp.symbols('xx', real=True)
n_lin = 1 + 2*G*M/(c**2*sp.sqrt(xx**2 + b**2))
defl = sp.integrate(sp.diff(n_lin, b), (xx, -sp.oo, sp.oo))
assert sp.simplify(-defl - 4*G*M/(c**2*b)) == 0
ok('step 6: deflection = integral of grad n along the ray = 4GM/(c^2 b) (1.75" at the Sun)')
Msun, Rsun, Gv, cv = 1.98892e30, 6.957e8, 6.674e-11, 2.998e8
print('    sun limb deflection = %.3f arcsec' % (4*Gv*Msun/(cv**2*Rsun)*206264.806))

# ---------- Step 7: flowing medium (river) ----------
uf = sp.symbols('u_f', positive=True)  # flow speed, inward
vr = sp.symbols('v_r', real=True)
Lflow = -m*c*sp.sqrt(c**2 - (vr + uf)**2)
wv = sp.symbols('w', real=True)  # w = v - u, speed relative to the local medium
lf = sp.series(Lflow.subs(vr, wv - uf), wv, 0, 3).removeO()
expect = -m*c**2 + m*wv**2/2
assert sp.simplify(sp.expand(lf - expect)) == 0
uf_val = sp.sqrt(2*G*M/r)
assert sp.simplify(m*uf_val**2/2 - G*M*m/r) == 0
ok('step 7: L ~ -mc^2 + 1/2 m (v - u)^2; with u = sqrt(2GM/r), 1/2 m u^2 = GMm/r (Newton potential)')
# cross term m v.u is a total time derivative (u is a gradient): u_r = -sqrt(2GM/r) = d/dr(-2 sqrt(2GM r))
f = -2*sp.sqrt(2*G*M*r)
assert sp.simplify(sp.diff(f, r) + sp.sqrt(2*G*M/r)) == 0
ok('step 7: the cross term m v.u = d/dt[m f(r)], so it drops out of the equations of motion')

# ---------- Step 8: lapse/shift reading (ADM) ----------
# PG metric: N = 1, shift = flow, flat slices. ds^2 = c^2 dt^2 - (dr + u dt)^2 - r^2 dOmega^2
# g_tt = c^2 - u^2 = c^2 (1 - 2GM/(r c^2)) = Schwarzschild g_tt
assert sp.simplify((c**2 - uf_val**2) - c**2*(1 - 2*G*M/(r*c**2))) == 0
ok('step 8: PG g_tt = c^2 - u^2 = c^2(1 - 2GM/rc^2), same as Schwarzschild')

# Hamiltonian constraint with flat slices: R3 + K^2 - K_ij K^ij = 16 pi G rho (c = 1).
# For a radial flow u(r), the strain rate (= extrinsic curvature K_ij) has rr = u', theta-theta = phi-phi = u/r.
ur = sp.Function('u')(r)
K_tr = ur.diff(r) + 2*ur/r
KK = ur.diff(r)**2 + 2*ur**2/r**2
lhs = sp.simplify(K_tr**2 - KK)
assert sp.simplify(lhs - 2*sp.diff(r*ur**2, r)/r**2) == 0
ok('step 8: K^2 - K_ij K^ij = (2/r^2) d(r u^2)/dr for a radial flow')
assert sp.simplify(lhs.subs(ur, -sp.sqrt(2*G*M/r)).doit()) == 0
ok('step 8: vacuum (rho = 0) forces r u^2 = const, i.e. u = sqrt(2GM/r): the flow law is derived, not assumed')
rhoS = sp.Function('rho_s')(r)
mr = sp.Integral(4*sp.pi*rhoS*r**2, r)
u_in = -sp.sqrt(2*G*mr/r)
assert sp.simplify((lhs.subs(ur, u_in).doit()) - 16*sp.pi*G*rhoS) == 0
ok('step 8: inside matter, r u^2 = 2 G m(r): the enclosed mass sets the flow')

# ---------- Step 9: grain term and dispersion ----------
xi, w, kk = sp.symbols('xi omega k', positive=True)
phi9 = sp.Function('phi')(t, x)
L9 = sp.Rational(1, 2)*phi9.diff(t)**2/c**2 - sp.Rational(1, 2)*phi9.diff(x)**2 - sp.Rational(1, 2)*xi**2*phi9.diff(x, 2)**2
# Euler-Lagrange with second derivatives, by hand
dLdp = sp.diff(L9, phi9)
d1t = sp.diff(L9, phi9.diff(t)); d1x = sp.diff(L9, phi9.diff(x)); d2x = sp.diff(L9, phi9.diff(x, 2))
EL9 = dLdp - sp.diff(d1t, t) - sp.diff(d1x, x) + sp.diff(d2x, x, 2)
wave = sp.exp(sp.I*(kk*x - w*t))
disp = sp.simplify(EL9.subs(phi9, wave).doit()/wave)
wsol = sp.solve(sp.Eq(disp, 0), w)
wsol = [s_ for s_ in wsol if s_.is_positive is not False][0]
assert sp.simplify(wsol**2 - c**2*kk**2*(1 + xi**2*kk**2)) == 0
vg = sp.diff(wsol, kk)
vg_ser = sp.series(vg/c, kk, 0, 3).removeO()
assert sp.simplify(vg_ser - (1 + sp.Rational(3, 2)*xi**2*kk**2)) == 0
ok('step 9: grain term -(xi^2/2)(phi_xx)^2 gives omega^2 = c^2 k^2 (1 + xi^2 k^2), v_g/c ~ 1 + (3/2) xi^2 k^2')

# Published bounds on the quadratic scale, convention v = c[1 - (3/2)(E/E_QG2)^2] (lagging sign).
# Matching (3/2) xi^2 k^2 = (3/2)(E/E_QG2)^2 with k = E/(hbar c) gives xi = hbar c / E_QG2.
hbar_c = 1.973269804e-16  # GeV*m
for lab, EQG2 in [("Fermi GRB 090510 (Vasileiou 2013)", 1.3e11), ("LHAASO GRB 221009A (2402.06009)", 6e-8*1.22e19)]:
    print('    %s: E_QG2 > %.2e GeV  ->  xi < %.2e m' % (lab, EQG2, hbar_c/EQG2))
# For a simple cubic lattice of spacing l along an axis, (kl)^2/8 = (3/2) xi^2 k^2  ->  xi = l/sqrt(12)
print('    LHAASO bound as cubic-lattice spacing: l = sqrt(12) xi < %.2e m (matches the grain-size page)' % (12**0.5*hbar_c/(6e-8*1.22e19)))
xi_b = hbar_c/(6e-8*1.22e19)
kv = 31.0/hbar_c
print('    at that xi, a 31 GeV photon: (3/2)(xi k)^2 = %.2e' % (1.5*(xi_b*kv)**2))
print('all checks passed')
