"""Independent checks for the STL glide test simulator (glidesim-core.js).
1. AeroSandbox VLM on the glider built from the DESIGN numbers (geometry.md), not from the STL.
2. NeuralFoil (neural net trained on XFoil) profile drag of the glider's own airfoil vs the simulator's cd model.
Run: python3 verify_glidesim.py   (needs aerosandbox, neuralfoil)
"""
import math, json, subprocess, numpy as onp
import aerosandbox as asb, aerosandbox.numpy as np
import neuralfoil as nf

# ---- the design airfoil: 10% NACA thickness + yc = 0.02 sin(pi x)(1-1.3x) ----
x = 0.5 * (1 - onp.cos(onp.linspace(0, onp.pi, 81)))
yt = 0.5 * (0.2969 * onp.sqrt(x) - 0.1260 * x - 0.3516 * x**2 + 0.2843 * x**3 - 0.1015 * x**4)
yc = 0.02 * onp.sin(onp.pi * x) * (1 - 1.3 * x)
up = onp.c_[x, yc + yt][::-1]; lo = onp.c_[x, yc - yt][1:]
af = asb.Airfoil(name='hab', coordinates=onp.vstack([up, lo]))

# ---- 1. VLM from design numbers (metres, x aft, y right, z up; root LE at x = 0.18 from the pod nose) ----
HALF, CR, CT, SW, DIH, WASH = 0.60, 0.32, 0.16, 25, 2, -3
xle0 = 0.18
def xs(y, tw):
    c = CR - (CR - CT) * y / HALF
    return asb.WingXSec(xyz_le=[xle0 + y * math.tan(math.radians(SW)), y, y * math.tan(math.radians(DIH))], chord=c, twist=tw, airfoil=af)
wing = asb.Wing(name='w', symmetric=True, xsecs=[xs(0, 0), xs(HALF, WASH)])
S, cbar, b = wing.area(), wing.mean_aerodynamic_chord(), wing.span()
ap = asb.Airplane(wings=[wing], s_ref=S, c_ref=cbar, b_ref=b, xyz_ref=[0, 0, 0])
res = {}
for a in [0, 4]:
    res[a] = asb.VortexLatticeMethod(ap, asb.OperatingPoint(velocity=14, alpha=a), spanwise_resolution=20,
                                     chordwise_resolution=8, spanwise_spacing_function=np.cosspace).run()
CLa = (res[4]['CL'] - res[0]['CL']) / math.radians(4)
Cma = (res[4]['Cm'] - res[0]['Cm']) / math.radians(4)
xnp = -Cma / CLa * cbar
xmac = wing.mean_aerodynamic_chord_le_x() if hasattr(wing, 'mean_aerodynamic_chord_le_x') else None
asbres = dict(S=S, cbar=cbar, b=b, CL0=float(res[0]['CL']), CLa=float(CLa), xnp_wing_only=float(xnp),
              Cm0_about_x0=float(res[0]['Cm']))
print('AeroSandbox VLM (design numbers):', json.dumps(asbres, indent=1))

# ---- simulator on the STL (same wing, through the mesh) ----
out = subprocess.run(['node', 'tests/run_node.js', 'models/hab-glider-full.stl', '1.668'], capture_output=True, text=True).stdout
d = json.loads(out)
xnp_wing = d['xnp'] + d['dCmaBody'] / d['CLa'] * d['ref']['cbar']   # remove the body term for a like-for-like check
# simulator x is measured from the pod nose; root LE design 0.18 m from nose -> same frame as above
Cm0_sim_x0 = d['Cm0'] + d['CL0'] * (0 - d['xref']) / d['ref']['cbar']
print('Simulator (STL):', json.dumps(dict(S=d['ref']['S'], cbar=d['ref']['cbar'], CL0=d['CL0'], CLa=d['CLa'],
      xnp_wing_only=xnp_wing, xnp_with_body=d['xnp'], Cm0_about_x0=Cm0_sim_x0), indent=1))

# ---- 2. profile drag: NeuralFoil vs simulator model ----
print('\nProfile drag of the glider airfoil (NeuralFoil xxlarge, ncrit 9 / simulator model):')
def sim_cd_old(cl, Re, tc=0.10, clm=0.35):
    cdmin = 0.0044 + 3.3 / math.sqrt(max(Re, 2e4))
    ff = (1 + 2 * tc + 60 * tc**4) / (1 + 0.2 + 60e-4)
    k2 = 0.010 * (2e5 / max(Re, 2e4))**0.25
    return cdmin * ff + k2 * (cl - clm)**2
P = dict(a0=0.00006, a1=4.48126, b0=0.01551, b1=0.18969, k=0.77155, m=0.1707, c0=0.00769, d=0.22175)  # = GS.CD
def sim_cd(cl, Re, tc=0.10, cl0=0.011):
    ff = (1 + 2 * tc + 60 * tc**4) / (1 + 0.2 + 60e-4); clm = P['k'] * cl0 + P['m']; dc = cl - clm
    return (P['a0'] + P['a1'] / math.sqrt(Re)) * ff + P['b0'] * (2e5 / Re)**P['b1'] * dc**2 + P['c0'] * max(0, dc - P['d'])**3
rows = []
for Re in [6e4, 1e5, 1.5e5, 2e5, 3e5, 5e5]:
    alphas = onp.linspace(-4, 12, 33)
    r = nf.get_aero_from_airfoil(af, alpha=alphas, Re=Re, model_size='xxlarge')
    cl, cd = onp.array(r['CL']), onp.array(r['CD'])
    for target in [0.2, 0.4, 0.6, 0.8]:
        i = onp.argmin(abs(cl - target))
        rows.append((Re, target, float(cl[i]), float(cd[i]), sim_cd(float(cl[i]), Re)))
    print(f"Re {Re:8.0f}: clmax ~{cl.max():.2f} at {alphas[cl.argmax()]:.1f} deg; " +
          "  ".join(f"cl {c:.2f}: {nfcd:.4f}/{sc:.4f}" for (_, _, c, nfcd, sc) in rows[-4:]))
err = [ (sc - c) / c for (_, _, _, c, sc) in rows ]
print(f"simulator / NeuralFoil cd: mean {onp.mean(err)*100:+.1f}%, range {min(err)*100:+.0f}% to {max(err)*100:+.0f}%")
