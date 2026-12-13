# Audit of "Aether hypothesis notes" (9214fc83…, version 1797172610-91b5) and "Modern Lorentzian aether" (b6f993c8…, version 1797172600-a799)

Method: read both pages in full via read_artifact; recomputed every number in Python (results in each section); checked contested points against primary/secondary sources found by web search (Dec 2026). Verdict keys: CORRECT / WRONG / OVERSTATED / CAVEAT. Most of both pages is accurate; the defects are a handful of specific errors listed first in each section.

## 1. 19th-century aether models and experiments (main page)

### Takeaway
The historical narrative and nearly all arithmetic are correct (MM 0.37 fringe, Fresnel 0.4375, 20.6″ aberration, 5e-9 contraction). Real errors: (a) the Stokes model is mis-described as failing on Fizeau / "cannot give both aberration and Fizeau" (Stokes reproduced Fresnel's coefficient; his real failure is Lorentz's 1886 irrotational/no-slip contradiction); (b) the Trouton–Noble torque formula is missing a factor 2; (c) "local time" is dated 1899/1904 but was introduced in 1892/1895; (d) a small error in the aberration "check" box (order of the relativistic correction).

### Cited Findings
**Python recomputation (all by me, c = 2.99792458e8 m/s):**
- MM: ΔN = 2Lv²/(λc²), L = 11 m, λ = 590 nm, v = 30 km/s → 0.373 fringe (v = 29.78 km/s → 0.368). Page's "≈0.37" and "~0.4": CORRECT. 1/20 of 0.373 = 0.019, 1/40 = 0.0093 → page's "<0.02, possibly <0.01": CORRECT. √(1/40)×30 = 4.7 km/s ("one-sixth", ~5 km/s): CORRECT. (5 km/s/c)² = 2.8e-10 ("≈3×10⁻¹⁰", "Δc/c ≲ 10⁻⁹"): CORRECT.
- Calculator at 370 km/s gives 56.8 fringes (369.82 → 56.7). Formula in JS matches page text: CORRECT.
- Aberration: arctan(1e-4) = 20.64″ (v = 29.78 km/s → 20.49″, matching modern constant 20.4955″): CORRECT. Relativistic (sin α = β) vs Newtonian (tan α = β): CORRECT for star perpendicular to motion. BUT arcsin β − arctan β = β³/2 ≈ 5.0e-13 rad: the absolute difference is third order, i.e. a *relative* correction of order β²/2 ≈ 5e-9. Quoted text "the full relativistic aberration formula differs at order v²/c², about 10⁻⁸" → CAVEAT/minor WRONG. Suggested: "differs by a fraction of order v²/c² (~5×10⁻⁹ of the angle, ~10⁻⁷ arcsec)."
- Fresnel coefficient: n = 4/3 → 0.4375; n = 1.333 → 0.4372. Page "1 − 0.5625 = 0.4375" is exact only for n = 4/3; CORRECT to 3 figures. Fizeau v/c = 7.059/c = 2.35e-8 ("≈2×10⁻⁸"): CORRECT.
- Lorentz contraction at 30 km/s: β²/2 = 5.0e-9; on 11 m = 5.5e-8 m = 0.055 µm ("about 0.06 µm"): CORRECT.
- Kennedy–Thorndike illustration (my numbers; arm difference ~16 cm, λ = 546.1 nm, Δ(v²) ≈ 2·370·30 km²/s² seasonal): expected contraction-only drift ≈ 0.07 fringe — gives the page a number it could add. Page's qualitative claim (shift ∝ (L₁−L₂)·Δ(v²)/c²): CORRECT.
- Ives–Stilwell illustration (my numbers): H₂⁺ at 6.8–18.4 kV → β = 0.0027–0.0044; second-order shift β²/2 × 4861 Å = 0.018–0.048 Å. Page claims qualitatively: CORRECT.

**Stokes model — WRONG/OVERSTATED:**
- Quoted (hero): "Stokes's fully dragged aether. Cannot give both stellar aberration and the Fizeau result." Quoted (table, Fizeau column): "Predicts full drag (coefficient 1), not 0.44." Stokes argued the aether is completely dragged inside a medium but condenses on entering and rarefies on leaving, which "leads to the same expression as Fresnel's" — so Stokes reproduced the Fizeau coefficient — [Wikipedia, Aether drag hypothesis](https://en.wikipedia.org/wiki/Aether-dragging). The decisive objection was Lorentz (1886): an incompressible aether matching Earth's normal velocity component cannot also match the tangential one, so Stokes's irrotational + no-slip conditions "cannot be fulfilled at the same time" — [same](https://en.wikipedia.org/wiki/Aether-dragging). Planck (1899) proposed a gravitationally condensed (compressible) aether to rescue it ("Stokes–Planck"), later counted against by Michelson–Gale–Pearson 1925; Lorentz noted it needs light speed unaffected by a ~50,000× density increase — [same](https://en.wikipedia.org/wiki/Aether-dragging).
- Corrected hero text: "Stokes's fully dragged aether. Its irrotational flow cannot also satisfy no-slip at Earth's surface (Lorentz 1886); the compressible Stokes–Planck rescue fails against Michelson–Gale (1925) and Lodge."
- Corrected table cell (Fizeau): "Reproduced Fresnel's coefficient only by adding an ad-hoc aether condensation inside matter (Stokes 1846)." The aberration cell ("Lorentz (1886) showed that is mathematically impossible") is CORRECT but should name the compressible-aether loophole.
- Table splits "Stationary aether (Fresnel, later Lorentz)" and "Fresnel partial drag" into two rows — CAVEAT: historically these are the same theory (Fresnel's stationary aether *with* partial drag); Lorentz later derived the coefficient from local time — [Wikipedia, Lorentz ether theory](https://en.wikipedia.org/wiki/Lorentz_ether_theory). Suggest merging, or labelling row 1 "stationary aether, no drag (strawman)".

**Fizeau / MM 1886 / Zeeman:** Fizeau ≈0.48 "rough" — PLAUSIBLE (I did not find a primary-source number; Fizeau's reported fringe shift 0.23 vs predicted 0.20 implies ~0.49). MM 1886 confirmed Fizeau "not just in water, but also in air"; Zeeman verified Lorentz's dispersion term in 1914–15 — [Wikipedia, Fizeau experiment](https://en.wikipedia.org/wiki/Fizeau_experiment). 0.434 ± 0.02: commonly quoted; not independently re-verified here (gap).

**Trouton–Noble — WRONG by factor 2:**
- Quoted: "τ ≈ −U (v²/c²) sin θ cos θ". Standard Laue/aether-theory form is τ = −E′(v²/c²) sin 2α′ — [Trouton–Noble experiment (mirror of Wikipedia)](https://www.hellenicaworld.com/Science/Physics/en/TroutonNobleExperiment.html). Since sin 2α = 2 sin α cos α, the page is low by 2. My own check: electromagnetic momentum G = (2U/c²)[v − n(n·v)], |G×v| = (U v²/c²) sin 2θ, agrees with the factor-2 form. Correction: "τ ≈ −U (v²/c²) sin 2θ". Laue (1911) elastic-stress resolution: CORRECT — [Wikipedia, Trouton–Noble](https://en.wikipedia.org/wiki/Trouton%E2%80%93Noble_experiment). Note: the page says the plates turn "to lie along the motion"; the Wikipedia text says the capacitor "should orient itself perpendicular to the motion". These conflict depending on whether "plates" means the plate plane or the normal; recommend the wording "the torque turns the plate normal perpendicular to v (plates parallel to v)" — direction from my own derivation; treat as PLAUSIBLE.

**Local time / Larmor dating — CAVEAT:**
- Quoted: "Lorentz (1899, 1904) and Larmor (1897) had already added 'local time' and time dilation." Lorentz introduced local time in 1892 and 1895; Larmor noticed time dilation in 1897; Lorentz noted the related frequency effect in 1899 — [Wikipedia, Lorentz ether theory](https://en.wikipedia.org/wiki/Lorentz_ether_theory). Correction: "Lorentz introduced 'local time' (1892, 1895); Larmor (1897) and Lorentz (1899) added time dilation."
- Poincaré named the "Lorentz transformation" and (1906 Palermo) the "Lorentz group" — [same](https://en.wikipedia.org/wiki/Lorentz_ether_theory). Page says "Poincaré (1905)": CORRECT (June 1905 note; full paper 1906).

**Items checked and CORRECT (no change):** Bradley 1729; Young's Bakerian lectures 1801–03; Fresnel diffraction 1818 and partial drag (letter to Arago 1818); Stokes 1845; Fizeau 1851 (~7 m/s); Maxwell 1865; Maxwell's 1879 letter published 1880; Airy 1871; FitzGerald 1889 / Lorentz 1892; Heaviside 1888 compressed field; Trouton–Noble 1903; Miller explained by temperature (Shankland 1955); Lodge 1893; Michelson–Gale 1925; Kennedy–Thorndike 1932; Ives–Stilwell 1938 (H ions); Botermann 2014 bound ~2×10⁻⁸ on the Mansouri–Sexl parameter; Einstein's 1920 Leiden address. All bibliographic volume/page numbers in the main-page source list match standard citations (my check, from memory; not re-fetched).

### Inferences
- The Stokes error matters for the owner's framing: it turns a subtle story (a fluid-dynamics contradiction, then a compressible-aether rescue that needed experiment to kill it) into a too-easy refutation. Fixing it makes the page fairer to aether theories.
- The page states the 1887 null and the 0.37-fringe expectation correctly; the frequently repeated "0.4 fringe" in textbooks is the same number rounded up.

### Gaps
- Primary-source value of Fizeau's 1851 coefficient and MM 1886's ±0.02 not fetched.
- Direction of the Trouton–Noble torque: sources word it ambiguously; not confirmed from the 1903 paper.

## 2. Is the LET vs SR comparison fair?

### Takeaway
Broadly fair and accurate: LET (in its Lorentz–Poincaré form) is empirically equivalent to SR, and the page says the choice rests on economy, not data. Three caveats: the equivalence holds for the post-1905 *corrected* theory, not Lorentz 1904 itself; "no natural extension to gravity" is overstated given Einstein-aether/khronometric theories (which the page itself lists); and the CMB speed is attributed to "Earth" and to the wrong Planck paper.

### Cited Findings
- LET and SR are not distinguishable by experiment; a one-way-speed test could in principle distinguish them under Mansouri–Sexl but is widely held to be impossible; SR is preferred partly because the aether is undetectable and superfluous — [Wikipedia, Lorentz ether theory](https://en.wikipedia.org/wiki/Lorentz_ether_theory). Page's "Identical for every test of Lorentz symmetry" and "choosing against it rests on economy, not data": CORRECT.
- Lorentz's 1904 theory was not fully Lorentz invariant (wrong charge/current density transformations), corrected by Poincaré 1905; Lorentz admitted the defects in 1921 — [same](https://en.wikipedia.org/wiki/Lorentz_ether_theory). Page cites "Lorentz (1904)" as the theory that "matches special relativity prediction for prediction" (modern page: "In Lorentz's 1904 theory … That is the version that matches special relativity prediction for prediction") → CAVEAT/WRONG in detail. Correction: "In the Lorentz–Poincaré theory (Lorentz 1904 as corrected by Poincaré 1905) …".
- Quoted: "Extension to gravity: No natural extension. A preferred frame has to be added to general relativity by hand." → OVERSTATED. Einstein-aether (Jacobson & Mattingly 2001) and Hořava/khronometric gravity are working gravitational theories with a dynamical preferred frame, which both pages discuss. Suggested: "No extension in Lorentz's own work; modern preferred-frame gravity theories (Einstein-aether, khronometric) exist but are tightly bounded and are not 'hidden' — they make testable predictions."
- Quoted: "Earth moves at about 370 km/s relative to it (Planck 2013: 369.8 ± 0.1 km/s)." → WRONG in two ways. The 369.82 ± 0.11 km/s value, toward l = 264.021 ± 0.011°, b = 48.253 ± 0.005°, is the **Sun's** velocity from **Planck 2018** — [Planck 2018 results I, Table 3](https://www.aanda.org/articles/aa/full_html/2020/09/aa33880-18/T3.html); [arXiv:1807.06205](https://arxiv.org/pdf/1807.06205). The cited "Planck 2013 XXVII Doppler boosting" paper measured the velocity from aberration/modulation with much larger errors (≈384 ± 78 ± 115 km/s, from memory, not re-fetched). Earth's own velocity varies by ±~30 km/s over the year. Correction: "The Sun moves at 369.82 ± 0.11 km/s relative to the CMB (Planck 2018 I); Earth's speed varies by about ±30 km/s over the year." The calculator caption "370 km/s is Earth's speed relative to the CMB" needs the same fix.
- Quoted (Bell): "John Bell (1976) argued the Lorentzian way of teaching is pedagogically useful because it shows contraction as a real effect of forces." CORRECT in substance (chapter in Speakable and Unspeakable — [Cambridge](https://www.cambridge.org/core/books/speakable-and-unspeakable-in-quantum-mechanics/how-to-teach-special-relativity/74F7023E4F9101356459BDC6069B804B)).
- Einstein 1920: "spacetime could be called an ether, but one with no state of motion" — CORRECT paraphrase (no source fetched; standard).

### Inferences
- A fair page for a Lorentz-leaning owner should add one sentence: the hidden-frame theory's predictions coincide with SR only because the theory *assumes* all forces are Lorentz-covariant; that assumption is exactly what modern SME/Einstein-aether tests probe. The main page's ledger already says this; good.
- The "Time dilation" row ("Clocks moving through the aether really run slow") is fair; LET also needs the twin asymmetry, which it gets automatically. No change needed.

### Gaps
- Planck 2013 XXVII headline numbers stated from memory; not re-fetched.

## 3. Modern page: Bell, Brown, Craig, Einstein-aether, Hořava, shape dynamics, SME, Bohm, superfluid vacuum

### Takeaway
Descriptions are mostly accurate and nicely hedged. Fix: the lede's range "parts in 10⁵ to 10¹⁸" contradicts the page's own bounds (10⁻¹⁵ GW; "far below" 10⁻¹⁸ for photons); Bell's calculation needs the relativistic electron momentum, not only Maxwell's equations; the Craig volume's contributor list is slightly mis-described; the Lorentz-1904 issue (above); shape dynamics equivalence needs a caveat. The Bell "safer" wording is unverified.

### Cited Findings
- Quoted lede: "Those predictions are now bounded to between parts in 10⁵ and parts in 10¹⁸, depending on the effect." → WRONG/understated. The page itself gives |c₁₃| ≲ 10⁻¹⁵ and says photon coefficients are bounded "far below" 10⁻¹⁸ by astrophysical polarisation; SME photon birefringence bounds reach ~10⁻³⁰s–10⁻⁴⁰s in some coefficients, and the 2026 edition of the Data Tables (v19, 5 Feb 2026, 198 pp.) compiles the matter, photon, neutrino and gravity sectors — [arXiv:0801.0287 v19](https://arxiv.org/abs/0801.0287). Suggested: "bounded to between parts in 10⁵ (some gravity couplings) and well beyond parts in 10¹⁸ (photon sector), depending on the effect and the sector."
- "Kostelecký–Russell … updated every year": CORRECT; annual updates appear as new arXiv versions since 2008 — [N. Russell data tables page](https://physics.nmu.edu/~nrussell/research/datatables.htm). Main page cites "Rev. Mod. Phys. 83, 11 (2011), updated yearly": CORRECT; suggest citing "2026 edition, arXiv:0801.0287v19".
- Bell 1976: the account of the electron orbit flattening and slowing: CORRECT in outline. CAVEAT: Bell's calculation uses Maxwell's equations *plus* the relativistic (Lorentz) equation of motion for the electron, p = γmv; it is not "only Maxwell's equations". Suggested: "using Maxwell's equations and the relativistic law of motion for the electron, in one frame". The quoted word "safer" could not be verified in the text (gap); recommend paraphrasing without quotation marks.
- Bell 1986 interview, "the cheapest resolution": standard quote from Davies & Brown, The Ghost in the Atom; CORRECT (not re-fetched).
- Brown (Physical Relativity 2005); Brown & Pooley "glorious non-entity" (2006); Brown is not an aether advocate; Janssen 2009 SHPMP 40:26–52: all CORRECT (citations standard; not re-fetched).
- Craig & Smith (2008): contributors include Craig Callender, Antony Valentini, Tim Maudlin, Franco Selleri, Tom Van Flandern, Michael Tooley, Richard Swinburne, Thomas Crisp, John Lucas, plus Craig and Smith; Smith's essay combines Bohmian mechanics with absolute time — [NDPR review](https://ndpr.nd.edu/reviews/einstein-relativity-and-absolute-simultaneity/). Page's "Others in the same 2008 volume (such as Lucas, Tooley and Smith)" is CORRECT but odd (Smith is co-editor) and leaves out the physicists (Valentini, Maudlin). Note also that Selleri and Van Flandern are fringe-leaning contributors; Callender and Maudlin are not straightforward advocates. Suggested: "Contributors include Valentini, Maudlin, Tooley, Swinburne, Lucas and Callender, from a range of positions."
- Einstein-aether (four couplings, unit timelike vector), Hořava 2009, Blas–Pujolàs–Sibiryakov 2010 consistent extension, low-energy khronometric limit = hypersurface-orthogonal aether: CORRECT (standard; not re-fetched).
- Shape dynamics: "reproduces GR's predictions for a wide class of spacetimes": CAVEAT. Equivalence holds for CMC-foliable solutions, and known differences exist (e.g. black-hole interiors in the Gomes–Herczeg-type solutions). From memory, not fetched → gap.
- Bohmian foliation (Dürr, Goldstein, Norsen, Struyve, Zanghì 2014, foliation from the wavefunction): CORRECT.
- Nonlocality speed tests: Yin et al. 2013 conclude the lower bound on the speed is "4 orders of magnitude" above c if Earth's speed in the frame is <10⁻³c — [ADS abstract](https://ui.adsabs.harvard.edu/abs/2013PhRvL.110z0407Y). Page "at least about 10⁴ times … in any frame moving slowly relative to Earth": CORRECT. The page's "16 km in China": my recollection is 15.3 km; the abstract I fetched gives no distance (minor, unverified). Bancal 2012; Tumulka 2006: CORRECT.
- Analogue gravity: Unruh 1981; Steinhauer 2016/2019; Muñoz de Nova et al. 2019 Nature 569, 688 (thermal spectrum and temperature): CORRECT. "Every particle to share one c to about 10⁻²⁰ or better": order-of-magnitude PLAUSIBLE (species-dependent limits range ~10⁻¹⁵ to ~10⁻²³); recommend "to between 10⁻¹⁵ and 10⁻²³ depending on the particle".
- Superfluid dark matter (Berezhiani & Khoury 2015) distinguished: CORRECT and well hedged.

### Inferences
- The "ladder" chart and the table are opinion-shaped but labelled as such; acceptable.
- For a Lorentz-leaning reader, the best upgrade is to spell out that the "Hidden frame" tag (Bell/Craig) and the "Dynamical aether" tag are distinct theories, which the page already does well.

### Gaps
- Bell's exact wording ("safer") not verified; shape-dynamics/GR difference not sourced in this pass.

## 4. Are the numeric bounds current (as of Dec 2026)?

### Takeaway
GW170817 (−3×10⁻¹⁵ < Δc/c < 7×10⁻¹⁶), c₁₃ ≲ 10⁻¹⁵, Fermi 1.2 E_Pl, Nagel 10⁻¹⁸, Shao α₁/α₂ are correctly quoted but several are no longer the newest. The CMB value is right but mis-cited. The quasar-dipole section is outdated: since 2021 the anomaly has been reported at >5σ (2025 RMP Colloquium), while a 2025–26 reassessment of CatWISE lowers it to ~3.3–3.6σ; Euclid has not yet reported a dipole.

### Cited Findings
**GW170817 / Einstein-aether:**
- Page: "−3×10⁻¹⁵ < (c_gw − c)/c < 7×10⁻¹⁶ … c₁₃ below about 10⁻¹⁵ (Oost, Mukohyama & Wang 2018)": CORRECT. My check: travel time 40 Mpc/c = 4.1×10¹⁵ s (130 Myr, matching "130 million years"); 1.7 s/4.1e15 s = 4×10⁻¹⁶. With c_T² = 1/(1−c₁₃), the bound maps to roughly −6×10⁻¹⁵ < c₁₃ < 1.4×10⁻¹⁵ (my derivation).
- Page (modern): "Binary pulsar timing … c₁₄ … About 10⁻⁵ (Gupta et al., 2021)": CAVEAT. Gupta et al. parametrise with c_θ, c_σ, c_ω, c_a, not c₁₄; their joint binary+triple fit gives α₁ = (−1.111 ± 0.674)×10⁻⁵ (1σ), 95% limit α₁ ≈ −2.4×10⁻⁵, and they say pulsars shrink the viable space by about an order of magnitude — [Gupta et al. 2021, arXiv:2104.04596](https://arxiv.org/pdf/2104.04596). With c₁₃ ≈ 0, α₁ ≈ −4c₁₄ (my derivation), so |c₁₄| ~ few×10⁻⁶–10⁻⁵. Suggested: "|α₁| ≲ 2×10⁻⁵ (95%), i.e. |c₁₄| ≲ 10⁻⁵ (Gupta et al. 2021)". The table cell "c₁₄ ~ 10⁻⁵" should read "≲".
- Newer: Vaglio, Carleo, Susobhanan, Barausse et al. (arXiv:2605.01436, 2 May 2026), PSR J1738+0333 timing: α₁ > −4.4×10⁻⁵ (68%), > −7.2×10⁻⁵ (90%); α₂ and c_ω not meaningfully constrained beyond priors; c_σ effectively zero from GW170817 — [arXiv:2605.01436](https://arxiv.org/pdf/2605.01436). Also LIGO/Virgo waveform constraints on æ-theory (Schumacher et al. 2023) — [arXiv:2304.06801](https://arxiv.org/abs/2304.06801) (not read in detail).
- α₁ ≲ 4×10⁻⁵ (Shao & Wex 2012) and α₂ ≲ 1.6×10⁻⁹ (Shao et al. 2013): CORRECT as cited (from memory; these are strong-field α̂ parameters — suggest writing α̂₁, α̂₂). The statement that these are evaluated for motion relative to the CMB frame: CORRECT.
- Hořava after GW170817 (Gümrükçüoğlu, Saravani, Sotiriou 2018): CORRECT summary.

**Photon / matter sectors:**
- Nagel et al. 2015, Δc/c ~ 10⁻¹⁸: CORRECT. Fermi GRB 090510, 31 GeV photon, most conservative E_QG,1 > 1.2 E_Pl, "later analyses push it higher": CORRECT (Abdo 2009; not re-fetched).
- Neutron comagnetometer "below a few × 10⁻³³ GeV": CAVEAT, likely dated. Allmendinger et al. 2014 (³He/¹²⁹Xe) reported ~8×10⁻³⁴ GeV for the neutron b̃⊥ (from memory; not re-fetched). Suggested: "below ~10⁻³³–10⁻³⁴ GeV; see the 2026 Data Tables".

**CMB dipole:**
- Correct value: Sun 369.82 ± 0.11 km/s toward (l, b) = (264.021°, 48.253°) — [Planck 2018 I, Table 3](https://www.aanda.org/articles/aa/full_html/2020/09/aa33880-18/T3.html). My conversion: RA 167.94° (11h11.8m), Dec −6.94°, inside Crater near the Leo/Sextans border, so "toward Crater" is CORRECT (better: "toward Crater, near the Leo border"). Both pages say "Planck 2013: 369.8 ± 0.1 km/s", which is mis-attributed (see section 2).

**Quasar / radio dipole — needs updating:**
- Page: "Secrest et al. (2021) counted about 1.36 million quasars and found a dipole in the same direction but about twice as large, at 4.9σ": CORRECT except "same direction". My computation: Secrest 2021 direction (l, b) ≈ (238.2°, 28.8°) is 27.8° from the CMB dipole. Suggest "roughly the same direction (~28° away)".
- 2025 Colloquium (Secrest, von Hausegger, Rameez, Mohayaee, Sarkar; arXiv:2505.23526, APS DOI 10.1103/9ygx-z2yq): the matter dipole in radio-galaxy and quasar catalogues points the same way as the CMB dipole but is anomalously large; the discrepancy "now exceeds 5σ"; "a serious challenge to FLRW cosmology" — [arXiv:2505.23526](https://arxiv.org/abs/2505.23526); [APS](https://link.aps.org/doi/10.1103/9ygx-z2yq).
- Counterpoint: Bashir, Chingangbam & Appleby (arXiv:2511.00822, Nov 2025, revised Apr 2026; ApJ) reanalysed CatWISE2020 and find 3.63σ (no clustering dipole), 3.44σ (random clustering dipole), 3.27σ (aligned); anomaly reduced but not explained — [arXiv:2511.00822](https://arxiv.org/abs/2511.00822); [ApJ](https://iopscience.iop.org/article/10.3847/1538-4357/ae6588).
- Land-Strykowski, Lewis & Murphy (arXiv:2509.18689, MNRAS 2026): tension with the Planck kinematic expectation is 5.1σ for CatWISE, ~3.4–4.0σ for RACS-low, ~2.0–2.6σ for NVSS; NVSS and CatWISE agree with each other; Euclid's Wide Survey (~4×10⁷ AGN) is listed as a *future* check — [arXiv:2509.18689](https://arxiv.org/pdf/2509.18689).
- Page "Secrest et al. (2021)" is the only citation; add Secrest et al. 2022 (ApJL 937, L31, radio + quasars, ~5.1σ, from memory) and the 2025 Colloquium.
- Suggested replacement status text: "Unresolved. Reported at 3–5σ depending on catalogue and treatment of clustering and systematics (Secrest et al. 2025 Colloquium: >5σ; Bashir et al. 2026: ~3.3–3.6σ for CatWISE). Euclid, SKA and Rubin data are expected to decide it; none had reported a definitive dipole as of Dec 2026."

### Inferences
- No 2023–2026 result that I found overturns the GW170817 or Einstein-aether headline bounds; the newest pulsar work tightens α₁ only modestly.
- I found no Euclid dipole result as of Dec 2026 (only "future" mentions); the page's "should settle it" is fair as a forecast.

### Gaps
- Did not fetch Allmendinger 2014 or the 2026 Data Tables' neutron rows; did not read Schumacher et al. 2023 numbers.
- No source checked for a 2026 Euclid/Quaia dipole paper beyond the listed ones.

## 5. Overclaims, "relativity causes X" wording, and cross-page consistency

### Takeaway
No serious "relativity causes X" overclaims; both pages carefully say "same predictions, different story". The main issues are internal inconsistencies in numbers and attributions between the two pages, listed below for reconciliation with other project pages.

### Cited Findings
- Inconsistency 1, CMB velocity subject: main page "Earth moves at about 370 km/s" (two places, including the calculator caption) vs modern page "The Sun moves …". Correct: Sun/solar-system barycentre, 369.82 ± 0.11 km/s — [Planck 2018 I](https://www.aanda.org/articles/aa/full_html/2020/09/aa33880-18/T3.html).
- Inconsistency 2, CMB citation: both cite "Planck 2013: 369.8 ± 0.1" and list "Planck 2013 results XXVII. Doppler boosting" in the sources → replace with Planck 2018 I (A&A 641, A1, 2020) — [arXiv:1807.06205](https://arxiv.org/pdf/1807.06205). Any other project page using 369.8 ± 0.1 "Planck 2013", 370 km/s "Earth", or Planck 2015 values (~369.0 km/s, from memory) should be aligned to 369.82 ± 0.11 km/s, (264.021°, 48.253°).
- Inconsistency 3, range of bounds: main hero "down to parts in 10¹⁸" and modern lede "between 10⁵ and 10¹⁸" vs the same pages' 10⁻³³ GeV comagnetometer and "far below 10⁻¹⁸" photon statements. Use one sentence across pages: "from ~10⁻⁵ (some gravity couplings) to far below 10⁻¹⁸ (photon sector)".
- Inconsistency 4, Lorentz 1904: both pages present "Lorentz 1904" as the SR-equivalent theory; should be "Lorentz–Poincaré (1904–05)" — [Wikipedia, LET](https://en.wikipedia.org/wiki/Lorentz_ether_theory).
- Inconsistency 5, c₁₄: modern bounds table says "About 10⁻⁵"; comparison table says "c₁₄ ~ 10⁻⁵". Make both "|c₁₄| ≲ 10⁻⁵" (Gupta 2021 via α₁) — [arXiv:2104.04596](https://arxiv.org/pdf/2104.04596).
- Wording watch, main page: "Ruled out … Stokes's fully dragged aether. Cannot give both stellar aberration and the Fizeau result": overclaim (section 1).
- Wording watch, modern page: "Bancal et al. (2012) proved that any finite-speed influence of this kind would allow faster-than-light signalling. So a hidden influence has to be truly instantaneous": slight overstatement; strictly, it must be infinitely fast *if* quantum predictions hold and no signalling is allowed. Suggest adding "assuming quantum predictions hold exactly".
- Wording watch, main page: "Collins et al. (2004) showed that … small Lorentz violation … tends to leak down … unless some extra symmetry protects it": CORRECT and fairly hedged.
- Fair-summary boxes ("Relativity is not proven 'true' in a way that rules Lorentz out …"): fair to a Lorentz-leaning owner, and accurate.

### Inferences
- Fixing the five inconsistencies above, plus the Stokes paragraph, the Trouton–Noble factor 2 and the local-time date, would leave both pages at a high standard. The rest of the content stands up to an adversarial check.

### Gaps
- I could not read the other pages in the project, so cross-page comparison is limited to these two plus the canonical values above.
- Memory: nothing in user memory was consulted or needed for this audit.
