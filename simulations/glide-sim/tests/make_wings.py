"""Synthetic test wings as STL (mm, x aft, y span, z up) for checking the simulator."""
import numpy as np, trimesh, sys
def naca(t, m, p, n=60):
    b=0.5*(1-np.cos(np.linspace(0,np.pi,n)))
    yt=5*t*(0.2969*np.sqrt(b)-0.1260*b-0.3516*b**2+0.2843*b**3-0.1036*b**4)
    if m>0:
        yc=np.where(b<p, m/p**2*(2*p*b-b**2), m/(1-p)**2*((1-2*p)+2*p*b-b**2))
    else: yc=0*b
    up=np.c_[b,yc+yt]; lo=np.c_[b,yc-yt]
    return np.vstack([up[::-1],lo[1:]])
def wing(half, cr, ct, sweep_le, dih=0, twist_tip=0, t=0.12, m=0.0, p=0.4, ns=40, inc=0):
    sec=naca(t,m,p); V=[]; F=[]; k=len(sec)
    ys=np.linspace(-half,half,2*ns+1)
    for y in ys:
        f=abs(y)/half; c=cr+(ct-cr)*f; tw=np.radians(inc+twist_tip*f)
        x=sec[:,0]*c; z=sec[:,1]*c
        xr=x*np.cos(tw)+z*np.sin(tw); zr=-x*np.sin(tw)+z*np.cos(tw)  # + twist = nose up (LE up)
        xr+=abs(y)*np.tan(np.radians(sweep_le)); zr+=abs(y)*np.tan(np.radians(dih))
        V+= [ (a,y,b) for a,b in zip(xr,zr)]
    V=np.array(V)
    for i in range(len(ys)-1):
        for j in range(k-1):
            a=i*k+j; b=a+1; c=a+k; d=c+1
            F+=[(a,c,b),(b,c,d)]
    for i in (0,len(ys)-1):  # caps
        base=i*k
        for j in range(1,k-2): F.append((base,base+j,base+j+1))
    return trimesh.Trimesh(V*1000,np.array(F),process=False)
wing(0.6,0.2,0.2,0).export('rect_AR6.stl')
wing(0.6,0.3,0.15,25,dih=2,twist_tip=-3,t=0.10,m=0.02,p=0.3).export('swept_taper.stl')
wing(1.0,0.1,0.1,0,t=0.12).export('rect_AR20.stl')
