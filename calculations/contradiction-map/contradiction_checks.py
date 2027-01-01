"""Checks behind 'Where the ether theories contradict'. Needs sympy + numpy. Writes contradiction_results.json."""
import json, math, itertools
import sympy as sp
out={}
c=299792458.0; G=6.67430e-11; hbar=1.054571817e-34; GeV=1.602176634e-10
hbarc_GeVm=hbar*c/GeV
GMe=3.986004418e14; Re=6.371e6

# ---------- 1. River vs khronon/ether field ----------
# Put the river's own flow (Painleve-Gullstrand, c=1, rs=2GM) into the full Einstein-aether field equation.
t,r,th,ph=x=sp.symbols('t r theta phi',positive=True); rs=sp.symbols('r_s',positive=True)
c1,c2,c3,c4=sp.symbols('c1 c2 c3 c4')
v=sp.sqrt(rs/r)
g=sp.Matrix([[1-v**2,-v,0,0],[-v,-1,0,0],[0,0,-r**2,0],[0,0,0,-r**2*sp.sin(th)**2]])   # (+,-,-,-), dr+v dt
gi=sp.simplify(g.inv())
Gam=[[[sp.simplify(sum(gi[a,d]*(sp.diff(g[d,b],x[e])+sp.diff(g[d,e],x[b])-sp.diff(g[b,e],x[d])) for d in range(4))/2) for e in range(4)] for b in range(4)] for a in range(4)]
def ric(b,d):
    return sp.simplify(sum(sp.diff(Gam[a][b][d],x[a])-sp.diff(Gam[a][b][a],x[d])+sum(Gam[a][a][e]*Gam[e][b][d]-Gam[a][d][e]*Gam[e][b][a] for e in range(4)) for a in range(4)))
out['river_metric_is_vacuum_solution']=all(ric(b,d)==0 for b in range(4) for d in range(b,4))
u=[sp.Integer(1),-v,0,0]; ul=[sp.simplify(sum(g[a,b]*u[b] for b in range(4))) for a in range(4)]
assert sp.simplify(sum(u[a]*ul[a] for a in range(4)))==1
Du=[[sp.simplify(sp.diff(u[n],x[b])+sum(Gam[n][b][e]*u[e] for e in range(4))) for n in range(4)] for b in range(4)]  # nabla_b u^n
acc=[sp.simplify(sum(u[b]*Du[b][n] for b in range(4))) for n in range(4)]
out['river_flow_acceleration']=str(acc)
K=sp.simplify(sum(Du[a][a] for a in range(4))); out['river_divergence']=str(K)
low=lambda V:[sum(g[m,n]*V[n] for n in range(4)) for m in range(4)]
Dul=[low(Du[b]) for b in range(4)]                                  # nabla_b u_m
twist_free=all(sp.simplify(Dul[a][b]-Dul[b][a])==0 for a in range(4) for b in range(4))
out['river_flow_is_curl_free']=twist_free
# J^a_m = c1 g^ab nabla_b u_m + c2 delta^a_m div u + c3 nabla_m u^a + c4 u^a acc_m
al=low(acc)
J=sp.Matrix(4,4,lambda a,m: c1*sum(gi[a,b]*Dul[b][m] for b in range(4))+c2*(K if a==m else 0)+c3*Du[m][a]+c4*u[a]*al[m])
def divJ(m):
    return sum(sp.diff(J[a,m],x[a])+sum(Gam[a][a][e]*J[e,m]-Gam[e][a][m]*J[a,e] for e in range(4)) for a in range(4))
E=[sp.simplify(divJ(m)-c4*sum(al[a]*Du[m][a] for a in range(4))) for m in range(4)]
lam=sp.simplify(sum(E[m]*u[m] for m in range(4)))
P=[sp.simplify(E[m]-lam*ul[m]) for m in range(4)]                     # part not absorbed by the Lagrange multiplier
Pgw=[sp.factor(sp.simplify(p.subs(c3,-c1))) for p in P]
out['ether_equation_residual_c13=0']=str(Pgw)
# weaker (khronon) equation: nabla_mu (N P^mu) = 0, N=1 on river slices
Pup=[sp.simplify(sum(gi[a,b]*Pgw[b] for b in range(4))) for a in range(4)]
kh=sp.factor(sp.simplify(sum(sp.diff(r**2*Pup[a],x[a]) for a in range(2))/r**2))
out['khronon_equation_residual_c13=0']=str(kh)
assert sp.simplify(Pgw[1].subs(c2,0))==0 and sp.simplify(Pgw[1])!=0 and sp.simplify(kh)!=0
# divergence-free flow (shape of the exact c14=0 black-hole ether, Berglund et al 2012): u^r=-w/r^2
w=sp.symbols('w'); out['divergence_of_1/r^2_flow']=str(sp.simplify(sp.diff(r**2*(-w/r**2),r)/r**2))

# ---------- 2. River vs conserved grains ----------
vE=math.sqrt(2*GMe/Re); out['river_speed_earth_km_s']=vE/1e3
out['river_volume_into_earth_m3_s']=4*math.pi*Re**2*vE
out['seconds_to_swallow_earth_volume']=(4/3*math.pi*Re**3)/(4*math.pi*Re**2*vE)
rG=26.5617e6
# continuity: n v r^2 = const -> n ~ r^-3/2; acoustic metric = (rho/c)*[river metric] -> clock factor sqrt(rho) ~ r^-3/4
ratio=(rG/Re)**-0.75
out['clock_rate_GPS_over_ground_if_conserved']=ratio
out['clock_rate_measured_shift']= (38.5e-6/86400)
out['density_ratio_ground_over_GPS']=(rG/Re)**1.5
# expansion: conserved grains, spacing grows as (1+z)
out['spacing_growth_since_z']={'CMB':1090,'helium(1 MeV)':1e6*11604.5/2.7255}

# ---------- 3. Grain that makes G vs matter protection ----------
MP=1.220890e19
lam_SM=MP*math.sqrt(2*math.pi/(1/6)); grain=hbarc_GeVm/lam_SM
alpha=1/137.035999; leak=4*math.pi*alpha/(6*math.pi**2)/4
out['sakharov']={'cutoff_GeV':lam_SM,'grain_m':grain,'qed_leak':leak,'over_limit':leak/1e-20}
out['horava_bottom']={'M_GeV':1e11,'length_m':hbarc_GeVm/1e11,'ratio_to_sakharov':lam_SM/1e11}

# ---------- 4. Testable light grain vs the rest ----------
lF=5e-28; lag=1.5
out['light_grain']={'ratio_to_sakharov':lF/grain,'lag_s_if_sakharov_grain':lag*(grain/lF)**2,'superfluid_limits_m':None}
for E_LIV in (1.27e24,2.21e25):
    pass
out['light_grain']['superfluid_limits_m']=[math.sqrt(2)*hbarc_GeVm/(e*1e-9) for e in (1.27e24,2.21e25)]
out['light_grain']['times_over_superfluid_limit']=lF/out['light_grain']['superfluid_limits_m'][0]

# ---------- 5. Index vs river ----------
GMs=1.32712440018e20; Rs=6.957e8; as_=180/math.pi*3600
d=4*GMs/(c*c*Rs)*as_
out['sun_bending_arcsec']={'index_alone':d,'river_alone':d,'both_added':2*d}
# shadow: critical impact parameter in units GM/c^2
b_idx=2*math.e; b_gr=3*math.sqrt(3); out['shadow']={'index/GR':b_idx/b_gr,'GR_uas':50.35,'index_uas':50.35*b_idx/b_gr}
out['fresnel_drag_river_n=1']=1-1/1**2

# ---------- 6. Bell link vs the ether's fastest wave ----------
cS=lambda c14,c2:math.sqrt(c2*(2-c14)/(c14*(2+3*c2)))
need=1.38e4
out['bell']={'cS_at_2e-7_0.095':cS(2e-7,.095),'shortfall':need/cS(2e-7,.095),'c14_needed':2*.095/(need**2*(2+3*.095))}

# ---------- 7. Liquid or jelly ----------
rho=5.25e-10/c**2
out['medium']={'dark_energy_mass_density':rho,'shear_modulus_needed_over_rho':c*c,'liquid_shear_speed':0.0}

# ---------- 8. alpha2 used two ways on project pages ----------
out['alpha2']={'c14_max_if_1e-7':2e-7,'c14_max_if_2e-9':4e-9,'factor':50}

# ---------- 9. The pair table and the largest sets with no clash ----------
names=json.load(open('pairs.json')); ids=[i['id'] for i in names['ideas']]; pr=names['pairs']
assert len(pr)==45, len(pr)
val={}
for k,p in pr.items():
    a,b=k.split('-'); assert a in ids and b in ids; val[frozenset((a,b))]=p['v']
cnt={s:sum(1 for z in val.values() if z==s) for s in ('clash','strain','gr','fit')}; out['pair_counts']=cnt
ok=lambda S:all(val[frozenset(q)]!='clash' for q in itertools.combinations(S,2))
good=[S for n in range(1,11) for S in itertools.combinations(ids,n) if ok(S)]
m=max(map(len,good)); out['largest_no_clash_size']=m; out['largest_no_clash_sets']=[list(S) for S in good if len(S)==m]
v2=names['v2']; out['clashes_inside_v2']=['-'.join(q) for q in itertools.combinations(v2,2) if val[frozenset(q)]=='clash']
sub=[S for S in good if set(S)<=set(v2)]; mm=max(map(len,sub)); out['largest_inside_v2']=[list(S) for S in sub if len(S)==mm]
json.dump(out,open('contradiction_results.json','w'),indent=1)
for k,z in out.items(): print(k,':',z)
