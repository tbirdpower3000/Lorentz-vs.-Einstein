import sympy as sp
x,t,v,c,rho,T,V,w,X,Tt=sp.symbols('x t v c rho T V omega X Tt',real=True)
g=1/sp.sqrt(1-v**2/c**2)
phi=sp.Function('phi')
# Step 1: Euler-Lagrange
L=sp.Rational(1,2)*rho*sp.diff(phi(x,t),t)**2-sp.Rational(1,2)*T*sp.diff(phi(x,t),x)**2
from sympy.calculus.euler import euler_equations
print('S1 EL:',euler_equations(L,phi(x,t),[x,t]))
f=sp.Function('f');G=sp.Function('G')
cs=sp.sqrt(T/rho)
sol=f(x-cs*t)+G(x+cs*t)
print('S1 dAlembert residual:',sp.simplify(rho*sp.diff(sol,t,2)-T*sp.diff(sol,x,2)))
# Step 2: SG with dimensional constants
Lsg=L-V*(1-sp.cos(phi(x,t)))
print('S2 EL:',euler_equations(Lsg,phi(x,t),[x,t]))
l=sp.sqrt(T/V)
pos=sp.symbols('v',positive=True)
kink=4*sp.atan(sp.exp(g*(x-v*t)/l))
res=rho*sp.diff(kink,t,2)-T*sp.diff(kink,x,2)+V*sp.sin(kink)
import random
for _ in range(3):
    vals={rho:random.uniform(.5,2),T:random.uniform(.5,2),V:random.uniform(.5,2),x:random.uniform(-2,2),t:random.uniform(-2,2)}
    vals[c]=sp.sqrt(vals[T]/vals[rho]); vals[v]=0.7*vals[c]
    print('S2 moving kink residual:',sp.N(res.subs(vals)))
# energy of moving kink numerically: E = int 1/2 rho phi_t^2 + 1/2 T phi_x^2 + V(1-cos)
import mpmath as mp
for vv in [0,0.6,0.9]:
    r_,T_,V_=1.3,0.8,1.7; c_=mp.sqrt(T_/r_); vel=vv*c_; gm=1/mp.sqrt(1-vv**2); l_=mp.sqrt(T_/V_)
    th=lambda x: gm*x/l_
    # phi = 4 atan(e^th); phi_x = 2 gm/l sech(th); phi_t = -vel phi_x ; 1-cos = 2 sech^2(th)
    dens=lambda x: 0.5*r_*(vel*2*gm/l_*mp.sech(th(x)))**2+0.5*T_*(2*gm/l_*mp.sech(th(x)))**2+V_*2*mp.sech(th(x))**2
    E=mp.quad(dens,[-mp.inf,mp.inf]); E0=8*mp.sqrt(T_*V_)
    M0=E0/c_**2; P=mp.quad(lambda x: -r_*(-vel*2*gm/l_*mp.sech(th(x)))*(2*gm/l_*mp.sech(th(x))),[-mp.inf,mp.inf])
    print(f'S2 v={vv}c E={E} gamma*E0={gm*E0} P={P} gamma*M0*v={gm*M0*vel} E^2-P^2c^2-E0^2={E**2-(P*c_)**2-E0**2}')
# Lorentz invariance of SG (dimensionless c=1): phi(x,t)=F(gamma(x-vt),gamma(t-vx)) 
F=sp.Function('F'); gg=1/sp.sqrt(1-v**2)
xp=gg*(x-v*t); tp=gg*(t-v*x)
expr=F(xp,tp)
box=sp.diff(expr,t,2)-sp.diff(expr,x,2)
a,b=sp.symbols('a b')
boxp=(sp.Derivative(F(a,b),b,2)-sp.Derivative(F(a,b),a,2))
# compare: substitute
lhs=sp.simplify(box)
print('S2 Lorentz invariance of wave operator: residual =',sp.simplify(lhs - (sp.diff(F(xp,tp),tp,2) if False else lhs*0)) )
# simpler: test with concrete function
Fc=sp.sin(3*x)*sp.exp(-t**2)  # arbitrary
sub=lambda e: e.subs({x:xp,t:tp},simultaneous=True)
lhs=sp.diff(sub(Fc),t,2)-sp.diff(sub(Fc),x,2)
rhs=sub(sp.diff(Fc,t,2)-sp.diff(Fc,x,2))
print('S2 box invariant (test fn):',sp.simplify(lhs-rhs))
# Step 3 breather (dimensionless)
breather=lambda X,Tt: 4*sp.atan(sp.sqrt(1-w**2)/w*sp.sin(w*Tt)/sp.cosh(sp.sqrt(1-w**2)*X))
B=breather(x,t)
resB=sp.diff(B,t,2)-sp.diff(B,x,2)+sp.sin(B)
for ww in [0.3,0.7]:
    print('S3 breather residual:',[sp.N(resB.subs({w:ww,x:xx,t:tt})) for xx,tt in [(0.3,0.4),(-1.1,2.2)]])
Bm=breather(gg*(x-v*t),gg*(t-v*x))
resBm=sp.diff(Bm,t,2)-sp.diff(Bm,x,2)+sp.sin(Bm)
print('S3 moving breather residual:',sp.N(resBm.subs({w:0.5,v:0.6,x:0.2,t:0.9})))
# along center x=vt, internal phase w*t' with t'=t/gamma
print('S3 t prime at x=vt:',sp.simplify(gg*(t-v*v*t)*sp.sqrt(1-v**2)/t))
# breather energy 16 sqrt(1-w^2) (dimensionless E0=8)
ww=0.5
E=sp.N(sp.Integral(0,(x,0,1)))
import numpy as np
def Ebr(ww,tt=0.37):
    s=np.sqrt(1-ww**2)
    def ph(xx,t_): return 4*np.arctan(s/ww*np.sin(ww*t_)/np.cosh(s*xx))
    xs=np.linspace(-40,40,400001); h=1e-5;dx=xs[1]-xs[0]
    p=ph(xs,tt); pt=(ph(xs,tt+h)-ph(xs,tt-h))/(2*h); px=np.gradient(p,dx)
    return np.sum(0.5*pt**2+0.5*px**2+(1-np.cos(p)))*dx
print('S3 breather energy num vs 16sqrt(1-w^2):',Ebr(0.5),16*np.sqrt(0.75))
# Step 4: 3+1 effective metric: sqrt(-g) g^{mu nu} for g=Omega^2 diag(-c^2,1,1,1)
Om,cc=sp.symbols('Omega c',positive=True)
gm=sp.diag(-Om**2*cc**2,Om**2,Om**2,Om**2); gi=gm.inv(); sg=sp.sqrt(-gm.det())
print('S4 sqrt(-g)g^tt, g^xx:',sp.simplify(sg*gi[0,0]),sp.simplify(sg*gi[1,1]))
r_,T_=sp.symbols('rho T',positive=True)
print('S4 solve rho=Om^2/c, T=Om^2 c ->',sp.solve([sp.Eq(r_,Om**2/cc),sp.Eq(T_,Om**2*cc)],[Om,cc],dict=True))
# Impedance-matched rule: rho->n rho, T->T/n, V fixed
n=sp.symbols('n',positive=True)
rho0,T0,V0=sp.symbols('rho0 T0 V0',positive=True)
c_new=sp.sqrt((T0/n)/(n*rho0)); l_new=sp.sqrt((T0/n)/V0); tau_new=sp.sqrt(n*rho0/V0); E_new=8*sp.sqrt(T0/n*V0); Z=sp.sqrt(n*rho0*T0/n)
print('S4 c/c0, rod/rod0, tick/tick0, E/E0, Z:',sp.simplify(c_new/sp.sqrt(T0/rho0)),sp.simplify(l_new/sp.sqrt(T0/V0)),sp.simplify(tau_new/sp.sqrt(rho0/V0)),sp.simplify(E_new/(8*sp.sqrt(T0*V0))),sp.simplify(Z))
u=sp.symbols('u',positive=True)
print('S4 E_far with n=e^{2u}:',sp.series(sp.exp(-u),u,0,2))
# numbers
G_=6.674e-11;Ms=1.989e30;Rs=6.957e8;C=2.99792458e8
print('S4 Pound-Rebka gh/c^2 h=22.5:',9.81*22.5/C**2)
print('S4 sun deflection arcsec 4GM/bc^2:',4*G_*Ms/(Rs*C**2)*206264.806,' half:',2*G_*Ms/(Rs*C**2)*206264.806)
Me=5.972e24;Re=6.371e6
print('S4 GPS: grav ',G_*Me/C**2*(1/Re-1/26.56e6)*86400e6,'us/day')
# deflection from n = exp(2GM/rc^2) by integral of grad n
b,z=sp.symbols('b z',positive=True); k=sp.symbols('k',positive=True)
nn=1+2*k/sp.sqrt(b**2+z**2)
print('S4 deflection int d n/db dz:',sp.simplify(-sp.integrate(sp.diff(nn,b),(z,-sp.oo,sp.oo))))
# PG river metric Ricci flat
tt,r,th,ph,M=sp.symbols('t r theta phi M',positive=True)
vr=sp.sqrt(2*M/r)
coords=[tt,r,th,ph]
gpg=sp.zeros(4); gpg[0,0]=-(1-vr**2); gpg[0,1]=gpg[1,0]=vr; gpg[1,1]=1; gpg[2,2]=r**2; gpg[3,3]=r**2*sp.sin(th)**2
ginv=sp.simplify(gpg.inv())
Gam=[[[sp.simplify(sum(ginv[a_,d]*(sp.diff(gpg[d,b_],coords[c_])+sp.diff(gpg[d,c_],coords[b_])-sp.diff(gpg[b_,c_],coords[d])) for d in range(4))/2) for c_ in range(4)] for b_ in range(4)] for a_ in range(4)]
def Ric(b_,c_):
    return sp.simplify(sum(sp.diff(Gam[a_][b_][c_],coords[a_])-sp.diff(Gam[a_][b_][a_],coords[c_])+sum(Gam[a_][a_][d]*Gam[d][b_][c_]-Gam[a_][c_][d]*Gam[d][b_][a_] for d in range(4)) for a_ in range(4)))
print('S4 PG Ricci:',[Ric(i,j) for i in range(4) for j in range(i,4)])
# Step 5 dispersion
kk,a_,xi=sp.symbols('k a xi',positive=True)
om=2*c/a_*sp.sin(kk*a_/2)
print('S5 lattice v_g:',sp.simplify(sp.diff(om,kk)),' series:',sp.series(om,kk,0,4))
omB=c*kk*sp.sqrt(1+xi**2*kk**2)
print('S5 Bogoliubov v_g series:',sp.series(sp.diff(omB,kk),kk,0,3))
hbarc=1.97327e-7 # eV m
E=31e9; kv=E/hbarc
print('S5 k for 31 GeV:',kv,' xi bound (3/2 xi^2k^2<4e-18):',(4e-18/1.5)**0.5/kv)
print('S5 Planck length',1.616e-35)
# mass-spring chain equation -> wave equation check
# Step 6
E0,cc2,Phi=sp.symbols('E0 c Phi')
xx=sp.symbols('x'); P=sp.Function('Phi')(xx)
E=E0*sp.exp(P/cc2**2)  # E0/sqrt(n), n=exp(-2Phi/c^2)
print('S6 force:',sp.simplify(-sp.diff(E,xx)), ' weak-field:', sp.series(sp.exp(Phi/cc2**2),Phi,0,2))
G_=6.674e-11;C=2.99792458e8
print('S6 Earth self-energy uniform 3/5 GM/Rc^2:',0.6*G_*5.972e24/(6.371e6*C**2))
print('S6 proton quark fraction:',(2*2.16+4.67)/938.272)
for bet,gam in [(1,1),(2,1)]: print('S6 Nordtvedt eta',bet,gam,4*bet-gam-3)
Mns=1.4*1.989e30;u=G_*Mns/(12e3*C**2);import math
print('S6 NS u',u,'exp(-u)',math.exp(-u),'sqrt(1-2u)',math.sqrt(1-2*u))
mu0=1.25663706127e-6;eps0=8.8541878188e-12
print('mu0eps0 c:',1/math.sqrt(mu0*eps0),' Z0',math.sqrt(mu0/eps0),' 1kg E',1/(mu0*eps0))
print('Earth u',G_*5.972e24/(6.371e6*C**2),' Sun u',G_*1.989e30/(6.957e8*C**2))
print('Sun horizon r',2*G_*1.989e30/C**2)
import sympy as sp
# 7a index identity: (curl curl u)_i = d_i d_j u_j - d_j d_j u_i
x,y,z,t=sp.symbols('x y z t');X=[x,y,z]
u=[sp.Function(f'u{i}')(x,y,z,t) for i in range(3)]
def curl(F): return [sp.diff(F[2],y)-sp.diff(F[1],z),sp.diff(F[0],z)-sp.diff(F[2],x),sp.diff(F[1],x)-sp.diff(F[0],y)]
cc=curl(curl(u)); div=sum(sp.diff(u[i],X[i]) for i in range(3))
print('7a curlcurl identity:',[sp.simplify(cc[i]-(sp.diff(div,X[i])-sum(sp.diff(u[i],X[j],2) for j in range(3)))) for i in range(3)])
eps=sp.LeviCivita
print('7a eps eps identity holds:',all(sum(eps(i,j,k)*eps(i,m,n) for i in range(3))==(int(j==m)*int(k==n)-int(j==n)*int(k==m)) for j in range(3) for k in range(3) for m in range(3) for n in range(3)))
# 7b elastic waves: rho u_tt = (lam+2mu) grad div u - mu curl curl u
rho,lam,mu,k,w=sp.symbols('rho lambda mu k omega',positive=True)
for name,vec in [('long',[0,0,1]),('trans',[1,0,0])]:
    U=[a*sp.cos(k*z-w*t) for a in vec]
    d=sum(sp.diff(U[i],X[i]) for i in range(3)); c2=curl(curl(U))
    eq=[rho*sp.diff(U[i],t,2)-((lam+2*mu)*sp.diff(d,X[i])-mu*c2[i]) for i in range(3)]
    sol=sp.solve(eq[2] if name=='long' else eq[0],w)
    print('7b',name,'speed w/k =',[sp.simplify(s/k) for s in sol])
# strain tensor of pure rotation is zero
th=sp.symbols('theta');Ur=[-th*y,th*x,0]
strain=[[sp.Rational(1,2)*(sp.diff(Ur[j],X[i])+sp.diff(Ur[i],X[j])) for j in range(3)] for i in range(3)]
print('7b strain of rigid rotation:',strain)
# 7c MacCullagh: rho A_tt = -K curl curl A ; E=-A_t, B=curl A => eps dE/dt = (1/mu) curl B with eps=rho, 1/mu=K
K=sp.symbols('K',positive=True)
A=u; E=[-sp.diff(a,t) for a in A]; B=curl(A)
far=[sp.simplify(c+sp.diff(b,t)) for c,b in zip(curl(E),B)]
print('7c Faraday curlE+dB/dt:',far,' divB:',sp.simplify(sum(sp.diff(B[i],X[i]) for i in range(3))))
amp=[sp.simplify(rho*sp.diff(E[i],t) - K*curl(B)[i]) for i in range(3)]
eom=[rho*sp.diff(A[i],t,2)+K*curl(curl(A))[i] for i in range(3)]
print('7c Ampere residual = -(EOM):',[sp.simplify(amp[i]+eom[i]) for i in range(3)])
# 7d linearized gravity plane wave h_mn(t-z): Riemann depends only on combos
T,Z=sp.symbols('T Z');co=[t,x,y,z]
H=[[None]*4 for _ in range(4)]
for m in range(4):
    for n in range(m,4):
        H[m][n]=H[n][m]=sp.Function(f'h{m}{n}')(t-z)
def R(a,b,c,d):
    D=lambda f,i,j: sp.diff(f,co[i],co[j])
    return sp.Rational(1,2)*(D(H[a][d],b,c)+D(H[b][c],a,d)-D(H[a][c],b,d)-D(H[b][d],a,c))
eta=sp.diag(-1,1,1,1)
comps=set()
for a in range(4):
    for b in range(a+1,4):
        for c in range(4):
            for d in range(c+1,4):
                r=sp.simplify(R(a,b,c,d))
                if r!=0: comps.add(r)
print('7d distinct nonzero Riemann comps:',comps)
Ric=lambda b,d: sp.simplify(sum(eta[a,a]*R(a,b,a,d) for a in range(4)))
print('7d Ricci components nonzero:',{(b,d):Ric(b,d) for b in range(4) for d in range(b,4) if Ric(b,d)!=0})
# 7d GP-B frame dragging (polar orbit average): Omega = G I w /(2 c^2 a^3)
G=6.6743e-11;c=2.99792458e8;I=8.034e37;we=7.2921e-5;a=7027.4e3
Om=G*I*we/(2*c**2*a**3);mas=Om*3.15576e7*206264806.2
print('7d GP-B frame dragging mas/yr:',mas)
# geodetic check 3/2 (GM)^{3/2}/(c^2 a^{5/2})
GM=3.986004e14;geo=1.5*GM**1.5/(c**2*a**2.5)*3.15576e7*206264806.2
print('7d GP-B geodetic mas/yr:',geo)
import sympy as sp
# Step 7f: stiffness of the medium
K,G,rho,Y,nu=sp.symbols('K G rho Y nu',real=True)
lam=K-sp.Rational(2,3)*G
cL=sp.sqrt((lam+2*G)/rho); print('7f c_L^2 from Lame = (K+4G/3)/rho:',sp.simplify(cL**2-(K+sp.Rational(4,3)*G)/rho))
Yf=9*K*G/(3*K+G); nuf=(3*K-2*G)/(2*(3*K+G))
print('7f Y,nu in terms of lambda,mu:',sp.simplify(Yf-G*(3*lam+2*G)/(lam+G)),sp.simplify(nuf-lam/(2*(lam+G))))
print('7f Green K->oo: Y->',sp.limit(Yf,K,sp.oo),' nu->',sp.limit(nuf,K,sp.oo),' cL->',sp.limit(cL,K,sp.oo))
kel={K:-sp.Rational(4,3)*G}
print('7f Kelvin K=-4G/3: cL=',sp.simplify(cL.subs(kel)),' Y=',sp.simplify(Yf.subs(kel)),' nu=',sp.simplify(nuf.subs(kel)),' lambda=',sp.simplify(lam.subs(kel)))
# energy positivity: W = K/2 (u_kk)^2 + G (dev strain)^2 needs K>0,G>0
# rod speed vs shear for steel
import math
for name,Yv,Gv,Kv,r in [('steel',200e9,79.3e9,160e9,7850)]:
    print('7f steel rod sqrt(Y/rho)',math.sqrt(Yv/r),' shear',math.sqrt(Gv/r),' P',math.sqrt((Kv+4*Gv/3)/r))
print('7f water c',math.sqrt(2.2e9/1000))
c=2.99792458e8;Gn=6.6743e-11
F=c**4/(8*math.pi*Gn);print('7f c^4/8piG N:',F)
print('7f c^4/G (Planck force):',c**4/Gn)
mu0=1.25663706127e-6;eps0=8.8541878188e-12
print('7f MacCullagh c from K=1/mu0, rho=eps0:',math.sqrt((1/mu0)/eps0))
# dark energy: w=-1 -> P = -rho c^2 ; rho_Lambda
H0=67.4e3/3.0857e22;Om=0.685;rc=3*H0**2/(8*math.pi*Gn)
print('7f rho_crit kg/m3',rc,' rho_L c^2 J/m3',Om*rc*c**2,' P_L Pa',-Om*rc*c**2)
# Neutron-star redshift at the same areal radius R: static medium R = r_iso*exp(GM/(r_iso c^2)), factor exp(-GM/(r_iso c^2)); GR sqrt(1-2GM/(Rc^2))
def _iso(k,R):
    lo,hi=1.0,R
    for _ in range(200):
        m=(lo+hi)/2
        if m*math.exp(k/m)>R: hi=m
        else: lo=m
    return lo
for _m,_R in [(1.4,12e3),(1.4,13e3),(2.07,12.4e3)]:
    _k=6.6743e-11*_m*1.989e30/2.99792458e8**2
    print('NS',_m,_R,'medium',round(math.exp(-_k/_iso(_k,_R)),4),'GR',round(math.sqrt(1-2*_k/_R),4))
