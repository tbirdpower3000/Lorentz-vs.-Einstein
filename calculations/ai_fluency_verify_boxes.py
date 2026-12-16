"""Hand-checkable numbers, one per project page (AI Fluency page, Discernment section).
Each line: page, formula, inputs, result. Run: python3 verify_boxes.py"""
from math import *
c=299792458.0; G=6.67430e-11; hbar=1.054571817e-34; kB=1.380649e-23; g0=9.80665
GMsun=1.32712440018e20; Rsun=6.957e8; GMe=3.986004418e14; Re=6.371e6
rows=[]
def r(page,formula,val,unit,target): rows.append((page,formula,val,unit,target))
# 1 big picture: muon gamma=10 surviving 15 km, c*tau=658.6 m
g=10; b=sqrt(1-1/g**2); ct=c*2.1969811e-6
r("How objects interact with space","exp(-15 km/(γβcτ)), γ=10, cτ=658.6 m",exp(-15000/(g*b*ct))*100,"%","10.1%")
# 2 flow chart: n-1 at Sun's surface
r("Derivatives and limits flow chart","n−1 = 2GM/(Rc²) at the Sun's surface",2*GMsun/(Rsun*c**2),"","4.24e-6")
# 3 aether notes: MM 1887 expected shift
r("Aether hypothesis notes","ΔN = 2L(v/c)²/λ, L=11 m, v=30 km/s, λ=550 nm",2*11*(3e4/c)**2/550e-9,"fringe","0.40")
# 4 modern lorentzian: CMB beta
r("Modern Lorentzian aether","β = v/c, v=369.8 km/s",369.8e3/c,"","1.23e-3")
# 5 near light: CMB ahead at 0.99c
r("Near-light bodies and space","T·√((1+β)/(1−β)), T=2.7255 K, β=0.99",2.7255*sqrt(1.99/0.01),"K","38.45 K")
# 6 gravity medium: GPS net
a=Re+20183e3  # GPS orbit radius 26,554 km
grav=GMe/c**2*(1/Re-1/a)*86400e6; vel=GMe/a/(2*c**2)*86400e6
r("Gravity as a medium","GM/c²(1/R−1/r) − v²/2c², per day (GPS)",grav-vel,"µs/day","38.5 (45.7 − 7.2)")
# 7 tesla freq: Pound-Rebka
r("Tesla, frequency and gravity","gh/c², h=22.5 m",g0*22.5/c**2,"","2.46e-15")
# 8 high voltage: photon rocket thrust per kW
r("High-voltage experiments and space","F = P/c, P=1 kW",1000/c*1e6,"µN","3.34 µN/kW")
# 9 alaska: plasma frequency
r("Alaska Geophysical Institute","f_p = 8.98·√n_e Hz, n_e=1e12 m^-3",8.98*sqrt(1e12)/1e6,"MHz","8.98 MHz")
# 10 simulator: Frisch-Smith no-dilation survival
r("Space physics simulator","exp(−t/τ), t=1907 m/(0.995c), τ=2.197 µs",exp(-(1907/(0.995*c))/2.1969811e-6)*100,"%","~5.5% (31 of 563/h)")
# 11 cloud chamber: dry ice gas volume
r("Home cloud chamber","453.6 g / 44.01 g/mol × 24.5 L/mol",453.6/44.01*24.5,"L","≈250 L")
# 11a logger
r("Cloud chamber logger","±√N/N for N=100 counts",sqrt(100)/100*100,"%","10%")
# 12 experiments: Foucault
r("Experiments: home and Stony Brook","15.04°/h × sin(40.9°)",15.041*sin(radians(40.9)),"°/h","9.85°/h")
# 13 pump
Q=40*3.785411784e-3/60; H=9*0.3048
r("Tesla disc pump study","ρgQH, 40 gpm at 9 ft, vs 1/12 hp = 62.1 W",1000*g0*Q*H,"W","68 W (>62 W input)")
# 14 workbook: steel shear wave
r("Deriving the medium","c_T = √(G/ρ), G=79 GPa, ρ=7850 kg/m³",sqrt(79e9/7850),"m/s","≈3,180 m/s")
# 15 seismograph: pion range
r("Seismograph of the forces","ħc/(m_π c²) = 197.327/139.570 MeV·fm",197.3269804/139.57039,"fm","1.414 fm")
# 16 research path: analogue Hawking constant
r("Free-thinker research path","ħ/(2π k_B) (Hawking T per 1/s of surface gravity)",hbar/(2*pi*kB),"K·s","1.216e-12")
# 17 competing theories: GW170817
Mpc=3.0857e22
r("Competing theories of space","Δt·c/D, Δt=1.7 s, D=40 Mpc",1.7*c/(40*Mpc),"","4e-16 (bound uses −3e-15..7e-16)")
# 18 bell: CMB-frame offset
r("Bell tests and a preferred now","βL/c, β=1.234e-3, L=15.3 km",1.234e-3*15300/c*1e9,"ns","63 ns")
# 19 grain: lattice -> xi
r("Grain-size prediction","ξ = ℓ/√12, ℓ=9.3e-28 m",9.3e-28/sqrt(12),"m","2.7e-28 m (LHAASO)")
# 20 vacuum: rho_L c^2
r("Vacuum energy test","ρ_Λ c², ρ_Λ=5.84e-27 kg/m³",5.84e-27*c**2,"J/m³","5.25e-10")
# 21 lagrangian: light bending
r("The medium as a Lagrangian","4GM/(c²b), b = R_sun, in arcsec",4*GMsun/(c**2*Rsun)*206264.806,"″","1.75″")
# 22 circle square: speed circle angle
bb=0.6; gg=1/sqrt(1-bb**2)
r("Circle and square of c","θ = atan(βγ), β=0.6",degrees(atan(bb*gg)),"°","36.87°")
# glossary
mu0=1.25663706212e-6; eps0=8.8541878128e-12
r("Glossary and reading map","Z0 = √(μ0/ε0)",sqrt(mu0/eps0),"Ω","376.73 Ω")
# 23 glider
r("Balloon-launched return glider","glide ≈ height × L/D, 30 km × 10.7 (mean of 12 → 8.8)",30*10.7,"km","≈321 km")
# 24 rockoon
r("Rockoon propellant study","Δv = Isp·g0·ln(1/(1−0.55)), Isp=200 s",200*g0*log(1/0.45),"m/s","1,566 m/s (before drag, gravity)")
# 25 delegation
r("Who does what","1024³ cells × 3 fields × 4 bytes",1024**3*3*4/1e9,"GB","12.9 GB > 12 GB card")
for p,f,v,u,t in rows: print(f"{p:38s} | {f:58s} | {v:.4g} {u} | page: {t}")
