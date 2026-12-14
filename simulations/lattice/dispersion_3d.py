"""Step 2: measure the medium's dispersion (its "wave rule") on a 3D grain.

A 256^3 lattice is filled with tiny random ripples (amplitude 1e-4, so the
equation is linear) and left to ring. Every plane wave along a lattice axis
(1,0,0), a face diagonal (1,1,0) or the body diagonal (1,1,1) is pulled out
exactly by summing the field over planes of constant x, x+y or x+y+z, and its
frequency omega(k) is measured from the time series. Nothing is assumed about
omega(k): it is read off the simulation.

Two media:
  * massless ("light"): phi_tt = lap phi
  * massive ("matter"): sine-Gordon linearised, phi_tt = lap phi - phi  (mass 1)

Grain: the lattice spacing a = dx = 0.2 l, so the shortest wave is 2a = 0.4 l.
Time step dt = 0.02 (dt/a = 0.1) so the time grid adds little; its exact effect
is included in the "lattice theory" curve so the comparison is exact:

   (2/dt)^2 sin^2(omega dt/2) = m^2 + (4/a^2) sum_i sin^2(k_i a/2)

The speed circle: in the continuum every wave sits on v^2 + (1/gamma)^2 = 1 with
v = d omega/dk (group speed) and 1/gamma = m/omega. We measure both and see how
far the grain moves the points off the circle, and in which direction.

Run: python dispersion_3d.py [N]      (N = 256 default; writes results/dispersion_3d.*)
"""
import sys, os, json, math, time
import numpy as np
import cupy as cp
from scipy.optimize import minimize_scalar
from lattice import Lattice, gpu_name
import plotstyle as ps
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), 'results')
N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 256
A_GRAIN = 0.2          # lattice spacing in units of l
DT = 0.02
T = 200.0
EVERY = 5
DIRS = {'axis (1,0,0)': (1, 0, 0), 'face diagonal (1,1,0)': (1, 1, 0),
        'body diagonal (1,1,1)': (1, 1, 1)}


def run(model, mass):
    rng = cp.random.default_rng(1)
    lat = Lattice((N, N, N), A_GRAIN, DT, model)
    phi = (1e-4 * rng.standard_normal((N, N, N))).astype(cp.float32)
    lat.set(phi, phi)                          # zero initial velocity
    z, y, x = cp.indices((N, N, N), dtype=cp.int32)
    bins = {name: ((d[0] * x + d[1] * y + d[2] * z) % N).ravel()
            for name, d in DIRS.items()}
    del x, y, z
    series = {name: [] for name in DIRS}
    ts = []
    nsteps = int(round(T / DT))
    t0 = time.time()
    for k in range(nsteps):
        if k % EVERY == 0:
            a = lat.a.ravel()
            for name, b in bins.items():
                series[name].append(cp.asnumpy(cp.bincount(b, weights=a, minlength=N)))
            ts.append(lat.t)
        lat.step()
    cp.cuda.Device().synchronize()
    secs = time.time() - t0
    ts = np.array(ts)
    res = {}
    for name, d in DIRS.items():
        S = np.array(series[name])                       # (time, N)
        F = np.fft.fft(S, axis=1)                        # plane-wave amplitudes
        nlen = math.sqrt(sum(c * c for c in d))
        rows = []
        for n in range(1, N // 2):
            y = F[:, n].real
            w = measure_omega(ts, y)
            kvec = 2 * math.pi * n / (N * A_GRAIN) * np.array(d, float)
            rows.append((np.linalg.norm(kvec), w))
        res[name] = np.array(rows)
    return res, secs


def measure_omega(t, y):
    """Frequency of a single-frequency signal: windowed FFT peak, then a
    least-squares fit of A cos(wt) + B sin(wt)."""
    y = y - y.mean()
    win = np.hanning(len(y))
    pad = 16 * len(y)
    sp = np.abs(np.fft.rfft(y * win, pad))
    dts = t[1] - t[0]
    freqs = 2 * math.pi * np.fft.rfftfreq(pad, dts)
    i = int(np.argmax(sp[1:]) + 1)
    w0 = freqs[i]

    def resid(w):
        M = np.stack([np.cos(w * t), np.sin(w * t)], 1)
        c, *_ = np.linalg.lstsq(M, y, rcond=None)
        return np.sum((M @ c - y) ** 2)
    dw = freqs[1] - freqs[0]
    r = minimize_scalar(resid, bounds=(w0 - 2 * dw, w0 + 2 * dw), method='bounded',
                        options={'xatol': 1e-9})
    return r.x


def omega_theory(k, d, mass, dt=DT, a=A_GRAIN):
    d = np.array(d, float) / np.linalg.norm(d)
    s = mass ** 2 + (4 / a ** 2) * np.sum(np.sin(np.outer(k, d) * a / 2) ** 2, axis=1)
    return (2 / dt) * np.arcsin(np.clip(dt / 2 * np.sqrt(s), 0, 1)), np.sqrt(s)


def group_speed(k, w):
    return np.gradient(w, k)


def main():
    R = {'gpu': gpu_name(), 'N': N, 'grain_a': A_GRAIN, 'dt': DT, 'T': T, 'runs': {}}
    data = {}
    for label, model, mass in [('light', 'free', 0.0), ('matter', 'sg', 1.0)]:
        res, secs = run(model, mass)
        data[label] = res
        R['runs'][label] = {'seconds': secs, 'mass': mass, 'dirs': {}}
        for name, arr in res.items():
            k, w = arr[:, 0], arr[:, 1]
            wt_full, wt_space = omega_theory(k, DIRS[name], mass)
            vg = group_speed(k, w)
            entry = dict(k=k.tolist(), omega=w.tolist(), omega_lattice_theory=wt_full.tolist(),
                         omega_space_only=wt_space.tolist(),
                         omega_continuum=np.sqrt(mass ** 2 + k ** 2).tolist(),
                         max_rel_err_vs_lattice_theory=float(np.max(np.abs(w / wt_full - 1))),
                         group_speed=vg.tolist())
            if mass > 0:
                entry['circle_residual'] = (vg ** 2 + (mass / w) ** 2 - 1).tolist()
            R['runs'][label]['dirs'][name] = entry
            print('%-7s %-22s  max |omega/theory - 1| = %.2e   (%.0f s)'
                  % (label, name, entry['max_rel_err_vs_lattice_theory'], secs))
    # small-k check of the workbook formula 1 - v/c = A (ka)^2/8
    light = R['runs']['light']['dirs']
    checks = []
    for name, d in DIRS.items():
        n = np.array(d, float) / np.linalg.norm(d)
        A = float(np.sum(n ** 4))
        k = np.array(light[name]['k']); vg = np.array(light[name]['group_speed'])
        j = int(np.argmin(np.abs(k * A_GRAIN - 0.5)))     # k a ~ 0.5
        checks.append(dict(direction=name, A=A, ka=float(k[j] * A_GRAIN),
                           measured_1_minus_v=float(1 - vg[j]),
                           formula_A_ka2_over_8=float(A * (k[j] * A_GRAIN) ** 2 / 8)))
    R['small_k_check'] = checks
    for c in checks:
        print('light %-22s ka=%.3f  1-v measured %.4e   A(ka)^2/8 = %.4e'
              % (c['direction'], c['ka'], c['measured_1_minus_v'], c['formula_A_ka2_over_8']))
    with open(os.path.join(OUT, 'dispersion_3d.json'), 'w') as f:
        json.dump(R, f, indent=1)

    plot(R)


def plot(R):
    cols = dict(zip(DIRS, [ps.BLUE, ps.ORANGE, ps.AQUA]))
    fig, axs = plt.subplots(1, 3, figsize=(14.5, 4.4))
    ax = axs[0]
    for name in DIRS:
        e = R['runs']['light']['dirs'][name]
        k = np.array(e['k']) * A_GRAIN
        ax.plot(k[1:-1], e['group_speed'][1:-1], color=cols[name], label=name)
    ax.axhline(1, color=ps.TEXT2, lw=1, ls='--')
    ax.text(0.05, 1.015, 'smooth medium: v = c at every wavelength', fontsize=8, color=ps.TEXT2)
    ax.set_xlabel('wavenumber × grain size  (k a)'); ax.set_ylabel('group speed v / c')
    ax.set_title('A. Light on a grain: short waves lag')
    ax.set_ylim(0, 1.08); ax.legend(fontsize=8, loc='lower left')

    ax = axs[1]
    th = np.linspace(0, math.pi / 2, 200)
    ax.plot(np.sin(th), np.cos(th), color=ps.TEXT2, lw=1, ls='--')
    ax.text(0.03, 1.02, 'speed circle  v² + (1/γ)² = 1', fontsize=8, color=ps.TEXT2)
    for name in DIRS:
        e = R['runs']['matter']['dirs'][name]
        w = np.array(e['omega']); vg = np.array(e['group_speed'])
        ax.plot(vg[1:-1], 1.0 / w[1:-1], color=cols[name], label=name)
    ax.set_xlabel('speed through space  v / c'); ax.set_ylabel('clock rate  1/γ = m/ω')
    ax.set_aspect('equal'); ax.set_xlim(0, 1.05); ax.set_ylim(0, 1.08)
    ax.set_title('B. Matter waves (m a = 0.2) on the circle')
    ax.legend(fontsize=8, loc='lower left')

    ax = axs[2]
    for name in DIRS:
        e = R['runs']['matter']['dirs'][name]
        k = np.array(e['k']); ka = k * A_GRAIN
        res = np.abs(np.array(e['circle_residual']))
        sel = slice(2, -1, 3)
        ax.loglog(ka[sel], res[sel], 'o', ms=3.5, color=cols[name], label=name + ' (measured)')
        wt = np.array(e['omega_lattice_theory'])
        vth = np.gradient(wt, k)
        ax.loglog(ka[1:-1], np.abs(vth ** 2 + (1 / wt) ** 2 - 1)[1:-1], color=cols[name], lw=1)
    ax.set_xlabel('k a'); ax.set_ylabel('|v² + (1/γ)² − 1|')
    ax.set_title('C. Distance off the circle (lines: grain formula)')
    ax.legend(fontsize=7.5, loc='lower right')
    fig.savefig(os.path.join(OUT, 'dispersion_3d.png'))



if __name__ == '__main__':
    if sys.argv[-1] == '--plot-only':
        plot(json.load(open(os.path.join(OUT, 'dispersion_3d.json'))))
    else:
        main()
