# Audit: "Derivatives and limits flow chart" (artifact c97d4b8d-8c46-4447-af95-24bdba72dfc5, version 1797175123-ade2, footer "Version 1, 13 December 2026")

Method: read the full HTML (360 lines) with read_artifact. Re-derived every formula symbolically with sympy and recomputed every number with Python (script: /tmp/claude-0/-home-claude/069ef5b7-669e-5b5f-81e1-50b692041bb6/scratchpad/calc.py). Checked physics claims against primary sources where I could fetch them. Constants used: c = 299792458 m/s, G = 6.67430e-11, H0 = 67.4 km/s/Mpc, Omega_Lambda = 0.685, m_p = 0.938272 GeV.

Overall verdict: the mathematics is correct in every row (every derivative, the gamma^3 identity, the boosted fluid T'^00, the isotropic index, the kink solution all check out exactly). The problems are physics wording: a few overstatements ("obey this equation exactly", "prediction that came true", "thinnest a real sheet can be"), one framing problem (the section intro says rows A to D "fit a Lorentz-aether reading", but rows A and C are Lorentz-invariant with no preferred frame), and some missing caveats. No numeric error larger than rounding was found.

## Q1. Are the h-limit (first-principles) derivatives of p = mv, rho = m/V, P = ma/A correct, including the relativistic versions?

### Takeaway
Yes. Every derivative is correct, including dp/dv = gamma^3 m0, the gamma series, d(sigma)/dA, the pressure partials and mixed partial, and F = gamma^3 m0 a for a longitudinal force. The relativistic density note ("rest-mass density gamma*rho") is correct as worded. It should add that energy density goes as gamma^2 (which the page itself uses in row A). One wording slip concerns "order of limits".

### Cited Findings
- gamma series 1 + v^2/2c^2 + 3v^4/8c^4: sympy series agrees exactly. CORRECT. — [own computation, sympy]
- d(gamma m0 v)/dv - gamma^3 m0 simplifies to 0, and the page's hand check (gamma + v*gamma^3 v/c^2 = gamma^3) is valid. CORRECT. — [own computation]
- "Classical error is about v^2/2c^2. For a car at 30 m/s that is 5 x 10^-15 ... At 10% of c it is already 0.5%": recomputed 5.007e-15 and gamma - 1 = 0.504% at 0.1c. CORRECT. Nit: this is the error in gamma (so in p). The kinetic-energy error at 0.1c is about 0.75% (3v^2/4c^2). Suggested wording: "the classical momentum is off by about v^2/2c^2". — [own computation]
- gamma / gamma^3 table: 0.1c gives 1.005/1.015; 0.5c gives 1.1547/1.540; 0.9c gives 2.2942/12.075 (page 12.08, a rounding nit); 0.99c gives 7.0888/356.22. "At 10% of light speed the classical slope is off by about 1.5%": 1.519%. CORRECT. — [own computation]
- "Accelerators push protons to about 0.999999991c (gamma ~ 7,000 at the LHC)": at 6.8 TeV/beam (Run 3), gamma = 7247 and 1 - beta = 9.5e-9, i.e. 0.9999999905c. At 6.5 TeV, gamma = 6928. CORRECT. — [own computation]
- OVERSTATED: "Each extra bit of speed costs more momentum and energy, exactly as gamma^3 predicts." Accelerators measure momentum (magnetic rigidity) and energy. They do not directly measure dp/dv to high precision at gamma ~ 7000. The successful operation is consistent with relativistic kinematics. The direct velocity-energy tests are the classic Bertozzi-type (1964) and time-of-flight experiments. Suggested text: "Machine design built on p = gamma m0 v works at gamma ~ 7000. Speed saturates just below c while momentum and energy keep rising, as relativistic kinematics predicts." (No fetched source for the Bertozzi detail: see Gaps.)
- rho = m/V: d(rho)/dm = 1/V and d(rho)/dV = -m/V^2. CORRECT. — [own computation]
- Density ladder: solids ~1e4 kg/m^3 (osmium 2.26e4), white dwarfs ~1e9, nuclear saturation density 0.16 fm^-3 x m_n = 2.7e17 kg/m^3 (the page and graph say 2e17 / 2.3e17, which are order-of-magnitude values the footer allows). ACCEPTABLE. — [own computation]
- NEEDS CAVEAT: "Squeeze harder and the mass collapses into a black hole." This holds only above the maximum neutron-star mass (TOV limit, roughly 2.2 to 2.3 solar masses, sourced from general knowledge only, see Gaps). A small mass cannot be squeezed into a black hole by its own gravity, and quark/strange matter phases are hypothesised in between. Suggested text: "...if the total mass exceeds the neutron-star maximum (about 2 to 3 solar masses), it collapses to a black hole."
- "an observer it passes measures its rest-mass density as gamma*rho": CORRECT. The proper volume contracts by 1/gamma, so rest mass per volume is gamma*rho0. CAVEAT to add: mass-energy density (T^00/c^2) is gamma^2*rho0, as row A's formula with P = 0 shows. The single word "density" is otherwise ambiguous. Also: the sheet's surface density sigma changes by gamma only if it moves in its own plane. It is unchanged for motion normal to the sheet. — [own computation, consistent with row A formula]
- Sheet setup (V = t0 A^(1-k), rho = m A^(k-1)/t0, the k < 1 / k = 1 / k > 1 cases): CORRECT. "Only k = 1 matches stretching a real sheet": correct for an incompressible material (Poisson ratio 0.5). Real solids (nu < 0.5) gain a little volume under tension, which is effectively k slightly < 1. Minor nit.
- "A real sheet also cannot get thinner than one layer of atoms (about 0.1 to 0.3 nm)": graphene's conventional thickness is 0.335 nm (interlayer spacing). Suggested: "about 0.1 to 0.35 nm". Nit.
- d(sigma)/dA = -m/A^2 via the h-limit: CORRECT. — [own computation]
- Graphene sigma ~ 7.7e-7 kg/m^2: from lattice constant 2.46 Å, 2 C atoms per 5.24e-20 m^2, I get 7.61e-7 kg/m^2 (the widely quoted value is 0.77 mg/m^2). ACCEPTABLE. — [own computation]
- OVERSTATED: "The dashed line is graphene ... the thinnest a real sheet can be" and "a fixed mass m can only spread to about A_max ~ m/(7.7e-7) before it tears into separate atoms". Graphene's areal density is a floor only for a carbon monolayer. Other monolayers, or sparse nets and meshes, can have lower sigma, and a sheet of a different material would tear at a different area. Suggested: "For a graphene sheet, the one-atom-thick limit is sigma ~ 7.7e-7 kg/m^2. Other materials have their own monolayer floor."
- Pressure partials dP/da = m/A, dP/dA = -ma/A^2, d2P/dAda = -m/A^2: CORRECT. The j-power flag (P proportional to A^(j-1)) is CORRECT.
- NIT (math wording): "taking the limit first (P -> 0) then differentiating ... the order does not matter". Swapping lim and d/da is fine, because lim P = 0 for every a. But "differentiate with respect to A after A -> infinity" is not meaningful. Suggested: "For the a-derivative, limit and derivative can be swapped (both give 0)."
- "F = gamma^3 m0 a for a push along the direction of motion": CORRECT (longitudinal force, with a = dv/dt). One could add that the longitudinal force is frame-invariant under a boost along v, and the face area normal to v is not contracted, so P = F/A is the same in the sheet's instantaneous rest frame. That is a supporting note, not an error.
- "Coasting sheet: nothing touches it, so F_n = 0 and P = 0": true only in vacuum. In air, ambient pressure (~1e5 Pa) acts on both faces, so the net push is zero but P is not. Caveat suggested.

### Inferences
- The "math is correct in every row" claim in the Summary holds. The physics "reality checks" need the small caveats above.

### Gaps
- I did not fetch a source for the TOV maximum mass or the Bertozzi experiment. These are standard textbook facts, not verified here.

## Q2. Are the "extreme limit" rows and their reality-check notes physically sound?

### Takeaway
Mostly sound. v -> c "approach only", V -> 0 "not physical" and A -> infinity "fine as a trend" are all fair. The overstatements are graphene as a universal floor, "collapses into a black hole" without a mass condition, and "exactly as gamma^3 predicts". Details are under Q1.

### Cited Findings
- v -> c: p and dp/dv diverge. The speed never reaches c. Consistent with the LHC numbers above. — [own computation]
- V -> 0 (k > 1): rho and 1/V diverge. The page correctly flags this as unphysical and blocked by degeneracy pressure. Black hole collapse needs the mass caveat (Q1).
- r -> horizon in row B: in isotropic coordinates, n -> infinity at r = r_s/4. I verified that the exact n at r_iso = r_s is 2.604, against the weak-field value of 2. That r_iso corresponds to a Schwarzschild r of 1.5625 r_s. So "the weak-field formula ... fails long before the horizon" is CORRECT. Suggested addition: "r here is the isotropic radius, not the Schwarzschild r". — [own computation]

### Inferences
- None beyond Q1.

### Gaps
- None.

## Q3. Section "Four ways to describe space": rows A to D

### Takeaway
All four formulas are mathematically correct, and B's index (n = 1 + 2GM/rc^2, exact isotropic form) is the standard result with the right factor 2. The main issues are interpretive. (1) The section lead says the rows "fit a Lorentz-aether reading", but row A's w = -1 vacuum and row C's Poisson causal set are both exactly Lorentz-invariant and pick out no rest frame, so they cannot supply LET's preferred frame. (2) Row C's "Prediction that came true" overstates a heuristic order-of-magnitude argument whose dynamical models struggle with the CMB. (3) Row D's "obey this equation exactly" overstates the case: real junctions follow a perturbed sine-Gordon equation. Row A's Planck figure needs its dataset combination. The DESI wording is fair as of the March 2025 results.

### Cited Findings

Row A (vacuum as a fluid)
- T'^00 = gamma^2(rho c^2 + beta^2 P): sympy confirms it equals gamma^2(rho c^2 + P) - P, the boosted perfect-fluid T^00. CORRECT. dT'^00/dbeta = 2 beta gamma^4 (rho c^2 + P): CORRECT. The slope is zero for all beta iff P = -rho c^2: CORRECT. — [own computation]
- rho_Lambda ~ 5.9e-27 kg/m^3: Omega_Lambda x rho_crit = 0.685 x 8.53e-27 = 5.84e-27 kg/m^3. P = -5.25e-10 Pa. That is about 3.5 hydrogen-atom masses per m^3 (the page says "about 3"). ACCEPTABLE. The page calls it "Measured", but rho_Lambda is inferred within LambdaCDM. Suggested: "inferred (in LambdaCDM)". — [own computation; H0 from Planck 2018](https://ui.adsabs.harvard.edu/abs/2020A%26A...641A...6P/abstract)
- "Planck 2018 gives w = -1.03 ± 0.03": the Planck 2018 VI abstract says that "also combining with Type Ia supernovae (SNe), the dark-energy equation of state parameter is measured to be w0 = -1.03 ± 0.03". NEEDS CAVEAT: this is Planck combined with SNe (and BAO), not Planck alone. Corrected text: "Planck 2018 combined with supernova and BAO data gives w = -1.03 ± 0.03 (assuming constant w)." — [Planck 2018 VI](https://ui.adsabs.harvard.edu/abs/2020A%26A...641A...6P/abstract)
- DESI: DR2 (March 2025) reports a preference for evolving dark energy at 2.8 to 4.2 sigma, depending on whether CMB and which SN sample are combined. It is explicitly "not risen to 5 sigma". The page's "hint ... not yet confirmed" is ACCURATE. — [LBNL DESI DR2 release](https://newscenter.lbl.gov/2025/03/19/new-desi-results-strengthen-hints-that-dark-energy-may-evolve/)
- FRAMING ISSUE: "A medium with that pressure looks the same to every observer, so moving through it cannot be detected." This is correct, and it cuts against the lead sentence ("They fit a Lorentz-aether reading: space as a medium (rows A and B)"). A w = -1 medium has T proportional to g, so it defines no rest frame. It is compatible with LET only in the sense that it does not contradict it. It cannot be the frame LET needs. Suggested lead: "Rows B and D are medium-style pictures compatible with a Lorentz-aether reading. Rows A and C describe a 'substance' of space that is itself Lorentz-invariant and has no preferred frame." Fairness note for LET: a cosmological rest frame does exist observationally (the CMB dipole frame), without any violation of local Lorentz invariance. (No fetched source for the dipole value, see Gaps.)
- "w may change over time, which would make the medium detectable after all": roughly right. A w != -1 component (for example quintessence) has its own rest frame. Caveat: that frame coincides with the cosmic frame, which is already defined by the CMB, and having one does not imply violation of local Lorentz symmetry in lab physics. Suggested: "...which would give the dark-energy component its own rest frame (the cosmic frame), though not a violation of local Lorentz symmetry."
- "10^120 times smaller than quantum theory estimates": standard order-of-magnitude statement (60 to 120 orders depending on the cutoff). ACCEPTABLE with "roughly".

Row B (optical index)
- Exact form n = (1 + r_s/4r)^3/(1 - r_s/4r) with r_s = 2GM/c^2 (isotropic Schwarzschild coordinates). Its expansion is n = 1 + r_s/r + 7 r_s^2/16r^2 + ..., so the weak-field n = 1 + 2GM/rc^2 is CORRECT and the factor 2 is RIGHT. In PPN form the coefficient is (1 + gamma_PPN)GM/rc^2. Half of it comes from time curvature (g00) and half from space curvature (gamma_PPN = 1). A "Newtonian/equivalence-principle only" index would be 1 + GM/rc^2 and would give half the bending. Worth adding, because it is what light bending actually tests. — [own computation]
- dn/dr = -2GM/(c^2 r^2) via the h-limit: CORRECT. alpha = 4GM/(bc^2): CORRECT. For the Sun at R_sun I recompute 1.7516". — [own computation]
- "confirmed by radio telescopes to about 0.01%": Will's Living Review (2014) figure caption says VLBI light deflection has reached 0.01% precision (Hipparcos 0.1%). CORRECT. — [Will 2014, Living Rev. Rel., Fig. 5](https://www.maths.tcd.ie/EMIS/journals/LRG/Articles/lrr-2014-4/fig_5.html)
- "The Shapiro delay of radio signals from the Cassini spacecraft (2003) matched to about 2 parts in 10^5": Bertotti, Iess and Tortora, Nature 425, 374 (2003), give gamma - 1 = (2.1 ± 2.3) x 10^-5. CORRECT. Nit: the measurement was made at the June/July 2002 solar conjunction and published in 2003. Strictly, Cassini measured the Doppler (frequency) shift caused by the changing Shapiro delay. — [Bertotti et al. 2003, Nature](https://www.doi.org/10.1038/NATURE01997)
- "n is a coordinate speed. A local observer anywhere still measures light at exactly c": CORRECT and well stated. A suggested extra caveat: the optical-medium description works only for static (or stationary) spacetimes and depends on the coordinate choice (here isotropic). Unlike a real material, this "medium" is non-dispersive (the same n at all frequencies), which multi-frequency VLBI checks implicitly.

Row C (causal sets)
- The Poisson formula, <N> = rho_c V, Delta N = sqrt(N) and d<N>/dV = rho_c are all CORRECT.
- NEEDS CAVEAT: "about one per Planck 4-volume, rho_c ~ 1/l_P^4". Surya's review treats the discreteness scale V_c as a free fundamental parameter: "The most obvious choice for Vc is the Planck volume, but we will not require it at this stage." Suggested: "usually assumed to be about one per Planck 4-volume". — [Surya 2019, Living Rev. Rel. (arXiv:1903.11544)](https://arxiv.org/pdf/1903.11544)
- Numbers: age 13.79 Gyr = 8.07e60 Planck times (~10^61), so N ~ 10^243.6 (~10^244) and 1/sqrt(N) = 1.5e-122. Measured Lambda l_P^2 = 3 Omega_Lambda H0^2 l_P^2/c^2 = 2.85e-122 (the page says 2.9e-122). Numbers CORRECT. — [own computation]
- OVERSTATED: "Prediction that came true ... Sorkin predicted this order of magnitude before Lambda was measured in 1998." Sorkin did make the estimate in 1987 to 1990, before 1998. Surya calls it the most striking phenomenological result but describes the original argument as "a kinematic estimate". The prediction is a fluctuation whose "standard deviation ... at any time is of the order of the total energy density", with mean zero and either sign possible. It does not predict the sign or the value. Dynamical "everpresent Lambda" models remain under test: in Das et al. (2023), about 16 of 90,000 random seeds fit SNe better than LambdaCDM, the model "struggles to improve on LambdaCDM" for the CMB, and many realisations hit H^2 < 0 "crashes". Corrected text: "Heuristic anticipation: before 1998, Sorkin estimated that Lambda should fluctuate with magnitude ~1/sqrt(N) ~ 10^-122 in Planck units, which matches the observed order of magnitude. The sign and the detailed dynamics are not predicted. Current 'everpresent Lambda' models fit supernova data in rare realisations but struggle with the CMB." — [Surya 2019](https://arxiv.org/pdf/1903.11544); [Das, Nasiri, Yazdi et al. 2023, Everpresent Lambda II](https://arxiv.org/html/2307.13743v2)
- Wording nit: the page says "the fluctuation in N shows up as a fluctuation in Lambda". It should be "Lambda is conjugate to 4-volume, so a sqrt(N) fluctuation in N implies Delta Lambda ~ 1/sqrt(N)". The current text is acceptable as a summary.
- "Random scattering does not pick out a preferred frame": CORRECT. Poisson sprinkling "not only preserves Lorentz invariance on average, but in every realisation" (Bombelli, Henson and Sorkin theorem). "So gamma-ray-burst limits on Lorentz violation do not rule it out" is FAIR, but needs a caveat: the price is fundamental non-locality, and causal-set phenomenology (momentum-space diffusion or "swerves", non-local QFT effects) has its own constraints. — [Surya 2019](https://arxiv.org/pdf/1903.11544); [Bombelli, Henson, Sorkin, "Discreteness without symmetry breaking: a theorem" (gr-qc/0605006)](https://www.arxiv.org/abs/gr-qc/0605006)
- FRAMING (as in row A): local Lorentz invariance is a prediction of causal set theory ("an important prediction of CST is local Lorentz invariance", Surya). So row C is discreteness without an aether frame, not support for LET's preferred frame. — [Surya 2019](https://arxiv.org/pdf/1903.11544)

Row D (sine-Gordon kink)
- phi = 4 arctan exp(gamma(x - vt)/w), with w = c_s/omega0, solves phi_tt - c_s^2 phi_xx + omega0^2 sin(phi) = 0 (numerical residual ~1e-16 at test points). Width w/gamma, E = gamma E0 and d(w/gamma)/dv = -w gamma v/c_s^2 are all CORRECT. — [own computation]
- Laub et al. (1995): A. Laub et al., Phys. Rev. Lett. 75, 1372 (1995), "Lorentz contraction of flux quanta observed in experiments with annular Josephson tunnel junctions". They used low-temperature scanning electron microscopy to image the collision region of fluxon-antifluxon pairs, which shrank as fluxon speed rose. Imaging the contraction "directly" rests on the assumption that the collision-region length is proportional to the fluxon length. NEEDS CAVEAT: the page's "imaged them contracting by gamma" is slightly stronger than the paper. The image is of the collision region, used as a proxy. — [Laub et al. 1995 record](https://acnpsearch.tweb-dev.unibo.it/singlejournalindex/29665525)
- OVERSTATED: "fluxons in long Josephson junctions obey this equation exactly." Real junctions obey a perturbed sine-Gordon equation, with dissipation (quasiparticle and surface loss) and bias-current drive terms added. The pure equation is an approximation, and the velocity limit is the Swihart velocity. Corrected text: "obey a perturbed sine-Gordon equation (with small damping and bias-current terms) to good approximation." (Standard Josephson-junction physics. I did not fetch a specific review, see Gaps.)
- "Nothing in the model postulates this. It follows from the medium's own equation": TRUE, but add that the continuum equation is itself Lorentz-invariant with c_s as the invariant speed. The contraction follows from that symmetry of the medium's dynamics. Bell's point (1976, "How to teach special relativity") is that dynamics with this symmetry produce contraction without postulating it. The lattice floor and the radiation from a discrete (Frenkel-Kontorova) kink break the symmetry, as the page says. FAIR.
- Fairness note for both sides: the analogy shows that Lorentz contraction can be a dynamical effect in a medium with a rest frame (pro-LET point, as the page says). It does not show this is how real matter works. For LET to reproduce SR, all matter, fields and clocks must share the same invariant speed c, which is then empirically equivalent to SR. Suggested addition: "This shows contraction can arise dynamically. It is an analogy, not evidence that space is such a medium."

### Inferences
- The section keeps tested results separate from speculation reasonably well ("Measured:" / "Open:" labels). The weakest separation is row C's "Prediction that came true" and the lead sentence's LET framing of A and C.

### Gaps
- I could not confirm whether DESI or other collaborations released results after the March 2025 DR2 that change the 2.8 to 4.2 sigma figure by December 2026. My search returned only the 2025 releases. The report writer should treat "hints, not confirmed" as current as of my sources only.
- No fetched source for the CMB dipole speed (~370 km/s), the Swihart velocity, or perturbed sine-Gordon damping terms (standard knowledge, not verified here).

## Q4. Wording that says "relativity causes X" instead of "observed X; relativity predicts it"

### Takeaway
The page mostly frames things correctly ("as predicted", "matched", "GR's value"). A few phrases attribute causation or state frame-dependent effects as bare fact, and the "confirmed" list includes tests that LET passes equally.

### Cited Findings
- "GPS satellites' clocks need about +38 microseconds a day of correction (+45.9 from weaker gravity, -7.2 from speed), or positions drift by kilometres." Recomputed with a simple model: gravity term +45.7 µs/day, velocity term -7.21 µs/day, net +38.5 µs/day. The commonly quoted values (+45.85 / -7.21 / +38.6, which include the geoid potential) match the page. Numbers ACCEPTABLE. The phrasing attributes the parts to "gravity" and "speed" as causes. Suggested: "Observed: satellite clocks run fast by ~38.6 µs/day relative to ground clocks. GR predicts +45.9 (gravitational potential) and -7.2 (orbital speed), and the clocks are pre-adjusted accordingly." The "drift by kilometres" is the common ~11 km/day figure (38.5 µs x c = 11.5 km, recomputed). It is OVERSIMPLIFIED: a clock bias common to all satellites would largely be absorbed into the receiver clock solution. Suggested: "would cause range errors growing by ~10 km per day if uncorrected". — [own computation]
- "Moving clocks run slow": stated as bare fact. Suggested: "Observed: fast-moving clocks (muons, stored muons at CERN) show the dilation gamma predicts." Hafele-Keating's precision was only about 10%, a caveat worth adding.
- "A sheet moving at speed v is length-contracted by gamma": fine as SR's prediction. LET says the same thing with a different interpretation.
- "Searches for a preferred frame or a varying c (Lorentz violation) have found nothing, to very high precision" and the other items in "What experiments have confirmed": FAIRNESS CAVEAT. These tests confirm Lorentz symmetry of the laws. LET (in its modern, empirically equivalent form) predicts the same null results, so they do not discriminate SR from LET. They are evidence against non-Lorentz-invariant aether theories. Suggested addition: "These confirm Lorentz symmetry. They do not distinguish SR from an empirically equivalent Lorentz ether theory."
- "Mercury ... exactly GR's value": GR gives 42.98"/century, matching observation within error. Suggested "matches GR's 43 arcseconds". Minor.
- "E = mc^2 checks out ... better than 1 part in a million": consistent with the 2005 Rainville et al. test (~4e-7). No fetched source, see Gaps.
- "LIGO detected gravitational waves in 2015": detected September 2015, announced February 2016. CORRECT.
- "The Hubble tension: two methods ... disagree by about 8%": 73.0 vs 67.4 is 8.3%. ACCEPTABLE. Caveat for December 2026: some JWST-based distance ladders (CCHP/TRGB) give lower H0 (~70), so the size of the tension is debated. Suggested: "...disagree by up to about 8% (about 5 sigma for the Cepheid ladder). Some newer distance-ladder analyses find a smaller gap." — [recent review listing, arXiv:2601.00650](https://arxiv.org/pdf/2601.00650v2) (search hit only, not fully read)
- "GR ... treats spacetime as a smooth, curved surface": imprecise. Suggested "a smooth, curved four-dimensional manifold (spacetime geometry)".
- "Only the round-trip speed of light can be measured ... partly a convention": FAIR and standard (Reichenbach/Einstein synchronisation conventionality). This is the strongest legitimate LET-friendly point on the page, and it is stated fairly.
- "Special relativity has no adjustable parameters at all": FAIR.

### Inferences
- Balance check: the page does not overstate LET weaknesses. If anything, its lead sentence for rows A to D slightly overstates how much rows A and C support LET.

### Gaps
- I did not fetch Ashby's Living Review for the GPS numbers or Rainville et al. for E = mc^2. The figures match my own computation and commonly cited values.

## Cross-page consistency items (values on this page that other project pages should match)

### Takeaway
I did not open other project pages. The list below is what to compare against them.

### Cited Findings
- Refractive index: n = 1 + 2GM/rc^2 (isotropic, weak field). The exact form is n = (1 + r_s/4r)^3/(1 - r_s/4r). If another page uses n = 1 + GM/rc^2, or 1 - 2Phi/c^2 with a different sign convention, or Schwarzschild-coordinate forms (radial and transverse speeds differ there), it will conflict. — [own computation]
- PPN: the page gives no explicit gamma_PPN value. It cites VLBI 0.01% (Will 2014) and Cassini "2 parts in 10^5" (gamma - 1 = (2.1 ± 2.3)e-5). — [Will 2014](https://www.maths.tcd.ie/EMIS/journals/LRG/Articles/lrr-2014-4/fig_5.html); [Bertotti 2003](https://www.doi.org/10.1038/NATURE01997)
- GPS: +38 µs/day net, +45.9 gravity, -7.2 velocity, "kilometres" of drift.
- Dark energy: rho_Lambda 5.9e-27 kg/m^3, P -5.3e-10 Pa, w = -1.03 ± 0.03 (Planck 2018 with SNe), DESI "2024 and 2025 hints".
- Lambda in Planck units 2.9e-122. Universe age about 10^61 Planck times.
- LHC: gamma ~ 7000, 0.999999991c.
- Hubble tension "about 8%". Dark sector "about 95%".
- Muon storage ring: gamma confirmed to "about 0.1%".
- Light bending 1.75" at the Sun's limb.

### Inferences
- The likely conflict points are the index formula (factor 1 vs 2, coordinate choice), the GPS breakdown (45.7 vs 45.9) and whether w is attributed to "Planck" alone.

### Gaps
- I did not read the other pages, so I cannot confirm actual contradictions.
