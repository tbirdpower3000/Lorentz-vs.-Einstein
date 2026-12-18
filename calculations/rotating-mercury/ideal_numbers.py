"""'Ideal units' for a frame-dragging source: the scaling law, best rotor material, particle rings, compactness ladder.
Run: python3 ideal_numbers.py -> ideal_results.json"""
import json, math
G=6.67430e-11; c=2.99792458e8; e=1.602176634e-19; NA=6.02214076e23
TARGET=7.3e-14   # G Wettzell ring laser: 1e-9 of Earth's rate after ~1 day (Di Virgilio 2022)
GPB=5.71e-15
k=7.766          # Omega_centre = k G rho v R / c^2 for a solid cylinder with h = R (from mercury_numbers.py)
kappa=k/math.pi  # Omega = kappa * (GM/(c^2 R)) * omega
out={'target_rad_s':TARGET,'k':k,'kappa':kappa}
# 1. rotors: v_safe = sqrt(4 sigma/(3.3 rho 1.5)); figure of merit rho*v ~ sqrt(rho*sigma)
MAT=[('Tungsten heavy alloy (assumed 1.0 GPa)',1.0e9,18000),('Maraging steel 300',2.0e9,8100),('Beryllium copper',1.4e9,8250),
     ('Ti-6Al-4V',0.88e9,4430),('Carbon-fibre composite (assumed 2.0 GPa)',2.0e9,1600),('Mercury in carbon-fibre drum',None,13534)]
rows=[]
for name,s,rho in MAT:
    v=170.0 if s is None else math.sqrt(4*s/(3.3*rho*1.5))
    rv=rho*v; R=TARGET*c*c/(k*G*rv); M=math.pi*rho*R**3
    rows.append(dict(name=name,v=v,rho_v=rv,R_for_target_m=R,mass_kg=M,R_for_GPB_m=GPB*c*c/(k*G*rv),
                     Omega_R1m=k*G*rv*1.0/c**2))
out['rotors']=sorted(rows,key=lambda r:-r['rho_v'])
# 2. particle storage ring: one beam, energy E at ~c on radius R: Omega_centre = 2GE/(c^3 R^2)
def ring(E,R): return 2*G*E/(c**3*R*R)
R_lhc=26659/(2*math.pi)
out['lhc_one_beam']=dict(E_J=362e6,R=R_lhc,Omega=ring(362e6,R_lhc),J=362e6*R_lhc/c,protons=2808*1.15e11,mol=2808*1.15e11/NA)
out['lhc_both_beams_net']=0.0
E_mol=NA*7e12*e   # a full mole of protons at the LHC's 7 TeV on the same ring
out['one_mol_at_lhc']=dict(E_J=E_mol,Omega=ring(E_mol,R_lhc),E_vs_world_year=E_mol/6.2e20)
# what N (and moles) on a 10 m ring with 20 T magnets reaches the target? Omega = 2 G N e B/(c^2 R)
Rr=10.0;B=20.0;N=TARGET*c*c*Rr/(2*G*e*B);E=N*e*B*Rr*c
out['ring_10m_20T']=dict(N=N,mol=N/NA,E_J=E,E_vs_world_year=E/6.2e20,proton_energy_TeV=e*B*Rr*c/e/1e12)
# 3. compactness ladder: Omega/omega ~ kappa * GM/(c^2 R)
lad=[('Bench mercury rotor',170.07,0.2),('Earth',5.972e24,6.371e6),('Sun',1.989e30,6.957e8),('White dwarf (Sirius B)',1.02*1.989e30,5.8e6),
     ('Neutron star (1.4 Sun, 12 km)',1.4*1.989e30,1.2e4),('Black hole (edge)',1.0,None)]
L=[]
for name,M,R in lad:
    comp=0.5 if R is None else G*M/(c*c*R)
    L.append(dict(name=name,compactness=comp))
out['compactness']=L
json.dump(out,open('ideal_results.json','w'),indent=1)
print(json.dumps(out,indent=1))
