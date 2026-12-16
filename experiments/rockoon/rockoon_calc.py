"""Rockoon paper study: how high a small rocket goes when fired from a balloon at 28 km, against from the ground,
for three propellant cases. Vertical flight, point mass, drag, gravity falling off with height, 1976 standard
atmosphere (to 86 km, then thin exponential). Numbers marked ASSUMED are choices for the study, not measurements.
Run: python3 rockoon_calc.py"""
import math
G0, RE, R, GAM = 9.80665, 6.356766e6, 287.053, 1.4
L = [(0, 288.15, -0.0065, 101325.0), (11000, 216.65, 0.0, 22632.06), (20000, 216.65, 0.001, 5474.889),
     (32000, 228.65, 0.0028, 868.0187), (47000, 270.65, 0.0, 110.9063), (51000, 270.65, -0.0028, 66.93887),
     (71000, 214.65, -0.002, 3.956420), (84852, 186.946, 0.0, 0.3734)]
def isa(z):  # z geometric metres -> T, p, rho, a
    h = RE * z / (RE + z)
    for i in range(len(L) - 1, -1, -1):
        if h >= L[i][0]: hb, Tb, lr, pb = L[i]; break
    if lr == 0: T = Tb; p = pb * math.exp(-G0 * (h - hb) / (R * Tb))
    else: T = Tb + lr * (h - hb); p = pb * (T / Tb) ** (-G0 / (lr * R))
    if h > 84852: T = 186.9
    return T, p, p / (R * T), math.sqrt(GAM * R * T)
def cd(M):  # ASSUMED drag coefficient of a slim rocket against Mach (typical shape of such curves)
    return 0.45 if M < 0.8 else 0.45 + 0.35 * min(1, (M - 0.8) / 0.4) if M < 1.2 else max(0.35, 0.8 - 0.12 * (M - 1.2))
def fly(z0, m0, mp, isp, tb, dia=0.08, dt=0.01):
    A = math.pi * dia ** 2 / 4; mdot = mp / tb; F = mdot * isp * G0
    z, v, t, m, vmax, qmax = z0, 0.0, 0.0, m0, 0.0, 0.0
    while True:
        T, p, rho, a = isa(z); g = G0 * (RE / (RE + z)) ** 2; q = 0.5 * rho * v * v
        D = q * A * cd(abs(v) / a) * (1 if v >= 0 else -1)
        thrust = F if t < tb else 0.0
        acc = (thrust - D) / m - g
        v += acc * dt; z += v * dt; t += dt
        if t < tb: m -= mdot * dt
        vmax = max(vmax, v); qmax = max(qmax, q)
        if t > tb and v <= 0: return dict(apogee=z, vmax=vmax, qmax=qmax, t=t)
# The same 5 kg rocket, 8 cm across (ASSUMED example). What changes is the propellant: its specific impulse (Isp)
# and how much of the rocket can be propellant at this small size (tanks, valves and pressurant weigh more than a
# solid motor's case: ASSUMED fractions).
CASES = [("Hobby solid (APCP), Isp 200 s, 55% propellant", 200, 0.55, 4.0),
         ("Hypergolic (Aerozine-50/N2O4), small engine Isp 290 s, 40% propellant", 290, 0.40, 20.0),
         ("Hypergolic, best case: Delta II engine Isp 320.5 s, 40% propellant", 320.5, 0.40, 20.0)]
M0 = 5.0
if __name__ == "__main__":
    print("air at 28 km: T %.1f C, p %.1f hPa, rho %.4f kg/m3 (%.1f%% of sea level)" % (isa(28000)[0] - 273.15, isa(28000)[1] / 100, isa(28000)[2], 100 * isa(28000)[2] / 1.225))
    for name, isp, pf, tb in CASES:
        mp = M0 * pf; dv = isp * G0 * math.log(M0 / (M0 - mp)); I = mp * isp * G0
        cls = "Class 2 (<= 40,960 N s)" if I <= 40960 else "Class 3"
        g = fly(0, M0, mp, isp, tb); b = fly(28000, M0, mp, isp, tb)
        print("\n" + name)
        print("  propellant %.2f kg, total impulse %.0f N s (%s), ideal delta-v %.0f m/s" % (mp, I, cls, dv))
        print("  from the ground: apogee %.1f km, top speed %.0f m/s, max dynamic pressure %.0f kPa" % (g['apogee'] / 1e3, g['vmax'], g['qmax'] / 1e3))
        print("  from 28 km:      apogee %.1f km, top speed %.0f m/s, max dynamic pressure %.1f kPa, %.0f s to apogee" % (b['apogee'] / 1e3, b['vmax'], b['qmax'] / 1e3, b['t']))
