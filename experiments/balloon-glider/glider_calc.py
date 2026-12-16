"""Balloon-launched return glider: verified numbers for the design page.
ISA atmosphere, balloon sizing (CUSF-style method), glide + wind drift, powered return."""
import math
g=9.80665; R=287.053
def isa(h):
    # h in m, returns T(K), p(Pa), rho
    layers=[(0,288.15,-0.0065,101325.0),(11000,216.65,0.0,22632.06),(20000,216.65,0.001,5474.889),(32000,228.65,0.0028,868.0187)]
    for i,(hb,Tb,L,pb) in enumerate(layers):
        if i==len(layers)-1 or h<layers[i+1][0]: break
    T=Tb+L*(h-hb)
    p=pb*math.exp(-g*(h-hb)/(R*Tb)) if L==0 else pb*(T/Tb)**(-g/(L*R))
    return T,p,p/(R*T)
for h in [0,5e3,10e3,11e3,15e3,20e3,25e3,30e3]:
    T,p,r=isa(h); print(f"h={h/1e3:4.0f} km T={T-273.15:6.1f} C p={p/100:7.2f} hPa rho={r:.4f} a={math.sqrt(1.4*R*T):.0f} m/s")

# ---- balloon sizing ----
burst_d={600:6.02,800:7.00,1000:7.86,1200:8.63,1500:9.44,2000:10.54}  # Kaymont/Totex listed burst diameters (m)
rho0=isa(0)[2]; rhoH2=0.0899*rho0/1.225*1.0; rhoHe=0.1786*rho0/1.225
def size(mb,payload,ascent=5.0,gas='He',cd=0.3):
    rg=rhoHe if gas=='He' else rhoH2
    # solve for launch volume V so that free lift gives ascent rate at launch
    V=1.0
    for _ in range(200):
        r=(3*V/(4*math.pi))**(1/3); A=math.pi*r*r
        free=V*(rho0-rg)-(mb+payload)/1000  # kg
        if free<=0: V*=1.1; continue
        v=math.sqrt(2*free*g/(cd*rho0*A))
        V*=(ascent/v)**0.5
    rb=burst_d[mb]/2; Vb=4/3*math.pi*rb**3
    # burst when V*p0/p = Vb (isothermal gas approx: same as CUSF)
    pb=101325*V/Vb
    # invert isa pressure
    lo,hi=0,45000
    for _ in range(60):
        mid=(lo+hi)/2
        if isa(mid)[1]>pb: lo=mid
        else: hi=mid
    neck=(V*(rho0-rg))*1000-mb
    return V,neck,lo,free
print()
for gas in ['He','H2']:
  for mb in [800,1000,1200,1500]:
    for pay in [1500,1800,2700]:
        V,neck,hb,free=size(mb,pay,gas=gas)
        print(f"{gas} {mb}g balloon payload {pay}g: launch vol {V:.2f} m3 ({V*35.31:.0f} ft3) neck lift {neck:.0f} g burst {hb/1e3:.1f} km")

# ---- winds (ILLUSTRATIVE mid-latitude NE US profiles, +x = toward east) ----
WIN=[(0,6),(2e3,12),(5e3,25),(10e3,45),(12e3,42),(16e3,22),(20e3,10),(25e3,15),(30e3,25)]
SUM=[(0,4),(2e3,7),(5e3,12),(10e3,22),(12e3,25),(16e3,12),(20e3,2),(25e3,-10),(30e3,-15)]
def wind(prof,h):
    for (h0,u0),(h1,u1) in zip(prof,prof[1:]):
        if h<=h1: return u0+(u1-u0)*(h-h0)/(h1-h0)
    return prof[-1][1]
def ascent_drift(prof,top,va=5.0):
    x=0;h=0;dh=10
    while h<top: x+=wind(prof,h)*dh/va; h+=dh
    return x, top/va
# ---- glider ----
m=1.8; W=m*g; S=0.32; c=0.20
CD0s,k=0.025,0.0694  # sea-level polar: L/Dmax = 12 at CL=0.6
def mu(T): return 1.458e-6*T**1.5/(T+110.4)
def polar(h,CL):
    T,p,rho=isa(h); v=math.sqrt(2*W/(rho*S*CL)); Re=rho*v*c/mu(T)
    f=max(1.0,(150e3/Re)**0.3)   # assumed low-Reynolds penalty
    CD=f*CD0s+k*CL*CL
    return v, v*CD/CL, Re, CL/CD
def glide(prof,h0,x0,home=0.0,hend=300):
    x=x0;h=h0;t=0;dt=1.0;harr=None;mmax=0
    while h>hend:
        u=wind(prof,h); dirn=-1 if x>home else 1
        best=None
        for i in range(1,90):
            CL=0.1+i*0.01; v,s,Re,LD=polar(h,CL)
            gs=dirn*u+v   # ground speed toward home
            score=gs/s
            if best is None or score>best[0]: best=(score,CL,v,s,gs)
        _,CL,v,s,gs=best
        mmax=max(mmax,v/math.sqrt(1.4*R*isa(h)[0]))
        if abs(x-home)<200:
            if harr is None: harr=h
            if v<abs(u): x+=(u-math.copysign(v,u))*dt
        else:
            x+= (u + (-v if dirn<0 else v))*dt
        h-=s*dt; t+=dt
    glide.harr=harr; glide.mmax=mmax
    return x,t
print()
for h in [0,10e3,20e3,25e3,30e3]:
    v,s,Re,LD=polar(h,0.6); print(f"glide @{h/1e3:.0f} km: v={v:.1f} m/s sink={s:.2f} m/s Re={Re/1e3:.0f}k L/D={LD:.1f} Mach={v/math.sqrt(1.4*R*isa(h)[0]):.2f}")
print()
for name,prof in [('winter',WIN),('summer',SUM)]:
    for rel in [20e3,25e3,28e3]:
        xa,ta=ascent_drift(prof,rel)
        xl,tg=glide(prof,rel,xa)
        print(f"{name} release {rel/1e3:.0f} km: ascent drift {xa/1e3:.0f} km east in {ta/60:.0f} min; after glide land {xl/1e3:+.0f} km from launch, glide {tg/60:.0f} min, reaches home at {('%.1f km'%(glide.harr/1e3)) if glide.harr else 'n/a'}, max Mach {glide.mmax:.2f}")
# still air glide range
x,t=glide([(0,0),(40e3,0)],25e3,1e9,home=0)
print("still-air glide range from 25 km:",(1e9-x)/1e3,"km in",t/60,"min")
x,t=glide([(0,0),(40e3,0)],30e3,1e9,home=0)
print("still-air glide range from 30 km:",(1e9-x)/1e3,"km in",t/60,"min")
# ---- powered return at low level ----
print()
eta=0.45
for u in [0,5,8,12]:
    best=None
    for i in range(30,110):
        CL=i/100; v,s,Re,LD=polar(300,CL)
        P=W*s/eta  # electrical W
        if v<=u: continue
        epm=P/(v-u)  # J per metre over ground
        if best is None or epm<best[0]: best=(epm,v,P)
    epm,v,P=best
    for Wh in [25,50]:
        print(f"headwind {u} m/s: fly {v:.1f} m/s, {P:.0f} W elec, range on {Wh} Wh (80% usable) = {0.8*Wh*3600/epm/1e3:.0f} km")
