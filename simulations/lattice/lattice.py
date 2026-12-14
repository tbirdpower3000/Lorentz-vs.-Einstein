"""GPU lattice engine for the medium's field equations.

Solves, on a cubic grid of spacing dx (the "grain"), in units l = tau = c_s = 1:

    sine-Gordon:  phi_tt = lap(phi) - sin(phi)          V = 1 - cos(phi)
    phi^4:        phi_tt = lap(phi) - phi (phi^2 - 1)   V = (phi^2 - 1)^2 / 4

with the leapfrog (central-difference) scheme used in the workbook:

    phi[n+1] = 2 phi[n] - phi[n-1] + dt^2 (lap_dx phi[n] + F(phi[n]))

where lap_dx is the 7-point lattice Laplacian. An optional damping layer
(a "sponge", strength s(x)) adds  - s phi_t  so outgoing waves are absorbed
and counted, exactly as in the workbook's collisions.py.

The same kernel runs 1D, 2D or 3D: `ndim` says how many directions are
coupled. With ndim=1 and ny>1, every y row is an independent 1D medium, which
is used to run many 1D experiments in one launch.

Needs CuPy (tested with cupy-cuda12x 14.2 on an RTX 3060). All fields are
float32: consumer GeForce cards run float64 at 1/64 speed. Sums are done in
float64.
"""
import math
import numpy as np
import cupy as cp

_SRC = r'''
extern "C" __global__
void leapfrog(const float* __restrict__ a, const float* __restrict__ b,
              float* __restrict__ out, const float* __restrict__ damp,
              const int nx, const int ny, const int nz, const int ndim,
              const float r2, const float dt2, const float dthalf,
              const int model, const int use_damp)
{
    long n = (long)nx * ny * nz;
    long i = (long)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    int x = i % nx;
    int y = (i / nx) % ny;
    int z = i / ((long)nx * ny);
    long sx = 1, sy = nx, sz = (long)nx * ny;
    float p = a[i];
    long ixp = (x + 1 == nx) ? i - (long)(nx - 1) * sx : i + sx;
    long ixm = (x == 0)      ? i + (long)(nx - 1) * sx : i - sx;
    float lap = a[ixp] + a[ixm] - 2.f * p;
    if (ndim >= 2) {
        long iyp = (y + 1 == ny) ? i - (long)(ny - 1) * sy : i + sy;
        long iym = (y == 0)      ? i + (long)(ny - 1) * sy : i - sy;
        lap += a[iyp] + a[iym] - 2.f * p;
    }
    if (ndim >= 3) {
        long izp = (z + 1 == nz) ? i - (long)(nz - 1) * sz : i + sz;
        long izm = (z == 0)      ? i + (long)(nz - 1) * sz : i - sz;
        lap += a[izp] + a[izm] - 2.f * p;
    }
    float F = (model == 0) ? -sinf(p) : (model == 1 ? -p * (p * p - 1.f) : 0.f);
    float c = use_damp ? damp[i] * dthalf : 0.f;
    out[i] = (2.f * p - (1.f - c) * b[i] + r2 * lap + dt2 * F) / (1.f + c);
}

// Energy density at half step n+1/2, built from phi[n] (a) and phi[n+1] (anew).
// This combination is the one the leapfrog scheme conserves exactly for the
// linear part, so the total drifts only through the nonlinear potential.
extern "C" __global__
void energy_density(const float* __restrict__ a, const float* __restrict__ an,
                    float* __restrict__ e,
                    const int nx, const int ny, const int nz, const int ndim,
                    const float idx2, const float idt2, const int model)
{
    long n = (long)nx * ny * nz;
    long i = (long)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    int x = i % nx;
    int y = (i / nx) % ny;
    int z = i / ((long)nx * ny);
    long sy = nx, sz = (long)nx * ny;
    float p = a[i], q = an[i];
    float kin = 0.5f * (q - p) * (q - p) * idt2;
    long ixp = (x + 1 == nx) ? i - (nx - 1) : i + 1;
    float grad = (a[ixp] - p) * (an[ixp] - q);
    if (ndim >= 2) {
        long iyp = (y + 1 == ny) ? i - (long)(ny - 1) * sy : i + sy;
        grad += (a[iyp] - p) * (an[iyp] - q);
    }
    if (ndim >= 3) {
        long izp = (z + 1 == nz) ? i - (long)(nz - 1) * sz : i + sz;
        grad += (a[izp] - p) * (an[izp] - q);
    }
    float Vp, Vq;
    if (model == 0) { Vp = 1.f - cosf(p); Vq = 1.f - cosf(q); }
    else if (model == 1) { Vp = 0.25f*(p*p-1.f)*(p*p-1.f); Vq = 0.25f*(q*q-1.f)*(q*q-1.f); }
    else { Vp = 0.f; Vq = 0.f; }
    e[i] = kin + 0.5f * grad * idx2 + 0.5f * (Vp + Vq);
}
'''

_mod = cp.RawModule(code=_SRC, options=('--use_fast_math',))
_leap = _mod.get_function('leapfrog')
_edens = _mod.get_function('energy_density')
MODELS = {'sg': 0, 'phi4': 1, 'free': 2}
_BLOCK = 256


class Lattice:
    """A field phi on an nx*ny*nz periodic grid, stored as (nz, ny, nx)."""

    def __init__(self, shape, dx, dt, model, ndim=None, damp=None):
        nz, ny, nx = shape
        self.shape = (nz, ny, nx)
        self.nx, self.ny, self.nz = nx, ny, nz
        self.ndim = ndim if ndim is not None else sum(s > 1 for s in shape)
        self.dx, self.dt = float(dx), float(dt)
        self.model = MODELS[model]
        if self.ndim >= 2 and dt > dx / math.sqrt(self.ndim) * 0.999:
            raise ValueError('dt breaks the Courant limit dx/sqrt(ndim)')
        self.a = cp.zeros(self.shape, cp.float32)   # phi[n]
        self.b = cp.zeros(self.shape, cp.float32)   # phi[n-1]
        self.c = cp.zeros(self.shape, cp.float32)   # scratch
        self.damp = None if damp is None else cp.asarray(damp, cp.float32)
        self.e = cp.zeros(self.shape, cp.float32)
        self.t = 0.0
        self.n = self.a.size
        self._grid = ((self.n + _BLOCK - 1) // _BLOCK,)

    def set(self, phi_now, phi_prev):
        self.a[...] = cp.asarray(phi_now, cp.float32)
        self.b[...] = cp.asarray(phi_prev, cp.float32)

    def step(self, nsteps=1):
        r2 = np.float32((self.dt / self.dx) ** 2)
        dt2 = np.float32(self.dt ** 2)
        dth = np.float32(self.dt / 2)
        use = np.int32(self.damp is not None)
        dmp = self.damp if self.damp is not None else self.a
        args_c = (np.int32(self.nx), np.int32(self.ny), np.int32(self.nz),
                  np.int32(self.ndim), r2, dt2, dth, np.int32(self.model), use)
        for _ in range(nsteps):
            _leap(self._grid, (_BLOCK,), (self.a, self.b, self.c, dmp) + args_c)
            self.a, self.b, self.c = self.c, self.a, self.b
            self.t += self.dt

    def energy_density(self):
        """Energy density at t - dt/2, from phi[n-1] and phi[n]."""
        _edens(self._grid, (_BLOCK,),
               (self.b, self.a, self.e, np.int32(self.nx), np.int32(self.ny),
                np.int32(self.nz), np.int32(self.ndim),
                np.float32(1 / self.dx ** 2), np.float32(1 / self.dt ** 2),
                np.int32(self.model)))
        return self.e

    def cell_volume(self):
        return self.dx ** self.ndim

    def energy(self, mask=None):
        e = self.energy_density()
        if mask is not None:
            e = e * mask
        return float(cp.sum(e, dtype=cp.float64)) * self.cell_volume()

    def velocity(self):
        return (self.a - self.b) / self.dt


def sponge(coord, length, half_width, strength=0.5):
    """Workbook-style damping: 0 inside, rising as strength*(d/w)^2 in the last
    `half_width` of a box of total length `length` centred on 0."""
    d = np.abs(coord) - (length / 2 - half_width)
    return np.where(d > 0, strength * (d / half_width) ** 2, 0.0)


def gpu_name():
    return cp.cuda.runtime.getDeviceProperties(0)['name'].decode()
