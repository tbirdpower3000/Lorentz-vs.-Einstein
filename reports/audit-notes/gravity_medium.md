# Audit: "Gravity as a medium" (artifact ee31d1d8-0d0a-404a-9331-157f42495890, version 1797176081-b8f4)

Method: read the full page HTML/JS with read_artifact. Re-derived every formula with sympy and recomputed every number with Python (script: /tmp/claude-0/-home-claude/069ef5b7-669e-5b5f-81e1-50b692041bb6/scratchpad/audit.py). Light bending was integrated numerically with mpmath at 40 digits, using the invariant impact parameter b = n(r0)·r0. Then checked against primary literature. Verdict labels: CORRECT / WRONG / OVERSTATED / NEEDS CAVEAT.

Overall: the core weak-field algebra is right. γ, β, 28.7″, 4π vs 15π/4, 0.73 µas, 2e vs 3√3, +4.6%, 45.7 − 7.2 = 38.5 µs/day and the Puthoff scaling table are all correct. The main problems:
- (a) The headline "passes every weak-field test except two" is overstated. A metric with g0i ≡ 0 in a fixed medium frame implies PPN α1 = −8, which lunar laser ranging and pulsars exclude by about 5 orders of magnitude.
- (b) The step-3 field equation has a sign error.
- (c) "Self-coupling, the same idea as Feynman's" is misleading: the standard self-coupled scalar gives Nordström, not the exponential metric.
- (d) The clock calculator's "Model difference" readout contradicts the page's own "part in 10¹⁸" claim (0.39 µs/day for the Sun preset), and the Earth-rotation sign note is backwards.
- (e) The EHT precision is misquoted (M87* is about 17%, not about 10%). 4.6% is currently inside the 1σ error, not "close to testable".
- (f) "Checked with the ray tracer above" can't be true for a 10⁻¹² effect.
- (g) The "Lorentzian picture" framing of Feynman–Deser is overstated, because that background has no preferred frame.
- (h) The prior-art table leaves out the most direct prior critiques: Watt & Misner 1999 on the exponential-metric scalar theory, Misner 1995 on Yilmaz, and Ibison 2003 on PV, which predicts 2/3 of GR's binary-pulsar power.

## 1. Refractive-index models: PPN γ, β; Mercury 28.7″

### Takeaway
All γ/β assignments are CORRECT: Nordström (−1, ½), linear K = 1+2u (1, 2), exponential (1, 1), GR isotropic n = (1+u/2)³/(1−u/2). Mercury for the linear medium comes out at 28.65″/century, so "28.7″" is CORRECT. Caveat: the perihelion formula (2+2γ−β)/3 assumes a fully conservative theory with no preferred frame. That assumption fails for a static scalar medium (see section 4).

### Cited Findings
- My sympy expansion of the page's metric ds² = −dt²/K + K dx²:
  - Linear K = 1+2u gives g00 = −1 + 2u − 4u² and g_ij = 1 + 2u. Matching to the PPN form g00 = −1 + 2U − 2βU², g_ij = (1 + 2γU)δ_ij gives γ = 1, β = 2.
  - Exponential K gives g00 = −1 + 2u − 2u², g_ij = 1 + 2u + 2u², so γ = β = 1.
  - GR isotropic gives g00 = −1 + 2u − 2u² + (3/2)u³, g_ij = 1 + 2u + (3/2)u², so γ = β = 1.
  - PPN conventions and the perihelion factor (2+2γ−β)/3 are from [Will, Living Rev. Relativ. 17, 4 (2014)](https://arxiv.org/abs/1403.7377).
- The page's GR index n = (1+u/2)³/(1−u/2) (code: `(1+0.5/r)**3/(1-0.5/r)`) equals √(g_ij/−g00) for isotropic Schwarzschild. CORRECT. Code values also CORRECT: photon sphere r_iso = (2+√3)/2 = 1.866 (maps to Schwarzschild r = 3M), horizon r_iso = 0.5, rate (1−u/2)/(1+u/2) (my derivation; standard isotropic Schwarzschild metric, see Will 2014 above).
- Recomputed Mercury values (a = 0.387098 AU, e = 0.205630):
  - With IAU GM☉ = 1.32712440018e20: GR 42.981″/century; linear (β = 2, factor 2/3) 28.654″; Nordström (factor −1/6) −7.163″.
  - The page's constants (G = 6.674e−11, M☉ = 1.98892e30) give G·M☉ 2.1×10⁻⁴ high. That yields 42.994″ (computed in the scorecard) rather than 42.98″. A nit: use GM☉ directly.
  - Nordström γ = −1, β = ½ is the value listed for Nordström's conformally flat theory in Will's framework ([Will 2014](https://arxiv.org/abs/1403.7377)). Prior-art "perihelion −7″" is CORRECT.
- Watt & Misner analyse exactly the exponential metric ds² = −e^{2Φ}dt² + e^{−2Φ}dx² as a scalar theory. Their PPN values: "γ = β = … = 1", and the theory "agrees with general relativity with the exception of the Δ1 parameter." — [Watt & Misner, gr-qc/9910032](https://ar5iv.labs.arxiv.org/html/gr-qc/9910032)
- Puthoff's Eq. 62b gives K = e^{2GM/rc²} = 1 + 2GM/rc² + …, and notes that Dicke's linear form matches only to first order — [Puthoff, gr-qc/9909037 (Found. Phys. 32, 927, 2002)](https://arxiv.org/pdf/gr-qc/9909037)

### Inferences
- Statement to keep: "linear medium gives β = 2 → Mercury 28.7″/century". It is right when the linear index is taken literally in the page's metric form and in isotropic coordinates.
- Cross-page consistency: the flow chart's n = 1+2GM/rc² and the Tesla page's n = 1 − 2Φ/c² (with Φ = −GM/r) are the same first-order index. They agree with e^{2u} on light bending, Shapiro delay and redshift. Taken literally to second order, they are the β = 2 model this page rejects. Those pages should state "first order only", or they contradict this page.
- Scorecard tolerances: deflection uses near(fl, 3e−4). VLVI's γ−1 = ±1.2e−4 implies a (1+γ)/2 tolerance of about 6e−5, so the green band is 5× too loose. It doesn't change any verdict.

### Gaps
- I did not fetch Will's Table of theory PPN values to confirm Nordström β = ½ verbatim; it is from memory of Will's standard tables.

## 2. Clock calculator: GPS 45.7 − 7.2 = 38.5 µs/day

### Takeaway
The GPS numbers are CORRECT: 45.717 − 7.213 = 38.505 µs/day. The calculator has two problems:
1. The note "Earth's rotation adds about −0.1 µs/day" has the WRONG sign. With the code's sign convention, adding v1 = 465 m/s raises the net to 38.61. On the real rotating geoid the rotation term is mostly cancelled by the equatorial bulge, and the geoid-correct value is about 38.57 µs/day.
2. The "Model difference per day" readout shows 0.39 µs/day for the Sun preset and 5730 µs/day for Sirius B. That contradicts the text "agree to better than a part in 10¹⁸ anywhere in the solar system". The cause is a coordinate artifact (the same r is fed to both formulas), not physics.

### Cited Findings
- I replicated the page's JS `calc()` in Python.
  - GPS preset (r1 = 6371 km, r2 = 26561.75 km, circular v2 = 3873.75 m/s): gravity +45.717, speed −7.213, net 38.505 µs/day (medium); GR 38.505. The two models differ by 3.7e−8 µs/day.
  - v1 = 465.1 m/s at r1 = 6371 km: net 38.608 (+0.104).
  - Equatorial r1 = 6378.137 km with v1 = 465.1: net 38.541.
  - Geoid potential W0 = 62,636,856 m²/s² (gravity + centrifugal) gives a ground term of 60.215 µs/day. The satellite term is 14.426 + 7.213. Net about 38.57 µs/day.
  - Standard value: about 38.6 µs/day net, 45.7 gravitational and −7.1 to −7.2 velocity (Ashby, Living Rev. Relativ. 6, 1 (2003)). I did not fetch it this session, so treat this as a gap or cross-check.
- The page's claim "medium rate e^{−u}√(1−v²) vs GR √(1−2u−v²) agree to better than 10⁻¹⁸":
  - Same r in both: ln-rates differ by −u² − uv². At the Sun's surface u = 2.1225e−6, so u² = 4.5e−12, or 0.389 µs/day. That is exactly what the calculator displays (0.3894 µs/day).
  - Matched coordinates (GR in isotropic r): GR ln rate = −u − u³/12 − …, so the difference is u³/12 = 8.0e−19 at the solar surface. The text claim is CORRECT only in matched coordinates.
  - The disclaimer "matters only near neutron stars" is OVERSTATED. The mismatch shows up for the Sun (0.39 µs/day) and the white dwarf (5730 µs/day) presets. (My computation.)
- "38 µs/day correction" in the prose is consistent (38.5 µs/day ≈ 4.46×10⁻¹⁰ fractional; the factory offset is 10.23 MHz → 10.22999999543 MHz, the standard GPS figure, not fetched).

### Inferences
- Corrected text for the rotation note: "Clock 1 speed defaults to 0. Typing Earth's equatorial speed (465 m/s) adds about +0.10 µs/day to the net, but on the real geoid the bulge cancels most of that. The geoid-referenced value is about 38.57 µs/day."
- Fix for the calculator: convert r to isotropic r for the GR branch, r_iso = (r − M + √(r² − 2Mr))/2, or label the readout "includes coordinate offset". Otherwise users will see a medium-vs-GR "difference" that is not physical.
- Cross-page: if the simulator page quotes 38.6 (or 38.4), the gap from 38.5 is geoid, J2 and rounding, not physics. Recommend the project standardize on "≈38.5–38.6 µs/day (45.7 gravitational, −7.2 velocity)".

### Gaps
- Ashby 2003 was not fetched this session. The geoid value is my computation from the standard W0.

## 3. Puthoff PV scaling claims, and criticisms of PV/Yilmaz

### Takeaway
The page's scaling is CORRECT and faithful to Puthoff 2002: m ∝ K^{3/2}, ω ∝ K^{−1/2}, L ∝ K^{−1/2}, ε = Kε0, μ = Kμ0, α fixed. Its Bohr-radius and Rydberg algebra checks out. The step-3 field equation has a sign error. "Self-coupling, the same idea as Feynman's" is MISLEADING. Puthoff himself says frame dragging and gravitational radiation were not addressed. Ibison found that PV predicts 2/3 of GR's binary-pulsar power, which is excluded. Misner showed Yilmaz's N-body theory removes Newtonian forces between bodies. The page cites none of these critiques.

### Cited Findings
- Puthoff's table: v_L = c/K; m = m0 K^{3/2}; ω = ω0/√K; Δt = Δt0 √K; E = E0/√K; L = L0/√K. Eqs. 5–6 keep α fixed with ε → Kε0, μ → Kμ0. Solution K = e^{2GM/rc²} (Eq. 62b). Source-free static equation ∇²√K = (∇√K)²/√K (Eq. 61a), with the mass term entering with a leading minus sign (Eq. 59). — [Puthoff, gr-qc/9909037](https://arxiv.org/pdf/gr-qc/9909037)
- Puthoff states that "important topics such as gravitational radiation and frame-dragging effects were not addressed" — [Puthoff, gr-qc/9909037](https://arxiv.org/pdf/gr-qc/9909037)
- Page algebra, my check:
  - α = e²/(4π·Kε0·ħ·c/K) = α0: CORRECT.
  - a_B = ħ/(m0 K^{3/2}·(c/K)·α) = a0 K^{−1/2}: CORRECT.
  - ω_Ryd = m c_loc² α²/2ħ = ω0 K^{−1/2}: CORRECT.
- Sign error. Page: "∇² ln K = (8πG/c²)ρ ⇒ K = e^{2GM/rc²}". Since ∇²(1/r) = −4πδ³, ln K = 2GM/rc² requires ∇² ln K = −(8πG/c²)ρ. Corrected text: "∇² ln K = −(8πG/c²)ρ". This matches the minus sign in Puthoff's Eq. 59. The page's equation is also a simplification of Puthoff's, which has K-weighted source terms and an EM term. (My derivation; [Puthoff](https://arxiv.org/pdf/gr-qc/9909037).)
- Self-coupling: the standard result is that a self-consistently coupled scalar gravity (coupling to the trace of T, including its own energy) gives the conformally flat Nordström/Einstein–Fokker theory, with γ = −1 and no light bending. See [Deser & Halpern 1970 and follow-ups, reviewed in Pitts, "Self-Consistent, Self-Coupled Scalar Gravity", arXiv:1408.3594](https://arxiv.org/pdf/1408.3594) and [Pitts & Schieve, arXiv:1010.0227](https://arxiv.org/pdf/1010.0227).
  - Inference: K = e^{2u} with γ = 1 comes from the non-conformal ansatz ε = Kε0, μ = Kμ0 (time and space factors inverse to each other), not from Feynman-style self-coupling alone.
- Ibison on PV:
  - PV predicts binary radiation power at 2/3 of GR's value, which conflicts with PSR 1913+16's orbital decay.
  - PV cosmology has no big-bang solution, and its initial temperature is too low for nucleosynthesis.
  - [Ibison, astro-ph/0302273](https://arxiv.org/abs/astro-ph/0302273)
  - For comparison, Hulse–Taylor gives 0.9983 ± 0.0016 of GR, which excludes 0.667 at about 200σ ([Weisberg & Huang 2016](https://arxiv.org/abs/1606.02744)).
- Misner on Yilmaz: adding the gravitational stress-energy term leaves the Newtonian limit of the field, but via the Bianchi identities the fluid's Euler equation loses its gravitational force. Bodies would not attract each other. — [Misner, "Yilmaz Cancels Newton", gr-qc/9504050](https://arxiv.org/abs/gr-qc/9504050). Yilmaz's group published a rebuttal ([Alley et al., gr-qc/9506082](https://arxiv.org/abs/gr-qc/9506082)). The mainstream view sides with Misner (see the inference below).
- Watt & Misner 1999 (exponential scalar metric): "it will necessarily fail, as it allows no g0i metric components". They say Ni's closely related theory disagrees with Earth-rotation (preferred-frame) experiments. They present the theory only as a numerical testbed — [Watt & Misner, gr-qc/9910032](https://ar5iv.labs.arxiv.org/html/gr-qc/9910032)

### Inferences
- Corrected step-3 sentence: "If the medium's own energy also sources K, with a field equation built so that its vacuum solution is ln K = 2GM/rc² (Puthoff's choice), then ∇² ln K = −(8πG/c²)ρ. Note that the 'standard' self-coupled scalar (Freund–Nambu, Deser–Halpern) instead gives Nordström's theory. The γ = 1 result comes from ε and μ both scaling with K."
- "Yilmaz exponential metric (1958); Puthoff PV" appear in one row, but they differ. Yilmaz's theory is a tensor theory with gravitational stress-energy, attacked by Misner. Puthoff's PV is a scalar theory, critiqued by Ibison. The row should cite both critiques.
- The step-2 caveat "The medium model must impose it, as GR does" is fair. Strictly, GR does not "impose" universal clock scaling beyond the EEP built into metric coupling. The open problem "Where the mass scaling comes from" is honest.
- MICROSCOPE: "η < about 10⁻¹⁵" is a nit. The final result is η = (−1.5 ± 2.3 stat ± 1.5 syst)×10⁻¹⁵ (Touboul et al., PRL 129, 121102, 2022; not fetched), so |η| ≲ 3×10⁻¹⁵ (1σ).

### Gaps
- Didn't retrieve Deser & Halpern 1970 (GRG 1, 131) directly; the claim rests on the Pitts reviews.

## 4. Failures of a static scalar medium (GP-B, Hulse–Taylor, LIGO), and the spin-2 "fix"

### Takeaway
The listed failures are CORRECT but incomplete. Zero g0i together with γ = 1 forces the PPN preferred-frame parameter α1 = −4(1+γ) = −8. Lunar laser ranging and pulsars bound |α1| to about 10⁻⁴–10⁻⁵, so "passes every weak-field test except two" is OVERSTATED. "Feynman–Deser = GR on a flat background" is CORRECT as field equations. Calling that "the Lorentzian picture" is OVERSTATED: the Feynman–Deser background has no observable or preferred rest frame, which is the opposite of LET's privileged frame.

### Cited Findings
- PPN: g0j = −½(4γ + 3 + α1 − α2 + ζ1 − 2ξ)V_j − ½(1 + α2 − ζ1 + 2ξ)W_j. Requiring g0j ≡ 0 and adding the two coefficients gives 4γ + 4 + α1 = 0, so α1 = −8 for γ = 1. The frame-dragging coefficient is (1 + γ + α1/4)/2, which equals 0 for the static medium. This is consistent with the page's fd = 0. — [Will 2014, Living Rev. Relativ.](https://arxiv.org/abs/1403.7377)
- Watt & Misner say the same of the exponential scalar metric: no g0i, so it "will necessarily fail"; it predicts the wrong amount of frame dragging — [gr-qc/9910032](https://ar5iv.labs.arxiv.org/html/gr-qc/9910032)
- Bounds on α1:
  - Binary-pulsar strong-field limits on α1 and α2 surpass weak-field ones — [Shao & Wex 2012, arXiv:1209.5171](https://web3.arxiv.org/abs/1209.5171). The published value is about |α1| < 3–4×10⁻⁵ (95%); the number was not visible in the abstract fetched.
  - LLR gives α1 = (−7 ± 9)×10⁻⁵ (Müller, Williams & Turyshev 2008, as tabulated in [Will 2014](https://arxiv.org/abs/1403.7377)).
- GP-B: geodetic 6601.8 ± 18.3 mas/yr, frame dragging 37.2 ± 7.2 mas/yr; GR predictions 6606.1 and 39.2 ([Everitt et al., PRL 106, 221101, 2011](https://arxiv.org/abs/1105.3456)). Page values CORRECT.
  - The page's circular-orbit formulas give 6604.1 and 40.8 mas/yr (my run). The page's "0.2–4%" disclaimer is accurate: 40.8 vs 39.2 is +4.1%.
  - The open problem says "39 mas/yr": CORRECT.
- Hulse–Taylor: 0.9983 ± 0.0016 of the GR quadrupole rate ([Weisberg & Huang, ApJ 829, 55, 2016](https://arxiv.org/abs/1606.02744)): CORRECT. Ibison computes PV's power at 2/3 of GR ([astro-ph/0302273](https://arxiv.org/abs/astro-ph/0302273)). This is more specific than the page's generic "monopole/dipole".
- GW170817: −3×10⁻¹⁵ < Δc/c < 7×10⁻¹⁶ ([Abbott et al., ApJL 848, L13, 2017](https://arxiv.org/abs/1710.05834)): CORRECT.
- Polarization:
  - GW170814 favoured pure tensor over pure vector by a Bayes factor > 200 and over pure scalar by > 1000 ([Abbott et al., PRL 119, 141101, 2017](https://arxiv.org/abs/1709.09660); numbers from memory, not re-fetched).
  - GWTC-3 finds "no evidence for … non-GR modes of polarization" using mixed-polarization null-stream tests — [LVK, arXiv:2112.06861](https://arxiv.org/pdf/2112.06861)
  - Caveat: current networks rule out pure scalar, but scalar admixtures are only weakly bounded.
- Feynman–Deser: Deser 1970 (Gen. Rel. Grav. 1, 9) showed that a self-coupled spin-2 field on flat space reproduces Einstein's equations, with the flat metric not observable. The page's prior-art row says this ("Gauge invariance makes the flat background unobservable"), but the hero lede contradicts it with "which is the Lorentzian picture". (Deser 1970 not re-fetched; the standard result.)
- River model: Hamilton & Lisle, Am. J. Phys. 76, 519 (2008). The citation is correct, and the page correctly notes the flow is coordinate-dependent (prior-art row).

### Inferences
- Corrected lede. Original: "passes every weak-field test of gravity except two: frame dragging and the shape of gravitational waves." Suggested: "matches GR's γ and β and so passes the static weak-field tests (redshift, bending, Shapiro, perihelion, geodetic precession). Because it has no g0i, it fails frame dragging and every preferred-frame test (α1 = −8 against |α1| ≲ 10⁻⁴ from lunar laser ranging and pulsars), and its waves are scalar."
- Corrected framing. Original: "the medium's equations are GR's equations written on a flat background, which is the Lorentzian picture." Suggested: "… which is GR in flat-space (field-theory) form. Its flat background has no preferred rest frame and cannot be observed, so it supports LET's flat-space ontology but not a detectable aether frame." This is fair to the owner's LET leaning: the spin-2 formulation is a legitimate flat-space reading of GR. What it doesn't do is restore a privileged frame.
- "Flowing (velocity v) + shearing (strain h_μν)" is a heuristic. A velocity field plus a symmetric strain is not literally the content of h_μν (10 components, gauge-reduced to 2 radiative ones). Label it an analogy.
- Monopole/dipole wording: for a pure metric scalar theory with universal coupling, dipole radiation scales with differences in body sensitivities. Monopole radiation appears for eccentric orbits. "Radiates as monopoles and dipoles" is acceptable shorthand, but the decisive number is PV's 2/3 power (Ibison).

### Gaps
- The exact Shao & Wex α1 number wasn't visible in the fetched abstract. The GW170814 Bayes factors are from memory.

## 5. Second-order light bending: 4π vs 15π/4, 0.7 µas

### Takeaway
CORRECT. Numerical integration with the invariant impact parameter gives second-order coefficients of 4.0000π (exponential) and 3.7500π (GR). The difference at the solar limb is (π/4)(M/b)² = 0.730 µas. GR's full second-order term is 10.95 µas. "Checked with the ray tracer above" is UNSUPPORTED: the in-page tracer runs at about 10⁻⁴ precision, has a finite start distance of about 26 M, and outputs no deflection number. "Within reach of proposed laser missions" needs the caveat that LATOR-class missions are unfunded proposals.

### Cited Findings
- My mpmath integration, α(b) = 2∫ b dr / (r√(n²r² − b²)) − π, fit as (α − 4M/b)/(M/b)², for b = 10⁴, 10⁵, 10⁶ M:
  - Exponential: 4.0015π, 4.00015π, 4.000015π, converging to 4π.
  - GR isotropic: 3.75136π, 3.750136π, 3.7500136π, converging to 15π/4.
  - Linear K = 1+2u: converges to 2π.
- Analytic cross-check with the standard 2PN-deflection form α₂ = π[2(1+γ) − β + (3/4)δ](M/b)²:
  - GR: γ = β = δ = 1 gives 15π/4.
  - Exponential: spatial 2u² means (3/2)δ = 2, so δ = 4/3, giving 4π.
  - Form per Epstein & Shapiro 1980 and Keeton & Petters 2005 (Phys. Rev. D 72, 104006). Not re-fetched; the numerics confirm it independently.
- Solar limb: M/b = GM☉/(c²R☉) = 2.1225×10⁻⁶. First order 1.7512″; GR second-order term 10.95 µas; exponential minus GR = 0.730 µas (my computation).
- Page code `trace()` uses a Hamiltonian ray integrator (dx/dλ = p, dp/dλ = ∇n²/2, |p| = n). Its parameterization is correct. The derivative is a central finite difference with h = 10⁻⁴ r, and the start point is X0 ≈ 1.1 × view half-width. It cannot resolve a 10⁻¹² relative effect (my reading of the code).

### Inferences
- Corrected text: "Second-order light bending at the Sun's limb differs by 0.73 µas: medium 4π(M/b)² vs GR (15π/4)(M/b)², with b the invariant impact parameter. GR's own second-order term is 11 µas. Verified by numerical quadrature (not the canvas tracer). Far beyond Gaia; would need a LATOR-class (proposed, unfunded) mission measuring the second-order term to about 5%."
- Coordinate caveat: the coefficient depends on what "b" means. With coordinate closest-approach distance instead of the invariant b, both coefficients change. Comparing at the same invariant b, as I did, is the meaningful comparison.

### Gaps
- Didn't fetch Keeton & Petters or LATOR documents to quote the mission accuracy.

## 6. Shadow: 2e vs 3√3 (+4.6%), EHT constraints, "no horizon", ringdowns

### Takeaway
The numbers are CORRECT: the photon sphere is at r = 2 (where d(nr)/dr = 0), b_sh = 2e = 5.4366 vs 3√3 = 5.1962, +4.63%. The EHT precision is WRONG or OVERSTATED: M87* is consistent with GR "within 17%", not "roughly 10%". The tightest current bound is Sgr A* at about ±9–10% (1σ). So +4.6% sits inside current 1σ errors and is not excluded. "No horizon" is CORRECT (g00 = −e^{−2M/r} never vanishes). The ringdown sentence is OUTDATED for Dec 2026: GW250114 bounds the quadrupolar frequency to within a few percent.

### Cited Findings
- My check: nr = r e^{2/r}, d/dr = e^{2/r}(1 − 2/r) = 0 at r = 2, b = 2e. Ratio 2e/(3√3) − 1 = 0.04627.
- The 2019 M87* image found a shadow diameter "within 17% of predictions" — [Psaltis group summary of Psaltis et al., PRL 125, 141104 (2020)](https://psaltisgroup.physics.gatech.edu/2020/10/01/putting-the-squeeze-on-general-relativity/). That paper also says spacetimes that pass weak-field tests can still be "inconsistent with even the current EHT measurements" — [arXiv:2010.01055](https://arxiv.org/abs/2010.01055)
- Sgr A* fractional shadow deviation: δ = −0.04 (+0.09/−0.10) with the Keck mass prior and −0.08 ± 0.09 with VLTI; "consistent … with no deviation from the General Relativistic predictions" — [EHT Sgr A* Paper VI, arXiv:2311.09484](https://arxiv.org/pdf/2311.09484)
  - Inference: δ = +0.046 lies within about 1σ of the Keck value and about 1.4σ above the VLTI central value. Not excluded, mildly disfavoured at most.
- GW250114: the dominant quadrupolar mode and its first overtone match Kerr "to tens of percent"; the quadrupolar frequency is "within a few percent of the GR prediction" — [LVK, arXiv:2509.08099](https://arxiv.org/abs/2509.08099)
- The Watt & Misner exponential theory puts the ISCO within 5.6% of GR's circumference and the ISCO frequency within 6.9% ([gr-qc/9910032](https://ar5iv.labs.arxiv.org/html/gr-qc/9910032)). These are further strong-field discriminants at a similar few-percent level.

### Inferences
- Corrected shadow text: "… shadow 2e = 5.44 GM/c² vs GR's 3√3 = 5.20 (+4.6%). Current limits: M87* agrees with GR to about 17%, Sgr A* to about 10% (1σ), so +4.6% is not yet excluded. Next-generation EHT/space VLBI at the ~2% level would test it."
- Corrected ringdown text: "With no horizon, a merger remnant would be a compact horizonless object. The early ringdown (photon-sphere modes) could look Kerr-like, but late-time echoes or reflections are expected. GW250114 (2025) matches Kerr's quadrupolar frequency to within a few percent and the overtone to tens of percent. A full horizonless exponential-metric merger model has never been computed." Also, "no Hawking-style absorption" is muddled wording: replace it with "no one-way absorbing surface".
- A further caveat: the shadow comparison assumes a non-rotating object. M87* and Sgr A* spin. The scalar medium has no Kerr analogue because there is no g0i, which is another unresolved strong-field gap.

### Gaps
- I found no paper that fits the Yilmaz/PV exponential metric directly to EHT data; my searches turned up none. The comparison above uses the EHT δ parameter.

## 7. Prior-art table and open problems

### Takeaway
Mostly CORRECT citations. The table leaves out the most directly relevant critiques: Watt & Misner 1999, Misner 1995, Ibison 2003. It also leaves out flat-background tensor rivals that failed (Rosen bimetric). The open problems are reasonable. "Strong-field choice … both testable" should note that the no-horizon option is only weakly constrained today.

### Cited Findings
- Correct as cited (my knowledge plus the fetched sources):
  - Nordström 1913 (γ = −1; −7″).
  - Dicke 1957, Rev. Mod. Phys. 29, 363.
  - Yilmaz 1958 (Phys. Rev. 111, 1417).
  - Puthoff 2002, Found. Phys. 32, 927 ([gr-qc/9909037](https://arxiv.org/pdf/gr-qc/9909037)).
  - Barceló–Liberati–Visser, Living Rev. Relativ. 14, 3 (2011).
  - Hamilton & Lisle 2008.
  - Deser 1970, GRG 1, 9.
  - Sakharov 1967 and Visser 2002.
  - Jacobson & Mattingly 2001 (PRD 64, 024028).
  - Volovik 2003.
  - The Einstein-aether bound c13 ≲ 10⁻¹⁵ after GW170817 is standard.
- Missing for the PV/Yilmaz row: PV binary power 2/3 GR (excluded) — [Ibison](https://arxiv.org/abs/astro-ph/0302273); Yilmaz N-body loses mutual gravity — [Misner](https://arxiv.org/abs/gr-qc/9504050); exponential scalar metric "will necessarily fail" (no g0i) — [Watt & Misner](https://ar5iv.labs.arxiv.org/html/gr-qc/9910032)
- Puthoff did not address frame dragging or radiation ([gr-qc/9909037](https://arxiv.org/pdf/gr-qc/9909037)). The table's "where it fails" column for PV is therefore correct in substance, but it reads as the page's own inference. The Ibison result makes the radiation failure quantitative.
- Analogue gravity: "Horizons and Hawking-like radiation reproduced in lab BECs (Steinhauer 2016, 2019)" is fair, though the thermality and interpretation have been debated (not fetched).

### Inferences
- Suggested added rows:
  - Watt & Misner 1999: the exponential scalar metric, γ = β = 1, no g0i, fails frame dragging.
  - Rosen bimetric (1940/1973): a flat-background tensor theory, ruled out by binary-pulsar dipole radiation.
- Scorecard header nit: "six models against seven tests", but the table has 8 test columns (redshift, deflection, Shapiro, perihelion, GP-B geodetic, GP-B frame drag, GW speed, wave type).
- The scorecard always marks redshift green for every model, including Newton. That is defensible, since redshift tests only the EEP, but it deserves a note.
- Prior-art row 1: "Ruled out by the 1919 eclipse" is fine. Strictly, Nordström was disfavoured once GR's perihelion success arrived in 1915, and 1919 settled bending.

### Gaps
- No independent check of the Steinhauer claims or the Volovik characterization.

---
## Summary table of findings (quote → verdict → fix)

| # | Quoted text | Verdict | Correction | Source |
|---|---|---|---|---|
| 1 | "passes every weak-field test of gravity except two: frame dragging and the shape of gravitational waves" | OVERSTATED | g0i ≡ 0 implies α1 = −8; LLR and pulsars give \|α1\| ≲ 10⁻⁴–10⁻⁵. Also fails preferred-frame tests. | Will 2014; Shao & Wex 2012; Watt & Misner 1999 |
| 2 | "∇² ln K = (8πG/c²)ρ ⇒ K = e^{2GM/rc²}" | WRONG (sign) | ∇² ln K = −(8πG/c²)ρ | Own derivation; Puthoff Eq. 59 |
| 3 | "If the medium's own energy also sources K (self-coupling, the same idea as Feynman's)" | MISLEADING | Standard self-coupled scalar gives Nordström (γ = −1); γ = 1 comes from the ε, μ ∝ K ansatz | Pitts 1408.3594 |
| 4 | "Earth's rotation adds about −0.1 µs/day at the equator" | WRONG sign | +0.10 µs/day with r fixed; geoid-correct net ≈ 38.57 | Own computation |
| 5 | "They agree to better than a part in 10¹⁸ anywhere in the solar system" / "matters only near neutron stars" | NEEDS CAVEAT / OVERSTATED | True only in matched coordinates (u³/12 = 8e−19 at the solar surface). The readout shows 0.39 µs/day (Sun), 5730 µs/day (Sirius B). | Own computation |
| 6 | "Checked with the ray tracer above" (0.7 µas) | UNSUPPORTED | Value correct (0.73 µas) by quadrature; the canvas tracer can't resolve it | Own computation |
| 7 | "EHT's M87* ring is measured to roughly 10%, so this is close to testable" | WRONG / OVERSTATED | M87* ≈ 17%; Sgr A* δ ≈ −0.04 ± 0.10 / −0.08 ± 0.09; 4.6% is inside 1σ | Psaltis 2020; EHT Sgr A* VI |
| 8 | "LIGO–Virgo ringdowns match GR's black-hole modes at about the 10–20% level" | OUTDATED | GW250114: quadrupolar frequency within a few %, overtone tens of % | LVK 2509.08099 |
| 9 | "…GR's equations written on a flat background, which is the Lorentzian picture" | OVERSTATED | The Feynman–Deser background has no preferred, observable frame | Deser 1970; page's own prior-art row |
| 10 | "η < about 10⁻¹⁵ (MICROSCOPE 2022)" | NIT | \|η\| ≲ 3×10⁻¹⁵ (1σ) | Touboul 2022 |
| 11 | Scorecard computed perihelion ≈ 42.99″ | NIT | Using GM☉ gives 42.98″; G·M☉ in code is 2×10⁻⁴ high | Own computation |
| 12 | "Six models against seven tests" | NIT | 8 test columns | Page |
| 13 | Prior-art PV/Yilmaz row | INCOMPLETE | Add Ibison (2/3 GR power), Misner 1995, Watt & Misner 1999 | Cited above |

Verified CORRECT: γ, β for all four index models; 28.65″ (page 28.7″); Nordström −7.2″; 1.7512″; 4π and 15π/4; 0.73 µas; photon sphere r = 2, shadow 2e = 5.437 vs 5.196 (+4.63%); GR isotropic n, photon sphere (2+√3)/2, horizon 0.5; g00 and n exponent series (−2u − u³/6; 2u − u²/4 + u³/6); GPS 45.72 − 7.21 = 38.50 µs/day; Puthoff scaling table and α invariance; GP-B, Cassini, VLBI, GW170817 and Hulse–Taylor observed values; geodetic factor (1+2γ)/3; Shapiro round-trip formula (259.9 µs for the defaults).
