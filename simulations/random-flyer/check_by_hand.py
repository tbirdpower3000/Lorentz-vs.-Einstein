"""Independent check of the random flyer's nominal runs: the same physics written again in Python from the formulas
(1976 standard atmosphere, lift = weight, CD = f*CD0 + k*CL^2 with f = max(1,(150000/Re)^0.3), best CL into the
headwind, 1 s steps), NOT by calling GEO-VR's code. Prints drift, glide shortfall and motor reach to compare with
results.json 'base'."""
import math
G0, R = 9.80665, 287.053
L = [(0, 288.15, -0.0065, 101325), (11000, 216.65, 0, 22632.06), (20000, 216.65, 0.001, 5474.889), (32000, 228.65, 0.0028, 868.0187)]
def isa(h):
    i = max(j for j in range(len(L)) if h >= L[j][0]) if h >= 0 else 0
    hb, Tb, a, pb = L[i]; T = Tb + a * (h - hb)
    p = pb * math.exp(-G0 * (h - hb) / (R * Tb)) if a == 0 else pb * (T / Tb) ** (-G0 / (a * R))
    return T, p / (R * T), 1.458e-6 * T ** 1.5 / (T + 110.4)
WIN = [(0, 6), (2000, 12), (5000, 25), (10000, 45), (12000, 42), (16000, 22), (20000, 10), (25000, 15), (30000, 25)]
SUM = [(0, 4), (2000, 7), (5000, 12), (10000, 22), (12000, 25), (16000, 12), (20000, 2), (25000, -10), (30000, -15)]
def wind(rows, h):
    if h <= rows[0][0]: return rows[0][1]
    for (h0, e0), (h1, e1) in zip(rows, rows[1:]):
        if h <= h1: return e0 + (h - h0) / (h1 - h0) * (e1 - e0)
    return rows[-1][1]
m, S, c, CD0, LD = 1.67, 0.32, 0.24, 0.008 / 0.32, 13.0   # spec figures; glide ratio = the random flyer's nominal 13
k = (0.6 / LD - CD0) / 0.36
def polar(h, CL):
    T, rho, mu = isa(h); v = math.sqrt(2 * m * G0 / (rho * S * CL)); Re = rho * v * c / mu
    CD = max(1, (150e3 / Re) ** 0.3) * CD0 + k * CL * CL; return v, v * CD / CL
for name, rows in (('winter', WIN), ('summer', SUM)):
    e, h, t = 0.0, 0.0, 0
    while h < 28000: e += wind(rows, h) * 2; h = min(28000, h + 10); t += 2
    drift = e; over = None
    while h > 300:
        w = wind(rows, h); ux = -1 if e > 1 else (1 if e < -1 else 0); head = -(w * ux)
        if abs(e) <= 200:
            v, sk = max((polar(h, 0.1 + i * 0.01) for i in range(1, 90)), key=lambda p: p[0] / p[1])
            over = over or h
            if v < abs(w): e += math.copysign(abs(w) - v, w)
        else:
            v, sk = max((polar(h, 0.1 + i * 0.01) for i in range(1, 90)), key=lambda p: (p[0] - head) / p[1])
            e += w + v * ux
        h -= sk
    # motor reach at 300 m into the ground wind
    head = -(wind(rows, 300) * (-1 if e > 0 else 1)); best = None
    for i in range(30, 110):
        v, sk = polar(300, i / 100)
        if v <= head: continue
        J = m * G0 * sk / 0.45 / (v - head); best = J if best is None or J < best else best
    print(name, 'drift %.1f km, glide ends %.2f km from home, over home at %s m, motor reach %.1f km' % (drift / 1e3, abs(e) / 1e3, None if over is None else round(over), 0.8 * 50 * 3600 / best / 1e3))
