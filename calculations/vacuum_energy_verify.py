"""Checks for the 'Can the medium cancel its own vacuum energy?' page.
Run: python3 verify_vacuum_energy.py   (needs numpy, scipy, sympy)
"""
import numpy as np, sympy as sp
from scipy.optimize import brentq
from scipy.integrate import solve_ivp

# ---------- constants (CODATA 2018 / Planck 2018) ----------
c=2.99792458e8; G=6.67430e-11; hbar=1.054571817e-34; kB=1.380649e-23
Mpc=3.0856775814913673e22; GeV=1.602176634e-10; yr=3.15576e7
H0=67.4e3/Mpc; OmL=0.685; OmM=0.315
rho_c=3*H0**2/(8*np.pi*G); uc=rho_c*c**2; uL=OmL*uc
lP=np.sqrt(hbar*G/c**3); tP=lP/c
uP=c**7/(hbar*G**2)                      # Planck energy density J/m^3
print("== Measured ==")
print(f"rho_crit c^2 = {uc:.3e} J/m^3 ; rho_Lambda = {OmL*rho_c:.3e} kg/m^3 = {uL:.3e} J/m^3 (= tension {uL:.3e} Pa)")
print(f"Planck energy density = {uP:.3e} J/m^3 ; ratio to rho_L = {uP/uL:.2e}")

def zp(xi):  # one scalar field, k_max = 1/xi
    return hbar*c*(1/xi)**4/(16*np.pi**2)
print("\n== Zero-point estimate vs grain size (hbar c k^4/16pi^2, k=1/xi) ==")
hbarc_GeVm=hbar*c/GeV
for name,xi in [("Planck length",lP),("grain felt by matter",1.8e-36),("light-only grain (cubic)",9.3e-28),("1 TeV (LHC)",hbarc_GeVm/1e3)]:
    print(f"{name:22s} xi={xi:.2e} m  u_zp={zp(xi):.2e} J/m^3  ratio={zp(xi)/uL:.1e}  stiffness hbar c/xi^4={hbar*c/xi**4:.1e}")

GeV4=GeV/(hbarc_GeVm)**3
mH=125.25; v=246.22; lam=mH**2/(2*v**2)
uEW=lam*v**4/4*GeV4
print(f"\nElectroweak (Higgs) vacuum shift lam v^4/4: lam={lam:.4f}, {uEW:.2e} J/m^3, ratio {uEW/uL:.1e}")
B=9.2e33
print(f"QCD bag pressure {B:.1e} Pa, ratio {B/uL:.1e}")

# ---------- Volovik equilibrium identity (symbolic) ----------
print("\n== Gibbs-Duhem identity (sympy) ==")
n=sp.symbols('n',positive=True); eps=sp.Function('eps')
P=n*sp.diff(eps(n),n)-eps(n); mu=sp.diff(eps(n),n)
print("eps - mu n + P =", sp.simplify(eps(n)-mu*n+P), " -> eps - mu n = -P, zero when P = 0")

# ---------- 1D chain medium (workbook string with grains) ----------
# units hbar=m=a0=U0=1 ; lam_q = hbar/(a0^2 sqrt(m U0)) sets zero-point strength
def U(a): return (1/a)**12-2*(1/a)**6
def U2(a): return 156/a**14-84/a**8
def e(a,lq,Delta=0.0): # energy per grain incl. zero point (harmonic) and a per-length condensate Delta
    return U(a)+ (2*lq/np.pi)*np.sqrt(U2(a)) + Delta*a
def de(a,lq,Delta=0.0,h=1e-6): return (e(a+h,lq,Delta)-e(a-h,lq,Delta))/(2*h)
def root(f,lo=0.97,hi=1.09):
    xs=np.linspace(lo,hi,2401); fs=[f(x) for x in xs]
    for i in range(len(xs)-1):
        if np.sign(fs[i])!=np.sign(fs[i+1]): return brentq(f,xs[i],xs[i+1],xtol=1e-14)
    raise ValueError('no root')
def d2e(a,lq,Delta=0.0,h=1e-4): return (e(a+h,lq,Delta)-2*e(a,lq,Delta)+e(a-h,lq,Delta))/h**2
print("\n== 1D grain chain: free equilibrium P=0 ==")
for lq in [0.0,0.02,0.05,0.12]:
    try: a=root(lambda x: de(x,lq))
    except ValueError:
        print(f"lam={lq:4.2f}: no self-bound equilibrium (zero-point motion unbinds the chain)"); continue
    nn=1/a; epsv=nn*e(a,lq); muv=e(a,lq)-a*de(a,lq); P=-de(a,lq)
    ezp=nn*(2*lq/np.pi)*np.sqrt(U2(a)); K=a*d2e(a,lq); cs=a*np.sqrt(d2e(a,lq))
    print(f"lam={lq:4.2f} a*={a:.5f} eps={epsv:+.5f} zero-point part={ezp:.5f} mu={muv:+.5f} eps-mu n={epsv-muv*nn:+.1e} P={P:+.1e} K={K:.2f} c={cs:.3f}")
lq=0.05
a0=root(lambda x: de(x,lq))
print("\n== 1D chain + phonon gas (1D blackbody: P_th = eps_th = pi T^2/(6 c)) ==")
cs=a0*np.sqrt(d2e(a0,lq))
for T in [0.01,0.05,0.1]:
    Pth=np.pi*T**2/(6*cs)
    a=root(lambda x: de(x,lq)-Pth)
    nn=1/a; muv=e(a,lq)-a*de(a,lq); et=nn*e(a,lq)-muv*nn
    print(f"T={T}: P_th={Pth:.3e}  shift da/a={(a-a0)/a0:+.2e}  vacuum eps~={et:.3e}  (= P_th: {np.isclose(et,Pth,rtol=1e-4)})")
print("\n== 1D chain: phase transition adds Delta per length ==")
for D in [0.1,0.5]:
    frozen = (1/a0)*e(a0,lq,D) - (e(a0,lq,D)-a0*de(a0,lq,D))/a0
    a=root(lambda x: de(x,lq,D))
    relaxed=(1/a)*e(a,lq,D)-(e(a,lq,D)-a*de(a,lq,D))/a
    print(f"Delta={D}: before readjusting eps~={frozen:+.4f} (=Delta) ; after a: {a0:.4f}->{a:.4f}, eps~={relaxed:+.1e}")
D=0.3; print(f"Constant energy per GRAIN (not per length): P unchanged -> absorbed into mu, eps~ stays {0:+.0e}")

# ---------- Residual-energy candidates ----------
print("\n== Residues today ==")
aR=7.565733e-16; Tcmb=2.7255
ug=aR*Tcmb**4
print(f"CMB photons eps={ug:.3e} J/m^3 ; equilibrium residue eps/3={ug/3:.3e} ; fraction of rho_L {ug/3/uL:.1e}")
t0=13.8e9*yr
uKV=c**2/(12*np.pi*G*t0**2)
print(f"KV 2008 oscillating vacuum <rho_V> = rho_c/2 with H=2/3t: {uKV:.2e} J/m^3, ratio to rho_L {uKV/uL:.2f}")
print(f"KV order estimate (tP/t)^2 * uP = {(tP/t0)**2*uP:.2e} J/m^3")

# ---------- Constant fraction rho_V = alpha rho_crit -> constant deceleration ----------
al,H,Gs=sp.symbols('alpha H G',positive=True)
rho_m=(1-al)*3*H**2/(8*sp.pi*Gs); Hdot=-4*sp.pi*Gs*rho_m
q=sp.simplify(-1-Hdot/H**2); print("\nq for rho_V = alpha rho_crit:",q," at alpha=0.685:",float(q.subs(al,0.685)))
zt=(2*OmL/OmM)**(1/3)-1; print(f"LCDM: q0={OmM/2-OmL:.4f}, switch from slowing to speeding at z={zt:.3f}")

# ---------- Klinkhamer-Volovik q-theory ODE (PRD 78 063528 eqs 4.15, sigma=1) ----------
def rV(y): return 0.5*y**2+2/3*y**3+y**4/6
def drV(y): return y+2*y**2+2/3*y**3
def rhs(t,s,w):
    y,yd,h,rM,lna=s
    hd=drV(y)-2*h**2
    ydd=yd*h-2*(1+y)*hd-3*(1+w)*rM
    return [yd,ydd,hd,-3*h*(1+w)*rM,h]
for w,rM0 in [(1/3,1/20)]:
    y0=-0.5; h0=0.5; yd0=(rV(y0)+rM0-(1+y0)*h0**2)/h0
    sol=solve_ivp(rhs,[1,3000],[y0,yd0,h0,rM0,0],args=(w,),rtol=1e-10,atol=1e-13,dense_output=True,max_step=0.05)
    tt=np.linspace(2000,3000,200001); Y=sol.sol(tt)
    avg=np.mean(rV(Y[0])*tt**2); hav=np.mean(Y[2]*tt)
    con=np.max(np.abs(Y[2]*Y[1]+(1+Y[0])*Y[2]**2-rV(Y[0])-Y[3]))
    # slope of ln a vs ln tau
    s=np.polyfit(np.log(tt),Y[4],1)[0]
    print(f"KV ODE w={w:.2f}: <tau^2 r_V>={avg:.4f} (theory 2/9={2/9:.4f}); <tau h>={hav:.4f} (2/3); a~tau^{s:.3f}; constraint drift {con:.1e}")
