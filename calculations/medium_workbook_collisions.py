import numpy as np
N=3000;dx=0.04;dt=0.02;L=N*dx;x=-L/2+np.arange(N)*dx
sp=np.where(np.abs(x)>L/2-15,0.5*((np.abs(x)-(L/2-15))/15)**2,0.0)
def run(model,v,T=300,x0=8):
    g=1/np.sqrt(1-v*v)
    if model=='p4':
        f=lambda X,t: np.tanh(g*(X+x0-v*t)/np.sqrt(2))-np.tanh(g*(X-x0+v*t)/np.sqrt(2))-1
        force=lambda p: -p*(p*p-1); V=lambda p:0.25*(p*p-1)**2; E0=2*np.sqrt(2)/3
    else:
        f=lambda X,t: 4*np.arctan(np.exp(g*(X+x0-v*t)))-4*np.arctan(np.exp(g*(X-x0+v*t)))
        force=lambda p:-np.sin(p); V=lambda p:1-np.cos(p); E0=8
    a=f(x,0);b=f(x,-dt);absE=0
    def energy(a,b):
        pt=(a-b)/dt;px=np.diff(a,append=a[-1])/dx
        return np.sum((.5*pt**2+.5*px**2+V(a)))*dx
    Ei=energy(a,b);out=[]
    for n in range(int(T/dt)):
        lap=np.empty(N);lap[1:-1]=a[2:]-2*a[1:-1]+a[:-2];lap[0]=a[1]-a[0];lap[-1]=a[-2]-a[-1]
        c=sp*dt/2
        new=(2*a-(1-c)*b+(dt/dx)**2*lap+dt*dt*force(a))/(1+c)
        pt=(new-b)/(2*dt);absE+=np.sum(sp*pt**2)*dx*dt
        b,a=a,new
        if n%int(25/dt)==0:
            E=energy(a,b);
            # lump energy: |x|<x0+? count energy within 12 of any kink: approximate central |x|<20
            pt=(a-b)/dt;px=np.diff(a,append=a[-1])/dx;dens=.5*pt**2+.5*px**2+V(a)
            out.append((round(n*dt),round(E,4),round(absE,4),round(E+absE,4)))
    # final kink positions: locate where phi crosses mid
    return Ei,2*g*E0,out,a
for m,v in [('sg',0.3),('p4',0.1),('p4',0.2),('p4',0.3)]:
    Ei,pred,out,a=run(m,v)
    mid=0 if m=='p4' else np.pi
    cr=x[np.where(np.diff(np.sign(a-mid))!=0)[0]]
    print(m,v,'Ei',round(Ei,4),'pred',round(pred,4),out[::3],'crossings',np.round(cr,1)[:6], 'maxabs centre', round(np.max(np.abs(a[np.abs(x)<5])),3))
def frac(T):
    v=0.1;g=1/np.sqrt(1-v*v);x0=8
    f=lambda X,t: np.tanh(g*(X+x0-v*t)/np.sqrt(2))-np.tanh(g*(X-x0+v*t)/np.sqrt(2))-1
    a=f(x,0);b=f(x,-dt);absE=0
    for n in range(int(T/dt)):
        lap=np.empty(N);lap[1:-1]=a[2:]-2*a[1:-1]+a[:-2];lap[0]=a[1]-a[0];lap[-1]=a[-2]-a[-1]
        c=sp*dt/2;new=(2*a-(1-c)*b+(dt/dx)**2*lap+dt*dt*(-a*(a*a-1)))/(1+c)
        pt=(new-b)/(2*dt);absE+=np.sum(sp*pt**2)*dx*dt;b,a=a,new
        if n%int(250/dt)==0 and n>0:
            pt=(a-b)/dt;px=np.diff(a,append=a[-1])/dx;d=(.5*pt**2+.5*px**2+.25*(a*a-1)**2)*dx
            out=d[(np.abs(x)>15)&(sp==0)].sum()+absE;tot=d.sum()+absE
            print(round(n*dt),'radiated frac',round(out/tot,3),'tot',round(tot,4))
frac(2001)
