"""Step 4: a 3D clock made of the medium, sent moving. Does it tick slower by gamma?

The workbook's clock is the 1D sine-Gordon breather. In 3D the closest thing is
an "oscillon": a ball of phi^4 field that throbs at a steady frequency just
below the medium's mass (omega < sqrt 2) and lasts thousands of ticks
(Bogolyubsky & Makhankov 1976; Gleiser 1994; Copeland, Gleiser & Mueller 1995).
It is not an exact solution, so this is a real test, not a formula check.

Method
 1. Grow an oscillon at rest with an accurate radial (1D) solver from a Gaussian
    bubble, wait until it settles, and keep its history phi0(r, t).
 2. Build the moving oscillon on the 3D lattice by the Lorentz transformation of
    that history (x' = gamma(x - vt), t' = gamma(t - vx)). This is the only place
    relativity enters: as an initial condition. Everything after is the lattice
    evolving by its own rule.
 3. Measure, in the lattice frame: the tick period at the oscillon's centre, its
    energy, and its shape (time-averaged second moments of the field).

Continuum predictions: period = gamma * rest period, energy = gamma * rest
energy, length along motion / length across = 1/gamma. The grain (a = dx)
should spoil these only when the contracted ball gets close to a few grains.

Run: python oscillon_clock_3d.py [N] [dx]     (defaults 256, 0.15)
"""
import sys, os, json, math, time
import numpy as np
import cupy as cp
from lattice import Lattice, gpu_name
import plotstyle as ps
import matplotlib.pyplot as plt
from dispersion_3d import measure_omega

OUT = os.path.join(os.path.dirname(__file__), 'results')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 256
DX = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != '--plot-only' else 0.15
DT = DX / 5
L = N * DX
VS = [0.0, 0.5, 0.8, 0.9, 0.95]
R0 = 3.0          # initial Gaussian bubble radius (units of l; vacuum mass sqrt 2)
T_REF = 800.0     # rest-frame age at which the moving copy is made
T_LAB = 100.0     # how long each 3D run lasts in the lattice frame


# ------------------------------------------------------------- 1. radial solver
def radial_history(dr=0.02, dt=0.01, rmax=150.0, t_end=1100.0, keep=(None, None), rkeep=32.0):
    """psi = phi + 1 (vacuum at 0). u = r psi obeys u_tt = u_rr - u (psi-1)(psi-2).
    Returns centre value psi(0,t) for all t and the table psi(r<rkeep, t) for t in keep."""
    r = np.arange(int(rmax / dr) + 1) * dr
    psi0 = 2 * np.exp(-r ** 2 / R0 ** 2)
    u = r * psi0
    damp = np.where(r > rmax - 50, 0.5 * ((r - (rmax - 50)) / 50) ** 2, 0.0)
    c = damp * dt / 2
    rs = r.copy(); rs[0] = 1.0
    ub = u.copy()               # zero initial velocity
    nr_keep = int(rkeep / dr) + 1
    k0 = int(round(keep[0] / dt)); k1 = int(round(keep[1] / dt))
    table = np.zeros((k1 - k0 + 1, nr_keep), np.float32)
    centre = np.zeros(int(t_end / dt) + 1)
    E_core = []
    lam = (dt / dr) ** 2
    for k in range(int(t_end / dt) + 1):
        psi = u / rs
        psi[0] = (4 * u[1] - u[2]) / (2 * dr)      # u ~ psi(0) r near r = 0
        centre[k] = psi[0]
        if k0 <= k <= k1:
            table[k - k0] = psi[:nr_keep]
        if k % 5000 == 0:
            E_core.append((k * dt, core_energy(r, psi, (u - ub) / dt / rs, dr)))
        lap = np.zeros_like(u)
        lap[1:-1] = u[2:] - 2 * u[1:-1] + u[:-2]
        F = -u * (psi - 1) * (psi - 2)
        new = (2 * u - (1 - c) * ub + lam * lap + dt * dt * F) / (1 + c)
        new[0] = 0.0; new[-1] = 0.0
        ub, u = u, new
    return r[:nr_keep], table, centre, dt, E_core


def core_energy(r, psi, psit, dr, rcut=10.0):
    m = r < rcut
    psir = np.gradient(psi, dr)
    phi = psi - 1
    e = 0.5 * psit ** 2 + 0.5 * psir ** 2 + 0.25 * (phi ** 2 - 1) ** 2
    return float(np.sum(4 * np.pi * r[m] ** 2 * e[m]) * dr)


# ------------------------------------------------------------- 2. 3D runs
def boosted_field(table_gpu, r_tab, t0_tab, dt_tab, v, t_lab, coords):
    X, Y, Z = coords
    g = 1 / math.sqrt(1 - v * v)
    xp = g * (X - v * t_lab)
    tp = T_REF + g * (t_lab - v * X)
    rp = cp.sqrt(xp * xp + Y * Y + Z * Z)
    dr = float(r_tab[1] - r_tab[0])
    fr = rp / dr
    ir = cp.clip(cp.floor(fr).astype(cp.int32), 0, len(r_tab) - 2)
    wr = cp.clip(fr - ir, 0, 1)
    ft = (tp - t0_tab) / dt_tab
    it = cp.clip(cp.floor(ft).astype(cp.int32), 0, table_gpu.shape[0] - 2)
    wt = cp.clip(ft - it, 0, 1)
    nr = table_gpu.shape[1]
    T = table_gpu.ravel()
    i00 = it * nr + ir
    val = ((1 - wt) * ((1 - wr) * T[i00] + wr * T[i00 + 1])
           + wt * ((1 - wr) * T[i00 + nr] + wr * T[i00 + nr + 1]))
    val = cp.where(rp >= r_tab[-1], 0.0, val)
    return (val - 1.0).astype(cp.float32)        # phi = psi - 1


def run3d(v, table_gpu, r_tab, t0_tab, dt_tab):
    ax = (cp.arange(N, dtype=cp.float32) - N / 2) * DX
    lat = Lattice((N, N, N), DX, DT, 'phi4')
    slab = 32
    for z0 in range(0, N, slab):           # build the moving clock slab by slab (saves memory)
        Z, Y, X = cp.meshgrid(ax[z0:z0 + slab], ax, ax, indexing='ij')
        lat.a[z0:z0 + slab] = boosted_field(table_gpu, r_tab, t0_tab, dt_tab, v, 0.0, (X, Y, Z))
        lat.b[z0:z0 + slab] = boosted_field(table_gpu, r_tab, t0_tab, dt_tab, v, -DT, (X, Y, Z))
    del Z, Y, X
    lat.step()
    E0 = lat.energy()
    # tracking: find the clock's centre from the field itself every step
    nsteps = int(T_LAB / DT)
    ts, centre, xcs = [], [], []
    m_xx = m_yy = m_zz = 0.0; nmom = 0
    every_m = max(1, int(round(0.5 / DT)))
    i_mid = N // 2
    W = 6.0                                    # same window along and across
    ax64 = ax.astype(cp.float64)
    xc_guess = 0.0
    for k in range(nsteps):
        t = lat.t
        # centre of the lump along x: psi^2 summed over a tube |y|,|z| < W
        tube = lat.a[i_mid - int(W / DX):i_mid + int(W / DX), i_mid - int(W / DX):i_mid + int(W / DX)]
        wx = cp.sum((tube + 1.0) ** 2, axis=(0, 1), dtype=cp.float64)
        dxp = ((ax64 - xc_guess + L / 2) % L) - L / 2
        win = (cp.abs(dxp) < W).astype(cp.float64)
        shift = float(cp.sum(wx * win * dxp) / cp.sum(wx * win))
        xc = ((xc_guess + shift + L / 2) % L) - L / 2
        xc_guess = ((xc + v * DT + L / 2) % L) - L / 2
        fi = xc / DX + N / 2
        i0 = int(math.floor(fi)) % N; w = fi - math.floor(fi)
        val = (1 - w) * lat.a[i_mid, i_mid, i0] + w * lat.a[i_mid, i_mid, (i0 + 1) % N]
        centre.append(val); ts.append(t); xcs.append(xc)
        if k % every_m == 0 and t > 5:
            psi2 = (lat.a + 1.0) ** 2
            dxw = ((ax64 - xc + L / 2) % L) - L / 2
            mx = (cp.abs(dxw) < W); my = (cp.abs(ax64) < W)
            sub = psi2[my][:, my][:, :, mx].astype(cp.float64)   # window |x-xc|,|y|,|z| < W
            tot = cp.sum(sub)
            m_xx += float(cp.sum(cp.sum(sub, axis=(0, 1)) * dxw[mx] ** 2) / tot)
            m_yy += float(cp.sum(cp.sum(sub, axis=(0, 2)) * ax64[my] ** 2) / tot)
            m_zz += float(cp.sum(cp.sum(sub, axis=(1, 2)) * ax64[my] ** 2) / tot)
            nmom += 1
        lat.step()
    E1 = lat.energy()
    centre = np.array([float(c) for c in cp.stack(centre).get()])
    ts = np.array(ts)
    # tick frequency at the centre: skip the first 5 time units (settling)
    sel = ts > 5
    w_lab = measure_omega(ts[sel], centre[sel])
    xu = np.unwrap(np.array(xcs) * 2 * math.pi / L) * L / (2 * math.pi)
    v_meas = np.polyfit(ts[sel], xu[sel], 1)[0]
    return dict(v=v, gamma=1 / math.sqrt(1 - v * v), E_start=E0, E_end=E1, speed_measured=v_meas,
                omega_lab=w_lab, period_lab=2 * math.pi / w_lab,
                sx=math.sqrt(m_xx / nmom), sy=math.sqrt(m_yy / nmom), sz=math.sqrt(m_zz / nmom),
                centre_series=centre[::10].tolist(), t_series=ts[::10].tolist())


def main():
    t0 = time.time()
    win = (T_REF - 60.0, T_REF + 60.0)
    r_tab, table, centre, dt_rad, Ecore = radial_history(keep=win)
    print('radial solve: %.0f s; core energy history (t, E):' % (time.time() - t0),
          [(round(a), round(b, 3)) for a, b in Ecore])
    # rest frequency in the window of proper time each moving clock lives through
    tr = np.arange(len(centre)) * dt_rad
    rest = {}
    for v in VS:
        g = 1 / math.sqrt(1 - v * v)
        sel = (tr > T_REF + 5 / g) & (tr < T_REF + T_LAB / g)
        rest[v] = measure_omega(tr[sel], centre[sel])
    table_gpu = cp.asarray(table)
    R = {'gpu': gpu_name(), 'N': N, 'dx': DX, 'dt': DT, 'box': L, 'R0': R0, 'T_ref': T_REF,
         'T_lab': T_LAB, 'radial_core_energy': Ecore, 'runs': []}
    for v in VS:
        t1 = time.time()
        r = run3d(v, table_gpu, r_tab, win[0], dt_rad)
        r['omega_rest_radial_same_proper_time'] = rest[v]
        r['seconds'] = time.time() - t1
        R['runs'].append(r)
    base = R['runs'][0]
    for r in R['runs']:
        g = r['gamma']
        r['period_ratio'] = r['period_lab'] / base['period_lab']
        # compare with the rest clock over the same stretch of its own life
        r['period_ratio_drift_corrected'] = (r['period_lab'] / (2 * math.pi / r['omega_rest_radial_same_proper_time'])) \
            / (base['period_lab'] / (2 * math.pi / base['omega_rest_radial_same_proper_time']))
        r['energy_ratio'] = r['E_start'] / base['E_start']
        r['shape_ratio'] = r['sx'] / (0.5 * (r['sy'] + r['sz']))
        r['gamma_measured'] = 1 / math.sqrt(1 - r['speed_measured'] ** 2)
        print('speed measured %.4f  gamma of that speed %.4f' % (r['speed_measured'], r['gamma_measured']))
        print('v=%.2f gamma=%.4f | period ratio %.4f (drift-corrected %.4f) | energy ratio %.4f | '
              'length along/across %.4f (1/gamma %.4f) | energy drift %.1e | %.0f s'
              % (r['v'], g, r['period_ratio'], r['period_ratio_drift_corrected'], r['energy_ratio'],
                 r['shape_ratio'], 1 / g, (r['E_end'] - r['E_start']) / r['E_start'], r['seconds']))
    with open(os.path.join(OUT, 'oscillon_clock_%d.json' % N), 'w') as f:
        json.dump(R, f, indent=1, default=float)
    plot(R)


def plot(R):
    fig, axs = plt.subplots(1, 3, figsize=(14.5, 4.2))
    runs = R['runs']
    gl = np.array([r['gamma'] for r in runs])
    gm = np.array([r['gamma_measured'] for r in runs])
    gg = np.linspace(1, gl.max() * 1.05, 50)
    ax = axs[0]
    ax.plot(gg, gg, color=ps.TEXT2, lw=1, ls='--', label='equal')
    ax.plot(gm, [r['period_ratio_drift_corrected'] for r in runs], 'o', color=ps.BLUE,
            label='tick period ÷ rest tick, vs γ of measured speed')
    ax.plot(gl, [r['energy_ratio'] for r in runs], 's', color=ps.ORANGE,
            label='energy ÷ rest energy, vs launch γ')
    ax.set_xlabel('γ'); ax.set_title('Moving 3D clock: ticks slow by γ'); ax.legend(fontsize=7.5)
    ax = axs[1]
    ax.plot(gg, 1 / gg, color=ps.TEXT2, lw=1, ls='--', label='1/γ')
    ax.plot(gm, [r['shape_ratio'] for r in runs], 'o', color=ps.AQUA, label='length along ÷ across')
    ax.set_xlabel('γ of measured speed'); ax.set_title('…and flattens along its motion'); ax.legend(fontsize=8)
    ax = axs[2]
    vl = [r['v'] for r in runs]
    ax.plot([0, 1], [0, 1], color=ps.TEXT2, lw=1, ls='--', label='no grain')
    ax.plot(vl, [r['speed_measured'] for r in runs], 'o-', color=ps.VIOLET, label='grain a = %.3f l' % R['dx'])
    ax.set_xlabel('launch speed v / c'); ax.set_ylabel('measured speed v / c')
    ax.set_title('The grain caps how fast the clock can go'); ax.legend(fontsize=8)
    fig.savefig(os.path.join(OUT, 'oscillon_clock_%d.png' % R['N']))


if __name__ == '__main__':
    if sys.argv[-1] == '--plot-only':
        plot(json.load(open(os.path.join(OUT, 'oscillon_clock_%d.json' % N))))
    else:
        main()
