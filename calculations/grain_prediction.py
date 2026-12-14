"""Grain-size prediction for the medium model: verification script.
Every number on the 'Grain-size prediction' page comes from here.
Conventions:
  Jacob-Piran / LHAASO 2402.06009 / Vasileiou 2013:  v = c[1 - s (n+1)/2 (E/E_QG,n)^n]
  Maccione et al 0902.1756:   E^2 = p^2 + m^2 + eta p^4 / M_Pl^2,  M_Pl = 1.22e19 GeV
  LHAASO 2106.12350:          E^2 - p^2 = +|alpha_2| p^4,  E_LIV2 = alpha_2^(-1/2)
"""
import numpy as np

def quad(f, a, b, n=20001):
    x = np.linspace(a, b, n); y = f(x)
    return np.trapezoid(y, x) if hasattr(np,'trapezoid') else np.trapz(y, x), 0

hbarc = 1.973269804e-16   # GeV*m
EPl   = 1.22e19           # GeV (Planck energy, sqrt(hbar c^5/G))
lPl   = hbarc/EPl         # m
Mpc   = 3.0857e22         # m
c     = 2.99792458e8

print(f"Planck length hbar c/E_Pl = {lPl:.4e} m")

# ---- 1. Lattice dispersion: exact vs expansion ----------------------------
# Discrete wave eq. on a simple cubic lattice of spacing l:
#   omega^2 = (4c^2/l^2) * sum_i sin^2(k_i l/2)
# small kl:  omega ~ ck [1 - (kl)^2 A/24],  group v ~ c[1 - (kl)^2 A/8],  A = sum n_i^4
def omega(kvec, l):
    return (2*c/l)*np.sqrt(np.sum(np.sin(kvec*l/2)**2))
l = 1.0
for name, n in [("axis",[1,0,0]),("face diag",[1,1,0]),("body diag",[1,1,1])]:
    n = np.array(n,float); n/=np.linalg.norm(n); A = np.sum(n**4)
    k = 0.01; dk = 1e-6
    vg = (omega(n*(k+dk),l)-omega(n*(k-dk),l))/(2*dk)
    print(f"{name:9s} A={A:.4f}  exact 1-vg/c={1-vg/c:.6e}  formula A(kl)^2/8={A*(k*l)**2/8:.6e}")

# ---- 2. Matching to the published conventions ------------------------------
# photon: (3/2)(E/E_QG2)^2 = A (E l/hbar c)^2 / 8  ->  E_QG2 = sqrt(12/A) hbar c / l
EQG2_LHAASO = 6e-8*EPl            # 2402.06009 abstract
EQG2_Fermi  = 1.3e11              # Vasileiou 2013, GRB 090510, subluminal
for A in (1, 1/3):
    print(f"A={A:.3f}: LHAASO GRB bound  l < {np.sqrt(12/A)*hbarc/EQG2_LHAASO:.3e} m ;"
          f" Fermi 090510 bound l < {np.sqrt(12/A)*hbarc/EQG2_Fermi:.3e} m")
print(f"LHAASO E_QG2 = {EQG2_LHAASO:.3e} GeV")

# matter (same grain): E^2 = p^2 + m^2 - (A/12) l^2 p^4/(hbar c)^2  -> eta = -(A/12)(l E_Pl/hbar c)^2
def eta_lattice(l, A=1): return (A/12)*(l/lPl)**2
for bound in (1e-6, 1e-3):
    for A in (1, 1/3):
        print(f"UHECR |eta|<{bound:g}, A={A:.3f}: l < {np.sqrt(12*bound/A)*lPl:.3e} m")
print(f"Planck-length cubic grain: |eta| = {eta_lattice(lPl):.4f} (A=1), {eta_lattice(lPl,1/3):.4f} (A=1/3)")

# superfluid (Bogoliubov) grain: omega^2 = c^2k^2(1 + (k xi)^2/2) -> alpha_2 = xi^2/(2 (hbar c)^2)
#   E_LIV2 = sqrt(2) hbar c / xi
for lab, ELIV in [("gamma->e+e-, J2032", 12.7e23*1e-9), ("gamma->3gamma, J2032", 2.21e25*1e-9)]:
    print(f"superfluid photon grain, {lab}: E_LIV2>{ELIV:.3e} GeV -> xi < {np.sqrt(2)*hbarc/ELIV:.3e} m")
print(f"superfluid universal (proton eta=+xi^2 E_Pl^2/2 < 1e-6): xi < {np.sqrt(2e-6)*lPl:.3e} m")

# ---- 3. Time delays -----------------------------------------------------
def D2(z, H0, Om):
    H = lambda zz: H0*np.sqrt(Om*(1+zz)**3 + 1-Om)
    val,_ = quad(lambda zz: (1+zz)**2/H(zz), 0, z)
    return val   # in units of 1/(H0 units)
H0_221 = 67.36*1e3/Mpc   # 1/s
D_221 = D2(0.151, H0_221, 0.315)
H0_090 = 73.8*1e3/Mpc
D_090 = D2(0.903, H0_090, 0.272)
print(f"D2(GRB221009A)= {D_221:.4e} s ;  D2(GRB090510)= {D_090:.4e} s")

def delay(l, Eh, El, D, A=1):
    # Delta t = A l^2 (Eh^2 - El^2)/(8 (hbar c)^2) * D2
    return A*l**2*(Eh**2-El**2)/(8*hbarc**2)*D

for l in (lPl, 1e-30, 1e-28, 5e-28, 9.4e-28):
    print(f"l={l:.3e} m: GRB221009A 5 TeV vs 0.3 TeV delay = {delay(l,5e3,0.3e3,D_221):.3e} s ;"
          f" 10 TeV dv/c = {(1e4*l/hbarc)**2/8:.3e} ; GRB090510 31 GeV = {delay(l,31,0.1,D_090):.3e} s")

# ---- 4. Why UHECR are so sensitive -----------------------------------------
E = 1e11  # GeV (1e20 eV)
for l in (lPl,):
    term = (1/12)*(E*l/hbarc)**2*E**2
    print(f"Proton at 1e20 eV: lattice term / m_p^2 = {term/0.938272**2:.3e}")

# ---- 5. Planck grain headline numbers ------------------------------------
k10 = 1e4/hbarc
print(f"10 TeV photon: k = {k10:.3e} 1/m, k*lPl = {k10*lPl:.3e}, dv/c = {(k10*lPl)**2/8:.3e}")
print(f"Delay at 10 TeV vs 0.3 TeV, GRB221009A, l=lPl: {delay(lPl,1e4,0.3e3,D_221):.3e} s ; A=1/3: {delay(lPl,1e4,0.3e3,D_221,1/3):.3e} s")
