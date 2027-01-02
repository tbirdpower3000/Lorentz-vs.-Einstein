"""Section 15: metallurgy for a series high-voltage disc stack, a bench Faraday disc that does work, and the near-c numbers.
Run: python3 hv_stack_numbers.py -> hv_stack_results.json"""
import json, math
c=2.99792458e8; nu_p=0.3; SF=1.5
# yield strength (Pa), density (kg/m3): Wikipedia, Dec 2026 (mild steel ~250 MPa is a typical textbook value)
MAT={'Maraging steel 300':(2.0e9,8100),'Beryllium copper (peak aged)':(1.4e9,8250),'Ti-6Al-4V':(0.88e9,4430),
     'Aluminium 7075-T6':(0.48e9,2810),'Mild steel':(0.25e9,7850)}
def vmax(s,rho,sf=SF): return math.sqrt(4*s/((3+nu_p)*rho*sf))   # bore hoop stress of a spinning disc with a small hole
R=0.2; N=40; t=5e-3
rows=[]
for k,(s,rho) in MAT.items():
    v=vmax(s,rho); row=dict(material=k,yield_MPa=s/1e6,density=rho,vmax=v,rpm=v/R*60/2/math.pi,v_burst=vmax(s,rho,1))
    for B in (1.0,2.0,5.0,20.0): row[f'V_disc_B{int(B)}']=0.5*B*v*R
    row['V_stack_B5']=N*row['V_disc_B5']
    m=rho*math.pi*R*R*t; row['KE_stack_MJ']=N*0.25*m*v*v/1e6
    rows.append(row)
out={'R':R,'N':N,'disc_t':t,'SF':SF,'materials':rows}
# bench Faraday disc (copper, R 5 cm, ~0.3 T average from NdFeB ring magnets: an assumption to replace by a gaussmeter reading)
Rb=0.05; Bb=0.3; w=3000*2*math.pi/60
emf=0.5*Bb*w*Rb*Rb
I=10.0; tq=0.5*Bb*I*Rb*Rb; r_drum=0.005; Fl=tq/r_drum
out['bench']=dict(R=Rb,B=Bb,rpm=3000,emf_mV=emf*1e3,mV_per_rpm=emf*1e3/3000,
  disc_ohm=math.log(Rb/0.005)/(2*math.pi*5.96e7*0.002),
  motor_I=I,torque_Nm=tq,lift_force_N=Fl,lift_mass_g=Fl/9.80665*1e3,work_J_0p5m=Fl*0.5)
# near c, 170 kg stack
m=170.07
for b in (0.5,0.9,0.99,0.999):
    g=1/math.sqrt(1-b*b); out[f'c_{b}']=dict(gamma=g,KE_J=(g-1)*m*c*c,length_frac=1/g,frac_world_energy=(g-1)*m*c*c/6.2e20)
out['rim_vs_c']=vmax(2.0e9,8100,1)/c
json.dump(out,open('hv_stack_results.json','w'),indent=1)
print(json.dumps(out,indent=1))
