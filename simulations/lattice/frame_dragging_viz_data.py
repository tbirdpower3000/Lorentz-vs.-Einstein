"""Export the fields behind the frame-dragging test for the 3D visualization page.

Reruns the spinning source (40 time units, a few minutes) at the same grid as
frame_dragging_3d.py, recomputes the medium's index n and swirl u from it, and
writes small samples of them, together with the gyroscope turn measured by the
main run, to results/frame_dragging_viz.json.

Run: python frame_dragging_viz_data.py 256 0.25   (after frame_dragging_3d.py 256 0.25)
"""
import os, json
import numpy as np
import cupy as cp
import frame_dragging_3d as F


def main():
    main_json = os.path.join(F.OUT, 'frame_dragging_3d%s.json' % F.TAG)
    R = json.load(open(main_json))
    s = F.run_source(+F.M_SRC)
    G = R['G_lattice']
    pot = F.isolated_potential(s['e'])
    n = 1 + 2 * G * pot
    u = [4 * G * F.isolated_potential(q) for q in s['p']]
    N, DX, c = F.N, F.DX, F.N // 2
    ax = (np.arange(N) - N / 2 + 0.5) * DX
    # swirl and index along the x axis in the equator (x > 0)
    line = slice(c, N)
    out = {'grid': N, 'dx': DX, 'R_source': F.R_SRC, 'tube': F.TUBE, 'winding': F.M_SRC,
           'R_probe': F.R_PRB, 'probe_pattern': F.L_PRB, 'G': G,
           'source': R['source'], 'prediction': R['prediction'], 'n_minus_1_at_probe': R['n_minus_1_at_probe']}
    out['axis_r'] = ax[line].round(3).tolist()
    out['axis_uphi'] = cp.asnumpy(u[1][c, c, line]).astype(float).tolist()   # u_y on the +x axis = u_phi
    out['axis_n_minus_1'] = cp.asnumpy(n[c, c, line] - 1).astype(float).tolist()
    # equatorial-plane vector field, every k cells
    k = max(1, N // 32)
    idx = np.arange(k // 2, N, k)
    ii = cp.asarray(idx)
    plane = lambda f: cp.asnumpy(f[c][ii][:, ii]).astype(float)
    out['plane_xy'] = ax[idx].round(3).tolist()
    out['plane_ux'] = np.round(plane(u[0]), 9).tolist()
    out['plane_uy'] = np.round(plane(u[1]), 9).tolist()
    # meridional plane (x, z at y = 0): u_phi = u_y
    out['merid_uphi'] = np.round(cp.asnumpy(u[1][ii][:, c][:, ii]).astype(float), 9).tolist()
    # source energy density cross-section in (rho, z), rho = x > 0
    sl = slice(c, c + int(12 / DX))
    zs = slice(c - int(5 / DX), c + int(5 / DX))
    e = cp.asnumpy(s['e'][zs, c, sl])
    out['src_rho'] = ax[sl].round(3).tolist()
    out['src_z'] = ax[zs].round(3).tolist()
    out['src_e'] = np.round(e / e.max(), 4).tolist()
    out['probes'] = [dict(label=p['label'], Omega=p['Omega'], ratio=p['ratio_to_GR_for_this_body'],
                          t=p['t'], angle=p['angle']) for p in R['probes']]
    with open(os.path.join(F.OUT, 'frame_dragging_viz%s.json' % F.TAG), 'w') as f:
        json.dump(out, f, separators=(',', ':'))
    print('wrote', os.path.getsize(os.path.join(F.OUT, 'frame_dragging_viz%s.json' % F.TAG)), 'bytes')


if __name__ == '__main__':
    main()
