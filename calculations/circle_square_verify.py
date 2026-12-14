"""Checks every number on the 'Circle and square' page.
Run: python3 verify_circle_square.py"""
import math
c = 299_792_458.0                 # m/s, exact (SI definition)
mu0 = 1.25663706127e-6            # N/A^2, CODATA 2022
eps0 = 8.8541878188e-12           # F/m, CODATA 2022
ok = lambda name, cond: print(("PASS " if cond else "FAIL ") + name)

# 1. The labels at the top of the sketch
prod = mu0*eps0
print("mu0*eps0 =", prod, " 1/c^2 =", 1/c**2)
ok("1/c^2 = mu0 eps0 (to 1e-9)", abs(prod*c**2-1) < 1e-9)
ok("m = E*mu0*eps0: 1 J -> kg", abs(1*prod - 1.11265e-17) < 1e-21)
print("1 J ->", prod, "kg;  1 kWh ->", 3.6e6*prod, "kg;  1 kg ->", c**2, "J")
print("Z0 =", math.sqrt(mu0/eps0), "ohm")

# 2. Geometry of the drawing, radius r, square side 2r
r = 1.0
chord = math.hypot(r, r); arc = math.pi*r/2; corner = math.hypot(r, r)
print("chord", chord, "arc", arc, "center-corner", corner)
ok("chord = r*sqrt2", abs(chord-math.sqrt(2)) < 1e-12)
ok("chord = centre-to-corner", abs(chord-corner) < 1e-12)
print("circle/square area", math.pi/4, " corners", 1-math.pi/4)
print("triangle", r*r/2, " sector", math.pi/4, " segment", (math.pi-2)/4)
print("arc/chord", arc/chord, " corner gap (sqrt2-1) r =", math.sqrt(2)-1)

# 3. Speed circle: (v, c/gamma) has length c for every v
for b in [0, 0.1, 0.5, 0.6, 0.8, 1/math.sqrt(2), 0.9, 0.99, 0.999]:
    g = 1/math.sqrt(1-b*b)
    th = math.degrees(math.asin(b)); phi = math.atanh(b) if b < 1 else float('inf')
    assert abs(b*b + 1/g**2 - 1) < 1e-12
    # Gudermannian: theta = gd(phi) = 2 atan(tanh(phi/2)) = atan(sinh phi)
    assert abs(math.radians(th) - math.atan(math.sinh(phi))) < 1e-12
    assert abs(math.cosh(phi)-g) < 1e-9*g and abs(math.sinh(phi)-b*g) < 1e-9*g
    print(f"beta={b:.4f} gamma={g:.4f} 1/gamma={1/g:.4f} theta={th:.2f} deg phi={phi:.4f} beta*gamma={b*g:.4f}")
ok("speed circle, gd link, cosh/sinh", True)
# chord midpoint
b = 1/math.sqrt(2); print("chord midpoint: beta", b, "gamma", 1/math.sqrt(1-b*b))

# 4. Rapidity adds, speeds don't: 0.6c + 0.6c
u = (0.6+0.6)/(1+0.36); print("0.6c (+) 0.6c =", u)
ok("rapidities add", abs(math.atanh(u) - 2*math.atanh(0.6)) < 1e-12)
# Five boosts of 0.5c
phi5 = 5*math.atanh(0.5); print("5 x 0.5c ->", math.tanh(phi5), " theta", math.degrees(math.atan(math.sinh(phi5))))

# 5. Energy triangle E^2 = (pc)^2 + (mc^2)^2 = scaled speed circle
MeV = 1.602176634e-13
for name, mc2 in [("electron", 0.51099895), ("proton", 938.27208816)]:
    for b in [0.6, 0.99]:
        g = 1/math.sqrt(1-b*b); E = g*mc2; pc = g*b*mc2
        assert abs(E*E - pc*pc - mc2*mc2) < 1e-9*E*E
        print(f"{name} beta={b}: E={E:.4f} MeV pc={pc:.4f} MeV KE={E-mc2:.4f} MeV")
ok("energy triangle", True)
# LHC proton 6.8 TeV
g = 6.8e6/938.27208816; print("LHC 6.8 TeV gamma", g, " 1-beta", 1/(2*g*g), " theta deficit (deg)", math.degrees(math.acos(1/g*0)+0) )
print("LHC: angle from vertical", math.degrees(math.acos(1/g)), "deg; gap to 90 =", 90-math.degrees(math.acos(1/g)), "deg")

# 6. Medium (gravity index) shrinks the local circle: radius c/n, n = exp(2GM/rc^2)
G = 6.67430e-11
for name, M, R in [("Earth surface", 5.9722e24, 6.371e6), ("Sun surface", 1.98847e30, 6.957e8),
                   ("neutron star 1.4 Msun, 12 km", 1.4*1.98847e30, 12e3)]:
    x = 2*G*M/(R*c*c); n = math.exp(x)
    print(f"{name}: 2GM/rc^2={x:.4e} n={n:.10g} local c/n={c/n:.6e} m/s  slowdown {1-1/n:.4e}")

# ---- Section additions (connections to other pages) ----
hbar = 1.054571817e-34; eV = 1.602176634e-19; lP = 1.616255e-35
print("\n# 7. Grain lifts light off the 'light' point")
for E_TeV, l in [(10, lP), (10, 9.3e-28), (1, 9.3e-28), (100, 9.3e-28)]:
    k = E_TeV*1e12*eV/(hbar*c); dv = (k*l)**2/8          # A = 1 (axis)
    lift = math.sqrt(2*dv)                               # cos(theta) for v = c(1-dv)
    print(f"E={E_TeV} TeV l={l:.3g}: kl={k*l:.3e} dv/c={dv:.3e} cos(theta)={lift:.3e} gap from 90 deg={math.degrees(lift):.3e} deg")
ok("grain dv/c at 10 TeV, Planck = 8.4e-32", abs((10e12*eV/(hbar*c)*lP)**2/8/8.4e-32-1) < 0.01)

print("\n# 8. Gravity map: static index vs flowing medium (units GM/c^2)")
for x in [20, 10, 6, 4, 3, 2, 1.5]:
    n = math.exp(2/x); u = math.sqrt(2/x)
    print(f"r={x}: radius c/n={1/n:.4f}c  flow u={u:.4f}c  outward light c-u={1-u:+.4f}c inward {-(1+u):.4f}c")
ok("flow reaches c at r = 2GM/c^2", abs(math.sqrt(2/2)-1) < 1e-12)

print("\n# 9. Muon decay length -> tan(theta) = beta*gamma")
ctau = 2.1969811e-6*c; print("c*tau_mu =", ctau, "m")
mmu = 105.6583755  # MeV
for L in [ctau, 6.6e3, 25e3]:
    bg = L/ctau; g = math.sqrt(1+bg*bg)
    print(f"L={L:.0f} m: beta*gamma={bg:.3f} gamma={g:.3f} theta={math.degrees(math.atan(bg)):.2f} deg  E={g*mmu/1000:.3f} GeV")
g4 = 4000/mmu; print("4 GeV muon: gamma", g4, "theta", math.degrees(math.acos(1/g4)), "L", math.sqrt(g4**2-1)*ctau/1e3, "km")

print("\n# 10. Force carriers at pc = 100 GeV: tan(theta) = pc/mc^2, range = hbar c / mc^2")
hbarc = 197.3269804  # MeV fm
for name, m in [("photon", 0), ("pion", 139.57039), ("W", 80369.2), ("Z", 91188.0), ("Higgs", 125200.0)]:
    th = 90 if m == 0 else math.degrees(math.atan(100e3/m))
    rng = float('inf') if m == 0 else hbarc/m
    print(f"{name}: theta={th:.2f} deg  range={rng:.4g} fm")

print("\n# 11. Near-light cases: angle, gas proton KE, CMB ahead")
for b in [0.5, 0.9, 0.99, 0.999]:
    g = 1/math.sqrt(1-b*b)
    print(b, round(math.degrees(math.asin(b)), 2), round((g-1)*938.27208816, 1), "MeV", round(2.7255*math.sqrt((1+b)/(1-b)), 2), "K")

print("\n# 12. Speed sphere: two perpendicular boosts, Thomas-Wigner rotation (matrix check)")
import numpy as np
def boost(b):
    b = np.array(b, float); bb = b@b; g = 1/math.sqrt(1-bb); L = np.eye(4)
    L[0, 0] = g; L[0, 1:] = L[1:, 0] = -g*b
    if bb > 0: L[1:, 1:] += (g-1)*np.outer(b, b)/bb
    return L
for u, v in [(0.6, 0.6), (0.9, 0.9), (0.8, 0.6)]:
    gu, gv = 1/math.sqrt(1-u*u), 1/math.sqrt(1-v*v)
    L = boost([0, v, 0])@boost([u, 0, 0]); w = np.linalg.inv(L)@np.array([1, 0, 0, 0]); V = w[1:]/w[0]
    R = L@np.linalg.inv(boost(V)); ang = math.degrees(math.atan2(R[2, 1], R[1, 1]))
    f = math.degrees(math.acos((gu+gv)/(1+gu*gv)))
    gap = math.degrees(math.atan2(V[1], V[0]) - math.atan2(v, u/gv))
    assert abs(abs(ang)-f) < 1e-9 and abs(abs(gap)-f) < 1e-9 and abs(w[0]-gu*gv) < 1e-9
    assert abs(V[0]**2+V[1]**2+1/w[0]**2-1) < 1e-12   # on the sphere
    print(f"u={u} v={v}: V=({V[0]:.4f},{V[1]:.4f}) gamma={w[0]:.4f} Wigner={f:.3f} deg = angle between the two orders")
ok("Wigner angle = gap between boost orders; both on the sphere", True)

print("\n# 13. Closed loop: gyroscope turn = hyperbolic area; circle lap = 360(gamma-1)")
def step(L, V):
    x = L@np.linalg.inv(boost(V))@np.array([1, 0, 0, 0]); u = x[1:]/x[0]; return boost(u)@L
def rap(a, b):
    a = np.array(a); b = np.array(b); return math.acosh((1-a@b)/math.sqrt((1-a@a)*(1-b@b)))
for v1, v2 in [((0.9, 0), (0, 0.9)), ((0.5, 0), (0.3, 0.5))]:
    L = np.eye(4)
    for V in [v1+(0,), v2+(0,), (0, 0, 0)]: L = step(L, V)
    A, B, C = rap((0, 0), v1), rap((0, 0), v2), rap(v1, v2)
    an = lambda a, b, c: math.acos((math.cosh(a)*math.cosh(b)-math.cosh(c))/(math.sinh(a)*math.sinh(b)))
    area = math.degrees(math.pi-an(A, B, C)-an(A, C, B)-an(B, C, A)); turn = abs(math.degrees(math.atan2(L[2, 1], L[1, 1])))
    assert abs(area-turn) < 1e-9 and abs(L[0, 0]-1) < 1e-9
    print(f"loop 0->{v1}->{v2}->0: turn {turn:.6f} deg = area {area:.6f} deg")
v = 0.6; N = 4000; L = boost((v, 0, 0))
for k in range(1, N+1): L = step(L, (v*math.cos(2*math.pi*k/N), v*math.sin(2*math.pi*k/N), 0))
Rm = L@np.linalg.inv(boost((v, 0, 0))); print("0.6c lap:", round(abs(math.degrees(math.atan2(Rm[2, 1], Rm[1, 1]))), 4), "deg vs 360(gamma-1) =", 360*(1/math.sqrt(1-v*v)-1))

print("\n# 14. Gravity Probe B, circular-orbit formulas at r = 7027.4 km")
GM = 3.986004418e14; Ie = 8.034e37; omE = 7.2921159e-5; r = 7027.4e3
mas = 180/math.pi*3600e3*3.15576e7
geo = 1.5*GM**1.5/(c*c*r**2.5)*mas; lt = G*Ie*omE/(2*c*c*r**3)*mas
print(f"geodetic (gamma+1/2) = {geo:.1f} mas/yr (clock third {geo/3:.1f}, space two-thirds {2*geo/3:.1f}); published 6606.1, measured 6601.8 +- 18.3")
print(f"frame dragging {lt:.2f} x cos16.8 = {lt*math.cos(math.radians(16.8)):.2f} mas/yr; published 39.2, measured 37.2 +- 7.2")
print(f"Nordstrom (gamma=-1): {(-1+0.5)/1.5*6606.1:.0f} mas/yr; still medium frame dragging 0 is {37.2/7.2:.1f} sigma off")
print(f"U/c^2 = {GM/(r*c*c):.3e}, g0i ~ 2GJ/(c^3 r^2) = {2*G*Ie*omE/(c**3*r*r):.2e}, swirl 2GJ/(c^2 r^3) = {2*G*Ie*omE/(c*c*r**3):.2e} rad/s")

print("\n# 15. Whirlpool: gyroscope = half the curl of the medium swirl w = 2G(J x r)/(c^2 r^3) (sympy)")
try:
    import sympy as sp
    x, y, z, Gs, cs, Js = sp.symbols('x y z G c J', positive=True)
    rr = sp.sqrt(x**2+y**2+z**2); Jv = sp.Matrix([0, 0, Js]); Rv = sp.Matrix([x, y, z])
    w = 2*Gs*Jv.cross(Rv)/(cs**2*rr**3)
    curl = sp.Matrix([sp.diff(w[2], y)-sp.diff(w[1], z), sp.diff(w[0], z)-sp.diff(w[2], x), sp.diff(w[1], x)-sp.diff(w[0], y)])
    target = (Gs/cs**2)*(3*(Jv.dot(Rv)/rr)*Rv/rr - Jv)/rr**3
    ok("1/2 curl w = GR frame-dragging rate", sp.simplify(curl/2-target) == sp.zeros(3, 1))
except ImportError:
    print("sympy not installed: skipped symbolic check")
Jn = Ie*omE
print(f"swirl speed at surface {2*G*Jn/(c*c*6.371e6**2)*1e6:.3f} um/s, at GP-B {2*G*Jn/(c*c*r**2)*1e6:.3f} um/s; equatorial gyro rate {G*Jn/(c*c*r**3):.2e} rad/s")
print(f"GP-B swirl strength k = {37.2/39.2:.3f} +- {7.2/39.2:.3f}")

print("\n# 16. Muon g-2 storage ring")
a_mu = 0.00116592; mmu_GeV = 0.1056583755; e = 1.602176634e-19; m_mu = 1.883531627e-28; B = 1.4513
gm = math.sqrt(1+1/a_mu); p = mmu_GeV*math.sqrt(gm*gm-1)
print(f"magic gamma {gm:.3f}, p {p:.4f} GeV/c, radius {p*1e9*e/c/(e*B):.3f} m")
fa = a_mu*e*B/m_mu/(2*math.pi); fc = e*B/(m_mu*gm)/(2*math.pi)
print(f"f_a {fa/1e3:.1f} kHz, f_c {fc/1e6:.3f} MHz, slip per lap 360*a*gamma = {360*a_mu*gm:.3f} deg (= 360 f_a/f_c {360*fa/fc:.3f})")

print("\n# 17. Sky from a near-light ship: aberration and Doppler beaming")
T0 = 2.7255
def ab(th, b): return math.acos((math.cos(th)+b)/(1+b*math.cos(th)))  # star at angle th in medium frame -> seen angle
for b in (0.5, 0.9, 0.99, 0.999):
    g = 1/math.sqrt(1-b*b); half = math.degrees(ab(math.pi/2, b))
    ok(f"beta {b}: side star (90 deg) seen at arccos(beta)", abs(half-math.degrees(math.acos(b))) < 1e-9)
    Dahead = math.sqrt((1+b)/(1-b)); Dback = 1/Dahead
    print(f"beta {b}: half the sky inside {half:.2f} deg; CMB ahead {T0*Dahead:.2f} K, behind {T0*Dback:.3f} K; side star D = {1/g:.3f}")
# check D(theta') = 1/(gamma(1 - beta cos theta')) equals gamma(1 + beta cos theta)
b = 0.9; g = 1/math.sqrt(1-b*b); th = 1.1; thp = ab(th, b)
ok("Doppler forms agree", abs(1/(g*(1-b*math.cos(thp))) - g*(1+b*math.cos(th))) < 1e-12)

print("\n# 18. Pion decay pi -> mu nu in 3D: rest-frame sphere becomes a stretched, shifted ellipsoid")
mpi, mmu = 139.57039, 105.6583755
ps = (mpi**2-mmu**2)/(2*mpi); Es = math.hypot(ps, mmu); bs = ps/Es; gs = Es/mmu
print(f"p* {ps:.3f} MeV/c, E* {Es:.3f} MeV, beta* {bs:.4f}, gamma* {gs:.4f}, muon K.E. {Es-mmu:.3f} MeV")
for Epi in (1000.0, 10000.0):
    g = Epi/mpi; b = math.sqrt(1-1/g**2)
    thmax = math.degrees(math.asin(bs*gs/(b*g)))
    # brute force: boost rest-frame directions, take max lab angle
    best = 0
    for k in range(200001):
        c_ = -1+2*k/200000; s_ = math.sqrt(max(0, 1-c_*c_))
        pz = g*(ps*c_+b*Es); pt = ps*s_; best = max(best, math.degrees(math.atan2(pt, pz)))
    ok(f"E_pi {Epi:.0f} MeV: max muon angle {thmax:.4f} deg (brute {best:.4f})", abs(thmax-best) < 1e-3)
    print(f"  ellipsoid: transverse semi-axis {ps:.2f}, long semi-axis {g*ps:.2f}, centre {g*b*Es:.1f} MeV/c; muon p from {g*(b*Es-ps):.1f} (backward) to {g*(b*Es+ps):.1f} (forward) MeV/c")

print("\n# 19. A swirl tied to the medium's rest frame (PPN preferred-frame terms)")
w = 369.8e3; Re = 6.371e6; U = GM/Re
g0i_pf = 0.5*(w/c)*U/c**2          # coefficient of (alpha1 - 2 alpha2)
spin = 2*G*Jn/(c*c*Re**2)
print(f"Earth surface: preferred-frame swirl speed = (alpha1-2alpha2) x {c*g0i_pf*1e6:.1f} um/s vs spin swirl {spin*1e6:.3f} um/s (ratio {c*g0i_pf/spin:.0f})")
a1 = 3.7e-5
print(f"alpha1 <~ {a1:.1e} (PSR J1738+0333, 95%): medium-frame swirl <= {a1*c*g0i_pf*1e6:.4f} um/s = {a1*c*g0i_pf/spin*100:.1f}% of spin swirl")
print(f"alpha2: weak field |alpha2| < 4e-7 (solar spin vs ecliptic); strong field |alpha2| < 1.8e-4 (pulsars)")
