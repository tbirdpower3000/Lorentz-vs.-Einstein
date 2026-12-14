"""Checks every number on the 'Bell tests and a preferred now' page."""
import itertools, math, random
import numpy as np
c = 299_792_458.0
# 1. Quantum singlet correlation E(a,b) = -cos(a-b); CHSH at the best angles
E = lambda a, b: -math.cos(a - b)
a, a2, b, b2 = 0, math.pi/2, math.pi/4, 3*math.pi/4
S = abs(E(a,b) - E(a,b2) + E(a2,b) + E(a2,b2))
print("1 CHSH quantum S =", S, " 2*sqrt2 =", 2*math.sqrt(2))
# 2. Local deterministic strategies: max over all 16
best = max(abs(A0*B0 - A0*B1 + A1*B0 + A1*B1) for A0,A1,B0,B1 in itertools.product([1,-1], repeat=4))
print("2 local max S =", best)
# 3. Tsirelson: max eigenvalue of CHSH operator
sx = np.array([[0,1],[1,0]]); sz = np.array([[1,0],[0,-1]])
A0, A1 = sz, sx; B0, B1 = (sz+sx)/math.sqrt(2), (sz-sx)/math.sqrt(2)
CH = np.kron(A0,B0)+np.kron(A0,B1)+np.kron(A1,B0)-np.kron(A1,B1)
print("3 Tsirelson bound (max |eig|) =", max(abs(np.linalg.eigvalsh(CH))))
# 4. 'Now'-ordered model: A decided first, B updated instantly. Monte Carlo.
def run(N, model, seed=1):
    rnd = random.Random(seed); sets = [(a,b),(a,b2),(a2,b),(a2,b2)]; out = {}
    margB = {}
    for (x, y) in sets:
        s = 0; nb = 0
        for _ in range(N):
            if model == "now":
                A = 1 if rnd.random() < 0.5 else -1
                p_same = (1 - math.cos(x - y)) / 2        # P(B = A) for singlet
                B = A if rnd.random() < p_same else -A
            else:   # best local model: shared hidden angle lam, each side sees only its own setting
                lam = rnd.uniform(0, 2*math.pi)
                A = 1 if math.cos(x - lam) >= 0 else -1
                B = -1 if math.cos(y - lam) >= 0 else 1
            s += A*B; nb += (B == 1)
        out[(x,y)] = s/N; margB[(x,y)] = nb/N
    Ssim = abs(out[(a,b)] - out[(a,b2)] + out[(a2,b)] + out[(a2,b2)])
    return Ssim, margB
for m in ("now", "local"):
    Ssim, mb = run(200_000, m)
    print(f"4 {m}: S = {Ssim:.3f}; P(B=+1) per setting pair =", [round(v,3) for v in mb.values()])
# 5. Speed bound, simple and Salart form
def vbound(D, dt, beta=0.0, beta_par=0.0):
    rho = c*dt/D
    return math.sqrt(1 + (1-beta**2)*(1-rho**2)/(rho+beta_par)**2)
print("5 dt needed for 1.38e4 c over 15.3 km:", 15.3e3/(1.38e4*c)*1e9, "ns")
print("  check vbound(15.3 km, that dt) =", vbound(15.3e3, 15.3e3/(1.38e4*c)))
print("  Salart-type 18 km, 1 ns, frame at rest:", vbound(18e3, 1e-9))
# 6. CMB frame simultaneity offset over 15.3 km
v_cmb = 369.82e3; beta = v_cmb/c; g = 1/math.sqrt(1-beta**2)
print("6 beta_CMB =", beta, " max offset g*beta*D/c over 15.3 km =", g*beta*15.3e3/c*1e9, "ns")
print("  bound if baseline is parallel to CMB motion and dt = 1 ns:", vbound(15.3e3, 1e-9, beta, beta))
print("  bound if baseline is perpendicular (beta_par=0):", vbound(15.3e3, 1e-9, beta, 0))
# 7. Hensen 2015 sigma-ish: (2.42-2)/0.20
print("7 Hensen excess over 2 in sigmas:", (2.42-2)/0.20, "; Storz:", (2.0747-2)/0.0033)
# 8. Light travel times
for name, D in [("Delft 1.3 km",1.3e3),("Storz 30 m",30.0),("Yin 15.3 km",15.3e3),("Weihs 400 m",400.0)]:
    print("8", name, "light time =", D/c*1e9, "ns")
