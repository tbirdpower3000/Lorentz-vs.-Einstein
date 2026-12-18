"""
Out-of-balance particles can send instant signals (Valentini 1991).

Two particles, each in its own harmonic trap (hbar = m = omega = 1), share
an entangled wave function
    psi0(x1, x2) = [phi0(x1) phi0(x2) + phi1(x1) phi1(x2)] / sqrt(2)
(energies 1 and 3, so psi changes in time and the particles move).
At t = 0 lab A chooses: (a) leave particle 1 alone, or (b) suddenly tighten particle 1's
trap (frequency 1 -> w1), acting on particle 1 only. Nothing acts on
particle 2. Lab B watches the spread of particle 2's positions.

Quantum theory (Born rule) says B's statistics cannot depend on A's
choice: no signalling. In pilot-wave theory that holds only in
equilibrium, rho = |psi|^2. Start B's ensemble out of equilibrium
(rho0 = |psi0|^2 squeezed by a factor s) and B's statistics shift the
moment A acts, whatever the distance: a signal along the preferred "now".

Wave function: split-step Fourier on a 2D grid. Particles: RK4 on the
guidance law v_k = Im(d_k psi / psi), velocities interpolated from the grid.
Usage: python signal_sim.py
"""
import json, math
import numpy as np
from scipy.ndimage import map_coordinates

L, n = 16.0, 256
x = (np.arange(n) - n // 2) * (L / n)
dx = L / n
k = 2 * np.pi * np.fft.fftfreq(n, d=dx)
X1, X2 = np.meshgrid(x, x, indexing='ij')
K1, K2 = np.meshgrid(k, k, indexing='ij')

phi0 = lambda q: np.pi ** -0.25 * np.exp(-q ** 2 / 2)
phi1 = lambda q: np.pi ** -0.25 * np.sqrt(2) * q * np.exp(-q ** 2 / 2)
psi0 = (phi0(X1) * phi0(X2) + phi1(X1) * phi1(X2)) / np.sqrt(2)


def evolve(w1, T, dt):
    V = 0.5 * (w1 ** 2 * X1 ** 2 + X2 ** 2)
    half = np.exp(-0.5j * dt * V)
    kin = np.exp(-0.5j * dt * (K1 ** 2 + K2 ** 2))
    psi = psi0.astype(complex)
    frames = [psi.copy()]
    for _ in range(int(round(T / dt))):
        psi = half * np.fft.ifft2(kin * np.fft.fft2(half * psi))
        frames.append(psi.copy())
    return frames


def grads(psi):
    f = np.fft.fft2(psi)
    return np.fft.ifft2(1j * K1 * f), np.fft.ifft2(1j * K2 * f)


def interp(F, q1, q2):
    i = (q1 - x[0]) / dx; j = (q2 - x[0]) / dx
    re = map_coordinates(F.real, [i, j], order=3, mode='nearest')
    im = map_coordinates(F.imag, [i, j], order=3, mode='nearest')
    return re + 1j * im


def velocity(psi, d1, d2, q1, q2):
    p = interp(psi, q1, q2) + 1e-30
    return np.imag(interp(d1, q1, q2) / p), np.imag(interp(d2, q1, q2) / p)


def sample(s, N, rng):
    """draw from |psi0(q/s)|^2 / s^2 by rejection"""
    out = []
    pmax = np.max(np.abs(psi0) ** 2) * 1.05
    while sum(len(o) for o in out) < N:
        q = rng.uniform(-6, 6, (4 * N, 2))
        u = q / s
        r = (phi0(u[:, 0]) * phi0(u[:, 1]) + phi1(u[:, 0]) * phi1(u[:, 1])) ** 2 / 2
        out.append(q[rng.uniform(0, pmax, 4 * N) < r])
    return np.concatenate(out)[:N]


def run_ensemble(frames, dt, q, sub=1):
    q1, q2 = q[:, 0].copy(), q[:, 1].copy()
    stats = [(float(np.mean(q2 ** 2)))]
    gr = [grads(f) for f in frames]
    for i in range(0, len(frames) - 2, 2):        # RK4 with step 2*dt using frames i, i+1, i+2
        h = 2 * dt
        f0, f1, f2 = frames[i], frames[i + 1], frames[i + 2]
        g0, g1, g2 = gr[i], gr[i + 1], gr[i + 2]
        a = velocity(f0, *g0, q1, q2)
        b = velocity(f1, *g1, q1 + h / 2 * a[0], q2 + h / 2 * a[1])
        c = velocity(f1, *g1, q1 + h / 2 * b[0], q2 + h / 2 * b[1])
        d = velocity(f2, *g2, q1 + h * c[0], q2 + h * c[1])
        q1 = q1 + h / 6 * (a[0] + 2 * b[0] + 2 * c[0] + d[0])
        q2 = q2 + h / 6 * (a[1] + 2 * b[1] + 2 * c[1] + d[1])
        stats.append(float(np.mean(q2 ** 2)))
    return np.array(stats)


if __name__ == '__main__':
    T, dt, w1, N = 3.0, 0.005, 2.0, 40000
    rng = np.random.default_rng(7)
    fa, fb = evolve(1.0, T, dt), evolve(w1, T, dt)
    # quantum prediction for <x2^2>: independent of A's choice
    qa = [float(np.sum(np.abs(f) ** 2 * X2 ** 2) * dx * dx) for f in fa[::2]]
    qb = [float(np.sum(np.abs(f) ** 2 * X2 ** 2) * dx * dx) for f in fb[::2]]
    out = dict(t=list(np.arange(len(qa)) * 2 * dt), quantum_a=qa, quantum_b=qb, w1=w1, N=N)
    for s in [1.0, 0.6]:
        q = sample(s, N, rng)
        sa = run_ensemble(fa, dt, q); sb = run_ensemble(fb, dt, q)
        out[f's{s}'] = dict(a=sa.tolist(), b=sb.tolist())
        d = sb - sa
        print(f's={s}: B spread <x2^2> A leaves trap {sa[-1]:.4f}, A tightens trap {sb[-1]:.4f}; '
              f'max |difference| over t<=T: {np.max(np.abs(d)):.5f} at t={np.argmax(np.abs(d))*2*dt:.2f}; '
              f'difference at t=0.5: {d[int(0.5/(2*dt))]:.5f}')
    print(f'quantum (Born) <x2^2>: max |a-b| = {max(abs(u-v) for u,v in zip(qa,qb)):.2e}  (no-signalling check)')
    json.dump(out, open('signal_results.json', 'w'))
