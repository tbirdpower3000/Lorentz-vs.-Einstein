"""What fits on Brian's RTX 3060 (12 GB) for lattice runs of the medium.
Specs: NVIDIA RTX 3060 12 GB: 3584 CUDA cores, 1.777 GHz boost, 192-bit GDDR6 at 15 Gb/s.
Measured: one 512^3 leapfrog step ~10 ms (simulations/lattice/README.md)."""
cores, clock = 3584, 1.777e9
fp32 = cores*2*clock            # FMA = 2 flops
fp64 = fp32/64                  # GA106 runs FP64 at 1/64 rate
bw = 192/8*15e9                 # bytes/s
usable = 10e9                   # leave ~2 GB for driver, CuPy pool, display
print(f"FP32 peak {fp32/1e12:.2f} TFLOPS, FP64 {fp64/1e12:.3f} TFLOPS, bandwidth {bw/1e9:.0f} GB/s")
for N in (256, 512, 768, 900, 1024):
    cells = N**3
    f1 = cells*4
    print(f"N={N}: {cells:.3e} cells, one float32 field {f1/1e9:.2f} GB, 3 fields {3*f1/1e9:.2f} GB, fits={3*f1<usable}")
Nmax = (usable/12)**(1/3)
print(f"largest cube with 3 float32 fields in {usable/1e9:.0f} GB: N ~ {Nmax:.0f}")
Nmax64 = (usable/24)**(1/3)
print(f"same in float64: N ~ {Nmax64:.0f}")
# bandwidth floor for one 512^3 step: read phi, phi_prev, write phi_new = 12 B/cell
c = 512**3
floor = c*12/bw
print(f"512^3 step bandwidth floor {floor*1e3:.1f} ms; measured ~10 ms -> {floor/0.010*100:.0f}% of peak bandwidth")
steps_hr = 3600/0.010
print(f"512^3 steps per hour at 10 ms: {steps_hr:.0f}")
# a 768^3 run: time per step scales with cells
t768 = 0.010*(768/512)**3
print(f"768^3 step ~{t768*1e3:.0f} ms, 10,000 steps ~{t768*1e4/60:.1f} min")
