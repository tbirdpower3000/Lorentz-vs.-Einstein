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
