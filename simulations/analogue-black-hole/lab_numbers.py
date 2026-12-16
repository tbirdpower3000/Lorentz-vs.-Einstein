"""Analogue black hole, part C: lab and astrophysical numbers used on the page.
All SI. Run: python lab_numbers.py
"""
import math
hbar, kB, c, G = 1.054571817e-34, 1.380649e-23, 2.99792458e8, 6.67430e-11
Msun = 1.98847e30
K_per_kappa = hbar / (2 * math.pi * kB)
print(f'T_H/kappa = {K_per_kappa:.4e} K s')

# BEC (Munoz de Nova et al. 2019, 87Rb): predicted T_H = 0.35 nK
T_bec = 0.35e-9
kap_bec = T_bec / K_per_kappa
print(f'BEC: T=0.35 nK -> kappa = {kap_bec:.0f} 1/s; c_out=0.52 mm/s, v_out=0.23, c_in=0.31, v_in=0.90 mm/s')
m_rb = 86.909 * 1.66053907e-27
print(f'   0.12 m c_out^2 / k_B = {0.12*m_rb*(0.52e-3)**2/kB*1e9:.3f} nK (paper: T_H = 0.12 m c_out^2)')

# Water tank (Weinfurtner et al. 2011): q = 0.045 m^2/s, h = 0.194 m -> mean speed q/h
print(f'Water: q/h = {0.045/0.194:.3f} m/s; shallow-water speed sqrt(g h) = {math.sqrt(9.81*0.194):.3f} m/s (horizon is over the obstacle where h is smaller)')
for kap in [1.0, 4.0]:
    print(f'   kappa={kap} 1/s -> T = {kap*K_per_kappa:.2e} K')

# Solar-mass black hole: kappa (1/s) = c^3/(4GM)
for name, M in [('Sun-mass BH', Msun), ('Sgr A* (4.3e6 Msun)', 4.297e6 * Msun)]:
    kap = c ** 3 / (4 * G * M)
    print(f'{name}: kappa = {kap:.3e} 1/s, T_H = {kap*K_per_kappa:.3e} K')

# Propulsion corner: Hawking-powered "black hole drive" (Crane & Westmoreland 2009 idea)
# Photon-only Page-free estimate: P = hbar c^6 / (15360 pi G^2 M^2), lifetime = 5120 pi G^2 M^3 / (hbar c^4)
for M in [1e8, 1e9, 1e10]:
    P = hbar * c ** 6 / (15360 * math.pi * G ** 2 * M ** 2)
    tau = 5120 * math.pi * G ** 2 * M ** 3 / (hbar * c ** 4)
    T = hbar * c ** 3 / (8 * math.pi * G * M * kB)
    rs = 2 * G * M / c ** 2
    print(f'BH drive M={M:.0e} kg: r_s={rs:.2e} m, T={T:.2e} K (kT={kB*T/1.602176634e-10:.2f} GeV), P={P:.2e} W, '
          f'max thrust P/c={P/c:.2e} N, life={tau:.2e} s = {tau/3.156e7:.2e} yr')
# For comparison: photon rocket thrust per watt
print(f'photon rocket thrust per kW: {1e3/c*1e6:.2f} uN/kW')
