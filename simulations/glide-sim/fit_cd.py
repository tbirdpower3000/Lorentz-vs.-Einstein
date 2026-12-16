"""Fit the simulator's generic low-Re section drag model to NeuralFoil polars of several
8-12% sailplane / flying-wing airfoils. Output coefficients go into GS.cdProfile."""
import numpy as onp, aerosandbox as asb, neuralfoil as nf
from scipy.optimize import least_squares
x = 0.5 * (1 - onp.cos(onp.linspace(0, onp.pi, 81)))
yt = 0.5 * (0.2969 * onp.sqrt(x) - 0.1260 * x - 0.3516 * x**2 + 0.2843 * x**3 - 0.1015 * x**4)
yc = 0.02 * onp.sin(onp.pi * x) * (1 - 1.3 * x)
hab = asb.Airfoil(name='hab', coordinates=onp.vstack([onp.c_[x, yc + yt][::-1], onp.c_[x, yc - yt][1:]]))
foils = [hab, asb.Airfoil('sd7037'), asb.Airfoil('mh45'), asb.Airfoil('naca0010'), asb.Airfoil('naca2412'), asb.Airfoil('e387')]
def cl0_thin(af):
    # thin-airfoil cl at zero angle, from the mean line: cl0 = -2 pi alpha_L0
    th = onp.linspace(0, onp.pi, 401)[1:-1]; u = 0.5 * (1 - onp.cos(th))
    zc = onp.array(af.local_camber(u)); dz = onp.gradient(zc, u)
    aL0 = -onp.trapezoid(dz * (onp.cos(th) - 1), th) / onp.pi
    return -2 * onp.pi * aL0
data = []
for af in foils:
    tc = af.max_thickness(); c0t = cl0_thin(af); print(af.name, 'tc', round(tc,3), 'thin-airfoil cl0', round(c0t,3))
    for Re in [5e4, 8e4, 1.2e5, 2e5, 3e5, 5e5, 8e5]:
        al = onp.linspace(-3, 11, 29)
        r = nf.get_aero_from_airfoil(af, alpha=al, Re=Re, model_size='xxlarge')
        cl, cd = onp.array(r['CL']), onp.array(r['CD'])
        clmax = cl.max(); i = cl.argmax()
        for c, d in zip(cl[:i], cd[:i]):
            if -0.1 < c < 0.92 * clmax: data.append((af.name, tc, Re, c, d, c0t))
D = onp.array([(t, R, c, d, z) for (_, t, R, c, d, z) in data])
names = [n for (n, *_ ) in data]
def model(p, tc, Re, cl, cl0):
    a0, a1, b0, b1, k, m, c0, d = p
    ff = (1 + 2 * tc + 60 * tc**4) / (1 + 0.2 + 60e-4)
    clm = k * cl0 + m
    return (a0 + a1 / onp.sqrt(Re)) * ff + b0 * (2e5 / Re)**b1 * (cl - clm)**2 + c0 * onp.maximum(0, cl - clm - d)**3
def resid(p): return (model(p, D[:, 0], D[:, 1], D[:, 2], D[:, 4]) - D[:, 3]) / D[:, 3]
fit = least_squares(resid, [0.003, 3.0, 0.01, 0.25, 0.7, 0.1, 0.05, 0.3])
p = fit.x; e = resid(p)
print('coefficients a0,a1,b0,b1,k,m,c0,d =', [round(v, 5) for v in p])
print(f'relative error: rms {onp.sqrt((e**2).mean())*100:.1f}%  90% within {onp.percentile(abs(e),90)*100:.0f}%')
for n in sorted(set(names)):
    m = onp.array([q == n for q in names]); print(f'  {n:10s} mean {e[m].mean()*100:+5.1f}%  rms {onp.sqrt((e[m]**2).mean())*100:4.1f}%')
