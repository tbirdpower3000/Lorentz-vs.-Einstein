"""Tesla-style disc stack with mercury between the discs: what stacking does.
Run: python3 stack_numbers.py -> stack_results.json"""
import json, math
from scipy import integrate
G=6.67430e-11; c=2.99792458e8
rHg=13534.; rSt=7850.; rW=19300.; eta=1.53e-3; nu=eta/rHg; sHg=1.04e6; sSt=1.4e6
F=lambda a,z:0.0 if a==0 else (a*a+2*z*z)/math.sqrt(a*a+z*z)-2*abs(z)   # radial integral 0..a of r^3/(r^2+z^2)^1.5
def slab(rho,R1,R2,z1,z2,w):
    v,_=integrate.quad(lambda z:F(R2,z)-F(R1,z),z1,z2,limit=200)
    return 4*math.pi*G*rho*w*v/c**2
def J_slab(rho,R1,R2,h,w): return 0.5*rho*math.pi*h*(R2**4-R1**4)*w
R=0.20; R1=0.02; H=0.10; w=2400*2*math.pi/60; t=1e-3
out={'R':R,'R1':R1,'H':H,'rpm':2400,'disc_t_mm':1}
def stack(N,rho_disc=rSt,rho_gap=rHg,signs=None):
    if signs is None: signs=[1]*N
    g=(H-N*t)/(N-1); z=-H/2; Om=0; J=0; M=0
    for i in range(N):
        Om+=slab(rho_disc,R1,R,z,z+t,signs[i]*w); J+=J_slab(rho_disc,R1,R,t,signs[i]*w); M+=rho_disc*math.pi*(R*R-R1*R1)*t; z+=t
        if i<N-1:
            s=signs[i] if signs[i]==signs[i+1] else 0   # co-rotating gap moves with discs; counter-rotating gap averages to 0
            Om+=slab(rho_gap,R1,R,z,z+g,s*w); J+=J_slab(rho_gap,R1,R,g,s*w); M+=rho_gap*math.pi*(R*R-R1*R1)*g; z+=g
    Om+=slab(rSt,0,R1,-H/2,H/2,w)  # steel shaft
    return dict(N=N,gap_mm=g*1e3,Omega=Om,J=J,mass=M,wetted_m2=2*(N-1)*math.pi*(R*R-R1*R1),
                hg_fraction=(N-1)*g/H)
rows=[stack(N) for N in (2,5,11,21,41,81)]
out['stack_rows']=rows
out['solid_Hg']=slab(rHg,R1,R,-H/2,H/2,w)+slab(rSt,0,R1,-H/2,H/2,w)
out['solid_steel']=slab(rSt,0,R,-H/2,H/2,w)
out['solid_W']=slab(rW,0,R,-H/2,H/2,w)
alt=[1 if i%2==0 else -1 for i in range(21)]
out['counter_21']=stack(21,signs=alt)
# same mass of mercury, different shape: far-field J vs centre Omega
# ---- viscous coupling (Tesla): only matters while speeds differ
g=0.5e-3
delta=math.sqrt(nu/w)
out['visc']=dict(nu=nu,ekman_layer_um=delta*1e6,spinup_viscous_s=g*g/nu,spinup_ekman_s=g/(2*math.sqrt(nu*w)),
   Re_gap_counter=(2*w*R)*g/nu)
P=2*math.pi*eta*w*w*R**4/g   # laminar lower bound per gap, discs counter-rotating
mgap=rHg*math.pi*(R*R-R1*R1)*g
out['visc'].update(P_laminar_per_gap_W=P, Hg_per_gap_kg=mgap, heat_K_per_s=P/(mgap*139.5),
   time_to_boil_s=(356.7-20)/(P/(mgap*139.5)))
# ---- stress / rim-speed limit
def vmax(sig,rho_sh,frac): return math.sqrt(sig/(rho_sh+0.5*rHg/frac))
out['stress']=dict(steel_disc_alone=math.sqrt(1e9/((3.3/8)*rSt)),
   steel_shroud_10pct=vmax(1e9,rSt,0.1), cfrp_shroud_10pct=vmax(2e9,1600,0.1), cfrp_shroud_20pct=vmax(2e9,1600,0.2))
# best lab case: all-mercury envelope R=0.2 H=0.2 at cfrp 10% rim speed
vb=out['stress']['cfrp_shroud_10pct']; wb=vb/0.2
out['best_lab']=dict(rim=vb,rpm=wb*60/2/math.pi,Omega=slab(rHg,0,0.2,-0.1,0.1,wb),vs_gpb=5.71e-15/slab(rHg,0,0.2,-0.1,0.1,wb))
# ---- MHD in axial field 1 T
B=1.0
emf=0.5*B*w*(R*R-R1*R1)
sig_mix=(sHg+sSt)/2
Rint=math.log(R/R1)/(2*math.pi*sig_mix*H)
out['mhd']=dict(emf_one_disc_V=emf, internal_ohm=Rint, short_current_A=emf/Rint,
  series_if_insulated_41=41*emf, braking_s=rHg/(sHg*B*B))
# ---- medium: index change 2GM/(c^2 R) depends on mass only
for r in rows: r['index_change']=2*G*r['mass']/(c*c*R)
# ---- does space itself have viscosity? GP-B gyros: 38 mm fused quartz, spin-down time ~15,000 yr at <1e-14 torr
a=0.019; m=2200*4/3*math.pi*a**3; I=0.4*m*a*a; T=15000*3.15576e7
out['space_viscosity_bound_Pa_s']=I/(8*math.pi*a**3*T)
out['ratio_Hg_to_bound']=eta/out['space_viscosity_bound_Pa_s']
json.dump(out,open('stack_results.json','w'),indent=1)
print(json.dumps(out,indent=1))
