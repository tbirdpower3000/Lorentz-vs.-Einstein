"""Step 1: validate the GPU engine against known 1D results.

Every run uses the same kernel as the 3D runs (ndim=1, one row per experiment).

  A. Sine-Gordon kink: energy 8*gamma, momentum 8*gamma*v, width l/gamma, speed v.
  B. Sine-Gordon breather (omega = 0.5): period gamma * 2*pi/omega when moving.
  C. Sine-Gordon kink-antikink: pass through with (almost) no radiation.
  D. phi^4 kink-antikink at 0.1 c_s: captured, radiates (workbook: 11%, 25%, 29%
     by t = 250, 1000, 2000).
  E. phi^4 kink-antikink velocity scan: critical speed about 0.2598 and
     two-bounce windows below it (Campbell, Schonfeld & Wingate 1983;
     Anninos, Oliveira & Matzner 1991).

Run:  python validate_1d.py      (writes results/validate_1d.json and .png files)
"""
import json, math, time, os
import numpy as np
import cupy as cp
from lattice import Lattice, sponge, gpu_name
import plotstyle as ps
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), 'results')
os.makedirs(OUT, exist_ok=True)
R = {'gpu': gpu_name()}
TWO_PI = 2 * math.pi


def g(v):
    return 1 / math.sqrt(1 - v * v)


def crossing(x, f, level):
    """x positions where f crosses `level` (linear interpolation)."""
    d = f - level
    i = np.where(((d[:-1] <= 0) & (d[1:] > 0)) | ((d[:-1] >= 0) & (d[1:] < 0)))[0]
    return x[i] + (level - f[i]) * (x[i + 1] - x[i]) / (f[i + 1] - f[i])


# ---------------------------------------------------------------- A. kinks
def test_kinks():
    vs = [0.0, 0.6, 0.9, 0.99]
    L, dx = 80.0, 0.005
    dt = 0.5 * dx
    nx = int(L / dx)
    x = -L / 2 + np.arange(nx) * dx
    x1, x2 = -L / 4, L / 4

    def field(t):
        rows = []
        for v in vs:
            G = g(v)
            rows.append(4 * np.arctan(np.exp(G * (x - x1 - v * t)))
                        + 4 * np.arctan(np.exp(-G * (x - x2 - v * t))) - TWO_PI)
        return np.array(rows)[None]           # shape (1, ny, nx)

    lat = Lattice((1, len(vs), nx), dx, dt, 'sg', ndim=1)
    lat.set(field(0.0), field(-dt))
    T = 10.0
    track = {v: [] for v in vs}
    nsteps = int(round(T / dt))
    for k in range(nsteps + 1):
        if k % int(round(1.0 / dt)) == 0:
            a = cp.asnumpy(lat.a[0])
            for j, v in enumerate(vs):
                left = x < 0
                c = crossing(x[left], a[j][left], math.pi)
                track[v].append((lat.t, c[0]))
        if k < nsteps:
            lat.step()
    # measurements at t = T
    e = cp.asnumpy(lat.energy_density()[0])       # at t - dt/2
    a = cp.asnumpy(lat.a[0]); b = cp.asnumpy(lat.b[0])
    pt = (a - b) / dt
    out = []
    left = x < 0
    for j, v in enumerate(vs):
        G = g(v)
        px = np.gradient(0.5 * (a[j] + b[j]), dx)
        E = e[j][left].sum() * dx
        P = -(pt[j] * px)[left].sum() * dx
        slope = np.abs(np.gradient(a[j], dx))[left].max()
        width = 2 / slope                             # = l/gamma for the exact kink
        tt, xx = np.array(track[v]).T
        vfit = np.polyfit(tt, xx, 1)[0]
        out.append(dict(v=v, gamma=G, E=E, E_pred=8 * G, P=P, P_pred=8 * G * v,
                        width=width, width_pred=1 / G, speed=vfit))
    R['A_kinks'] = dict(dx=dx, dt=dt, rows=out)
    print('A. SG kinks (dx = %.3f)' % dx)
    for r in out:
        print('  v=%.2f  E=%.5f (8g=%.5f)  P=%.5f (8gv=%.5f)  width=%.5f (1/g=%.5f)  speed=%.5f'
              % (r['v'], r['E'], r['E_pred'], r['P'], r['P_pred'], r['width'], r['width_pred'], r['speed']))


# ---------------------------------------------------------------- B. breathers
def test_breathers():
    w = 0.5
    vs = [0.0, 0.6, 0.9]
    L, dx = 200.0, 0.02
    dt = 0.5 * dx
    nx = int(L / dx)
    x = -L / 2 + np.arange(nx) * dx
    s = math.sqrt(1 - w * w)

    def field(t):
        rows = []
        for v in vs:
            G = g(v)
            xp = G * (x - v * t); tp = G * (t - v * x)
            rows.append(4 * np.arctan((s / w) * np.sin(w * tp) / np.cosh(s * xp)))
        return np.array(rows)[None]

    lat = Lattice((1, len(vs), nx), dx, dt, 'sg', ndim=1)
    lat.set(field(0.0), field(-dt))
    T = 200.0
    every = 5
    ts, samples = [], []
    E0 = [lat.energy()]  # total for all rows
    nsteps = int(round(T / dt))
    rows_idx = cp.arange(len(vs))
    for k in range(nsteps):
        if k % every == 0:
            t = lat.t
            xc = np.array([((v * t + L / 2) % L) - L / 2 for v in vs])
            fi = (xc + L / 2) / dx
            i0 = np.floor(fi).astype(int) % nx
            fr = fi - np.floor(fi)
            a0 = lat.a[0, rows_idx, cp.asarray(i0)]
            a1 = lat.a[0, rows_idx, cp.asarray((i0 + 1) % nx)]
            samples.append(cp.asnumpy(a0 * (1 - cp.asarray(fr)) + a1 * cp.asarray(fr)))
            ts.append(t)
        lat.step()
    ts = np.array(ts); samples = np.array(samples)
    out = []
    for j, v in enumerate(vs):
        zc = crossing(ts, samples[:, j], 0.0)
        half = np.polyfit(np.arange(len(zc)), zc, 1)[0]
        P = 2 * half
        out.append(dict(v=v, gamma=g(v), period=P, period_pred=g(v) * TWO_PI / w,
                        n_half_periods=len(zc)))
    E1 = lat.energy()
    R['B_breathers'] = dict(omega=w, dx=dx, dt=dt, rows=out,
                            energy_drift=(E1 - E0[0]) / E0[0],
                            E_rest_pred=16 * s)
    print('B. SG breathers omega=0.5')
    for r in out:
        print('  v=%.2f  period=%.4f  predicted g*2pi/w=%.4f  (%d half periods)'
              % (r['v'], r['period'], r['period_pred'], r['n_half_periods']))
    print('  total energy drift over t=200: %.2e' % R['B_breathers']['energy_drift'])


# ---------------------------------------------------------------- C/D collisions
def collide(model, vs, T, dx=0.04, dt=0.02, N=3000, x0=8.0, report_times=()):
    L = N * dx
    x = -L / 2 + np.arange(N) * dx
    sp = sponge(x, L, 15.0, 0.5)
    damp = np.broadcast_to(sp, (1, len(vs), N)).copy()

    def field(t):
        rows = []
        for v in vs:
            G = g(v)
            if model == 'phi4':
                rows.append(np.tanh(G * (x + x0 - v * t) / math.sqrt(2))
                            - np.tanh(G * (x - x0 + v * t) / math.sqrt(2)) - 1)
            else:
                rows.append(4 * np.arctan(np.exp(G * (x + x0 - v * t)))
                            - 4 * np.arctan(np.exp(G * (x - x0 + v * t))))
        return np.array(rows)[None]

    lat = Lattice((1, len(vs), N), dx, dt, model, ndim=1, damp=damp)
    lat.set(field(0.0), field(-dt))
    lat.step()
    e = lat.energy_density()[0]
    E_init = cp.asnumpy(cp.sum(e, axis=1, dtype=cp.float64)) * dx
    inner = cp.asarray((np.abs(x) < 15)[None, :].astype(np.float32))
    res = {}
    nsteps = int(round(T / dt))
    marks = {int(round(tr / dt)): tr for tr in report_times}
    for k in range(1, nsteps + 1):
        lat.step()
        if k in marks or k == nsteps:
            e = lat.energy_density()[0]
            Ein = cp.asnumpy(cp.sum(e * inner, axis=1, dtype=cp.float64)) * dx
            res[marks.get(k, T)] = ((E_init - Ein) / E_init).tolist()
    return res, E_init, cp.asnumpy(lat.a[0]), x


def test_collisions():
    _, Ei, a, x = collide('sg', [0.3], T=1, report_times=())
    res_p4, Ei4, a4, _ = collide('phi4', [0.1], T=2000, report_times=(250, 1000))
    R['C_sg_collision'] = dict(v=0.3, E_init=Ei.tolist(), E_pred=2 * 8 * g(0.3))
    R['D_phi4_capture'] = dict(v=0.1, E_init=Ei4.tolist(), E_pred=2 * g(0.1) * 2 * math.sqrt(2) / 3,
                               radiated_fraction=res_p4,
                               workbook=dict(t250=0.11, t1000=0.25, t2000=0.29))
    # for SG, energy "outside |x|<15" late on includes the kinks themselves once they
    # pass through and fly apart, so report the energy that reached the sponge instead
    print('C. SG kink-antikink v=0.3:  initial E=%.4f (pred %.4f)' % (Ei[0], 16 * g(0.3)))
    print('D. phi4 v=0.1 radiated/escaped fraction:', {k: round(v[0], 3) for k, v in res_p4.items()})


def test_sg_radiation():
    """Energy absorbed by the sponge in an SG kink-antikink collision (should be ~0:
    sine-Gordon is integrable). Kinks start at +-8 and are stopped by reflection
    symmetry only if they never reach the sponge, so run a short time."""
    dx, dt, N, x0, v = 0.04, 0.02, 3000, 8.0, 0.3
    L = N * dx
    x = -L / 2 + np.arange(N) * dx
    sp = sponge(x, L, 15.0, 0.5)
    G = g(v)
    f = lambda t: (4 * np.arctan(np.exp(G * (x + x0 - v * t)))
                   - 4 * np.arctan(np.exp(G * (x - x0 + v * t))))[None, None]
    lat = Lattice((1, 1, N), dx, dt, 'sg', ndim=1, damp=sp[None, None])
    lat.set(f(0.0), f(-dt)); lat.step()
    E0 = lat.energy()
    T = 120.0   # collision at t~27; kinks reach the sponge (|x|=45) at t~150
    lat.step(int(T / dt))
    E1 = lat.energy()
    a = cp.asnumpy(lat.a[0, 0])
    c = crossing(x, np.abs(a), math.pi)   # kink centres sit where |phi| = pi
    R['C_sg_collision'].update(dict(energy_lost_to_sponge_by_t120=(E0 - E1) / E0,
                                    kink_positions_t120=c.tolist(),
                                    free_flight_positions_t120=[-(v * T - x0), v * T - x0],
                                    forward_shift_measured=float(np.mean(np.abs(c)) - (v * T - x0)),
                                    forward_shift_exact=2 * math.log(1 / v) / G))
    print('   SG energy absorbed by t=120: %.2e of total; kinks at %s (free flight +-%.2f); '
          'shift %.3f (exact 2 ln(1/v)/gamma = %.3f)'
          % ((E0 - E1) / E0, np.round(c, 2), v * T - x0, np.mean(np.abs(c)) - (v * T - x0), 2 * math.log(1 / v) / G))


# ---------------------------------------------------------------- E. phi^4 scan
def test_phi4_scan(v_lo=0.15, v_hi=0.30, dv=0.001, dx=0.02, T=300.0):
    vs = np.round(np.arange(v_lo, v_hi + dv / 2, dv), 6)
    dt = 0.5 * dx
    L = 120.0
    N = int(L / dx)
    x = -L / 2 + np.arange(N) * dx
    x0 = 8.0
    sp = sponge(x, L, 15.0, 0.5)
    damp = np.broadcast_to(sp, (1, len(vs), N)).copy()

    def field(t):
        G = 1 / np.sqrt(1 - vs ** 2)
        X = x[None, :]
        return (np.tanh(G[:, None] * (X + x0 - vs[:, None] * t) / math.sqrt(2))
                - np.tanh(G[:, None] * (X - x0 + vs[:, None] * t) / math.sqrt(2)) - 1)[None]

    lat = Lattice((1, len(vs), N), dx, dt, 'phi4', ndim=1, damp=damp)
    lat.set(field(0.0), field(-dt))
    i0 = N // 2
    every = 10
    centre = []
    nsteps = int(round(T / dt))
    k_mid = nsteps - int(round(50.0 / dt))
    for k in range(nsteps):
        if k % every == 0:
            centre.append(cp.asnumpy(lat.a[0, :, i0]))
        if k == k_mid:
            a_mid = cp.asnumpy(lat.a[0])
        lat.step()
    centre = np.array(centre)                  # (time, v)
    a = cp.asnumpy(lat.a[0])
    rows = []
    for j, v in enumerate(vs):
        s = centre[:, j]
        # escaped: the centre stays in the +1 vacuum for the last 100 time units and
        # the two walls are further apart than 50 time units earlier
        c1 = crossing(x, a[j], 0.0); c0 = crossing(x, a_mid[j], 0.0)
        c1 = c1[np.abs(c1) < L / 2 - 15]; c0 = c0[np.abs(c0) < L / 2 - 15]
        last = s[-int(100.0 / (every * dt)):]
        escaped = bool(np.all(last > 0.3) and len(c1) >= 2 and len(c0) >= 2
                       and np.min(np.abs(c1)) > np.min(np.abs(c0)) + 0.5)
        dips = int(np.sum((s[:-1] >= 0) & (s[1:] < 0)))
        rows.append(dict(v=float(v), escaped=escaped, bounces=dips))
    # critical speed: lowest v above which every run escapes
    esc = np.array([r['escaped'] for r in rows])
    above = np.where(~esc)[0]
    v_c = float(vs[above[-1] + 1]) if len(above) and above[-1] + 1 < len(vs) else None
    # windows: escaped runs below v_c
    windows, start = [], None
    for j, r in enumerate(rows):
        if v_c is not None and r['v'] >= v_c:
            break
        if r['escaped'] and start is None:
            start = r['v']
        if not r['escaped'] and start is not None:
            windows.append([start, rows[j - 1]['v'], rows[j - 1]['bounces']]); start = None
    R['E_phi4_scan'] = dict(dx=dx, dv=dv, v_c=v_c, windows=windows, rows=rows,
                            literature=dict(v_c=0.2598,
                                            source='Campbell, Schonfeld & Wingate, Physica D 9, 1 (1983); '
                                                   'Anninos, Oliveira & Matzner, PRD 44, 1147 (1991)'))
    print('E. phi4 scan: v_c = %s (literature 0.2598); windows (v_lo, v_hi, bounces): %s'
          % (v_c, windows))
    return rows


def plot(rows_scan):
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.6))
    A = R['A_kinks']['rows']
    G = [r['gamma'] for r in A]
    ax = axs[0]
    gg = np.linspace(1, 7.5, 100)
    ax.plot(gg, 8 * gg, color=ps.TEXT2, lw=1, ls='--', label='8γ (theory)')
    ax.plot(G, [r['E'] for r in A], 'o', color=ps.BLUE, label='measured energy')
    ax.plot(gg, 1 / gg * 8, color=ps.TEXT2, lw=1, ls=':')
    ax.plot(G, [8 * r['width'] for r in A], 's', color=ps.ORANGE, label='measured width × 8')
    ax.set_xlabel('γ'); ax.set_title('Kink: energy rises, width shrinks')
    ax.legend(fontsize=8)
    ax = axs[1]
    B = R['B_breathers']['rows']
    ax.plot([r['gamma'] for r in B], [r['period'] for r in B], 'o', color=ps.BLUE, label='measured period')
    gg = np.linspace(1, 2.4, 50)
    ax.plot(gg, gg * TWO_PI / 0.5, color=ps.TEXT2, lw=1, ls='--', label='γ·2π/ω (theory)')
    ax.set_xlabel('γ'); ax.set_ylabel('period (τ)'); ax.set_title('Breather clock slows by γ')
    ax.legend(fontsize=8)
    ax = axs[2]
    vs = [r['v'] for r in rows_scan]
    ax.scatter(vs, [r['bounces'] if r['escaped'] else 0 for r in rows_scan], s=10,
               c=[ps.BLUE if r['escaped'] else ps.ORANGE for r in rows_scan])
    ax.axvline(0.2598, color=ps.TEXT2, lw=1, ls='--')
    ax.text(0.2605, 2.6, 'literature\nv_c = 0.2598', fontsize=8, color=ps.TEXT2)
    ax.set_xlabel('collision speed v / c_s'); ax.set_ylabel('bounces before escape (0 = captured)')
    ax.set_title('φ⁴ kink–antikink: capture and windows')
    fig.savefig(os.path.join(OUT, 'validate_1d.png'))


if __name__ == '__main__':
    t0 = time.time()
    test_kinks()
    test_breathers()
    test_collisions()
    test_sg_radiation()
    rows = test_phi4_scan()
    plot(rows)
    R['wall_seconds'] = time.time() - t0
    with open(os.path.join(OUT, 'validate_1d.json'), 'w') as f:
        json.dump(R, f, indent=1, default=float)
    print('done in %.0f s' % R['wall_seconds'])
