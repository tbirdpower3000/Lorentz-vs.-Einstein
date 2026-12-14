"""Step 3: do moving "particles" contract by gamma on a grainy 3D medium?

A sine-Gordon domain wall (a kink stretched into a plane, the 3D version of the
workbook's ruler) is launched across a 3D lattice of grain a = 0.2 l, moving
along a lattice axis (1,0,0), a face diagonal (1,1,0) or the body diagonal
(1,1,1). The box holds a wall and an anti-wall moving the same way so the field
is periodic.

For each speed we measure, from the simulated field only:
  * the wall's thickness (2 / max slope, which is l/gamma for the exact wall)
  * its energy per unit area (8 gamma for the exact wall)
  * its speed, early and late (a drop means the grain makes it radiate)

The continuum says thickness*gamma = 1 and energy/(8 gamma) = 1 at every speed.
On the grain we expect that to hold while the wall is many grains thick and
to fail, differently in each direction, once l/gamma approaches a.

Run: python walls_3d.py [N]     (N = 256 default; writes results/walls_3d_N.json/.png)
"""
import sys, os, json, math, time
import numpy as np
import cupy as cp
from lattice import Lattice, gpu_name
import plotstyle as ps
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), 'results')
N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 256
A = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != '--plot-only' else 0.2
DT = 0.05
GAMMAS = [1.0, 1.5, 2.0, 3.0, 5.0, 8.0]
DIRS = {'axis (1,0,0)': (1, 0, 0), 'face diagonal (1,1,0)': (1, 1, 0),
        'body diagonal (1,1,1)': (1, 1, 1)}


def run(direction, gam, idx_cache):
    d = np.array(direction)
    nrm = math.sqrt((d ** 2).sum())
    h = A / nrm                         # distance between neighbouring lattice planes
    P = N * h                           # period of the box along the wall normal
    shape = (N, N, N) if direction[2] else ((1, N, N) if direction[1] else (1, 4, N))
    if direction == (1, 0, 0):
        shape = (4, 4, N)               # a planar wall along an axis is the same in every row
    if direction not in idx_cache:
        z, y, x = cp.indices(shape, dtype=cp.int32)
        idx_cache[direction] = ((d[0] * x + d[1] * y + d[2] * z) % N).ravel()
        del x, y, z
    plane = idx_cache[direction]
    counts = cp.bincount(plane, minlength=N).astype(cp.float64)
    v = math.sqrt(1 - 1 / gam ** 2)
    d1, d2 = P / 4, 3 * P / 4
    dist = plane.astype(cp.float32) * h

    def field(t):
        return (4 * cp.arctan(cp.exp(cp.clip(gam * (dist - d1 - v * t), -60, 60)))
                - 4 * cp.arctan(cp.exp(cp.clip(gam * (dist - d2 - v * t), -60, 60)))).reshape(shape)

    lat = Lattice(shape, A, DT, 'sg', ndim=3)
    lat.set(field(0.0), field(-DT))
    T = min((P / 4 - 3.0) / max(v, 1e-9), 20.0)
    nsteps = int(T / DT)
    s = np.arange(N) * h
    rows = []
    every = max(1, int(round(0.5 / DT)))
    for k in range(nsteps + 1):
        if k % every == 0 or k == nsteps:
            prof = cp.asnumpy(cp.bincount(plane, weights=lat.a.ravel(), minlength=N) / counts)
            e = lat.energy_density().ravel()
            eprof = cp.asnumpy(cp.bincount(plane, weights=e, minlength=N) / counts)
            half = s < P / 2
            pos = crossing(s[half], prof[half], math.pi)
            sigma = eprof[half].sum() * h
            rows.append((lat.t, pos[0] if len(pos) else np.nan, fit_width(s[half], prof[half]), sigma))
        if k < nsteps:
            lat.step()
    rows = np.array(rows)
    t, xpos, wid, sig = rows.T
    n = len(t)
    early = slice(1, max(3, n // 3)); late = slice(2 * n // 3, n)
    v_early = np.polyfit(t[early], xpos[early], 1)[0] if n > 4 else np.nan
    v_late = np.polyfit(t[late], xpos[late], 1)[0] if n > 4 else np.nan
    v_all = np.polyfit(t[1:], xpos[1:], 1)[0] if n > 4 else 0.0
    g_meas = 1 / math.sqrt(1 - min(abs(v_all), 0.999999) ** 2)
    return dict(gamma=gam, v=v, plane_spacing=h, T=T,
                speed_measured=float(v_all), gamma_measured=float(g_meas),
                width_gamma_measured=float(np.mean(wid[1:]) * g_meas),
                sigma_over_8gamma_measured=float(np.mean(sig[1:]) / (8 * g_meas)),
                width_gamma=float(np.mean(wid[1:]) * gam),
                width_gamma_end=float(wid[-1] * gam),
                sigma_over_8gamma=float(np.mean(sig[1:]) / (8 * gam)),
                speed_early=float(v_early), speed_late=float(v_late),
                width_over_grain=float(1 / gam / A))


def fit_width(s, f):
    """Thickness w from the exact kink shape: ln tan(phi/4) = (s - s0)/w, fitted
    over the points inside the wall (0.3 < phi < 2 pi - 0.3)."""
    m = (f > 0.3) & (f < 2 * math.pi - 0.3)
    if m.sum() < 2:
        return np.nan
    u = np.log(np.tan(f[m] / 4))
    slope = np.polyfit(s[m], u, 1)[0]
    return 1 / slope


def crossing(x, f, level):
    dd = f - level
    i = np.where(((dd[:-1] <= 0) & (dd[1:] > 0)) | ((dd[:-1] >= 0) & (dd[1:] < 0)))[0]
    return x[i] + (level - f[i]) * (x[i + 1] - x[i]) / (f[i + 1] - f[i])


def main():
    R = {'gpu': gpu_name(), 'N': N, 'grain_a': A, 'dt': DT, 'dirs': {}}
    cache = {}
    t0 = time.time()
    for name, d in DIRS.items():
        R['dirs'][name] = []
        for gam in GAMMAS:
            r = run(d, gam, cache)
            R['dirs'][name].append(r)
            print('%-22s g=%4.1f v=%.4f | w*g=%.4f E/8g=%.4f | moves at %.4f (g=%.3f): w*g=%.4f E/8g=%.4f | speed %.4f->%.4f'
                  % (name, gam, r['v'], r['width_gamma'], r['sigma_over_8gamma'], r['speed_measured'],
                     r['gamma_measured'], r['width_gamma_measured'], r['sigma_over_8gamma_measured'],
                     r['speed_early'], r['speed_late']))
    R['seconds'] = time.time() - t0
    with open(os.path.join(OUT, 'walls_3d_%d.json' % N if A == 0.2 else 'walls_3d_%d_a%g.json' % (N, A)), 'w') as f:
        json.dump(R, f, indent=1)
    plot(R)


def plot(R):
    cols = dict(zip(DIRS, [ps.BLUE, ps.ORANGE, ps.AQUA]))
    fig, axs = plt.subplots(1, 3, figsize=(14.5, 4.2))
    for name in DIRS:
        rows = R['dirs'][name]
        g = [r['gamma'] for r in rows]
        c = cols[name]
        axs[0].plot(g, [r['width_gamma'] for r in rows], 'o-', color=c, label=name)
        axs[0].plot(g, [r['width_gamma_measured'] for r in rows], 's--', color=c, ms=4, lw=1)
        axs[1].plot(g, [r['sigma_over_8gamma'] for r in rows], 'o-', color=c, label=name)
        axs[1].plot(g, [r['sigma_over_8gamma_measured'] for r in rows], 's--', color=c, ms=4, lw=1)
        axs[2].plot(g, [r['gamma_measured'] for r in rows], 'o-', color=c, label=name)
    gg = np.linspace(1, max(GAMMAS), 50)
    axs[2].plot(gg, gg, color=ps.TEXT2, lw=1, ls='--')
    axs[2].text(4.2, 4.8, 'no grain: moves as launched', fontsize=8, color=ps.TEXT2, rotation=33)
    for ax in axs[:2]:
        ax.axhline(1, color=ps.TEXT2, lw=1, ls='--')
    for ax in axs:
        ax.set_xlabel('launch γ   (wall is %.0f grains thick ÷ γ)' % (1 / R['grain_a']))
        ax.legend(fontsize=8, loc='best')
    axs[0].set_title('Thickness × γ   (continuum: 1)')
    axs[0].text(0.02, 0.02, 'solid: launch γ;  dashed: γ of the speed it really moves at',
                transform=axs[0].transAxes, fontsize=7.5, color=ps.TEXT2)
    axs[1].set_title('Energy per area ÷ 8γ   (continuum: 1)')
    axs[2].set_title('γ of the speed it really moves at')
    axs[2].set_ylabel('measured γ')
    fig.savefig(os.path.join(OUT, 'walls_3d_%d.png' % R['N'] if R['grain_a'] == 0.2 else 'walls_3d_%d_a%g.png' % (R['N'], R['grain_a'])))


if __name__ == '__main__':
    if sys.argv[-1] == '--plot-only':
        plot(json.load(open(os.path.join(OUT, 'walls_3d_%d.json' % N if A == 0.2 else 'walls_3d_%d_a%g.json' % (N, A)))))
    else:
        main()
