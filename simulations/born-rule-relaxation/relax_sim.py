"""
Relaxation to the Born rule in pilot-wave (de Broglie-Bohm) theory.

A particle in a 2D square box [0, pi]^2 (hbar = m = 1) is guided by
  psi(x,y,t) = sum_{m,n<=K} c_mn phi_mn(x,y) exp(-i E_mn t),
  phi_mn = (2/pi) sin(m x) sin(n y),  E_mn = (m^2 + n^2)/2,
with equal |c_mn| and random phases (M = K^2 modes).
Guidance law: v = Im(grad psi / psi).

Start out of quantum equilibrium: particle positions drawn from
rho_0 = |phi_11|^2 (the ground-state shape), NOT from |psi(0)|^2.
Evolve many particles forward with RK4 and measure the coarse-grained
H-function (Valentini 1991):
  H(t) = sum_cells  rho_cell * ln(rho_cell / P_cell),
P_cell = integral of |psi|^2 over the cell. H = 0 exactly at the Born rule.
Fit H(t) ~ H0 exp(-t / tau).

Checks: particles that start from |psi(0)|^2 must stay at H ~ noise floor
(equivariance); halving dt must not change H.

numpy, or cupy on an NVIDIA GPU.  Usage: python relax_sim.py [--quick]
"""
import argparse, json, math, time
try:
    import cupy as xp
    GPU = True
except Exception:
    import numpy as xp
    GPU = False
import numpy as np


def asnp(a):
    return a.get() if GPU else np.asarray(a)


class Box:
    def __init__(self, K, seed):
        rng = np.random.default_rng(seed)
        self.K = K
        self.m = xp.arange(1, K + 1, dtype=float)
        ph = rng.uniform(0, 2 * np.pi, (K, K))
        self.c0 = xp.asarray(np.exp(1j * ph) / K)          # sum |c|^2 = 1
        mm, nn = np.meshgrid(np.arange(1, K + 1), np.arange(1, K + 1), indexing='ij')
        self.E = xp.asarray((mm ** 2 + nn ** 2) / 2.0)

    def C(self, t):
        return self.c0 * xp.exp(-1j * self.E * t) * (2 / math.pi)

    def psi_grad(self, x, y, t):
        C = self.C(t)
        sx, sy = xp.sin(xp.outer(x, self.m)), xp.sin(xp.outer(y, self.m))
        cx, cy = xp.cos(xp.outer(x, self.m)) * self.m, xp.cos(xp.outer(y, self.m)) * self.m
        A = sx @ C
        B = cx @ C
        psi = xp.sum(A * sy, axis=1)
        px = xp.sum(B * sy, axis=1)
        py = xp.sum(A * cy, axis=1)
        return psi, px, py

    def vel(self, x, y, t):
        psi, px, py = self.psi_grad(x, y, t)
        d = psi + 1e-30
        return xp.imag(px / d), xp.imag(py / d)

    def density_grid(self, n, t):
        g = (xp.arange(n) + 0.5) * math.pi / n
        C = self.C(t)
        S = xp.sin(xp.outer(g, self.m))
        psi = S @ C @ S.T
        return xp.abs(psi) ** 2


def sample(rho_fn, N, rng):
    """rejection sampling in the box from an unnormalised density with known max"""
    out_x, out_y = [], []
    have = 0
    while have < N:
        x = rng.uniform(0, math.pi, 4 * N); y = rng.uniform(0, math.pi, 4 * N)
        r, rmax = rho_fn(x, y)
        keep = rng.uniform(0, rmax, 4 * N) < r
        out_x.append(x[keep]); out_y.append(y[keep]); have += keep.sum()
    return np.concatenate(out_x)[:N], np.concatenate(out_y)[:N]


def H_coarse(box, x, y, t, ncell, fine=8):
    h, _, _ = np.histogram2d(asnp(x), asnp(y), bins=ncell, range=[[0, math.pi], [0, math.pi]])
    rho = h / h.sum()
    dens = asnp(box.density_grid(ncell * fine, t))
    P = dens.reshape(ncell, fine, ncell, fine).sum(axis=(1, 3))
    P = P / P.sum()
    m = rho > 0
    return float(np.sum(rho[m] * np.log(rho[m] / P[m])))


def run(K, N=400_000, tmax=6 * math.pi, dt=0.002, ncell=16, nsamp=40, seed=1, equilibrium=False):
    rng = np.random.default_rng(seed + 100)
    box = Box(K, seed)
    if equilibrium:  # start from |psi(0)|^2 (control)
        dens0 = asnp(box.density_grid(512, 0.0))
        def f(x, y):
            psi, _, _ = box.psi_grad(xp.asarray(x), xp.asarray(y), 0.0)
            return asnp(xp.abs(psi) ** 2), dens0.max() * 1.05
    else:            # ground-state shape |phi_11|^2
        def f(x, y):
            return (np.sin(x) * np.sin(y)) ** 2, 1.0
    x0, y0 = sample(f, N, rng)
    x, y = xp.asarray(x0), xp.asarray(y0)
    times, Hs = [], []
    every = max(1, int(round(tmax / nsamp / dt)))
    nsteps = int(round(tmax / dt))
    t = 0.0
    for s in range(nsteps + 1):
        if s % every == 0:
            times.append(t); Hs.append(H_coarse(box, x, y, t, ncell))
        if s == nsteps:
            break
        k1 = box.vel(x, y, t)
        k2 = box.vel(x + 0.5 * dt * k1[0], y + 0.5 * dt * k1[1], t + 0.5 * dt)
        k3 = box.vel(x + 0.5 * dt * k2[0], y + 0.5 * dt * k2[1], t + 0.5 * dt)
        k4 = box.vel(x + dt * k3[0], y + dt * k3[1], t + dt)
        x = x + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        y = y + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        # walls are nodes of psi, so particles cannot cross; clip round-off
        x = xp.clip(x, 1e-9, math.pi - 1e-9); y = xp.clip(y, 1e-9, math.pi - 1e-9)
        t += dt
    return np.array(times), np.array(Hs)


def fit_tau(t, H, floor):
    """fit ln(H - floor) = a - t/tau over the window where H - floor > 3 floor"""
    Hc = H - floor
    m = Hc > 3 * floor
    m[0] = True
    if m.sum() < 3:
        return None, None
    A = np.vstack([np.ones(m.sum()), -t[m]]).T
    sol, *_ = np.linalg.lstsq(A, np.log(Hc[m]), rcond=None)
    return 1 / sol[1], math.exp(sol[0])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--K', type=int, nargs='*', default=[2, 3, 4, 5])
    ap.add_argument('--N', type=int, default=400_000)
    ap.add_argument('--dt', type=float, default=0.002)
    ap.add_argument('--tmax', type=float, default=6 * math.pi)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--control', action='store_true', help='also run the equilibrium start')
    ap.add_argument('--out', default='relax_results.json')
    a = ap.parse_args()
    ncell = 16
    floor = (ncell * ncell - 1) / (2 * a.N)   # expected H from sampling noise alone
    res = []
    for K in a.K:
        t0 = time.time()
        t, H = run(K, N=a.N, tmax=a.tmax, dt=a.dt, ncell=ncell, seed=a.seed)
        tau, H0 = fit_tau(t, H, floor)
        r = dict(K=K, M=K * K, t=t.tolist(), H=H.tolist(), tau=tau, H0=H0, floor=floor,
                 N=a.N, dt=a.dt, seed=a.seed, seconds=time.time() - t0, gpu=GPU)
        if a.control:
            tc, Hc = run(K, N=a.N, tmax=a.tmax, dt=a.dt, ncell=ncell, seed=a.seed, equilibrium=True)
            r['H_control'] = Hc.tolist()
        res.append(r)
        print(f'K={K} (M={K*K} modes): H(0)={H[0]:.4f} H(end)={H[-1]:.5f} floor={floor:.5f} tau={tau}'
              + (f' control max H={max(r["H_control"]):.5f}' if a.control else '') + f'  {r["seconds"]:.0f}s', flush=True)
    json.dump(res, open(a.out, 'w'))
