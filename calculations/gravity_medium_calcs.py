import mpmath as mp, math
mp.mp.dps=40
c=299792458.0; C2=c*c; GMS=1.32712440018e20; GME=3.986004418e14; AU=1.495978707e11; RS=6.957e8
YR=3.15576e7; ARC=180/math.pi*3600; UAS=ARC*1e6; day=86400e6
print("== GPS (static ground clock at 6371 km, circular orbit r=26561.75 km)")
r1=6.371e6; r2=2.656175e7; v2=math.sqrt(GME/r2)
u1=GME/(C2*r1); u2=GME/(C2*r2)
grav=math.expm1(u1-u2)*day
# exact GR in Schwarzschild coords for comparison (treat r as isotropic radius -> GR iso)
lnrate_med=lambda u,v:-u+0.5*math.log1p(-v*v/C2)
lnrate_gr=lambda u,v:math.log1p(-u/2)-math.log1p(u/2)+0.5*math.log1p(-v*v/C2)
netM=math.expm1(lnrate_med(u2,v2)-lnrate_med(u1,0))*day
netG=math.expm1(lnrate_gr(u2,v2)-lnrate_gr(u1,0))*day
print(f"v2={v2:.2f} m/s grav={grav:.4f} speed={netM-grav:.4f} netMedium={netM:.4f} netGR={netG:.4f} diff={netM-netG:.2e} us/day")
v1=465.1
print(f"with v1=465.1 m/s at 6371 km: net={math.expm1(lnrate_med(u2,v2)-lnrate_med(u1,v1))*day:.4f}")
W0=62636856.0
sat=(GME/r2+0.5*v2*v2)/C2*day
print(f"geoid W0 ground term={W0/C2*day:.3f}, satellite term={sat:.3f}, net={W0/C2*day-sat:.3f} us/day; design 4.465e-10*day={4.465e-10*day:.2f}")
print("== Pound-Rebka 22.5 m")
g=GME/r1**2; print(f"g={g:.4f} gh/c^2={g*22.5/C2:.4e}; exact potential diff={(GME/r1-GME/(r1+22.5))/C2:.4e}; per day={(GME/r1-GME/(r1+22.5))/C2*day:.4e} us")
print("== Mercury perihelion, a=0.387098 AU e=0.205630")
a=0.387098*AU; e=0.205630; P=2*math.pi*math.sqrt(a**3/GMS)
peri=6*math.pi*GMS/(C2*a*(1-e*e))*(100*YR/P)*ARC
for n,g_,b_ in [("Nordstrom",-1,0.5),("Linear K=1+2u",1,2),("Exponential",1,1),("GR",1,1)]:
    print(f"{n:15s} gamma={g_} beta={b_} factor={(2+2*g_-b_)/3:.4f} -> {peri*(2+2*g_-b_)/3:.3f} arcsec/century")
print("== Light bending, invariant impact parameter b, quadrature (M=1 units)")
def defl(n,b):
    r0=mp.findroot(lambda r:n(r)*r-b,b)
    f=lambda x: b/mp.sqrt((n(r0/x)*r0/x)**2-b**2)/x
    return 2*mp.quad(f,[0,0.5,0.99,1])-mp.pi
models={'exp':lambda r:mp.e**(2/r),'GR':lambda r:(1+1/(2*r))**3/(1-1/(2*r))}
coef={}
for k,n in models.items():
    for b in [mp.mpf(10)**5,mp.mpf(10)**6]:
        al=defl(n,b); c2=(al-4/b)*b*b
    coef[k]=float(c2/mp.pi); print(f"{k}: second-order coefficient -> {coef[k]:.6f} pi (b=1e6 M)")
mb=GMS/C2/RS
print(f"solar limb M/b={mb:.5e}; first order 4M/b={4*mb*ARC:.4f} arcsec")
print(f"second order: exp 4pi(M/b)^2={4*math.pi*mb**2*UAS:.3f} uas; GR 15pi/4={15*math.pi/4*mb**2*UAS:.3f} uas; difference={math.pi/4*mb**2*UAS:.3f} uas")
print("== Sgr A* shadow diameters")
MSUN=GMS
for lab,M,D in [("EHT Paper I nominal",4.0e6,8.15),("Keck prior",3.951e6,7.953),("VLTI/GRAVITY prior",4.297e6,8.277)]:
    thg=M*GMS/C2/(D*3.0856775814913673e19)*ARC*1e6
    print(f"{lab}: M={M:.3e} Msun D={D} kpc theta_g={thg:.3f} uas; GR shadow 2*3sqrt3*thg={2*3*math.sqrt(3)*thg:.2f} uas; exponential 2*2e*thg={2*2*math.e*thg:.2f} uas; ratio-1={2*math.e/(3*math.sqrt(3))-1:.4f}")
print("== Model difference (medium vs GR), matched isotropic coordinates, static clock vs infinity")
def diff(u):
    return float(-u - (mp.log(1-mp.mpf(u)/2)-mp.log(1+mp.mpf(u)/2)))
for lab,GM,R in [("Sun surface",GMS,6.957e8),("Sun surface (page R=695700 km)",GMS,6.957e8),("Sirius B 1.018 Msun 5840 km",1.018*GMS,5.84e6),("NS 1.4 Msun 12 km",1.4*GMS,1.2e4)]:
    u=GM/C2/R; d=diff(u)
    # per day relative to far clock: rates differ by d in log; difference in accumulated far-clock gain
    rm=math.exp(-u); rg=math.exp(math.log1p(-u/2)-math.log1p(u/2))
    print(f"{lab}: u={u:.5e} dln={d:.4e} (u^3/12={u**3/12:.4e}); per-day diff in far-clock gain={(1/rm-1/rg)*day:.3e} us; unmatched u^2 artifact={u*u*day:.4e} us/day")
print("== Scorecard checks: Shapiro, GP-B")
sb=1.6*RS; sr2=7.4*AU
print(f"Shapiro round trip={4*GMS/c**3*math.log(4*AU*sr2/sb**2)*1e6:.2f} us")
JE=5.86e33; rg_=6.378137e6+649e3; MAS=ARC*1e3; G=6.6743e-11
print(f"GP-B geodetic={1.5*GME**1.5/(C2*rg_**2.5)*YR*MAS:.1f} mas/yr; frame drag={G*JE/(2*C2*rg_**3)*YR*MAS:.2f} mas/yr")
print(f"Nordstrom geodetic factor (1+2g)/3=-1/3 -> {-1/3*1.5*GME**1.5/(C2*rg_**2.5)*YR*MAS:.0f}")
