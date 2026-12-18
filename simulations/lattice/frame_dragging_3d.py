"""Step 6: does the medium drag a gyroscope around a spinning body (frame dragging)?

Gravity Probe B measured that a gyroscope near the spinning Earth turns by
37.2 +- 7.2 milliarcseconds a year (GR: 39.2). Any medium model of gravity has
to reproduce that. This script tests two versions of the project's medium:

  * still scalar medium: gravity is only an index n(x) = 1 + 2 G * (energy nearby)
    (the "gravity as a medium" page, part 2 of the hypothesis)
  * flowing medium: the same index plus a swirl u(x) of the medium, set by the
    momentum of matter nearby with the coefficient that linear general
    relativity uses:  laplacian(u) = -16 pi G * (momentum density)

How (all on the GPU lattice, 192^3, grain 1/3 l, units c = 1):
 1. The spinning body is made of the medium's own field: a complex (two-field)
    Klein-Gordon wave held on a ring of radius 6 by a mass well, circulating
    with winding m = +6 (or -6). Its energy and angular momentum J are measured
    from the evolving field, then time-averaged.
 2. The medium's response (n, and u in the flowing version) is computed from
    those measured averages (isolated Poisson solves).
 3. A probe "gyroscope": a standing wave cos(3 theta) held on a second ring of
    radius 16 (well outside the body). Frame dragging turns its pattern at a
    rate Omega. In GR, Omega = 2 G J / r^3 (the Lense-Thirring frame rotation).
    The probe is evolved on the GPU in the medium:
        L = 1/2 n (phi_t + u.grad phi)^2 - 1/(2n) |grad phi|^2 - 1/2 n m^2(x) phi^2
    and the angle of its pattern is tracked.

Pass = the pattern turns at 2GJ/r^3 and reverses with the spin. Fail = it does
not turn. The cos(3 theta) pattern is used because the cubic grain itself splits
cos(4 theta) from sin(4 theta) (and 2 theta), which would fake a turn.

Run: python frame_dragging_3d.py     (about 25 min on an RTX 3060)
"""
import os, json, math, time, sys
import numpy as np
import cupy as cp
import scipy.fft as sfft
from lattice import gpu_name
import plotstyle as ps
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), 'results')
_args = [a for a in sys.argv[1:] if not a.startswith('--')]
N = int(_args[0]) if _args else 192
DX = float(_args[1]) if len(_args) > 1 else 1.0 / 3.0
TAG = '' if N == 192 else '_%d' % N
L = N * DX
DT = 0.1
M2_FAR, WELL, TUBE = 4.0, 2.5, 1.2          # mass^2 far away, well depth, well tube width
R_SRC, M_SRC = 6.0, 6                        # source ring radius and winding
R_PRB, L_PRB = 16.0, 3                       # probe ring radius and pattern number
T_SRC, T_PRB = 40.0, 400.0
U_TARGET = 0.01                              # swirl speed wanted at the probe ring (sets G)

ax = (cp.arange(N, dtype=cp.float32) - N / 2 + 0.5) * DX
Z, Y, X = cp.meshgrid(ax, ax, ax, indexing='ij')
RHO = cp.sqrt(X * X + Y * Y)
TH = cp.arctan2(Y, X)


def ring(R):
    return cp.exp(-((RHO - R) ** 2 + Z ** 2) / (2 * TUBE ** 2))


# ------------------------------------------------------------ finite differences
def d(f, axis):                      # central difference, periodic
    return (cp.roll(f, -1, axis) - cp.roll(f, 1, axis)) / (2 * DX)


def grad(f):                         # arrays are (z, y, x): x is axis 2
    return d(f, 2), d(f, 1), d(f, 0)


def lap(f):
    out = -6 * f
    for a in (0, 1, 2):
        out = out + cp.roll(f, 1, a) + cp.roll(f, -1, a)
    return out / DX ** 2


class Medium:
    def __init__(self, n=None, u=None):
        self.n = n
        self.u = u
        if n is not None:
            self.inv_n = 1.0 / n
            self.g_inv_n = grad(self.inv_n)

    def rhs(self, phi, pi, m2):
        if self.n is None:
            dphi = pi
            dpi = lap(phi) - m2 * phi
        else:
            gx, gy, gz = grad(phi)
            dphi = pi * self.inv_n
            dpi = (self.inv_n * lap(phi) + self.g_inv_n[0] * gx + self.g_inv_n[1] * gy
                   + self.g_inv_n[2] * gz - self.n * m2 * phi)
            if self.u is not None:
                ux, uy, uz = self.u
                dphi = dphi - (ux * gx + uy * gy + uz * gz)
                dpi = dpi - (d(ux * pi, 2) + d(uy * pi, 1) + d(uz * pi, 0))
        return dphi, dpi

    def rk4(self, phi, pi, m2, dt):
        k1 = self.rhs(phi, pi, m2)
        k2 = self.rhs(phi + 0.5 * dt * k1[0], pi + 0.5 * dt * k1[1], m2)
        k3 = self.rhs(phi + 0.5 * dt * k2[0], pi + 0.5 * dt * k2[1], m2)
        k4 = self.rhs(phi + dt * k3[0], pi + dt * k3[1], m2)
        return (phi + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
                pi + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))


# ------------------------------------------------------------ 1. the spinning body
def run_source(m):
    m2 = (M2_FAR - WELL * ring(R_SRC)).astype(cp.float32)
    g = ring(R_SRC)
    omega_guess = math.sqrt(M2_FAR - WELL + 1 / TUBE ** 2 + (m / R_SRC) ** 2)
    psi = (0.05 * g * cp.exp(1j * m * TH)).astype(cp.complex64)
    pi = (-1j * omega_guess * psi).astype(cp.complex64)
    med = Medium()
    e_avg = cp.zeros((N, N, N), cp.float32)
    p_avg = [cp.zeros((N, N, N), cp.float32) for _ in range(3)]
    nav = 0
    hist = []
    probe_pt = (N // 2, N // 2, N // 2 + int(round(R_SRC / DX)))
    phase = []
    for k in range(int(T_SRC / DT)):
        if k % 5 == 0:
            gx, gy, gz = grad(psi)
            e = 0.5 * (cp.abs(pi) ** 2 + cp.abs(gx) ** 2 + cp.abs(gy) ** 2 + cp.abs(gz) ** 2
                       + m2 * cp.abs(psi) ** 2)
            p = [-(cp.conj(pi) * gq).real for gq in (gx, gy, gz)]
            E = float(cp.sum(e, dtype=cp.float64)) * DX ** 3
            J = float(cp.sum(X * p[1] - Y * p[0], dtype=cp.float64)) * DX ** 3
            hist.append((k * DT, E, J))
            e_avg += e
            for i in range(3):
                p_avg[i] += p[i]
            nav += 1
            phase.append(complex(psi[probe_pt]))
        psi, pi = med.rk4(psi, pi, m2, DT)
    e_avg /= nav
    p_avg = [q / nav for q in p_avg]
    ph = np.unwrap(np.angle(np.array(phase)))
    omega = -np.polyfit(np.arange(len(ph)) * 5 * DT, ph, 1)[0]
    hist = np.array(hist)
    return dict(e=e_avg, p=p_avg, E=hist[:, 1].mean(), J=hist[:, 2].mean(),
                E_drift=(hist[-1, 1] - hist[0, 1]) / hist[0, 1],
                J_drift=(hist[-1, 2] - hist[0, 2]) / hist[0, 2], omega=omega)


# ------------------------------------------------------------ 2. medium response
def isolated_potential(src_gpu, coarsen=2):
    """phi(x) = sum src(x') dV / |x - x'| on an isolated (zero-padded) grid,
    solved on a 2x coarser grid and interpolated back."""
    s = cp.asnumpy(src_gpu.reshape(N // coarsen, coarsen, N // coarsen, coarsen,
                                   N // coarsen, coarsen).mean(axis=(1, 3, 5))).astype(np.float32)
    n = s.shape[0]
    h = DX * coarsen
    M = 2 * n
    i = np.fft.fftfreq(M, 1.0 / M).astype(np.float32) * h
    zz, yy, xx = np.meshgrid(i, i, i, indexing='ij')
    r = np.sqrt(xx ** 2 + yy ** 2 + zz ** 2)
    G = np.where(r > 0, 1.0 / np.maximum(r, 1e-9), 2.38 / h).astype(np.float32)
    big = np.zeros((M, M, M), np.float32)
    big[:n, :n, :n] = s
    out = sfft.irfftn(sfft.rfftn(big, workers=-1) * sfft.rfftn(G, workers=-1), s=(M, M, M), workers=-1)
    pot = out[:n, :n, :n] * h ** 3
    from cupyx.scipy.ndimage import zoom
    fine = zoom(cp.asarray(pot), coarsen, order=1)
    return fine.astype(cp.float32)


# ------------------------------------------------------------ 3. the gyroscope
def run_probe(med, label):
    m2 = (M2_FAR - WELL * ring(R_PRB)).astype(cp.float32)
    g = ring(R_PRB)
    phi = (g * cp.cos(L_PRB * TH)).astype(cp.complex64)
    pi = cp.zeros_like(phi)
    wc = (g * cp.cos(L_PRB * TH)).astype(cp.float32)
    ws = (g * cp.sin(L_PRB * TH)).astype(cp.float32)
    ts, ac, as_ = [], [], []
    t0 = time.time()
    for k in range(int(T_PRB / DT)):
        if k % 2 == 0:
            re = phi.real
            ac.append(cp.sum(re * wc, dtype=cp.float64)); as_.append(cp.sum(re * ws, dtype=cp.float64))
            ts.append(k * DT)
        phi, pi = med.rk4(phi, pi, m2, DT)
    ac = np.array([float(a) for a in cp.stack(ac).get()])
    as_ = np.array([float(a) for a in cp.stack(as_).get()])
    ts = np.array(ts)
    amp = np.hypot(ac, as_)
    ang = 0.5 * np.arctan2(2 * ac * as_, ac ** 2 - as_ ** 2)        # pattern angle x L, mod pi
    ok = amp > 0.5 * amp.max()
    ang_u = np.unwrap(2 * ang[ok]) / 2 / L_PRB                      # pattern angle (rad)
    Omega = np.polyfit(ts[ok], ang_u, 1)[0]
    print('  %-28s Omega = %+.4e rad/time   (%.0f s)' % (label, Omega, time.time() - t0))
    return dict(label=label, Omega=float(Omega), t=ts[ok][::10].tolist(), angle=ang_u[::10].tolist())


def main():
    R = {'gpu': gpu_name(), 'N': N, 'dx': DX, 'dt': DT, 'R_source': R_SRC, 'winding': M_SRC,
         'R_probe': R_PRB, 'probe_pattern': L_PRB}
    t0 = time.time()
    src = {}
    for m in (+M_SRC, -M_SRC):
        s = run_source(m)
        src[m] = s
        print('source m=%+d: E=%.5f  J=%+.5f  J/E=%+.4f  m/omega=%+.4f  E drift %.1e  J drift %.1e'
              % (m, s['E'], s['J'], s['J'] / s['E'], m / s['omega'], s['E_drift'], s['J_drift']))
    sp, sm = src[+M_SRC], src[-M_SRC]
    # does the energy (all a scalar medium can feel) know which way the body spins?
    e_mirror = cp.flip(sm['e'], axis=1)                               # reflect y -> -y
    diff_e = float(cp.max(cp.abs(sp['e'] - sm['e'])) / cp.max(sp['e']))
    diff_mirror = float(cp.max(cp.abs(sp['e'] - e_mirror)) / cp.max(sp['e']))
    p_flip = float(cp.max(cp.abs(sp['p'][0] + sm['p'][0])) / cp.max(cp.abs(sp['p'][0])))
    print('energy density, spin + vs spin -: max difference %.2e of peak (mirror: %.2e); '
          'momentum density reverses (sum/peak %.2e)' % (diff_e, diff_mirror, p_flip))
    R['source'] = {str(m): dict(E=s['E'], J=s['J'], omega=s['omega'], E_drift=s['E_drift'],
                                J_drift=s['J_drift']) for m, s in src.items()}
    R['energy_density_difference_spin_up_vs_down'] = diff_e
    # set G so the swirl at the probe ring is about U_TARGET
    J = sp['J']
    G = U_TARGET * R_PRB ** 2 / (2 * J)
    R['G_lattice'] = G
    pot_e = isolated_potential(sp['e'])
    n = (1 + 2 * G * pot_e).astype(cp.float32)
    u_plus = [(4 * G * isolated_potential(q)).astype(cp.float32) for q in sp['p']]
    u_minus = [(4 * G * isolated_potential(q)).astype(cp.float32) for q in sm['p']]
    # predictions on the probe ring, weighted by the probe's |phi|^2 n
    w = ring(R_PRB) ** 2 * n
    uphi = (-u_plus[0] * Y + u_plus[1] * X) / cp.maximum(RHO, 1e-6)
    Om_u = float(cp.sum(w * uphi / cp.maximum(RHO, 1e-6)) / cp.sum(w))
    r3 = (RHO ** 2 + Z ** 2) ** 1.5
    Om_LT = float(cp.sum(w * 2 * G * J / r3) / cp.sum(w))
    R['n_minus_1_at_probe'] = float(cp.sum(w * (n - 1)) / cp.sum(w))
    R['prediction'] = dict(swirl_on_probe_ring=Om_u, lense_thirring_2GJ_r3=Om_LT)
    print('G=%.3e  n-1 at probe %.3e  predicted Omega: swirl %.4e, Lense-Thirring 2GJ/r^3 %.4e'
          % (G, R['n_minus_1_at_probe'], Om_u, Om_LT))
    runs = [(Medium(), 'no gravity (control)'),
            (Medium(n=n), 'still scalar medium'),
            (Medium(n=n, u=u_plus), 'flowing medium, spin +'),
            (Medium(n=n, u=u_minus), 'flowing medium, spin -')]
    R['probes'] = [run_probe(med, lab) for med, lab in runs]
    for p in R['probes']:
        p['ratio_to_LT_point_formula'] = p['Omega'] / Om_LT
        p['ratio_to_GR_for_this_body'] = p['Omega'] / Om_u
    R['seconds'] = time.time() - t0
    with open(os.path.join(OUT, 'frame_dragging_3d%s.json' % TAG), 'w') as f:
        json.dump(R, f, indent=1)
    plot(R)


def plot(R):
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.4))
    ax = axs[0]
    cols = [ps.TEXT2, ps.VIOLET, ps.BLUE, ps.ORANGE]
    Om = R['prediction']['swirl_on_probe_ring']
    tt = np.linspace(0, 400, 50)
    ax.plot(tt, np.degrees(Om * tt), color=ps.TEXT2, lw=1, ls='--', label='linear GR for this body')
    ax.plot(tt, -np.degrees(Om * tt), color=ps.TEXT2, lw=1, ls='--')
    for p, c in zip(R['probes'], cols):
        ax.plot(p['t'], np.degrees(np.array(p['angle']) - p['angle'][0]), color=c, label=p['label'])
    ax.set_xlabel('time (τ)'); ax.set_ylabel('turn of the gyroscope pattern (degrees)')
    ax.set_title('Does the spinning body turn the gyroscope?'); ax.legend(fontsize=8)
    ax = axs[1]
    labels = ['no gravity\n(control)', 'still scalar\nmedium', 'flowing medium\nspin +', 'flowing medium\nspin −']
    vals = [p['Omega'] / Om for p in R['probes']]
    ax.bar(range(len(vals)), vals, color=cols, width=0.6)
    ax.axhline(1, color=ps.TEXT2, lw=1, ls='--'); ax.axhline(-1, color=ps.TEXT2, lw=1, ls='--')
    ax.axhline(0, color=ps.TEXT2, lw=0.8)
    for i, v in enumerate(vals):
        ax.text(i, v + (0.06 if v >= 0 else -0.16), '%.3f' % v, ha='center', fontsize=9, color=ps.TEXT)
    ax.set_xticks(range(len(vals))); ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(-1.35, 1.35)
    ax.set_ylabel('measured turn rate ÷ GR prediction')
    ax.set_title('Pass needs ±1   (GP-B measured 0.95 ± 0.18)')
    fig.savefig(os.path.join(OUT, 'frame_dragging_3d%s.png' % TAG))


if __name__ == '__main__':
    if sys.argv[-1] == '--plot-only':
        plot(json.load(open(os.path.join(OUT, 'frame_dragging_3d%s.json' % TAG))))
    else:
        main()
