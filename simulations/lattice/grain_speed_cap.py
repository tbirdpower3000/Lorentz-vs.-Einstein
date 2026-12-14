"""The top speed of matter on a cubic grain (no GPU needed).

For a wave of mass m on a cubic lattice of spacing a (time continuous):
    omega^2 = m^2 + (4/a^2) sum_i sin^2(k_i a / 2)
The group speed d omega/dk rises with k, peaks, then falls. Its peak is the
fastest any wave packet (any "particle" made of this field) can go. The 3D runs
see exactly this cap (dispersion_3d.py, oscillon_clock_3d.py, walls_3d.py).

Result: 1 - v_max = m a / 2 along a lattice axis, m a / (2 sqrt 3) along a body
diagonal, for small m a. The peak is at momentum p* = sqrt(2 m / (sqrt(A) a))
with A = sum n_i^4 (1 on an axis, 1/3 on a body diagonal), i.e. at energy
about m c^2 * sqrt(2 / (sqrt(A) m a)).

Run: python grain_speed_cap.py
"""
import math
import numpy as np


def v_max(ma, d=(1, 0, 0)):
    n = np.array(d, float) / np.linalg.norm(d)
    k = np.linspace(1e-6, math.pi * math.sqrt(3), 400001)
    w = np.sqrt(ma ** 2 + 4 * np.sum(np.sin(np.outer(k, n) / 2) ** 2, 1))
    v = np.gradient(w, k)
    i = int(np.argmax(v))
    return v[i], k[i]


if __name__ == '__main__':
    print('  m a      1-vmax axis   (ma/2)      1-vmax diag   ma/(2 sqrt3)')
    for ma in (0.4, 0.2, 0.1, 0.05, 0.01, 0.001):
        va, _ = v_max(ma); vd, _ = v_max(ma, (1, 1, 1))
        print('  %-7g  %.4e    %.4e  %.4e    %.4e' % (ma, 1 - va, ma / 2, 1 - vd, ma / (2 * math.sqrt(3))))
    # real particles on a Planck-length grain (if matter feels the grain)
    hbarc_MeV_fm = 197.3269804
    lP = 1.616255e-35            # m
    for name, mc2 in (('electron', 0.51099895), ('proton', 938.27208816)):
        m_inv_m = mc2 / hbarc_MeV_fm * 1e15     # mc/hbar in 1/m
        ma = m_inv_m * lP
        deficit = ma / 2
        E_peak_eV = mc2 * 1e6 * math.sqrt(2 / ma)
        print('%s on a Planck grain: m a = %.3e, top speed 1 - %.2e c (axis), '
              'energy stops buying speed above about %.1e eV' % (name, ma, deficit, E_peak_eV))
