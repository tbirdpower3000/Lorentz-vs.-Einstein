"""Entangled-lattice medium detector: verification script.
Every number on the page comes from this file's output (results.json).
numpy only. Run: python lattice_detector.py  -> prints checks, writes results.json
Sections:
 1 sand analogy and pair counting
 2 area law: entanglement of a region scales with its boundary (exact state vectors)
 3 sensing power (quantum Fisher information) of product, GHZ, cluster, random states
 4 no-signalling check: Alice's basis choice never changes Bob's local state
 5 decoherence: GHZ vs unentangled atoms with local dephasing (Huelga 1997)
 6 detector sizing for a preferred-frame (sidereal) signal
 7 grain (dispersion) reach of lab atoms vs astrophysics
 8 Valentini non-equilibrium: trials needed
"""
import json, math
import numpy as np
rng = np.random.default_rng(7)
R = {}

# ---------- 1 sand analogy ----------
L, g = 1e-2, 1e-6
n_grains = (L / g) ** 3
R['sand'] = dict(area_ratio=n_grains * 6 * g**2 / (6 * L**2), grains=n_grains)
R['pairs'] = {str(N): N * (N - 1) // 2 for N in (10, 1000, 10**4, 10**6)}

# ---------- state builders ----------
def plus(N):
    return np.full(2**N, 2 ** (-N / 2), complex)

def bits(N):
    idx = np.arange(2**N)
    return ((idx[:, None] >> (N - 1 - np.arange(N))) & 1).astype(np.int8)  # qubit 0 = most significant

def cluster(N, edges):
    psi = plus(N); b = bits(N)
    sign = np.ones(2**N)
    for i, j in edges:
        sign *= np.where((b[:, i] & b[:, j]) == 1, -1, 1)
    return psi * sign

def ghz(N):
    psi = np.zeros(2**N, complex); psi[0] = psi[-1] = 2**-0.5; return psi

def rand_state(N):
    v = rng.normal(size=2**N) + 1j * rng.normal(size=2**N); return v / np.linalg.norm(v)

def grid_edges(r, c):
    e = []
    for i in range(r):
        for j in range(c):
            q = i * c + j
            if j + 1 < c: e.append((q, q + 1))
            if i + 1 < r: e.append((q, q + c))
    return e

def entropy(psi, N, A):
    """von Neumann entropy (bits) of region A (list of qubit indices)."""
    B = [q for q in range(N) if q not in A]
    t = psi.reshape([2] * N).transpose(list(A) + B).reshape(2 ** len(A), -1)
    s = np.linalg.svd(t, compute_uv=False) ** 2
    s = s[s > 1e-14]
    return float(-(s * np.log2(s)).sum())

# ---------- 2 area law ----------
N1 = 12
c1 = cluster(N1, [(i, i + 1) for i in range(N1 - 1)])
g1, r1 = ghz(N1), rand_state(N1)
area1 = []
for k in (1, 2, 3, 4, 5, 6):  # block in the middle: two boundaries
    A = list(range(3, 3 + k)) if 3 + k <= N1 else list(range(k))
    area1.append(dict(block=k, cluster=round(entropy(c1, N1, A), 4),
                      ghz=round(entropy(g1, N1, A), 4), random=round(entropy(r1, N1, A), 3)))
R['area_1d'] = area1
r, c = 4, 4; N2 = r * c
c2 = cluster(N2, grid_edges(r, c)); r2 = rand_state(N2)
def block(i0, j0, h, w): return [i * c + j for i in range(i0, i0 + h) for j in range(j0, j0 + w)]
regions = {'1x1 corner': block(0, 0, 1, 1), '2x2 corner': block(0, 0, 2, 2), '1x1 centre': block(1, 1, 1, 1),
           '2x2 centre': block(1, 1, 2, 2), '2x4 half': block(0, 0, 2, 4), '3x3 corner': block(0, 0, 3, 3)}
def boundary(A):
    return sum(1 for (i, j) in grid_edges(r, c) if (i in A) != (j in A))
R['area_2d'] = [dict(region=k, size=len(A), boundary_bonds=boundary(A), cluster=round(entropy(c2, N2, A), 4),
                     random=round(entropy(r2, N2, A), 3), volume_max=min(len(A), N2 - len(A))) for k, A in regions.items()]

# ---------- 3 sensing power ----------
def qfi_collective(psi, N):
    """pure-state QFI for phase from H = sum sigma_z / 2: F = Var(sum sigma_z)."""
    z = (1 - 2 * bits(N)).sum(1).astype(float)
    p = np.abs(psi) ** 2
    return float(p @ z**2 - (p @ z) ** 2)
qfi = []
for N in (4, 8, 12):
    qfi.append(dict(N=N, product=round(qfi_collective(plus(N), N), 6), ghz=round(qfi_collective(ghz(N), N), 6),
                    cluster_1d=round(qfi_collective(cluster(N, [(i, i + 1) for i in range(N - 1)]), N), 6),
                    random=round(qfi_collective(rand_state(N), N), 3)))
R['qfi'] = qfi
# pair decomposition for GHZ: F = N + sum_{i!=j} <z_i z_j>
N = 12; z = 1 - 2 * bits(N); p = np.abs(ghz(N)) ** 2
zz = (p[:, None, None] * z[:, :, None] * z[:, None, :]).sum(0)
R['ghz_pairs'] = dict(N=N, diag=float(np.trace(zz)), offdiag=float(zz.sum() - np.trace(zz)), ordered_pairs=N * (N - 1))

# ---------- 4 no-signalling ----------
def rand_u():
    q, rr = np.linalg.qr(rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)))
    return q * (np.diag(rr) / abs(np.diag(rr)))
def bob_state(psi, N, nA, us):
    """Alice measures her nA qubits in bases given by unitaries us; Bob's state averaged over her outcomes."""
    t = psi.reshape([2] * N)
    for q, U in enumerate(us):
        t = np.moveaxis(np.tensordot(U.conj().T, t, axes=([1], [q])), 0, q)
    m = t.reshape(2**nA, -1)
    rho = np.zeros((m.shape[1],) * 2, complex)
    for a in range(2**nA):  # explicit sum over Alice's outcomes
        rho += np.outer(m[a], m[a].conj())
    return rho
def tdist(a, b): return 0.5 * float(np.abs(np.linalg.eigvalsh(a - b)).sum())
Nn, nA = 8, 4
ns = {}
for name, psi in (('GHZ', ghz(Nn)), ('cluster', cluster(Nn, [(i, i + 1) for i in range(Nn - 1)])), ('random', rand_state(Nn))):
    ref = bob_state(psi, Nn, nA, [np.eye(2)] * nA)
    worst = max(tdist(ref, bob_state(psi, Nn, nA, [rand_u() for _ in range(nA)])) for _ in range(200))
    ns[name] = worst
# contrast: conditional (selective) state does change -> correlation exists
t = ghz(Nn).reshape(2, -1)
cond0 = np.outer(t[0], t[0].conj()) / np.vdot(t[0], t[0]).real
cond1 = np.outer(t[1], t[1].conj()) / np.vdot(t[1], t[1]).real
R['no_signal'] = dict(N=Nn, alice_qubits=nA, settings=200, max_trace_distance=ns,
                      ghz_conditional_trace_distance=tdist(cond0, cond1))

# ---------- 5 decoherence (local dephasing rate gamma) ----------
def best_rate(N, ghz_state, gamma=1.0):
    t = np.linspace(1e-4, 3 / gamma, 300001)
    if ghz_state: F = N**2 * t * np.exp(-2 * N * gamma * t)      # Fisher per unit time, one GHZ of N
    else:         F = N * t * np.exp(-2 * gamma * t)               # N independent atoms
    i = int(np.argmax(F)); return float(F[i]), float(t[i])
dec = []
for N in (1, 2, 4, 9, 20, 100):
    fg, tg = best_rate(N, True); fp, tp = best_rate(N, False)
    dec.append(dict(N=N, ghz_F=fg, prod_F=fp, ratio=fg / fp, ghz_tbest=tg, prod_tbest=tp))
R['dephasing'] = dict(rows=dec, analytic='both = N/(2 e gamma)', optimal_state_gain_max=math.sqrt(math.e))

# ---------- 6 detector sizing ----------
f0 = 429.228004229873e12   # Sr clock transition, Hz
yr = 3.15576e7
def d_sql(N, T, Tc, tau): return 1 / (2 * math.pi * f0 * T * math.sqrt(N * tau / Tc))
def d_hl(N, T, Tc, tau): return 1 / (2 * math.pi * f0 * T * N * math.sqrt(tau / Tc))
G_best = 10 ** (18.5 / 20)  # best measured metrological gain (Hosten 2016), amplitude factor
G_clock = 10 ** (2.0 / 20)  # squeezed optical clock comparison (Robinson 2024)
# calibrate a 'today' scenario on Robinson: 1.25e-15 /sqrt(tau) for two-ensemble comparison
N_rob = 8500; Tc_rob = 1.0
T_fit = 1 / (2 * math.pi * f0 * 1.25e-15 * math.sqrt(N_rob / Tc_rob))
targets = {'Ca+ entangled pair (2015)': 2.2e-19, 'Yb+ best (2022)': 3.9e-21, 'midway': 1e-25, 'project benchmark eps': 1e-30}
def need_sql(d, T, Tc, tau, G=1): return (1 / (2 * math.pi * f0 * T * d * G)) ** 2 * Tc / tau
def need_hl(d, T, Tc, tau): return 1 / (2 * math.pi * f0 * T * d * math.sqrt(tau / Tc))
scen = {'today (Robinson-like: T fitted, Tc 1 s)': (T_fit, 1.0), 'good laser (T 1 s, Tc 1.5 s)': (1.0, 1.5), 'future (T 30 s, Tc 31 s)': (30.0, 31.0)}
siz = []
for sname, (T, Tc) in scen.items():
    for tname, d in targets.items():
        siz.append(dict(scenario=sname, target=tname, delta=d, N_sql=need_sql(d, T, Tc, yr), N_best_squeeze=need_sql(d, T, Tc, yr, G_best),
                        N_heisenberg=need_hl(d, T, Tc, yr)))
R['sizing'] = dict(T_fit_robinson=T_fit, G_best=G_best, G_clock=G_clock, f0=f0, tau_s=yr, rows=siz,
                   check_robinson_model=d_sql(N_rob, T_fit, Tc_rob, 1.0),
                   sql_1e5_goodlaser=d_sql(1e5, 1.0, 1.5, yr), hl_1e5_goodlaser=d_hl(1e5, 1.0, 1.5, yr))
# how many decades entanglement covers vs how many are needed
R['decades'] = dict(gap_to_eps=math.log10(3.9e-21 / 1e-30), best_squeeze=math.log10(G_best),
                    clock_squeeze=math.log10(G_clock))

# ---------- 7 grain reach ----------
hbar_c = 1.973269804e-7  # eV m
a0 = 5.29177210903e-11
k_e = 1 / a0                    # electron in an atom
k_n = 250e6 / hbar_c            # nucleon at Fermi momentum ~250 MeV/c
lP = 1.616255e-35
def lmax(d, k): return math.sqrt(12 * d) / k   # sidereal modulation (1 - 1/3)(kl)^2/8 = (kl)^2/12
grain = []
for name, d in (('Yb+ today 3.9e-21', 3.9e-21), ('benchmark 1e-30', 1e-30)):
    grain.append(dict(sens=name, electron_l=lmax(d, k_e), nucleon_l=lmax(d, k_n)))
R['grain'] = dict(rows=grain, k_e=k_e, k_n=k_n, lP=lP, matter_bound_uhecr=1.8e-36, light_bound_lhaaso=9.3e-28,
                  electron_at_lP=(k_e * lP) ** 2 / 12, uhecr_k=1e20 / hbar_c)

# ---------- 8 Valentini non-equilibrium ----------
def eps5(M, p=0.5): return 5 * math.sqrt(p * (1 - p) / M)
rates = {'photon-pair source 1e6/s': 1e6, 'time-domain cluster 1.2e7 modes/s': 1.2e7, '1000 parallel cluster lines': 1.2e10}
val = []
for nm, rt in rates.items():
    val.append(dict(source=nm, day=eps5(rt * 86400), year=eps5(rt * yr)))
R['valentini'] = dict(rows=val, M_for_1e6=(5 * 0.5 / 1e-6) ** 2, relax_time_electron_1nm=3.8e-15)

json.dump(R, open(__file__.replace('lattice_detector.py', 'results.json'), 'w'), indent=1)

# ---------- print + asserts ----------
print('sand area x', R['sand']['area_ratio'])
for row in area1: print('1D', row)
for row in R['area_2d']: print('2D', row)
for row in qfi: print('QFI', row)
print('GHZ pairs', R['ghz_pairs'])
print('no-signal', R['no_signal'])
for row in dec: print('dephase', row)
print('T_fit Robinson %.3e s ; model check %.3e' % (T_fit, R['sizing']['check_robinson_model']))
print('SQL 1e5 good laser 1 yr %.2e ; HL %.2e' % (R['sizing']['sql_1e5_goodlaser'], R['sizing']['hl_1e5_goodlaser']))
for row in siz: print('size %-42s %-28s N_sql %.2e N_sq %.2e N_HL %.2e' % (row['scenario'], row['target'], row['N_sql'], row['N_best_squeeze'], row['N_heisenberg']))
print('decades', R['decades'])
for row in grain: print('grain', row)
print('electron at lP', R['grain']['electron_at_lP'])
for row in val: print('valentini', row)
print('M for 1e-6', R['valentini']['M_for_1e6'])

assert all(abs(x['cluster'] - (1 if x['block'] == 1 else 2)) < 1e-9 for x in area1[:5])  # middle block: 2 cuts
assert all(abs(x['ghz'] - 1) < 1e-9 for x in area1)
assert all(abs(q['product'] - q['N']) < 1e-9 and abs(q['ghz'] - q['N']**2) < 1e-9 and abs(q['cluster_1d'] - q['N']) < 1e-9 for q in qfi)
assert max(ns.values()) < 1e-12
assert all(abs(d['ratio'] - 1) < 1e-3 for d in dec)
assert abs(R['sizing']['check_robinson_model'] - 1.25e-15) / 1.25e-15 < 1e-9
print('ALL CHECKS PASSED')
