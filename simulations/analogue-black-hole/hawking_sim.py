"""
Analogue black hole, part B: simulate a sonic horizon and measure its
Hawking spectrum, with and without a "grain" (dispersion).

Model (1+1 D, units c = 1, hbar = k_B = 1):
  Lagrangian  L = 1/2 (phi_t + v phi_x)^2 - 1/2 phi_x^2 - (1/(2 Lam^2)) phi_xx^2
  pi = phi_t + v phi_x
  phi_t = pi - v phi_x
  pi_t  = -(v pi)_x + phi_xx - phi_xxxx / Lam^2
  Comoving dispersion: Omega^2 = k^2 + k^4/Lam^2  (superluminal, like a
  Bose-Einstein condensate; grain length xi = 1/Lam).
  Flow v(x): fluid moves left. Subsonic plateau v = -1 + D between a black-hole
  horizon x_B (surface gravity kappa: v ~ -1 + kappa (x - x_B)) and a
  white-hole horizon x_W; supersonic v = -1 - D elsewhere (periodic ring).

Method (Unruh 1995; Corley & Jacobson 1996): build a late-time, positive-
norm outgoing packet of lab frequency omega in the subsonic region, evolve
it BACKWARD in time through the horizon, then split what arrives in the
supersonic region into positive- and negative-norm parts. The negative-
norm share is |beta(omega)|^2, the number of Hawking quanta per mode.
Thermal prediction: |beta|^2 = 1/(exp(omega/T) - 1), T = kappa/(2 pi).

Runs on CPU (numpy) or on an NVIDIA GPU if CuPy is installed
(pip install cupy-cuda12x). Many omegas run as one batch.

Usage: python hawking_sim.py [--quick] [--out results.json]
"""
import argparse, json, math, time
try:
    import cupy as xp
    GPU = True
except Exception:  # no CuPy / no GPU
    import numpy as xp
    GPU = False
import numpy as np


def asnp(a):
    return a.get() if GPU else np.asarray(a)


def make_grid(L, N):
    x = (xp.arange(N) - N // 2) * (L / N)
    k = 2 * math.pi * xp.fft.fftfreq(N, d=L / N)
    return x, k


def flow(x, kappa, D, xB, xW):
    s = kappa / D
    f = xp.tanh(s * (x - xB)) - xp.tanh(s * (x - xW)) - 1.0
    return -1.0 + D * f


def run_batch(omegas, kappa=1.0, Lam=10.0, D=0.5, L=819.2, N=8192,
              xB=0.0, xW=300.0, x0=150.0, sigma=25.0, dt=0.01, t_back=650.0):
    x, k = make_grid(L, N)
    v = flow(x, kappa, D, xB, xW)
    ik, k2, k4 = 1j * k, k ** 2, k ** 4
    # dealias / filter: keep |k| below 2/3 kmax
    kmax = float(xp.max(xp.abs(k)))
    filt = (xp.abs(k) < (2.0 / 3.0) * kmax).astype(float)

    om = xp.asarray(omegas, dtype=float)[:, None]
    # subsonic plateau: v = -1 + D; right-moving positive-norm branch:
    # omega = v k + Omega(k), solve for k0 by Newton
    vs = -1.0 + D
    k0 = om / (1.0 + vs)
    for _ in range(50):
        Om = xp.sqrt(k0 ** 2 + k0 ** 4 / Lam ** 2)
        dOm = (k0 + 2 * k0 ** 3 / Lam ** 2) / Om
        k0 = k0 - (vs * k0 + Om - om) / (vs + dOm)
    phi = xp.exp(-(x[None, :] - x0) ** 2 / (2 * sigma ** 2)) * xp.exp(1j * k0 * x[None, :])
    phik = xp.fft.fft(phi, axis=1)
    Omk = xp.sqrt(k2 + k4 / Lam ** 2)[None, :]
    phik = phik * (k[None, :] > 0)            # right-movers only
    pik = -1j * Omk * phik                     # positive comoving frequency
    phi = xp.fft.ifft(phik * filt, axis=1)
    pi = xp.fft.ifft(pik * filt, axis=1)
    dx = L / N

    def kg(ph, pp):
        return xp.real(1j * xp.sum(xp.conj(ph) * pp - xp.conj(pp) * ph, axis=1)) * dx

    n0 = kg(phi, pi)
    phi = phi / xp.sqrt(n0)[:, None]
    pi = pi / xp.sqrt(n0)[:, None]

    def rhs(ph, pp):
        phk = xp.fft.fft(ph, axis=1)
        ph_x = xp.fft.ifft(ik * phk * filt, axis=1)
        lap = xp.fft.ifft((-k2 - k4 / Lam ** 2) * phk * filt, axis=1)
        vpk = xp.fft.fft(v[None, :] * pp, axis=1)
        vp_x = xp.fft.ifft(ik * vpk * filt, axis=1)
        return pp - v[None, :] * ph_x, -vp_x + lap

    h = -dt                                    # backward in time
    nsteps = int(round(t_back / dt))
    for _ in range(nsteps):
        a1, b1 = rhs(phi, pi)
        a2, b2 = rhs(phi + 0.5 * h * a1, pi + 0.5 * h * b1)
        a3, b3 = rhs(phi + 0.5 * h * a2, pi + 0.5 * h * b2)
        a4, b4 = rhs(phi + h * a3, pi + h * b3)
        phi = phi + (h / 6) * (a1 + 2 * a2 + 2 * a3 + a4)
        pi = pi + (h / 6) * (b1 + 2 * b2 + 2 * b3 + b4)

    n_total = kg(phi, pi)
    # split field: supersonic window left of the black hole (x < xB - 20)
    vsup = -1.0 - D
    win = ((x < xB - 20.0) & (x > -L / 2 + 20.0)).astype(float)[None, :]
    # smooth edges
    phw, ppw = phi * win, pi * win
    phk = xp.fft.fft(phw, axis=1)
    # in a uniform region with velocity vsup: pi = -i Omega (a+ - a-), phi = a+ + a-
    # where Omega = omega - v k is the comoving frequency, sign gives norm
    ppk = xp.fft.fft(ppw, axis=1)
    Om = xp.where(Omk > 0, Omk, 1.0)
    ap = 0.5 * (phk + 1j * ppk / Om)
    am = 0.5 * (phk - 1j * ppk / Om)
    live = (Omk > 0).astype(float)
    Npos = xp.sum(live * 2 * Om * xp.abs(ap) ** 2, axis=1) * dx / N
    Nneg = xp.sum(live * 2 * Om * xp.abs(am) ** 2, axis=1) * dx / N
    # leftover in the subsonic region (reflected / not yet converted)
    sub = ((x > xB + 20.0) & (x < xW - 20.0)).astype(float)[None, :]
    n_sub = kg(phi * sub, pi * sub)
    return dict(omega=asnp(om[:, 0]).tolist(), beta2=asnp(Nneg).tolist(),
                alpha2=asnp(Npos).tolist(), norm_total=asnp(n_total).tolist(),
                norm_subsonic=asnp(n_sub).tolist())


def thermal(om, T):
    return 1.0 / (np.exp(om / T) - 1.0)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--lam', type=float, nargs='*', default=[10.0])
    ap.add_argument('--kappa', type=float, default=1.0)
    ap.add_argument('--out', default='hawking_results.json')
    ap.add_argument('--N', type=int, default=8192)
    ap.add_argument('--tback', type=float, default=450.0)
    a = ap.parse_args()
    omegas = [0.1, 0.2, 0.3, 0.45, 0.6, 0.8, 1.0]
    if a.quick:
        omegas = [0.2, 0.6]
    T = a.kappa / (2 * math.pi)
    results = []
    for lam in a.lam:
        t0 = time.time()
        r = run_batch(omegas, kappa=a.kappa, Lam=lam, N=a.N, t_back=a.tback)
        r.update(Lam=lam, kappa=a.kappa, T_pred=T, seconds=time.time() - t0, gpu=GPU)
        results.append(r)
        print(f'Lam={lam}  kappa={a.kappa}  T_pred={T:.4f}  ({r["seconds"]:.0f} s, GPU={GPU})')
        for o, b, al, n, ns in zip(r['omega'], r['beta2'], r['alpha2'], r['norm_total'], r['norm_subsonic']):
            print(f'  omega={o:5.2f}  |beta|^2={b:.4e}  thermal={thermal(o, T):.4e}  ratio={b/thermal(o,T):.3f}'
                  f'  |alpha|^2-|beta|^2={al-b:.4f}  norm={n:.5f}  left_subsonic={ns:.4f}')
    json.dump(results, open(a.out, 'w'), indent=1)
