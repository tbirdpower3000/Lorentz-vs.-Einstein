"""Step 7a: does the medium drag light through a moving region by Fresnel's 1 - 1/n^2?

In 1851 Fizeau measured that light in moving water is dragged along by only a
fraction f = 1 - 1/n^2 of the water's speed (Fresnel's drag coefficient). That
number is what makes moving experiments unable to see the ether. Step 7b uses it
to fix the frame-dragging strength without borrowing it from general relativity.

Here we ask whether the lattice medium produces Fresnel's coefficient by itself.
A wave ("light", the field psi) is sent through a region of "glass" moving at v:

  * glass made of the medium:  the region is a domain of the other phi^4 vacuum,
    bounded by a kink and an antikink moving at v (the walls are exact boosted
    solutions, Lorentz-contracted). Inside it psi gains a mass M through a
    coupling M^2 f(chi) psi^2, so it travels slower: group speed u' = k/omega.
    Nothing about drag is put in.
  * still index moved along:   n(x - vt)^2 psi_tt = psi_xx with the same n = 1/u'.
    The index pattern moves, but the medium carrying the wave does not flow.

The wave packet's speed inside the region is measured from its energy centroid.
Fresnel predicts V = u' + (1 - u'^2) v; full drag V = u' + v; the still index V = u'.

Run: python fresnel_drag_1d.py   (about 2 min on an RTX 3060)
"""
import os, json, math, time
import numpy as np
import cupy as cp
from lattice import gpu_name
import plotstyle as ps
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), 'results')
DX, DT = 0.1, 0.05
LX = 2600.0
NX = int(LX / DX)
x = cp.arange(NX, dtype=cp.float64) * DX
M, W0 = 1.0, 1.25                      # mass inside the glass, frequency in the glass's frame
U0 = math.sqrt(W0 ** 2 - M ** 2) / W0  # group speed inside the glass at rest (0.6)
NIDX = 1 / U0
LD, A0, X0, SIG = 400.0, 900.0, 600.0, 25.0
SPONGE = 200.0
damp = cp.asarray(0.5 * (np.clip((SPONGE - x.get()) / SPONGE, 0, 1) ** 2
                         + np.clip((x.get() - (LX - SPONGE)) / SPONGE, 0, 1) ** 2))


def glass(t, v):
    g = 1 / math.sqrt(1 - v * v)
    a = A0 + v * t
    b = a + LD / g
    cl = cp.tanh(g * (x - a) / math.sqrt(2))
    cr = cp.tanh(g * (x - b) / math.sqrt(2))
    return ((1 + cl) / 2) * ((1 - cr) / 2), a, b


def run(v, kind):
    g = 1 / math.sqrt(1 - v * v)
    w = W0 / (g * (1 - v))             # lab frequency that is W0 in the glass's frame
    pk = lambda t: (cp.exp(-((x - X0 - t) ** 2) / (2 * SIG ** 2)) * cp.cos(w * (x - X0 - t))).astype(cp.float64)
    prev, cur = pk(-DT), pk(0.0)
    ts, cs, es = [], [], []
    t = 0.0
    T = (LD + (A0 - X0) + 400) / max(0.2, U0 + 0.7 * v) + 200
    nstep = int(T / DT)
    for k in range(nstep):
        f, a, b = glass(t, v)
        lap = (cp.roll(cur, -1) - 2 * cur + cp.roll(cur, 1)) / DX ** 2
        if kind == 'medium':
            acc = lap - M ** 2 * f * cur
        else:
            acc = lap / (1 + (NIDX ** 2 - 1) * f)
        nxt = (2 * cur - prev + DT ** 2 * acc - DT * damp * (cur - prev)) / (1 + 0 * damp)
        prev, cur = cur, nxt
        t += DT
        if k % 20 == 0:
            vel = (cur - prev) / DT
            e = 0.5 * vel ** 2 + 0.5 * ((cp.roll(cur, -1) - cur) / DX) ** 2
            if kind == 'medium':
                e = e + 0.5 * M ** 2 * f * cur ** 2
            else:
                e = e * (1 + 0 * f)
            m = (x > a + 15) & (x < b - 15)
            ein = float(cp.sum(e * m))
            cin = float(cp.sum(e * m * x)) / max(ein, 1e-30)
            ts.append(t); cs.append(cin); es.append(ein)
    ts, cs, es = map(np.array, (ts, cs, es))
    # window: packet well inside, before it reaches the far wall
    gam = 1 / math.sqrt(1 - v * v)
    a_t = A0 + v * ts
    b_t = a_t + LD / gam
    ok = (es > 0.85 * es.max()) & (cs > a_t + 3 * SIG * U0 + 15) & (cs < b_t - 3 * SIG * U0 - 15)
    if ok.sum() < 10:
        ok = es > 0.85 * es.max()
    V = np.polyfit(ts[ok], cs[ok], 1)[0]
    return float(V), int(ok.sum())


def main():
    t0 = time.time()
    vs = [-0.3, -0.2, -0.1, -0.05, 0.0, 0.05, 0.1, 0.2, 0.3]
    R = {'gpu': gpu_name(), 'dx': DX, 'dt': DT, 'M': M, 'omega_glass_frame': W0, 'u_rest_theory': U0,
         'n_equiv': NIDX, 'fresnel_coefficient_theory': 1 - U0 ** 2, 'rows': []}
    for v in vs:
        Vm, nm = run(v, 'medium')
        Vs, ns = run(v, 'still')
        rel = (U0 + v) / (1 + U0 * v)
        R['rows'].append(dict(v=v, V_medium=Vm, V_still_index=Vs, relativistic=rel,
                              fresnel_linear=U0 + (1 - U0 ** 2) * v, full_drag=U0 + v, n_fit=[nm, ns]))
        print('v=%+.2f  glass of medium: V=%.5f (relativistic addition %.5f)   still index: V=%.5f   (%d,%d pts)'
              % (v, Vm, rel, Vs, nm, ns))
    rows = R['rows']
    V0m = [r['V_medium'] for r in rows if r['v'] == 0][0]
    V0s = [r['V_still_index'] for r in rows if r['v'] == 0][0]
    small = [r for r in rows if 0 < abs(r['v']) <= 0.1]
    fm = np.polyfit([r['v'] for r in small], [r['V_medium'] - V0m for r in small], 1)[0]
    fs = np.polyfit([r['v'] for r in small], [r['V_still_index'] - V0s for r in small], 1)[0]
    R['u_rest_measured'] = V0m
    R['drag_coefficient_medium'] = float(fm)
    R['drag_coefficient_still_index'] = float(fs)
    R['fresnel_from_measured_u'] = 1 - V0m ** 2
    print('rest speed in glass %.5f (theory %.5f); drag coefficient: medium %.4f, Fresnel 1-u^2 %.4f, still index %.4f'
          % (V0m, U0, fm, 1 - V0m ** 2, fs))
    R['seconds'] = time.time() - t0
    json.dump(R, open(os.path.join(OUT, 'fresnel_drag_1d.json'), 'w'), indent=1)
    plot(R)


def plot(R):
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    v = np.array([r['v'] for r in R['rows']])
    vv = np.linspace(-0.32, 0.32, 100)
    u = R['u_rest_theory']
    ax.plot(vv, u + vv, color=ps.TEXT2, ls=':', lw=1.2, label='full drag  u′ + v')
    ax.plot(vv, (u + vv) / (1 + u * vv), color=ps.TEXT2, ls='--', lw=1.2, label='Fresnel / relativistic  (u′+v)/(1+u′v)')
    ax.plot(vv, u + 0 * vv, color=ps.TEXT2, ls='-.', lw=1, label='no drag  u′')
    ax.plot(v, [r['V_medium'] for r in R['rows']], 'o', color=ps.BLUE, ms=7, label='glass made of the medium (measured)')
    ax.plot(v, [r['V_still_index'] for r in R['rows']], 's', color=ps.VIOLET, ms=6, label='still index moved along (measured)')
    ax.set_xlabel('speed of the glass, v (c = 1)')
    ax.set_ylabel('speed of light inside it, lab frame')
    ax.set_title('Drag coefficient: medium %.3f, Fresnel %.3f, still index %.3f'
                 % (R['drag_coefficient_medium'], R['fresnel_from_measured_u'], R['drag_coefficient_still_index']))
    ax.legend(fontsize=8)
    fig.savefig(os.path.join(OUT, 'fresnel_drag_1d.png'))


if __name__ == '__main__':
    import sys
    if sys.argv[-1] == '--plot-only':
        plot(json.load(open(os.path.join(OUT, 'fresnel_drag_1d.json'))))
    else:
        main()
