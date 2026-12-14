"""Continuum reference for annihilation_3d.py: the same collapsing phi^4 bubble,
solved with spherical symmetry on a very fine radial grid (no 3D grain at all).
CPU only. The 3D lattice runs should approach this as the grain shrinks.

u = r psi, psi = phi + 1:  u_tt = u_rr - u (psi - 1)(psi - 2)   (vacuum outside: phi = -1)

Run: python bubble_radial.py      (writes results/bubble_radial.json)
"""
import os, json, math
import numpy as np

OUT = os.path.join(os.path.dirname(__file__), 'results')
R0, R_IN = 10.0, 13.0


def run(dr, T=80.0, rmax=120.0):
    dt = dr / 2
    r = np.arange(int(rmax / dr) + 1) * dr
    phi = -np.tanh((r - R0) / math.sqrt(2))
    u = r * (phi + 1); ub = u.copy()
    damp = np.where(r > 70, 0.5 * ((r - 70) / 50) ** 2, 0.0)
    c = damp * dt / 2
    rs = r.copy(); rs[0] = 1.0
    lam = (dt / dr) ** 2
    out, Rw = [], []
    every = int(round(0.5 / dt)); every_r = int(round(0.1 / dt))
    E0 = None
    for k in range(int(T / dt) + 1):
        if k % every_r == 0:
            ps = u / rs; ps[0] = (4 * u[1] - u[2]) / (2 * dr)
            f = ps - 1
            i = np.where((f[:-1] > 0) & (f[1:] <= 0))[0]
            Rw.append((k * dt, r[i[0]] + f[i[0]] * dr / (f[i[0]] - f[i[0] + 1]) if len(i) else np.nan))
        if k % every == 0 and k > 0:
            ps = u / rs; ps[0] = (4 * u[1] - u[2]) / (2 * dr)
            pt = (u - ub) / dt / rs
            e = 0.5 * pt ** 2 + 0.5 * np.gradient(ps, dr) ** 2 + 0.25 * ((ps - 1) ** 2 - 1) ** 2
            Ein = float(np.sum((4 * math.pi * r ** 2 * e)[r < R_IN]) * dr)
            Etot = float(np.sum(4 * math.pi * r ** 2 * e) * dr)
            if E0 is None:
                E0 = Etot
            out.append((k * dt, 1 - Ein / E0))
        psi = u / rs
        lap = np.zeros_like(u); lap[1:-1] = u[2:] - 2 * u[1:-1] + u[:-2]
        new = (2 * u - (1 - c) * ub + lam * lap - dt * dt * u * (psi - 1) * (psi - 2)) / (1 + c)
        new[0] = 0.0; new[-1] = 0.0
        ub, u = u, new
    return E0, np.array(out), np.array(Rw)


if __name__ == '__main__':
    R = {'runs': []}
    for dr in (0.02, 0.01):
        E0, fr, Rw = run(dr)
        t = fr[:, 0]; f = fr[:, 1]
        tR, Rr = Rw.T
        j6 = np.where(Rr < 6)[0][0]
        v6 = -(Rr[j6 + 1] - Rr[j6 - 2]) / (tR[j6 + 1] - tR[j6 - 2])
        tc = tR[np.where(np.nan_to_num(Rr) < 1)[0][0]]
        rec = dict(dr=dr, E0=E0, collapse_time=float(tc), wall_speed_R6=float(v6),
                   radiated_by_t40=float(f[np.argmin(abs(t - 40))]),
                   radiated_by_t80=float(f[np.argmin(abs(t - 80))]),
                   frac=dict(t=t.tolist(), f=f.tolist()), R=dict(t=tR.tolist(), R=Rr.tolist()))
        R['runs'].append(rec)
        print('dr=%.3f E0=%.2f collapse %.2f  wall speed at R=6 %.4f  radiated by t=40 %.3f, t=80 %.3f'
              % (dr, E0, tc, v6, rec['radiated_by_t40'], rec['radiated_by_t80']))
    with open(os.path.join(OUT, 'bubble_radial.json'), 'w') as fh:
        json.dump(R, fh)
