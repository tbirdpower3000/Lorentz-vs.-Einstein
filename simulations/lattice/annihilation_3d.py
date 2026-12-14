"""Step 5: matter turning into radiation in 3D.

A ball of the "other" vacuum (phi = +1 inside, -1 outside) is a closed phi^4
domain wall: a 3D kink that is its own antikink. Its tension pulls it in, it
speeds up, the wall meets itself at the centre and annihilates. Where does the
energy go?

Measured (all from the lattice field):
  * the wall radius R(t) along a lattice axis and along a body diagonal, and the
    thin-wall prediction with relativistic wall energy sigma*4 pi R^2*gamma
    conserved:  dR/dt = -sqrt(1 - R^4/R0^4)
  * the fraction of the energy that leaves the centre (radiated), against time
  * whether the radiation is the same along axes and diagonals (grain anisotropy)
  * the radiation's frequency at a far probe: in phi^4 it must be above the mass
    gap sqrt 2, i.e. massive ripples, not light. Flagged in the write-up.

Run: python annihilation_3d.py [N] [dx]     (defaults 256, 0.2)
"""
import sys, os, json, math, time
import numpy as np
import cupy as cp
from lattice import Lattice, gpu_name
import plotstyle as ps
import matplotlib.pyplot as plt
from dispersion_3d import measure_omega

OUT = os.path.join(os.path.dirname(__file__), 'results')
N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 256
DX = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2
DT = DX / 5
L = N * DX
R0 = 10.0
R_SPONGE = 20.0
R_IN = 13.0
T_END = 80.0


def main():
    ax = (cp.arange(N, dtype=cp.float32) - N / 2 + 0.5) * DX
    damp = cp.zeros((N, N, N), cp.float32)
    phi0 = cp.zeros((N, N, N), cp.float32)
    inner = cp.zeros((N, N, N), cp.float32)
    cone_axis = cp.zeros((N, N, N), cp.float32)
    cone_diag = cp.zeros((N, N, N), cp.float32)
    for z0 in range(0, N, 32):
        Z, Y, X = cp.meshgrid(ax[z0:z0 + 32], ax, ax, indexing='ij')
        r = cp.sqrt(X * X + Y * Y + Z * Z)
        d = cp.maximum(r - R_SPONGE, 0) / (L / 2 - R_SPONGE)
        damp[z0:z0 + 32] = 0.5 * d * d
        phi0[z0:z0 + 32] = -cp.tanh((r - R0) / math.sqrt(2))      # +1 inside, -1 outside, at rest
        inner[z0:z0 + 32] = (r < R_IN)
        shell = (r > 15) & (r < 19)
        rs = cp.maximum(r, 1e-6)
        cmax = cp.maximum(cp.maximum(cp.abs(X), cp.abs(Y)), cp.abs(Z)) / rs   # cos to nearest axis
        cdiag = (cp.abs(X) + cp.abs(Y) + cp.abs(Z)) / (math.sqrt(3) * rs)       # cos to nearest diagonal
        cone_axis[z0:z0 + 32] = shell & (cmax > math.cos(math.radians(20)))
        cone_diag[z0:z0 + 32] = shell & (cdiag > math.cos(math.radians(20)))
    del Z, Y, X, r, d, rs, cmax, cdiag, shell
    lat = Lattice((N, N, N), DX, DT, 'phi4', damp=damp)
    lat.set(phi0, phi0)
    del phi0
    lat.step()
    E0 = lat.energy()
    m = N // 2
    diag_idx = cp.arange(m, N)                  # points (i,i,i) along the body diagonal
    r_axis = cp.asnumpy(ax[m:])
    r_diag = cp.asnumpy(ax[m:]) * math.sqrt(3)
    probe_i = m + int(round(17.0 / DX))
    rows, probe, tprobe = [], [], []
    flux_axis = flux_diag = 0.0
    vol_axis = float(cp.sum(cone_axis)); vol_diag = float(cp.sum(cone_diag))
    nsteps = int(T_END / DT)
    every_e = int(round(0.5 / DT)); every_r = max(1, int(round(0.1 / DT)))
    for k in range(nsteps):
        if k % every_r == 0:
            la = cp.asnumpy(lat.a[m, m, m:])
            ld = cp.asnumpy(lat.a[diag_idx, diag_idx, diag_idx])
            Ra = first_crossing(r_axis, la); Rd = first_crossing(r_diag, ld)
            row = [lat.t, Ra, Rd, np.nan]
            if k % every_e == 0:
                e = lat.energy_density()
                row[3] = float(cp.sum(e * inner, dtype=cp.float64)) * DX ** 3
                flux_axis += float(cp.sum(e * cone_axis, dtype=cp.float64)) / vol_axis
                flux_diag += float(cp.sum(e * cone_diag, dtype=cp.float64)) / vol_diag
            rows.append(row)
        probe.append(lat.a[m, m, probe_i].copy()); tprobe.append(lat.t)   # copy: buffers rotate
        lat.step()
    probe = np.array([float(p) for p in cp.stack(probe).get()]); tprobe = np.array(tprobe)
    rows = np.array(rows)
    t, Ra, Rd, Ein = rows.T
    # thin-wall prediction
    tt = np.linspace(0, 20, 2001)
    Rth = [R0]
    for i in range(1, len(tt)):
        R = Rth[-1]
        Rth.append(max(R - (tt[1] - tt[0]) * math.sqrt(max(1 - (R / R0) ** 4, 0)) - (1e-4 if R == R0 else 0), 0))
    Rth = np.array(Rth)
    # collapse time: first time the axis radius goes below 1
    tc = float(t[np.where(np.nan_to_num(Ra, nan=0) < 1.0)[0][0]]) if np.any(np.nan_to_num(Ra, nan=0) < 1.0) else None
    tc_th = float(tt[np.where(Rth < 1.0)[0][0]])
    # wall speed near R = 3 along axis and diagonal
    def speed_at(R, rr):
        ok = ~np.isnan(R)
        tt_, R_ = t[ok], R[ok]
        j = np.where(R_ < rr)[0]
        if len(j) == 0 or j[0] < 3:
            return None
        j = j[0]
        return float(-(R_[j + 1] - R_[j - 2]) / (tt_[j + 1] - tt_[j - 2]))
    late = (tprobe > 35) & (tprobe < 75)
    y = probe[late] - probe[late].mean()
    sp = np.abs(np.fft.rfft(y * np.hanning(len(y)), 16 * len(y)))
    fr = 2 * math.pi * np.fft.rfftfreq(16 * len(y), DT)
    band = (fr > 0.3) & (fr < 12)
    w_probe = float(fr[band][np.argmax(sp[band])])
    spectrum = dict(omega=fr[band][::8].tolist(), power=(sp[band][::8] / sp[band].max()).tolist())
    sel = ~np.isnan(Ein)
    frac = 1 - Ein[sel] / E0
    R = {'gpu': gpu_name(), 'N': N, 'dx': DX, 'dt': DT, 'box': L, 'R0': R0, 'E0': E0,
         'E0_thin_wall': 4 * math.pi * R0 ** 2 * 2 * math.sqrt(2) / 3,
         'collapse_time_axis': tc, 'collapse_time_thin_wall': tc_th,
         'wall_speed_R6_axis': speed_at(Ra, 6.0), 'wall_speed_R6_diag': speed_at(Rd, 6.0),
         'wall_speed_R6_thin_wall': math.sqrt(1 - (6 / R0) ** 4),
         'radiated_fraction': dict(t=t[sel].tolist(), frac=frac.tolist()),
         'radiation_energy_axis_vs_diag': flux_axis / flux_diag,
         'probe_frequency': w_probe, 'probe_spectrum': spectrum,
         'probe_series': dict(t=tprobe[::5].tolist(), phi=probe[::5].tolist()), 'mass_gap': math.sqrt(2),
         'R_axis': dict(t=t.tolist(), R=Ra.tolist()), 'R_diag': dict(t=t.tolist(), R=Rd.tolist()),
         'R_thin_wall': dict(t=tt.tolist(), R=Rth.tolist())}
    for tq in (20, 40, 80):
        j = np.argmin(np.abs(t[sel] - tq))
        R['radiated_by_t%d' % tq] = float(frac[j])
    print('E0 = %.2f (thin wall %.2f); collapse t = %s (thin wall %.2f)'
          % (E0, R['E0_thin_wall'], tc, tc_th))
    print('wall speed at R=6: axis %s, diag %s, thin wall %.4f'
          % (R['wall_speed_R6_axis'], R['wall_speed_R6_diag'], R['wall_speed_R6_thin_wall']))
    print('radiated fraction by t=20/40/80: %.3f %.3f %.3f' % (R['radiated_by_t20'], R['radiated_by_t40'], R['radiated_by_t80']))
    print('radiation energy density axis cones / diagonal cones = %.3f' % R['radiation_energy_axis_vs_diag'])
    print('far-probe frequency %.4f (mass gap %.4f)' % (w_probe, math.sqrt(2)))
    with open(os.path.join(OUT, 'annihilation_3d_%d.json' % N), 'w') as f:
        json.dump(R, f, indent=1, default=float)
    plot(R)


def first_crossing(r, f):
    i = np.where((f[:-1] > 0) & (f[1:] <= 0))[0]
    if len(i) == 0:
        return np.nan
    i = i[0]
    return r[i] + f[i] * (r[i + 1] - r[i]) / (f[i] - f[i + 1])


def plot(R):
    fig, axs = plt.subplots(1, 3, figsize=(15, 4))
    ax = axs[0]
    ax.plot(R['R_thin_wall']['t'], R['R_thin_wall']['R'], color=ps.TEXT2, lw=1, ls='--',
            label='thin wall, energy σ·4πR²·γ conserved')
    ax.plot(R['R_axis']['t'], R['R_axis']['R'], color=ps.BLUE, label='measured, along an axis')
    ax.plot(R['R_diag']['t'], R['R_diag']['R'], color=ps.ORANGE, lw=1.2, label='measured, along a diagonal')
    ax.set_xlim(0, 25); ax.set_ylim(0, 11)
    ax.set_xlabel('time (τ)'); ax.set_ylabel('wall radius (ℓ)')
    ax.set_title('A bubble of matter collapses on itself'); ax.legend(fontsize=8)
    ax = axs[1]
    ax.plot(R['radiated_fraction']['t'], R['radiated_fraction']['frac'], color=ps.VIOLET)
    ax.set_xlabel('time (τ)'); ax.set_ylabel('fraction of energy gone from the centre')
    ax.set_ylim(0, 1); ax.set_title('…and turns into outgoing waves')
    ax = axs[2]
    ax.plot(R['probe_spectrum']['omega'], R['probe_spectrum']['power'], color=ps.BLUE)
    ax.axvline(R['mass_gap'], color=ps.TEXT2, lw=1, ls='--')
    ax.text(R['mass_gap'] + 0.1, 0.9, 'mass gap √2:\nno wave can\nring slower', fontsize=8, color=ps.TEXT2)
    ax.set_xlim(0, 8); ax.set_xlabel('frequency ω (1/τ)'); ax.set_ylabel('relative strength')
    ax.set_title('What the radiation is: massive ripples')
    fig.savefig(os.path.join(OUT, 'annihilation_3d_%d.png' % R['N']))


def plot_compare():
    """Both 3D grains against the smooth (radial) reference from bubble_radial.py."""
    rad = json.load(open(os.path.join(OUT, 'bubble_radial.json')))['runs'][-1]
    runs = [json.load(open(os.path.join(OUT, 'annihilation_3d_%d.json' % n))) for n in (256, 512)]
    fig, axs = plt.subplots(1, 3, figsize=(15, 4))
    ax = axs[0]
    ax.plot(rad['R']['t'], rad['R']['R'], color=ps.TEXT2, lw=1.2, ls='--', label='smooth medium (radial solve)')
    for R, c in zip(runs, (ps.ORANGE, ps.BLUE)):
        ax.plot(R['R_axis']['t'], R['R_axis']['R'], color=c, lw=1.5, label='3D, grain a = %g' % R['dx'])
    ax.set_xlim(0, 40); ax.set_ylim(0, 11); ax.set_xlabel('time (τ)'); ax.set_ylabel('wall radius along an axis (ℓ)')
    ax.set_title('Collapse, annihilation, rebound'); ax.legend(fontsize=8)
    ax = axs[1]
    ax.plot(rad['frac']['t'], rad['frac']['f'], color=ps.TEXT2, lw=1.2, ls='--', label='smooth medium')
    for R, c in zip(runs, (ps.ORANGE, ps.BLUE)):
        ax.plot(R['radiated_fraction']['t'], R['radiated_fraction']['frac'], color=c, label='grain a = %g' % R['dx'])
    ax.set_ylim(0, 1); ax.set_xlabel('time (τ)'); ax.set_ylabel('fraction of energy radiated away')
    ax.set_title('A coarser grain radiates more'); ax.legend(fontsize=8)
    ax = axs[2]
    for R, c in zip(runs, (ps.ORANGE, ps.BLUE)):
        ax.plot(R['probe_spectrum']['omega'], R['probe_spectrum']['power'], color=c, label='grain a = %g' % R['dx'])
    ax.axvline(math.sqrt(2), color=ps.TEXT2, lw=1, ls='--')
    ax.annotate('mass gap √2: no ripple\ncan ring slower than this', xy=(math.sqrt(2), 0.5), xytext=(3.6, 0.5), fontsize=8, color=ps.TEXT2, arrowprops=dict(arrowstyle='->', color=ps.TEXT2, lw=0.8))
    ax.set_xlim(0, 8); ax.set_ylim(0, 1.05); ax.set_xlabel('frequency ω (1/τ)'); ax.set_ylabel('relative strength')
    ax.set_title('The radiation: massive ripples, not light'); ax.legend(fontsize=8, loc='upper right')
    fig.savefig(os.path.join(OUT, 'annihilation_3d_compare.png'))


if __name__ == '__main__':
    if sys.argv[-1] == 'compare':
        plot_compare()
    else:
        main()
