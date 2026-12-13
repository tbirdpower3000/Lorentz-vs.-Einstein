# Audit: "Near-light bodies and space" (artifact 894881f3-e9ef-4e31-92f0-f7a91a40a8a8, version 1797175091-f1fd)

Method: I read the full HTML and its JavaScript (`phys()` function, tables, charts), re-implemented every formula in Python (scripts in the scratchpad, a.py and b.py), and checked them against primary sources. I also read the companion "Space physics simulator" (0dee556a-054e-473d-af79-51f2a505a7e6, version 1797176157-2ad9) to check that the two pages agree. Verdict scale: CORRECT / WRONG / OVERSTATED / NEEDS CAVEAT.

Summary of verdicts: the core kinematics, the gas-beam formulas, the CMB Doppler and energy-density formulas, the Unruh numbers, Λ, the gravity-kick formula and the set-theory statements are essentially right. There are four real errors:
1. The CMB peak wavelength ahead at 0.999c is ~24 µm, not 12 µm.
2. The GZK arithmetic is off by a factor of 2: 2γ ≈ 2×10¹¹ gives ~1×10²⁰ eV, not 5×10¹⁹ eV.
3. "Composite body threshold = nuclear photodisintegration, γ ~ 10¹⁰" is wrong for real matter. Atomic and chemical binding (~eV) gives γ ~ 10³–10⁴.
4. "10¹⁵ m/s² ≈ electron in a strong laser field" is wrong by at least 8 orders of magnitude.

There is also one important omission: electrons double the radiation dose. Several smaller items need caveats or citation fixes (α₂ attribution, quasar-dipole significance, "LET usually paired with Hořava/shape dynamics", starlight +40%, slider range).

## 1. Interstellar gas as a proton beam (0.99c, n = 1 cm⁻³)

### Takeaway
All four headline numbers come out of the code exactly as the page states, and the formulas are right: 5.71 GeV is KINETIC energy (γ−1)mₚc², the flux is 2.10×10¹¹ cm⁻²s⁻¹, P/A is 1.93×10⁶ W/m² and the dose is 67.4 Gy/s. The dose is a defensible lower bound for the protons alone. It leaves out the co-moving electrons (about +90% at 0.99c), helium (about +35%) and hadronic-shower build-up, so the realistic surface dose is roughly 2–3× higher (~150 Gy/s).

### Cited Findings
- Python recomputation with the page's own constants. At β=0.99: γ=7.0888; K=(γ−1)mₚc²=5.713 GeV (total energy γmₚc² would be 6.65 GeV, so the page correctly uses kinetic); Φ′=γnv=2.104×10¹¹ cm⁻²s⁻¹; P/A=1.926×10⁶ W/m²; one-sided blackbody shield T=2,414 K; dose=67.4 Gy/s; F/A=γ²ρv²=7.40×10⁻³ N/m². At 0.5c: K=145 MeV, dose 5.55 Gy/s. At 0.9c: 1.21 GeV, 19.8 Gy/s. At 0.999c: 20.0 GeV, Φ′=6.70×10¹¹, P/A=2.15×10⁷ W/m², T=4,413 K, dose 215 Gy/s. — computed from the page's JS `phys()`; see artifact.
- Code dose formula: `flux[cm⁻²s⁻¹] × 2 MeV cm²/g × 1.602e-13 J/MeV × 1e3 g/kg` gives Gy/s. Dimensionally correct.
- The PDG minimum-ionization dE/dx for water is 1.992 MeV cm²/g, so the page's "2 MeV cm²/g" is correct as a minimum. The water nuclear interaction length is 83.3 g/cm² and the collision length is 58.5 g/cm². — [PDG Atomic & Nuclear Properties, water](https://pdg.lbl.gov/2010/AtomicNuclearProperties/HTML_PAGES/276.html)
- Inference from PDG: across a ~30 cm (30 g/cm²) body, 1−e^(−30/83.3) ≈ 30% of 5.7 GeV protons undergo a nuclear interaction. Their secondaries (pions, nucleons, EM showers from π⁰) add dose beyond the dE/dx floor, and much more behind any thick shield. So "a floor" is the right word, but the page should say that showers raise the real dose substantially. — [PDG water](https://pdg.lbl.gov/2010/AtomicNuclearProperties/HTML_PAGES/276.html)
- "at 0.5c the 145 MeV protons stop in about 15 cm of tissue": consistent with the CSDA range of ~150 MeV protons in water (~15.8 g/cm²; NIST PSTAR, standard value, not fetched this session). CORRECT.
- Edelstein & Edelstein ("Speed kills", arXiv:0903.4183; APS April 2010 talk) argued that interstellar hydrogen (they used ~2 atoms/cm³) makes highly relativistic flight lethal. The qualitative agreement the page cites is fine. I could not retrieve their exact speed and dose figures. — [APS abstract](https://meetings-archive.aps.org/apr/2010/d13/8); [press coverage](https://www.popsci.com/science/article/2010-02/stray-hydrogen-atoms-become-deadly-starships-traveling-light-speed)

### Problems and corrections
- **WRONG / omission, electrons.** Quoted: "Electrons arrive at the same flux with 1/1836 the energy and add little." True for heating and drag, false for dose. Every H atom brings one electron at the same γ. At 0.99c the electron K=(γ−1)·0.511 MeV=3.1 MeV, which is near minimum ionizing (~1.8–1.9 MeV cm²/g in water). So electrons deposit almost as much ionizing dose per cm² as the protons (range ~1.5 cm, so it is skin and near-surface dose). At 0.5c the 79 keV electrons stop within ~0.1 mm and give a very high skin dose. Suggested text: "Electrons arrive at the same flux. They carry 1/1836 of the energy, so they add little heating, but near minimum ionization they roughly double the surface dose." Source: the same PDG dE/dx physics (electron collision stopping power is ~ minimum ionizing at a few MeV).
- **NEEDS CAVEAT, helium and metals.** The page treats the gas as pure H with ρ=n·mₚ. In the cosmic mix (He/H ≈ 0.1 by number, mass fraction ~27%), ρ ≈ 1.4 n_H mₚ. That raises P/A, heating and drag by ~40%. Dose rises by ~35%, because each He nucleus has Z²=4 times the dE/dx at ~1/10 the number. Hoang et al. stress that heavy elements dominate track damage. Suggest adding "H only; He adds ~40% to energy flux."
- **NEEDS CAVEAT, dose wording.** Quoted: "An unshielded person takes tens of Gy per second." The proton dE/dx floor is 67 Gy/s; the realistic figure is ~100–200 Gy/s. Suggest "about 70 Gy/s from protons at minimum ionization alone, roughly double that with electrons and helium."
- Quoted: "roughly 5×10¹⁰ times the galactic cosmic-ray flux (about 4 cm⁻² s⁻¹)". The arithmetic 2.1e11/4=5.3e10 is CORRECT. The GCR omnidirectional flux in interplanetary space is a few cm⁻²s⁻¹ and varies with the solar cycle. Acceptable, but no source was fetched (see Gaps).
- Quoted: "about 5 Gy is lethal": CORRECT as LD50 order of magnitude (standard radiobiology, not fetched).
- Heating text: "At 0.999c, P/A ≈ 2×10⁷ W/m², about 16,000 times sunlight… near 4,400 K, above tungsten's melting point (3,695 K)". Recomputed 2.15e7/1361 = 15,800; T=4,413 K; W melts at 3,422 °C = 3,695 K. CORRECT.
- Drag: F/A=γ²ρv² is CORRECT (momentum γmₚv per proton × flux γnv). "Under 0.1 N/m²" is CORRECT (0.075 N/m² at 0.999c).
- Rapidity loss dφ/dx=γβρA/M: I DERIVED it and it is CORRECT under the stated assumption (isotropic re-emission in the ship frame, so rest mass stays constant). Proper acceleration a=γ²ρv²A/M; dφ/dτ=a/c; dx/dτ=γv. That gives d(1/γ)/dx ≈ ρA/M for β→1, so γ halves at x=M/(γ₀ρA). For M=10⁶ kg, A=10 m², γ=22.4, n=1: x=2.8×10⁸ ly. The page's "about 3×10⁸ light years" is CORRECT. Caveat: if the gas is absorbed rather than re-emitted, M grows and the result changes. The page states its assumption, so this is fine.
- Blandford–McKee analogy ("outflow slows once swept rest mass reaches M/γ"): CORRECT in scaling (Γ²m_swept c² ~ ΓMc²). — Blandford & McKee 1976, Phys. Fluids 19, 1130 (cited on page; not fetched).
- Pion threshold: quoted "Above about 300 MeV per proton (β ≳ 0.65)". The exact pp→ppπ⁰ threshold is T=mπ(4mₚ+mπ)/(2mₚ)=279.7 MeV (β=0.638); pp→pnπ⁺ is 289.5 MeV. Acceptable rounding. A more precise version would read "≈280 MeV (β ≈ 0.64)". Computed in b.py.
- "0.15 to 20 GeV": CORRECT (K at 0.5c and 0.999c).

### Inferences
- The proton-only numbers are right and correctly labelled as kinetic. The radiation conclusion ("radiation, not drag, is the problem") is robust, and the realistic dose is larger than shown.

### Gaps
- No fetched primary source for the GCR flux of ~4 cm⁻²s⁻¹ or for the Edelsteins' numbers.

## 2. Dust, CMB Doppler, CMB drag, GZK

### Takeaway
The dust energies and the CMB temperature formulas are correct: 38.4 K ahead at 0.99c and 122 K at 0.999c. The CMB drag formula (4/3)γ²βuA is exact for a sphere or an isotropic scatterer, and within 0.5% of a flat plate above 0.99c. Two numbers are wrong: the peak wavelength (should be ~24 µm) and the GZK arithmetic. The "composite body" threshold claim is physically wrong.

### Cited Findings
- Dust: 1 µm grain at 3 g/cm³ has m=1.257×10⁻¹⁴ kg; K(0.99c)=6.9 kJ = 1.65 g TNT. CORRECT. "Dust ~1% of interstellar mass" is the standard dust-to-gas ratio and is CORRECT.
- Hoang et al. (2017) modelled 0.2c (Starshot). Gas: "damage by track formation due to heavy elements is an important effect", ~0.1 mm in quartz after N_H ~ 2×10¹⁸ cm⁻². Dust: explosive evaporation and craters, ~0.5 mm eroded after N_H ~ 3×10¹⁷ cm⁻². — [Hoang et al., arXiv:1608.05284](https://arxiv.org/abs/1608.05284v1). The page's paraphrase ("surface erosion and rare large grains to be the main threats") is roughly fair but leaves out the heavy-element gas track damage the paper highlights. NEEDS CAVEAT.
- Grain size caveat: 1 µm and 10 µm grains are rare in the ISM (the MRN size distribution is dominated by grains ≤0.25 µm). The 0.1 µm row is the typical case. Standard ISM knowledge; not fetched.
- CMB: T₀=2.7255 K, dipole 369.8 km/s (β=1.234×10⁻³). CORRECT (Planck 2018 / FIRAS values; cited on page).
- T′(θ′)=T₀/(γ(1−βcosθ′)), with forward value T₀√((1+β)/(1−β)). Recomputed: 4.72 K (0.5c), 11.9 K (0.9c), **38.45 K (0.99c)**, 121.9 K (0.999c). Behind: 0.193 K at 0.99c. CORRECT.
- u′=γ²(1+β²/3)u, u=aT₀⁴=4.17×10⁻¹⁴ J/m³. CORRECT (boost of T⁰⁰ for isotropic radiation with p=u/3).
- CMB drag F=(4/3)γ²βuA. CORRECT for a sphere (projected area A from every direction) or a Thomson-like isotropic scatterer, since F = A·S′/c with S′=c(4/3)γ²βu. For a flat black plate (the simulator's integral), numerical integration gives plate/sphere = 0.8125 (0.5c), 0.9525 (0.9c), 0.9950 (0.99c), 0.9995 (0.999c). So the two pages agree at high γ and differ by up to 19% at 0.5c (b.py). Suggest a footnote: "for a sphere; a flat plate gets (1−…) less at low speed."
- Body equilibrium T=T₀[γ²(1+β²/3)]^¼. CORRECT for a black sphere (absorbs πr²·c·u′, emits 4πr²σT⁴): 7.79 K at 0.99c, 13.85 K at 0.999c.
- **WRONG, peak wavelength.** Quoted: "At 0.999c the sky ahead is 122 K (peak around 12 µm, mid-infrared)". By Wien's law λ_max=2.898 mm·K/121.9 K=**23.8 µm** (the frequency peak is ~42 µm). Corrected: "peak around 24 µm (far-/mid-infrared boundary)". The companion simulator computes this correctly ("Peak wavelength ahead" = b/T). So the two pages currently disagree.
- Quoted: "drag is 10⁻¹¹ N/m², a billion times smaller than gas drag at 1 cm⁻³". Recomputed 2.78×10⁻¹¹ N/m², ratio 2.7×10⁹. Order-correct; "a few billion" is more precise.
- **WRONG (internal arithmetic), GZK.** Quoted: "A typical CMB photon is 6×10⁻⁴ eV, so the boost needed is about 2γ ≈ 2×10¹¹: proton energies near 5×10¹⁹ eV". The mean CMB photon energy is 2.70kT=6.34×10⁻⁴ eV. Head-on, ε′=γ(1+β)ε≈2γε. For ε′=145 MeV (π⁰p threshold 144.7 MeV; π⁺n 151 MeV) that gives 2γ=2.3×10¹¹, so γ=1.1×10¹¹ and **E≈1.1×10²⁰ eV**, not 5×10¹⁹ eV. The real cutoff (~5×10¹⁹ eV) is lower because protons interact with photons in the Wien tail. Corrected: "…so for a typical photon γ ≈ 10¹¹ (10²⁰ eV); photons in the high-energy tail of the blackbody bring the effective threshold down to about 5×10¹⁹ eV, the GZK cutoff." (b.py)
- "A ship at 0.999c (γ = 22) is 10 orders of magnitude short": CORRECT (22 vs ~10¹¹).
- **WRONG / OVERSTATED, composite threshold.** Quoted: "Any composite body has a lower threshold, the binding energy of its parts (nuclear photodisintegration at about 10 MeV), still needing γ ~ 10¹⁰." For nuclei, the giant dipole resonance at ~10–20 MeV gives γ~8×10⁹, which is right for a bare nucleus. But a ship is made of atoms and molecules bound at 1–10 eV. Head-on, the mean CMB photon reaches 5–10 eV (UV, ionizing and bond-breaking) at γ≈4,000–8,000. Corrected: "For a ship the lowest threshold is atomic and chemical: CMB photons become ultraviolet (5–10 eV) at γ ≈ 4,000–8,000. Nuclear photodisintegration (~10 MeV) needs γ ~ 10¹⁰." Even then the CMB energy density stays tiny compared with the gas, so the conclusion "CMB is weak" survives. (b.py)
- Auger and TA: suppression "beyond 10^19.7 eV" (≈5×10¹⁹). The cause (GZK vs source maximum energy) is unsettled. Composition gets heavier, and the narrowing X_max spread suggests a purer composition. — [Auger review, arXiv:2504.10333](https://arxiv.org/pdf/2504.10333). The page's "about 4×10¹⁹ eV" is acceptable. Its "composition data lean toward a mix" is slightly off: the data lean toward heavier and less mixed composition at the top end, which many read as favouring a source-limited (rigidity) cutoff. NEEDS CAVEAT.

### Inferences
- The GZK and "composite body" fixes do not change the page's conclusion that the CMB is negligible at 0.999c. They only correct the stated thresholds.

### Gaps
- I did not fetch the 2023 Telescope Array Amaterasu paper (Science 382, 903). The 2.4×10²⁰ eV and Oh-My-God 3.2×10²⁰ eV values match standard references.

## 3. Vacuum, Unruh, gravity kick, Λ, p ∝ 1/a

### Takeaway
The ω³ invariance (Marshall/Boyer), the Unruh formula and its constant, Λ invariance, the p∝1/a rate and the gravity-kick formula Δv=2GMγ(1+β²)/(bv) are all correct. The kick formula is equivalent to the standard deflection angle 2GM(1+β²)/(bv²) via transverse-momentum invariance. One example in the Unruh table is badly wrong (laser fields).

### Cited Findings
- ω³ zero-point spectrum is the unique Lorentz-invariant isotropic spectrum (up to normalization): Marshall 1963 (Proc. R. Soc. A 276, 475), Boyer 1969 (Phys. Rev. 182, 1374). CORRECT as stated (cited on page; standard result in stochastic electrodynamics; not fetched). Caveat: in QFT, Lorentz invariance of the vacuum is an axiom (Wightman). The ω³ argument is the semiclassical picture. "No vacuum drag at constant velocity" is CORRECT.
- Storage-ring coasting (LHC γ≈7,250 for 6.8 TeV, 1−β≈9.5×10⁻⁹): CORRECT (recomputed).
- Unruh: T_U=ħa/(2πck_B)=4.055×10⁻²¹ K per m/s². Recomputed: 1 g → 3.98×10⁻²⁰ K; 10¹⁵ → 4.1×10⁻⁶ K; 1 K needs 2.47×10²⁰ m/s²; 10²³ → 405 K. All CORRECT (b.py). "1 g ship reaches 0.99c in 2.6 years proper time" is CORRECT ((c/g)·artanh 0.99 = 2.56 yr).
- **WRONG, laser example.** Quoted: "10¹⁵ m/s² … Electron in a strong laser field, roughly". a=10¹⁵ m/s² corresponds to E≈5.7 kV/m, which is weak. In a 10¹⁸–10²² W/cm² laser, E≈3×10¹²–3×10¹⁴ V/m, so a~5×10²³–5×10²⁵ m/s² (non-relativistic eE/m, an order-of-magnitude estimate) and T_U ~10³–10⁵ K. This is the basis of the Chen & Tajima 1999 proposal (PRL 83, 256; standard reference, not fetched). Corrected row: "10¹⁵ m/s²: 4×10⁻⁶ K, no practical system". Or replace it with "~10²⁵ m/s², ~10⁴–10⁵ K: electron in a 10²² W/cm² laser (Chen–Tajima proposal)." (b.py)
- Bell–Leinaas row: "~10²³ m/s², ~400 K, bunched electrons in storage rings". The order of magnitude is right: a 46 GeV electron at R≈3.1 km has proper acceleration γ²c²/R≈2.4×10²³ m/s², T_U≈950 K (b.py). The word "bunched" is misleading. The effect concerns circulating electrons, and Bell & Leinaas (Nucl. Phys. B 212, 131, 1983) tied it to the incomplete Sokolov–Ternov spin polarization. Suggested text: "~10²³ m/s², ~10³ K: electrons circulating in high-energy storage rings."
- "No unambiguous direct detection" of Unruh: CORRECT as of 2026 (see the review by Crispino, Higuchi & Matsas, Rev. Mod. Phys. 80, 787 (2008), arXiv:0710.5373; not fetched).
- Gravity kick: I derived it. Linearized GR gives a fast particle passing static M the deflection Δθ=2GM(1+β²)/(bv²), so p⊥=γmvΔθ=2GMmγ(1+β²)/(bv). Transverse momentum is invariant under the boost along the motion, so a test particle at rest receives Δv=2GMγ(1+β²)/(bv). The page's formula is CORRECT. In terms of the deflection factor (1+β²)/β², the two are the same thing: Δθ=(2GM/bc²)(1+β²)/β². "1.44 at 0.5c, 14 at 0.99c, 45 at 0.999c": recomputed 1.443, 14.04, 44.69, CORRECT. β=1 gives 4GE/(bc³): CORRECT. Δv for a 10⁶ kg ship at 0.99c, b=1 m: 6.3×10⁻¹² m/s, CORRECT. Supporting literature: Olson & Guarino, Am. J. Phys. 53, 661 (1985) found the γ(1+β²) factor for the "active gravitational mass" of a moving body (standard reference; search surfaced only forum discussions such as [PhysicsForums](https://www.physicsforums.com/threads/does-the-speed-of-moving-object-curve-spacetime.602644/), so the citation was not verified this session). Caveats: impulse approximation, b ≫ GM/c², point mass. Also, the readout label "Gravity kick factor γ(1+β²)" should say "relative to Newtonian 2GM/(bv)".
- "A fast body does not become a black hole": CORRECT (frame-invariant statement).
- Λ: T_μν=−ρ_Λc²g_μν is CORRECT for the page's (−,+,+,+) signature, which its foliation formula −u·(p−o)=ct implies. ρ_Λ from Planck 2018 (H₀=67.36, Ω_Λ=0.6847) = 5.84×10⁻²⁷ kg/m³ = 5.24×10⁻¹⁰ J/m³, CORRECT (b.py).
- "QFT estimates 10⁵⁰ to 10¹²⁰ times larger": the conventional range (10¹²⁰ for a Planck cutoff, ~10⁶⁰ for a TeV cutoff) is acceptable (Weinberg 1989 RMP; not fetched).
- DESI "3–4σ": DESI DR2 (2025) reported 2.8–4.2σ depending on the supernova sample (from memory; not fetched; see Gaps). "w≠−1 implies a rest frame" is CORRECT: a fluid with ρ+p≠0 has a rest frame.
- p∝1/a: CORRECT (FLRW geodesics, any speed). H₀=70 km/s/Mpc gives 7.2×10⁻¹¹ per year (b.py), CORRECT.

### Gaps
- Olson–Guarino, DESI DR2 and Crispino were not fetched this session. The math was verified independently.

## 4. Set-theory section

### Takeaway
The statements are essentially correct. The fixes are precision qualifiers: "orthochronous", Zeeman's dimension condition, the distinguishing condition for Malament/HKM, and frames vs 4-velocities.

### Cited Findings and checks
- Quoted: "Robb (1914) and Zeeman (1964): in Minkowski space of dimension ≥ 3, every bijection f: M → M that preserves ≤ in both directions is a Lorentz transformation times a translation and a dilation." Zeeman (J. Math. Phys. 5, 490, 1964) proved this for spacetime dimension n≥3 (he states the case of 4 dimensions and notes the general case). It holds for the **orthochronous** Lorentz group (time reversal does not preserve order); spatial reflections are allowed. Suggest "an orthochronous Lorentz transformation". NEEDS small caveat.
- Malament 1977 (J. Math. Phys. 18, 1399) and Hawking–King–McCarthy 1976 (J. Math. Phys. 17, 174): causal or chronological isomorphisms between **past- and future-distinguishing** spacetimes are smooth conformal isometries. The page's "order fixes the geometry up to a local scale" is CORRECT, but it should name the distinguishing-spacetime condition. (Standard results; citations on the page are correct. Not fetched.)
- BLMS 1987 (PRL 59, 521) and "order + number = geometry": CORRECT.
- Light cone ∂J⁺(p)=J⁺(p)\I⁺(p): CORRECT in Minkowski space (J⁺ closed, I⁺ its interior). In general spacetimes it requires causal simplicity.
- SO⁺(1,3) definition: CORRECT. "Inertial frames are its orbit on unit timelike vectors u": loose. The orbit of future unit timelike vectors is the hyperboloid H³=SO⁺(1,3)/SO(3), which is the set of 4-velocities, i.e. rest frames up to spatial rotation. A frame with axes is an orthonormal tetrad, on which SO⁺ acts simply transitively. NEEDS a one-word fix ("frame velocities" or "rest frames").
- Velocity addition and artanh isomorphism ((−1,1),⊕)≅(ℝ,+): CORRECT. Rapidities 0.549, 2.647, 3.800 recomputed: CORRECT. "c is not an element of the set": CORRECT.
- Simultaneity as equivalence classes and foliation: CORRECT.
- Encounter set |E| frame-invariant and N=nAL in both frames: CORRECT (an intersection of worldlines with a worldtube is frame-independent; ∫N^μdΣ_μ is invariant).
- "Fixed points of G" list (vacuum, ω³ ZPF, Λ): CORRECT. The heading "the body feels only what is not a fixed point of the boosts" holds for inertial motion only. Acceleration (Unruh) and gravity act even on invariant structures, as the page itself notes later. NEEDS CAVEAT on the heading: "at constant velocity".

## 5. LET vs SR vs dynamical aether; bounds; observed cases

### Takeaway
The table of readings is fair to Lorentz ether theory: equivalent predictions with G-invariant laws. Most bounds are accurate. Fixes: the α₂ attribution (solitary pulsars, not solar spin), the quasar-dipole significance (now ~3.3–3.6σ in a 2025 reassessment), and "usually paired with Hořava/shape dynamics" (overstated).

### Cited Findings
- α₂: |α̂₂| < 1.6×10⁻⁹ (95%) from two **solitary** millisecond pulsars (B1937+21, J1744−1134) over ~15 yr of Effelsberg data. That is more than two orders better than the solar-spin-alignment bound |α₂| < 2.4×10⁻⁷ (Nordtvedt). α̂₁ = −0.4(+3.7/−3.1)×10⁻⁵ comes from the binary PSR J1738+0333 (Shao & Wex 2012). — [Shao et al. 2013, arXiv:1307.2552](https://ar5iv.arxiv.org/html/1307.2552). Page row: "α₁ ≲ 10⁻⁵, α₂ ≲ 2×10⁻⁹ | Binary pulsars, solar spin alignment (Shao et al. 2013)". The solar-spin attribution is wrong. Corrected: "α₁ ≲ 4×10⁻⁵ (binary pulsar J1738+0333, Shao & Wex 2012); α₂ ≲ 1.6×10⁻⁹ (solitary millisecond pulsars, Shao et al. 2013; solar spin gives 2.4×10⁻⁷)."
- Nagel et al. 2015 (Nat. Commun. 6, 8174), Δc/c ~10⁻¹⁸; Botermann et al. 2014 (PRL 113, 120405), Li⁺ at 0.338c, Mansouri–Sexl α ≲ 2×10⁻⁸; Bailey et al. 1977 (Nature 268, 301), γ=29.3, τ=64.4 µs, ~0.1% agreement; Fermi GRB 090510 (Nature 462, 331), E_QG,1 > 1.2 E_Pl; GW170817 −3×10⁻¹⁵ < Δc/c < 7×10⁻¹⁶ (ApJL 848, L13). All match the published values as I know them (citations on the page are correct; not individually fetched). The GRB 221009A note ("push higher") is CORRECT: LHAASO 2024 reported E_QG,1 > ~10 E_Pl (from memory).
- Coleman–Glashow 1999 (PRD 59, 116008): bounds ~10⁻²³ on maximum-speed differences assume the GZK feature is real and are model-dependent. NEEDS CAVEAT ("if the GZK suppression is due to photopion losses").
- Quasar dipole: quoted "about twice the size … (Secrest et al. 2021, about 5σ)". The 2021 paper claimed 4.9σ. A 2025 reassessment of CatWISE2020 finds 3.27–3.63σ depending on how the clustering dipole is treated, still not explained by clustering or the mask. — [arXiv:2511.00822](https://arxiv.org/html/2511.00822v1). A 2025 Rev. Mod. Phys. colloquium reviews the anomaly. — [Colloquium: The Cosmic Dipole Anomaly, arXiv:2505.23526](https://arxiv.org/html/2505.23526v1). Suggested update: "about 5σ in the original analysis; a 2025 reassessment gives ~3.3–3.6σ. Still open."
- "Lorentz aether: usually paired with a preferred-time gravity (shape dynamics, Hořava)": OVERSTATED. Classic LET has no gravity theory. Hořava–Lifshitz and Einstein-aether are preferred-foliation gravity theories but not "Lorentz aether" in Lorentz's sense, and shape dynamics reproduces GR in most regimes. Suggest "can be paired with…". (Interpretive, no single source.)
- Fairness to LET: the page's central claim, "A hidden aether (Lorentz's, with G-invariant laws) survives all of these, because it predicts nothing different", is a fair, mainstream-accurate statement (empirical equivalence). Good.
- Observed cases:
  - LHC 6.8 TeV, γ≈7,250, 1−β≈10⁻⁸: CORRECT. As of Dec 2026, Run 3 has ended and Long Shutdown 3 has begun (schedule from memory). Wording in the present tense ("coast for hours") is fine as physics.
  - Muon γ=29.3 (CERN, Fermilab g−2 magic momentum): CORRECT.
  - Oh-My-God 3.2×10²⁰ eV and Amaterasu 2.4×10²⁰ eV: CORRECT. "γ up to ~10¹¹": a proton at 3.2×10²⁰ eV has γ=3.4×10¹¹. The simulator says "γ ≈ 3×10¹¹". Harmonize to "~3×10¹¹".
  - M87 apparent ~6c (HST-1), jets Γ 3–50, GRB Γ 100–1000, IC/CMB disputed by Fermi limits: CORRECT (standard; not fetched).
- Limits section: E′=γvB=0.63 V/m for 3 µG at 0.99c, CORRECT. KE of 1000 t at 0.99c = 5.47×10²³ J ≈ 880 yr at ~620 EJ/yr, CORRECT. Starlight "about four times the CMB … raises temperature by about 40%" is internally inconsistent: 4× gives (1+4)^¼=1.50 (+50%), while 2× (the more common ~0.5 eV/cm³ estimate) gives +32%. Suggest "30–50%". LIC 0.1–0.2 cm⁻³ and Local Bubble ~0.005 cm⁻³: CORRECT order.

### Code-level notes
- Slider max 3.30103 gives β=0.9995, not 0.999. The page text says "0.5c to 0.999c". Trivial; either change max to 3.0 or say 0.9995c.
- The formatter f() can show "10.0×10ⁿ" when the mantissa rounds up (e.g. 9.96e5). Cosmetic.
- Dust curve = gas/100 assumes the same (γ−1)c² per unit mass. CORRECT.
- All readouts (Ptot=P·A, drag F·A, L, τ, D=γ(1+β)) are coded correctly.

### Cross-page consistency (Space physics simulator, 0dee556a…)
- Same formulas for flux, (γ−1)mₚc², heating and ram pressure. Constants differ negligibly (c exact vs 2.998e8; <0.01%). Defaults differ (simulator A=100 m², M=10⁶ kg; near-light page A=10 m², M=10⁶ kg), so displayed totals differ by 10×. Per-m² values match.
- CMB T ahead is the same (γ(1+β)T₀ = √((1+β)/(1−β))T₀).
- CMB drag: the simulator uses an exact flat-plate integral, the near-light page the sphere formula. They agree within 0.5% at ≥0.99c and differ by 19% at 0.5c.
- Peak wavelength: the simulator is correct (Wien); the near-light text "12 µm" is wrong.
- GZK γ: simulator "≈3×10¹¹" vs near-light "~10¹¹". Harmonize.
- The simulator's medium flag says "Magnetic fields deflect charged particles only well below these energies". Consistent in spirit with the near-light page's E′ note.
- The simulator does not compute dose, so there is nothing to reconcile on the 67 Gy/s value.

### Gaps
- DESI DR2 significance, the LHAASO GRB 221009A bound, Olson–Guarino, Chen–Tajima and the Crispino RMP were stated from domain knowledge and not fetched this session. They should be verified before being quoted as page citations.
