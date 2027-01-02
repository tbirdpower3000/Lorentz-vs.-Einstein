"""Numbers for 'What could switch gravity on'. numpy + scipy only. Writes gravity_switch_results.json."""
import json, math, numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, fsolve
R={}
G=6.67430e-11;c=299792458.;hb=1.054571817e-34;kB=1.380649e-23;Ms=1.98892e30;yr=3.15576e7;pc=3.0856775815e16;AU=1.495978707e11;eV=1.602176634e-19
MPr=2.435e18 # GeV reduced
lP=math.sqrt(hb*G/c**3); age=13.8e9*yr
# ---------- 1 pulsing (Bjerknes) ----------
# F = -(rho q1 q2/8 pi r^2)[cos x + x sin x], x = 2 pi r/lambda ; q = pulsing volume-flow amplitude. Check by direct time average.
def avg(x,n=20000):
    t=np.linspace(0,2*np.pi,n,endpoint=False)          # V2 ~ sin t ; grad p ~ sin(t-x)+x cos(t-x)
    return 2*np.mean(np.sin(t)*(np.sin(t-x)+x*np.cos(t-x)))
R['bjerknes_check']=max(abs(avg(x)-(math.cos(x)+x*math.sin(x))) for x in np.linspace(0,6,25))
x0=brentq(lambda x:math.cos(x)+x*math.sin(x),2,3.1);R['flip_x']=x0;R['flip_r_over_lambda']=x0/(2*math.pi)
fl=x0/(2*math.pi)
R['peak_x']=math.pi/2; R['peak_gain']=math.pi/2
# reach: INPOP19a 99.7%: fifth force lambda/sqrt|a| > 3.02e13 km for a strengthening force; dF/F = +x^2/2 maps to lambda_wave = 2 pi * that
lam=2*math.pi*3.02e16; R['lambda_min_solar_m']=lam;R['lambda_min_solar_ly']=lam/(c*yr);R['period_min_solar_yr']=lam/c/yr
for n,r in dict(moon=3.844e8,saturn=9.58*AU,galaxy=50e3*pc,cluster=3e6*pc).items():
    R['period_reach_'+n+'_s']=r/fl/c
R['period_reach_cluster_yr']=R['period_reach_cluster_s']/yr
R['flip_1s_km']=fl*c/1e3
# slow: G(t)=G(1-cos 2wt): LLR Gddot/G=(1.6+-2.0)e-16/yr^2 ; best case sits at the peak, |Gddot/G|=2w^2
w=math.sqrt((2.0*2-1.6)*1e-16/2);R['period_min_LLR_yr']=2*math.pi/w
w1=(5.0+2*9.6)*1e-15;R['period_min_LLR_typical_yr']=2*math.pi/w1  # mean slope point |Gdot/G|=2w at w t=pi/4
R['period_min_LLR_typical_yr']=4*math.pi/((5.0+2*9.6)*1e-15)
# radiated power P = G m^2 w^2 / cs  (rho drops out); lifetime m c^2/P
def P(m,T):return G*m*m*(2*math.pi/T)**2/c
for n,m in dict(earth=5.972e24,sun=Ms).items():
    for tn,T in dict(s1=1.,h1=3600.,yr20=20*yr).items():
        R[f'power_{n}_{tn}_W']=P(m,T);R[f'life_{n}_{tn}_s']=m*c*c/P(m,T)
R['cs_needed_over_c']=(3e6*pc/fl)/1e-3/c  # averages within 1 ms and reaches 3 Mpc
# ---------- 2 transitions ----------
def H(T,g):return 1.660*math.sqrt(g)*T*T/1.220890e19 # GeV
GeVinv_s=6.582119569e-25
T0=2.7255*8.617333e-14 # GeV
tr=[]
for n,T,g,v in [('Grand unified (assumed)',1e16,106.75,1e16),('Electroweak',159.5,106.75,246.),('Quark-gluon to protons',0.1565,17.25*3,0.0922)]:
    g={'Electroweak':106.75,'Grand unified (assumed)':106.75}.get(n,26.)
    h=H(T,g);t=GeVinv_s/(2*h);dh=c*GeVinv_s/h;a=(T0/T)*(3.909/g)**(1/3);tr.append(dict(name=n,T=T,t_s=t,hor_m=dh,now_m=dh/a,now_AU=dh/a/AU,now_pc=dh/a/pc,xi=(MPr/v)**2))
R['transitions']=tr
R['bbn_t_s']=GeVinv_s/(2*H(1e-3,10.75))
R['observable_radius_m']=46.5e9*9.4607e15
R['patches_ew']=(R['observable_radius_m']/tr[1]['now_m'])**3;R['patches_qcd']=(R['observable_radius_m']/tr[2]['now_m'])**3
# ---------- 3 induced-gravity inflation: F=xi phi^2, V=lam/4(phi^2-v^2)^2, xi v^2=M_P^2 ; Einstein frame ----------
def infl(Nstar=55,xi=1e4,As=2.10e-9):
    k=1/math.sqrt(6+1/xi)*2       # phi^2/v^2 = exp(k chi), chi in M_P
    U=lambda x:(1-math.exp(-k*x))**2; dU=lambda x:2*(1-math.exp(-k*x))*k*math.exp(-k*x)
    def rhs(N,y):                  # y=chi, chi'=dchi/dN
        x,p=y;e=p*p/2;return [p,-(3-e)*(p+dU(x)/U(x))] if U(x)>0 else [p,0]
    # start well up the plateau
    xs=math.log(4*(Nstar+15)/3*1.1)/k
    ev=lambda N,y:y[1]**2/2-1;ev.terminal=True;ev.direction=1
    s=solve_ivp(rhs,[0,400],[xs,-dU(xs)/U(xs)],events=ev,rtol=1e-10,atol=1e-12,dense_output=True)
    Ne=s.t[-1];x,p=s.sol(Ne-Nstar);e=p*p/2
    eta=lambda N:np.log(s.sol(N)[1]**2/2)
    d=1e-3;e2=(eta(Ne-Nstar+d)-eta(Ne-Nstar-d))/(2*d)
    ns=1-2*e-e2;r=16*e
    Ga=lambda x:math.exp(-k*x)     # G/G0 in the matter (Jordan) frame
    U0=As*24*math.pi**2*e/U(x)     # U0 in M_P^4
    return s,Ne,x,Ga(x),Ga(s.y[0,-1]),ns,r,U0,k
out={}
for Ns in (50,55,60):
    s,Ne,x,g,ge,ns,r,U0,k=infl(Ns);out[Ns]=dict(G_ratio=g,weaker=1/g,G_end=ge,ns=ns,r=r,energy_GeV=(U0*(1-math.exp(-k*x))**2)**.25*MPr,m_GeV=math.sqrt(2*U0)*k*MPr)
R['inflation']=out
m=out[55]['m_GeV'];R['ring_Hz']=m/(2*math.pi*GeVinv_s)
# full evolution in time, units of 1/m, oscillation after the end, still coasting with GR-like expansion
s,Ne,x,g,ge,ns,r,U0,k=infl(55)
U=lambda x:(1-math.exp(-k*x))**2;dU=lambda x:2*(1-math.exp(-k*x))*k*math.exp(-k*x)
mm=math.sqrt(2)*k                 # mass in units sqrt(U0)/M_P
def rt(t,y):
    x,p,N=y;h=math.sqrt(max((p*p/2+U(x))/3,0));return [p,-3*h*p-dU(x),h]
x,p=s.sol(Ne-55);h=math.sqrt(U(x)/(3-p*p/2))
q=solve_ivp(rt,[0,400/mm*1.0],[x,p*h,0],rtol=1e-9,atol=1e-11,dense_output=True,max_step=.2)
t=np.linspace(0,400/mm,2400);y=q.sol(t)
R['curve']=dict(mt=[round(float(a*mm),2) for a in t],G=[round(float(math.exp(-k*a)),5) for a in y[0]],N=[round(float(a),3) for a in y[2]])
Gt=np.exp(-k*y[0]);ie=int(np.argmax(y[2]>=55));R['end_mt']=float(t[ie]*mm)
R['G_overshoot_max']=float(Gt.max());i=int(Gt.argmax());R['G_swing_min_after']=float(Gt[i:].min())
# ---------- 4 a light field ringing today ----------
rho=0.4e9*(1.973269804e-5)**3  # eV^4, 0.4 GeV/cm3
for mv,al in ((1e-23,1e-7),(1e-22,10**-4.5)):
    ph=math.sqrt(rho)/(mv*MPr*1e9);R[f'ring_today_{mv:g}']=dict(period_yr=2*math.pi*6.582119569e-16/mv/yr,phi=ph,dG_G=2*al*ph,f_Hz=mv/(2*math.pi*6.582119569e-16))
# ---------- 5 black holes ----------
def A(m,ch):return 8*math.pi*(G*m*Ms/c**2)**2*(1+math.sqrt(1-ch*ch))
Ai=A(33.6,0)+A(32.2,0);Af=A(62.7,.68);S=lambda a:a/(4*lP**2)
R['bh']=dict(Ai_km2=Ai/1e6,Af_km2=Af/1e6,ratio=Af/Ai,Si=S(Ai),Sf=S(Af),dbits=(S(Af)-S(Ai))/math.log(2),S_sun=S(A(1,0)),bits_sun=S(A(1,0))/math.log(2),area_per_bit_lP2=4*math.log(2),lP=lP)
# Srednicki lattice: entanglement entropy of one massless scalar, sphere radius (n+1/2)a
def ent(n,N=60,lmax=None):
    def Sl(l):
        K=np.zeros((N,N));j=np.arange(1,N+1)
        d=(l*(l+1)+ (j+.5)**2+(j-.5)**2)/j**2;d[0]=l*(l+1)+2.25
        K[np.arange(N),np.arange(N)]=d;o=-((j[:-1]+.5)**2)/(j[:-1]*(j[:-1]+1));K[np.arange(N-1),np.arange(1,N)]=o;K[np.arange(1,N),np.arange(N-1)]=o
        w2,V=np.linalg.eigh(K);w=np.sqrt(w2);X=(V/(2*w))@V.T;Pm=(V*(w/2))@V.T
        nu=np.sqrt(np.maximum(np.linalg.eigvals(X[:n,:n]@Pm[:n,:n]).real,.25))
        z=nu-.5;z=z[z>1e-14];return float(np.sum((z+1)*np.log(z+1)-z*np.log(z)))
    tot=0;L=lmax or 1000
    for l in range(0,L):tot+=(2*l+1)*Sl(l)
    # tail: S_l ~ b(ln)/l^4 -> fit from the last value
    return tot+ (2*L+1)*Sl(L)*L/2
ns_=[6,10,14,18,22];v=[ent(n) for n in ns_];x2=[(n+.5)**2 for n in ns_]
kap=float(np.polyfit(x2,v,1)[0]);R['srednicki']=dict(n=ns_,S=v,slope=kap)
al=kap/(4*math.pi)                # entropy = al * A/a^2 per field
R['entropy_grain']={str(N):dict(a_over_lP=math.sqrt(4*al*N),a_m=math.sqrt(4*al*N)*lP) for N in (1,28,118)}
# ---------- 6 Sakharov without a grid: Frolov-Fursaev-Zelnikov sum rules ----------
# 4 Dirac-weight balance: Ns=4Nd, sum ms^2=4 sum md^2, sum ms^4=4 sum md^4, sum ms^4 ln ms^2=4 sum md^4 ln md^2
# try Nd=2 (masses 1 and b), Ns=8: 2 distinct scalar masses groups (p,q,r multiplicities)
def solve():
    best=None
    for mult in [(a,b_,8-a-b_) for a in range(1,7) for b_ in range(1,8-a)]:
        for b in (1.5,2.,2.5,3.,4.):
            D=np.array([1.,b*b])
            def f(u):
                u=np.exp(u);M=np.array(mult)
                return [M@u-4*D.sum(),M@u**2-4*(D**2).sum(),M@(u**2*np.log(u))-4*(D**2*np.log(D)).sum()]
            for g in ([0,.5,1.5],[-1,.5,2],[1,0,2],[-2,1,1.5]):
                u,i,ok,_=fsolve(f,g,full_output=True)
                e=np.exp(u)
                if ok==1 and max(map(abs,f(u)))<1e-9 and len({round(float(z),3) for z in e})==3 and e.min()>1e-2: return mult,b,e
mult,b,e=solve()
M=np.array(mult,float);D=np.array([1.,b*b])
# xi: one value for each group subject to sum xi=(Ns+2Nd)/6 ; sum ms^2 (1-6xi)+2 sum md^2=0  -> one free parameter
def Ginv(z):
    Am=np.array([M[:2],(M*e)[:2]]);rhs=np.array([(8+4)/6-M[2]*z,(( M*e).sum()+2*D.sum())/6-(M*e)[2]*z]);xi=np.append(np.linalg.solve(Am,rhs),z)
    q0=(M*(1-6*xi)).sum()+4;q1=(M*e*(1-6*xi)).sum()+2*D.sum()
    return ((M*e*(1-6*xi)*np.log(e)).sum()+2*(D*np.log(D)).sum())/(12*math.pi),xi,q0,q1
pick=None
for z in np.linspace(-2,2,81):
    gi,xi,q0,q1=Ginv(z)
    if gi>0 and (pick is None or np.abs(xi).max()<np.abs(pick[1]).max()):pick=(gi,xi,q0,q1)
gi,xi,q0,q1=pick
MPl=1.220890e19;unit=MPl/math.sqrt(gi)
R['ffz']=dict(scalar_mult=list(mult),scalar_m_MPl=[float(math.sqrt(a)/math.sqrt(gi)) for a in e],dirac_m_MPl=[1/math.sqrt(gi),b/math.sqrt(gi)],xi=[float(a) for a in xi],Ginv_unit=float(gi),residuals=[float(8-8),float(q0),float(q1),float(M@e-4*D.sum()),float(M@e**2-4*(D**2).sum()),float(M@(e**2*np.log(e))-4*(D**2*np.log(D)).sum())])
# ---------- 7 Verlinde ----------
aM=1.2e-10
R['verlinde']=dict(mercury_extra=math.sqrt(aM*G*Ms)/(0.387*AU),saturn_extra=math.sqrt(aM*G*Ms)/(9.58*AU),saturn_newton=G*Ms/(9.58*AU)**2)
R['verlinde']['saturn_frac']=R['verlinde']['saturn_extra']/R['verlinde']['saturn_newton']
# 2010 argument: N=A c^3/(G hb), E=N kB T/2, T=hb a/(2 pi kB c) -> a=GM/R^2 (numeric check, Earth)
Me,Re=5.972e24,6.371e6;Nb=4*math.pi*Re**2*c**3/(G*hb);T=2*Me*c*c/(Nb*kB);R['verlinde']['bits_earth']=Nb;R['verlinde']['T_earth_K']=T;R['verlinde']['g_out']=2*math.pi*kB*c*T/hb
R['temp_sun_bh_K']=hb*c**3/(8*math.pi*G*Ms*kB)
# ---------- 8 extras used on the page ----------
# least energy to shift G by 1 % inside a 1 m ball: chi = (dG/G) sqrt(6)/2 M_P (large xi, massless = floor), static field energy 2 pi R chi^2
chi=.01*math.sqrt(6)/2;E1=2*math.pi*1.*chi**2*c**4/(8*math.pi*G);R['shift_1pct_1m']=dict(J=E1,kg=E1/c**2,moons=E1/c**2/7.346e22)
T46=math.sqrt(4.6e9*yr/R['life_sun_s1_s']);R['sun_period_min_s']=T46;R['sun_period_min_days']=T46/86400
R['zero_crossings_best']=2*13.8e9/R['period_min_LLR_yr'];R['tick_s']=GeVinv_s/m
json.dump(R,open('gravity_switch_results.json','w'),indent=1)
Z={k:v for k,v in R.items() if k!='curve'};print(json.dumps(Z,indent=1))
