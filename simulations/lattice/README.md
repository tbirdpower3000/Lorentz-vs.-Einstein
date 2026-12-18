# The medium on a GPU lattice

The workbook ([Deriving the medium](../../pages/12-deriving-the-medium.html)) derives contraction, slower clocks and E = γmc² from one wave field. Those derivations assume a smooth medium. This folder puts the same field equations on a **3D grid of up to 512³ = 134 million points** and lets the medium evolve by its own rule. Then we **measure** what happens, including what a grain (the grid spacing) does that a smooth medium would not.

**Plain version.** Think of a huge 3D net of springs and weights, each joined to its six neighbours. A "particle" is a knot or a throbbing lump in the net. We push the knot, then watch it with a ruler and a stopwatch. A smooth medium predicts exactly how much it shrinks and how much its ticking slows. A net made of separate knots (a grain) should agree for big, slow lumps and fail for small, fast ones. The runs show both, and where the change happens.

Units: ℓ = τ = c_s = 1 (the medium's own length, time and wave speed, as in the workbook). The grain is the lattice spacing **a**.

Tags as elsewhere in the project: *measured (simulation)* means read off the simulated field; *derived* means it follows by math from the stated model. None of this is a measurement of the real vacuum. It shows what this model of a medium does.

---

## How it was run

| | |
|---|---|
| Machine | the project owner's PC: NVIDIA GeForce RTX 3060 (12 GB), confirmed by the code before every run |
| Software | Python 3.11, CuPy 14.2 (CUDA 12.9 runtime), NumPy, SciPy, Matplotlib |
| Scheme | leapfrog (central differences in time), 7-point lattice Laplacian, float32 fields with float64 sums, the same scheme as the workbook's `collisions.py` |
| Equations | sine-Gordon φ_tt = ∇²φ − sin φ, and φ⁴ φ_tt = ∇²φ − φ(φ² − 1) |
| Speed | one 512³ step takes about 10 ms; the 256³ dispersion run (10,000 steps) takes 25 to 30 s |

Every number below is printed by the scripts and saved in [`results/`](results/) as JSON next to its plot.

## Step 1. Check the solver against known 1D results

Before trusting 3D runs, the same GPU kernel was run in 1D against results that are known exactly or from the literature. [`validate_1d.py`](validate_1d.py)

| Test | Measured (simulation) | Known | Source of the known value |
|---|---|---|---|
| Kink energy at 0.6 / 0.9 / 0.99 c | 9.992 / 18.338 / 56.686 | 8γ = 10.000 / 18.353 / 56.711 | exact (workbook Step 2) |
| Kink momentum at 0.6 c | 5.982 | 8γv = 6.000 | exact |
| Kink width × γ at 0.6 / 0.9 / 0.99 c | 1.0008 / 1.0003 / 0.997 | 1 | exact |
| Breather period (ω = 0.5) at rest / 0.6 c / 0.9 c | 12.564 / 15.707 / 28.811 | γ·2π/ω = 12.566 / 15.708 / 28.829 | exact (workbook Step 3) |
| Sine-Gordon kink–antikink at 0.3 c: energy lost to radiation | −3.6 × 10⁻⁵ (zero within error) | 0 | integrable equation |
| …forward jump of each kink after passing through | 2.30 | 2 ln(1/v)/γ = 2.297 | exact two-soliton solution |
| φ⁴ kink–antikink at 0.1 c: energy radiated by t = 250 / 1000 / 2000 | 10.0% / 24.8% / 29.2% | 11% / 25% / 29% | workbook (same method, CPU) |
| φ⁴ critical speed (above it the pair always bounces apart) | 0.2600 to 0.2605 (two grid sizes) | 0.2598 | Campbell, Schonfeld & Wingate 1983; Anninos, Oliveira & Matzner 1991 |
| φ⁴ first two-bounce window | 0.192 to 0.203 | near 0.19 to 0.20 | same papers |

The solver reproduces every known result to the precision of the grid. The 0.1% to 0.3% gap in the critical speed comes from starting the kinks a finite distance apart, and it does not change when the grid is halved.

![1D validation](results/validate_1d.png)

## Step 2. The medium's wave rule on a 3D grain (256³)

A 256³ lattice with grain a = 0.2 ℓ is filled with tiny random ripples and left to ring. Every plane wave along an axis, a face diagonal and the body diagonal is pulled out exactly and its frequency ω(k) is measured. [`dispersion_3d.py`](dispersion_3d.py)

* **The measured ω(k) matches the lattice formula** (2/Δt)² sin²(ωΔt/2) = m² + (4/a²) Σ sin²(k_i a/2) to better than 0.09% at every wavelength and in every direction. *measured (simulation)*
* **Light slows at short wavelengths, and by different amounts in different directions.** At ka ≈ 0.5, 1 − v/c is 0.0297 along an axis, 0.0145 along a face diagonal and 0.0105 along the body diagonal. The grain page's formula A(ka)²/8 (A = 1, ½, ⅓) gives 0.0301, 0.0148 and 0.0108. The 2 to 3% difference is the next term of the series. *measured (simulation)*
* **The speed circle bends inward.** For a matter wave, a smooth medium keeps every point on v² + (1/γ)² = 1 (the speed circle on the project's "Circle and square of c" page). On the grain the points fall inside it, by an amount growing as (ka)⁴ (panel C), and **the curve turns back before it reaches c**: a matter wave on this grain can never go faster than 0.905 c along an axis, 0.932 c along a face diagonal and 0.945 c along a body diagonal (m a = 0.2). *measured (simulation)*

![Dispersion on a 3D grain](results/dispersion_3d.png)

**The top speed of matter on a grain** ([`grain_speed_cap.py`](grain_speed_cap.py), no GPU needed, checked against the measured 0.905 and 0.945): for small m·a,

  1 − v_max ≈ m a / 2 along an axis, and m a / (2√3) along a body diagonal. *derived*

Here m is the particle's mass written as an inverse length (mc/ħ). Light (m = 0) has no such gap at long wavelengths. Every massive particle does, and heavier particles hit it sooner. If real matter felt a cubic Planck-length grain, a proton's top speed would be 1 − 3.8 × 10⁻²⁰ c, reached at about 5 × 10¹⁸ eV. Above that energy, extra energy would make it *slower*. Cosmic-ray protons are seen up to about 3 × 10²⁰ eV. They would still exist in such a medium, but they would travel slower than lower-energy ones. This fits the project's "Grain-size prediction" page, which uses how a grain changes particle reactions to rule out a Planck-size grain that matter feels. *speculative as a statement about the real vacuum*

## Step 3. Do moving particles contract by γ on the grain? (planar kinks, 256³ and 512³)

A sine-Gordon kink stretched into a flat wall (the workbook's ruler, in 3D) is launched at speeds up to γ = 8 along an axis, a face diagonal and the body diagonal. At rest the wall is 5 grains thick (a = 0.2) or 10 grains thick (a = 0.1, 512³ run). [`walls_3d.py`](walls_3d.py)

| Launch γ | Thickness ÷ grain when moving | Speed it really moves at (axis / body diagonal) | Thickness × γ, axis / body diagonal (continuum: 1) | Energy ÷ 8γ, axis (continuum: 1) |
|---|---|---|---|---|
| 1.5 | 3.3 | 0.743 / 0.745 (launched 0.745) | 1.001 / 1.000 | 0.999 |
| 2 | 2.5 | 0.860 / 0.864 (0.866) | 1.010 / 1.002 | 0.997 |
| 3 | 1.7 | 0.924 / 0.938 (0.943) | 1.116 / 1.006 | 0.993 |
| 5 | 1.0 | 0.954 / 0.970 (0.980) | 1.76 / 1.01 | 0.981 |
| 8 | 0.6 | 0.963 / 0.979 (0.992) | 3.81 / 1.38 | 0.968 |

(grain a = 0.2, 256³; the same run at a = 0.1 on 512³ is in [`results/walls_3d_512_a0.1.json`](results/walls_3d_512_a0.1.json))

* **While the moving wall is more than about two grains thick, it contracts by γ** (within 1%) and its energy is 8γ, in every direction. *measured (simulation)*
* **Below about two grains, the grain wins.** The wall keeps nearly all the energy it was given (97% of 8γ even at γ = 8) but stops getting thinner or faster: it moves at γ ≈ 3.7 along an axis and γ ≈ 4.9 along the body diagonal however hard it is pushed. Energy no longer buys speed. *measured (simulation)*
* **Halving the grain (512³, a = 0.1) pushes the break to twice the γ**: at launch γ = 8 the wall now reaches γ = 5.2 (axis) and 7.0 (body diagonal), up from 3.7 and 4.9. So the effect is the grain, not a numerical error. *measured (simulation)*
* **The time step is not the cause.** Cutting Δt from 0.05 to 0.01 changed the axis wall's speed at γ = 8 by 0.001 only. *measured (simulation)*

![Moving walls on a grain](results/walls_3d_256.png)

## Step 4. A 3D clock made of the medium (256³ and 512³)

The workbook's clock is the 1D breather. In 3D the nearest thing is an **oscillon**: a ball of φ⁴ field that throbs at a steady rate for thousands of ticks (Bogolyubsky & Makhankov 1976; Gleiser 1994; Copeland, Gleiser & Müller 1995). It is not an exact solution, so this is a real test. One was grown at rest, its history was Lorentz-transformed once to make a moving copy, and then the lattice ran on its own. The tick rate, energy and shape were measured from the field. [`oscillon_clock_3d.py`](oscillon_clock_3d.py)

| Launch speed | γ | Grain a = 0.15 (256³): speed / tick ratio / shape ratio | Grain a = 0.075 (512³): speed / tick ratio / shape ratio | Prediction for tick / shape |
|---|---|---|---|---|
| 0.5 c | 1.155 | 0.498 / 1.154 / 0.872 | 0.499 / 1.154 / 0.875 | 1.155 / 0.866 |
| 0.8 c | 1.667 | 0.788 / 1.644 / 0.601 | 0.798 / 1.662 / 0.607 | 1.667 / 0.600 |
| 0.9 c | 2.294 | 0.870 / 2.097 / 0.440 | 0.893 / 2.249 / 0.437 | 2.294 / 0.436 |
| 0.95 c | 3.203 | 0.884 / 2.176 / 0.529 | 0.933 / 2.878 / 0.318 | 3.203 / 0.312 |

"Tick ratio" is the moving clock's tick period divided by the resting clock's, measured over the same stretch of the clock's own life. "Shape ratio" is the clock's length along its motion divided by its width across, time-averaged.

* **A moving 3D clock ticks slower by γ and flattens by 1/γ** to within about 1% up to 0.8 c on the finer grain. Its energy is γ times its rest energy (1.6662 vs 1.6667 at 0.8 c). Nothing about relativity was built into the lattice; it is only the springs-and-weights rule. *measured (simulation)*
* **At 0.9 c and above, the grain caps the clock's speed**: at most 0.884 c at a = 0.15 and 0.933 c at a = 0.075, a little under Step 2's limits of 0.90 c and 0.95 c for a wave of this mass. The clock keeps the energy of its launch speed, and its tick period sits between the γ of the speed it was given and the γ of the speed it actually reaches. **Halving the grain moves every number toward the smooth-medium prediction**, so this is the grain, not an error. *measured (simulation)*

![Moving 3D clock](results/oscillon_clock_512.png)

## Step 5. Matter into radiation in 3D (256³, 512³)

A ball of the "other" φ⁴ vacuum (radius 10) is a closed wall: a 3D kink that is its own antikink. Its tension pulls it in, it speeds up, it meets itself at the centre and annihilates. [`annihilation_3d.py`](annihilation_3d.py)

A smooth-medium reference was computed with the same equation on a very fine radial grid (spherical symmetry, no 3D grain): [`bubble_radial.py`](bubble_radial.py).

| | Grain a = 0.2 (256³) | Grain a = 0.1 (512³) | Smooth medium (radial, dr = 0.01) |
|---|---|---|---|
| Starting energy | 1191.9 | 1192.3 | 1192.3 |
| Time to collapse to the centre | 11.72 | 11.82 | 11.80 |
| Wall speed at radius 6, along an axis / a diagonal | 0.949 / 0.977 | 0.947 / 0.941 | 0.946 |
| Energy radiated away by t = 40 / t = 80 | 57% / 92% | 46% / 60% | 42% / 50% |
| Radiation along the axes ÷ along the diagonals | 0.76 | 0.88 | 1 (by symmetry) |
| Main frequency of the radiation at r = 17 | 1.77 | 2.29 | above the mass gap √2 = 1.41 |

* **The wall accelerates almost to c, meets itself, annihilates, and bounces back out**, several times. Each bounce sends out a burst of radiation (the steps in the middle panel). A simple "thin wall" picture, with the wall's energy σ·4πR²·γ conserved, predicts the collapse time to within 3% (12.1). *measured (simulation)*
* **Half the energy leaves as radiation by t = 80 in the smooth medium**, and the rest is still a throbbing lump at the centre. *measured (simulation)*
* **The grain makes annihilation more violent.** The coarse grain radiates 92% by t = 80, the finer one 60%, the smooth medium 50%. The grain also sends less radiation along the lattice axes than along the diagonals, and that difference shrinks as the grain shrinks. So the radiated amount and its direction are grain effects; at a = 0.2 they should not be read as the medium's answer. *measured (simulation)*
* **The radiation is massive ripples, not light**: its spectrum starts at the mass gap √2, and nothing rings slower. This is the workbook's Step 2c caveat, now measured in 3D. *measured (simulation)*

![Annihilation in 3D](results/annihilation_3d_compare.png)

## Step 6. Does a spinning body drag the medium around it? (frame dragging, 192³)

Gravity Probe B watched gyroscopes orbiting the spinning Earth and found them turned by **37.2 ± 7.2 milliarcseconds a year**, against 39.2 from general relativity (the Lense–Thirring effect, Ω = 2GJ/c²r³ in the plane of a spinning body). Any medium theory of gravity has to give this. The project's gravity page says a medium in which gravity is only a change of index n(x) (a scalar) gives zero, and fails. This step tests that on the lattice. [`frame_dragging_3d.py`](frame_dragging_3d.py)

**How.** Units c = 1, grain a = 1/3, 192³ cells.
1. *The spinning body is made of the medium's own field:* a two-component (complex) Klein–Gordon wave held on a ring of radius 6, circulating with winding +6 or −6. Its energy E and angular momentum J are measured from the evolving field and time-averaged.
2. *The medium's response* is computed from those measured averages: the index n = 1 + 2G·(energy potential), and, in the flowing version, a swirl u of the medium with ∇²u = −16πG·(momentum density), the coefficient linear general relativity uses.
3. *The gyroscope* is a standing wave cos 3θ held on a second ring of radius 16. It is evolved on the GPU in the medium (n and u enter its wave equation the way a moving refractive medium does) and the angle of its pattern is tracked for 400 time units. The cos 3θ pattern is used because the cubic grain itself splits cos 4θ from sin 4θ, which would fake a turn.

| | Measured |
|---|---|
| Spinning body: E, J, J/E against m/ω (theory) | 1.532, ±4.497, 2.94 against 3.02 (the ring is not a pure mode) |
| Energy density of spin + against spin − | identical to 2.6 × 10⁻³ of its peak (the grain); its momentum density reverses |
| Energy and J drift over the source run | 1.5 × 10⁻³, 2.4 × 10⁻³ |
| G chosen so the swirl at the probe is 0.01 c | G = 0.285, n − 1 = 0.057 at the probe |

| Gyroscope turn rate | Ω (rad per time unit) | ÷ linear GR for this body |
|---|---|---|
| No gravity (control) | 1.4 × 10⁻¹² | 0.000 |
| Still scalar medium (index only) | 1.4 × 10⁻¹⁰ | 0.000 |
| Flowing medium, spin + | +6.813 × 10⁻⁴ | **+1.006** |
| Flowing medium, spin − | −6.813 × 10⁻⁴ | **−1.006** |

* **The still scalar medium fails GP-B.** The index it makes depends only on where the energy is, and that is the same whichever way the body spins, so it cannot know which way to turn a gyroscope. The measured turn is zero to 2 parts in 10⁷ of the needed rate. GP-B saw 37 mas/yr; this medium gives 0. *measured (simulation)*
* **A medium that flows, pushed by moving matter, passes.** The gyroscope turns at 1.006 times the GR rate for this body, and reverses exactly when the spin reverses. Against the point-body formula 2GJ/r³ the ratio is 1.085; that 8% is the ring's size (a ring of radius 6 seen from 16 drags 5.8% more than a point with the same J, computed separately) plus the probe's own width. *measured (simulation), checked against the formula*
* **Be clear what passes.** The flowing medium passes because its flow law was given the GR coefficient (16πG). What the lattice shows on its own is that a wave in a swirling medium is carried round at the swirl rate, and that an index alone carries nothing. The coefficient itself has to come from the theory; a medium flow law with any other number would miss GP-B by the same factor. *derived*
* **What this asks of the medium.** Frame dragging needs the medium to carry a direction, not just a density: at least a flow (vector) field set by momentum. That is enough for the steady drag tested here. Gravitational waves with two polarizations (seen by LIGO) need more, a tensor (spin 2), which this test does not check. *derived*
* **Scaled to the real world**, the passing flow law gives Earth's GR value, 39.2 mas/yr for GP-B, inside the measured 37.2 ± 7.2. For the rotating-mercury page's bench rotor (20 cm radius, 2400 rpm, J = 855 kg m²/s) it gives a drag of 5 × 10⁻²² rad/s at the centre, 3 × 10⁻⁶ mas/yr: about 10⁷ times too small for any gyroscope that exists. The still scalar medium gives 0 for both. *derived*

**Finer grain check (256³, a = 1/4, same box, 55 min on the RTX 3060):** still scalar medium 5 × 10⁻⁸ of the GR rate (zero); flowing medium +1.008 / −1.008 (192³ gave 1.006); the body's J 4.530 (192³: 4.497); energy drift 7 × 10⁻⁴. The result holds. Run with `python frame_dragging_3d.py 256 0.25`. *measured (simulation)*

![Frame dragging on the lattice](results/frame_dragging_3d.png)

## Step 7. Where the frame-dragging strength comes from (Fresnel drag, 1D)

Step 6 gave the flowing medium the flow law ∇²u = −16πG × (momentum density) by hand, borrowed from general relativity. This step asks whether a medium produces that number itself.

**The idea, in three lines.** *derived*
1. The medium's index near a mass is n = 1 + 2GM/(rc²). That factor 2 is the measured light bending (Eddington 1919, Cassini 2003: γ = 1); it is already on the gravity-as-medium page.
2. Light in moving glass is dragged along by Fresnel's fraction 1 − 1/n² of the glass's speed (measured by Fizeau in 1851). If each piece of matter carries its own index with it, like moving glass, the medium near it flows at u = (1 − 1/n²) v.
3. For a weak index, 1 − 1/n² ≈ 2(n − 1) = 4GM/(rc²). Adding up every moving piece gives u = 4G ∫ (momentum density)/r, which is exactly ∇²u = −16πG × (momentum density). So **16πG = 4πG × 2 (light bending) × 2 (Fresnel drag)**. Nothing is left to choose.

**The test: does the lattice medium produce Fresnel drag on its own?** [`fresnel_drag_1d.py`](fresnel_drag_1d.py) builds a slab of "glass" out of the medium: a region of the other φ⁴ vacuum, bounded by a kink and an antikink moving at speed v (exact boosted, Lorentz-contracted walls). Inside it a second wave ("light") gains a mass through a coupling M²f(χ)ψ², so it travels slower: u′ = 0.6, the same as an index n = 1.67. No drag rule is put in. A control moves only the index pattern, n(x − vt)² ψ_tt = ψ_xx, so the pattern moves but nothing flows. Grid dx = 0.1, dt = 0.05, 26 000 cells, v from −0.3 to +0.3.

| Glass speed v | −0.3 | −0.1 | 0 | +0.1 | +0.3 |
|---|---|---|---|---|---|
| Light speed inside, glass made of the medium | 0.3643 | 0.5309 | 0.5989 | 0.6591 | 0.7609 |
| Fresnel / relativistic addition (u′ + v)/(1 + u′v) | 0.3659 | 0.5319 | 0.6000 | 0.6604 | 0.7627 |
| Light speed inside, still index moved along | 0.5988 | 0.5978 | 0.5970 | 0.5958 | 0.5890 |

* **The medium makes Fresnel drag by itself.** Drag coefficient from the small speeds: **0.6410, against Fresnel's 1 − u′² = 0.6413** (0.05% apart). All nine speeds sit on the relativistic addition law to within 0.0019 (the grain makes light about 0.2% slow). *measured (simulation)*
* **An index pattern that only moves gives no drag** (−0.010, zero within the method's error). This is the still scalar medium of Step 6, and it fails in the same way. *measured (simulation)*
* **Put together with Step 6:** with the drag measured here, the flowing medium turns the gyroscope at 1.008 × 0.9995 = **1.007 times the GR rate**, with no number taken from GR. What is assumed: the index law n − 1 = 2GM/rc² (measured light bending), and that each piece of matter carries its own index with it, the way the glass slab carries its own. *derived from two measured results*

**What this means for the medium.** Frame dragging is not a separate law. It is Fresnel drag of the gravitational index, and it comes out right if the gravity part of the medium obeys the same Lorentz-invariant springs as everything else. A medium whose index stays at rest while matter moves through it gives no drag, fails Gravity Probe B, and would also show a preferred frame. Physicists measure that last thing with the parameter α₁: in the parametrized post-Newtonian framework the frame-dragging rate is GR × (1 + γ + α₁/4)/2, and binary pulsars give α₁ = (−0.4 +3.7/−3.1) × 10⁻⁵ (Shao & Wex 2012). So the medium's drag must be Fresnel-exact to about 1 part in 10⁵. *derived, with measured bounds*

**Not shown here.** This fixes the steady (gravitomagnetic) part only. A separate test of gravitational-wave shapes (PR #35) found that this flowing medium, whose flow law acts instantly, makes no plus/cross waves at all and fails there: the waves LIGO/Virgo see need a spin-2 (tensor) field on top of the index and the flow. The drag was measured in 1D at a strong index (n = 1.67); the weak-index step 1 − 1/n² ≈ 2(n − 1) is algebra, not simulation.

![Fresnel drag in the lattice medium](results/fresnel_drag_1d.png)

## What to take from this

1. **Contraction, slower clocks and E = γmc² come out of a medium of springs and weights in 3D, not only in the 1D workbook.** The 3D clock is not an exact solution, and it still ticks slower by γ to under 1%. *measured (simulation)*
2. **A grain gives matter a top speed below c**, 1 − v_max ≈ m a/2, different along an axis and a diagonal. Light has no such gap. This is a sharper signature than the light delay the grain page uses: it grows with mass, and it breaks rotation symmetry. *derived, checked by simulation*
3. **The grain breaks things gradually and in a fixed order**: first the speed circle bends by (ka)⁴, then very fast objects stop contracting when they are about two grains thin, then they stop speeding up. *measured (simulation)*
4. **Annihilation in φ⁴ produces massive ripples, not light**, as the workbook warned (Step 2c), and a grain makes it radiate more, and unevenly by direction. A model where annihilation makes photons needs a second, massless field coupled to the first.
5. **A medium whose only gravity is an index fails Gravity Probe B**: it cannot turn a gyroscope at all. A medium that flows when matter moves through it turns the gyroscope at the GR rate. The flow strength is not a free input: it is Fresnel drag (which the lattice medium produces to 0.05%, Step 7) acting on the light-bending index, and gives 1.007 × GR. *measured (simulation) and derived*

**What this does not show.** These are the workbook's toy equations, with one real scalar field. They do not contain electromagnetism, spin or quantum mechanics; gravity enters only in Steps 6 and 7, as a weak index (from light bending) and its Fresnel drag, and nothing here measures the real vacuum. The grain sizes used (a = 0.075 to 0.2 ℓ) are enormous compared with any grain the real world could have. They were chosen so the effects are big enough to see; the formulas in Step 2 say how they shrink.

## Run it yourself

To keep long runs apart from page edits, run them from a separate worktree folder: see [../WORKTREES.md](../WORKTREES.md).

```
pip install cupy-cuda12x nvidia-cuda-nvrtc-cu12 nvidia-cuda-runtime-cu12 nvidia-cuda-cccl-cu12 numpy scipy matplotlib
python validate_1d.py                    # about 10 s
python dispersion_3d.py 256              # about 1 min
python walls_3d.py 256                   # about 1 min;  python walls_3d.py 512 0.1  for the finer grain
python oscillon_clock_3d.py 256 0.15     # about 30 s;   python oscillon_clock_3d.py 512 0.075  (about 6 min)
python annihilation_3d.py 256 0.2        # about 1 min;  python annihilation_3d.py 512 0.1 (about 10 min)
python bubble_radial.py                  # smooth reference, CPU, seconds
python annihilation_3d.py compare        # the comparison plot
python grain_speed_cap.py                # no GPU
python frame_dragging_3d.py              # about 25 min, 192³;  python frame_dragging_3d.py 256 0.25 (about 55 min)
python frame_dragging_viz_data.py 256 0.25   # fields for the 3D page, a few minutes
python fresnel_drag_1d.py                # about 17 min
```

Needs an NVIDIA card with about 6 GB free for the 512³ runs. Consumer GeForce cards run float64 at 1/64 speed, so the fields are float32 and only the sums are float64. Every run prints its energy drift; all were below 2 × 10⁻³ (most below 10⁻⁴).

## Sources

- D. K. Campbell, J. F. Schonfeld, C. A. Wingate, "Resonance structure in kink-antikink interactions in φ⁴ theory", Physica D 9, 1 (1983).
- P. Anninos, S. Oliveira, R. A. Matzner, "Fractal structure in the scalar λ(φ² − 1)² theory", Phys. Rev. D 44, 1147 (1991).
- I. L. Bogolyubsky, V. G. Makhankov, JETP Lett. 24, 12 (1976); M. Gleiser, Phys. Rev. D 49, 2978 (1994); E. J. Copeland, M. Gleiser, H.-R. Müller, Phys. Rev. D 52, 1920 (1995).
- H. Fizeau, C. R. Acad. Sci. 33, 349 (1851); M. von Laue, Ann. Phys. 328, 989 (1907) (Fresnel drag from velocity addition).
- L. Shao, N. Wex, "New tests of local Lorentz invariance of gravity with small-eccentricity binary pulsars", Class. Quantum Grav. 29, 215018 (2012), [arXiv:1209.4503](https://arxiv.org/abs/1209.4503).
- C. M. Will, "The Confrontation between General Relativity and Experiment", Living Rev. Relativ. 17, 4 (2014).
- C. W. F. Everitt et al., "Gravity Probe B: final results of a space experiment to test general relativity", Phys. Rev. Lett. 106, 221101 (2011).
- Review of the kink-collision literature: T. I. Belova and A. E. Kudryavtsev, Phys. Usp. 40, 359 (1997); "Four decades of kink interactions in nonlinear Klein-Gordon models", [arXiv:1909.03128](https://arxiv.org/abs/1909.03128).
