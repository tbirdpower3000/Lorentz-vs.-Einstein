# Space physics simulator: audit of the math and physics

Audited file: `/mnt/project-files/simulator/index.html` (49,608 bytes, 443 lines plus a trailing newline). Live artifact: slug 0dee556a-054e-473d-af79-51f2a505a7e6, version 1797176157-2ad9, 443 lines. I read lines 203–227 and 345–429 of the live copy side by side with the disk copy (header, constants, state, speed model, interferometers, disk, medium, gravity). They match character for character, and the line counts match. **Conclusion: the disk copy matches the live copy.** I did not compare every byte (lines 1–202 and 228–344 of the live copy were not re-read), so the audit below applies to both.

How I checked it: the page ran headless in Playwright/Chromium with the state injected through `localStorage['physim1']`, at v = 0, γ−1 = 1e-18, 0.5c, 0.9c, 0.99c, 0.999c and γ−1 = 1e12, plus every tab preset I needed. The page threw no console errors. The scripts are in `/tmp/claude-0/-home-claude/069ef5b7-669e-5b5f-81e1-50b692041bb6/scratchpad/scr/` (`run.js`, `chk.py`, `out.txt`). I recomputed the numbers independently with mpmath at 40 digits.

Severity tags: **WRONG** (an incorrect number or statement), **OVERSTATED**, **CAVEAT** (correct, but needs a qualifier), **NIT** (cosmetic or minor), **OK**.

Sources marked "(fetched)" were opened in this session. Sources marked "(std ref)" are standard DOIs or reference pages that I cite from knowledge and did not open here.

## Kinematics tab: γ, rapidity, momentum, KE, velocity addition

### Takeaway
The core kinematics is correct and numerically excellent. Using γ−1 as the state variable, with cancellation-free formulas for 1−β and γ−1, gives clean values from γ−1 = 1e-18 to 1e12. The problems are in the surrounding text. The h-limit "floor near 10⁻⁸" only holds at moderate speed: it grows roughly ∝ γ. The claim that "the difference quotient stops existing" overstates a simple domain problem. The GZK/record flag needs caveats. There is also a NaN in the flag at v = 0. The tab has no velocity-addition calculator at all; only the label "Rapidity φ … adds linearly" alludes to it.

### Cited Findings
- **OK, verified numerically.** Displayed values against mpmath:
  - 0.5c: γ 1.154701 / 1.154700538; φ 0.5493 / 0.549306; KE ratio 1.2376 / 1.2376043; γ³ 1.5396 / 1.53960072.
  - 0.9c: γ 2.294157 / 2.294157339; φ 1.472 / 1.47222; KE ratio 3.1955 / 3.1954502.
  - 0.99c: γ 7.088812 / 7.08881205; φ 2.647 / 2.64665; KE ratio 12.425 / 12.424879; γ³m 356.221711 / 356.221711.
  - 0.999c: γ 22.36627 / 22.36627204; φ 3.8 / 3.8002; KE ratio 42.818 / 42.818138.
  - γ−1 = 1e12: 1−β = 5×10⁻²⁵, φ = 28.32, Doppler 2×10¹², all correct.
  - Formulas checked: `K()` (line 224) uses βγ = √(g1(g1+2)), β = βγ/γ, 1−β = 1/(γ²(1+β)) and φ = asinh(βγ). `fromB` (line 225) returns β²/(s(1+s)) with s = 1/γ, which equals γ−1 exactly. The rapidity input uses 2sinh²(φ/2) = coshφ − 1 = γ−1. All are algebraically exact and cancellation-free. Momentum γmv, KE (γ−1)mc², transverse force γma, Doppler γ(1+β) = √((1+β)/(1−β)), contraction L₀/γ, dilation γτ and distance γβcτ are all correct. — [Rindler, *Relativity: Special, General and Cosmological*, OUP 2006 (std ref)](https://global.oup.com/academic/product/relativity-9780198567325)
- **OK.** The flag "Classical KE is off by … (≈ ¾β²) … under 1% only below about 0.115c": the series is 2(γ−1)/β² = 1 + ¾β² + …, and the exact 1% crossing is β = 0.11483. Correct.
- **WRONG (UI), line 306.** `const err=2*g1/(b*b)-1;` gives 0/0 = NaN at v = 0, so the flag reads "Classical KE is off by — here". Headless output at v = 0: `FLAG[ok] Classical KE is off by — here`. Fix: `const err=b>0?2*g1/(b*b)-1:0;`. Line 300 already guards `r2`. Related NIT: at γ−1 = 1e-18 the big tile shows "KE ratio 1 + 0" because 2g1/β² rounds to 1. Show `¾β²` directly when β < 1e-4.
- **OVERSTATED, line 100.** The note says "…floating-point round-off takes over: the computer's version of 'h → 0' has a floor near 10⁻⁸ relative." The best relative error measured in the page's own table:
  - 1.1×10⁻⁸ at 0.5c
  - 6.1×10⁻⁸ at 0.9c
  - 3.2×10⁻⁷ at 0.99c
  - 1.3×10⁻⁶ at 0.999c
  
  For p = γmv the forward-difference truncation coefficient is (3/2)γ²β² per unit h/v, so the optimum error is about 2√(1.5γ²β²ε) ≈ 1.7×10⁻⁸·γ. Fix: "…has a floor near √ε ≈ 10⁻⁸ at low speed; near c it rises roughly ∝ γ (≈ 10⁻⁶ at 0.999c), because p(v) curves ever more sharply." — [Numerical differentiation, step-size trade-off (std ref)](https://en.wikipedia.org/wiki/Numerical_differentiation)
- **OVERSTATED, line 310.** The flag says "Near c, v + h can pass c and the difference quotient stops existing, which is the speed limit showing up inside the derivative." The derivative γ³m exists at every v < c. Only the *forward* stencil leaves the domain: at 0.999c the 10⁻² row reads "v + h ≥ c: undefined", and at γ−1 = 1e12 every row is undefined. A backward or central difference with h < c − v works fine. Fix: "…a forward step can leave the domain v < c; use a backward step or h < c − v. The derivative itself exists for every v < c."
- **CAVEAT, line 304.** "F along motion: γ³ma" is correct only if a is the *coordinate* acceleration in the medium frame. For proper acceleration α the longitudinal force is mα, with no γ³. The input is labelled just "Acceleration a". Fix: label it "a (coordinate acceleration in medium frame)". — [Rindler 2006 (std ref)](https://global.oup.com/academic/product/relativity-9780198567325)
- **CAVEAT, line 308.** The GZK flag reads: "Measured record: cosmic-ray protons near 3 × 10²⁰ eV (γ ≈ 3 × 10¹¹). Above about 5 × 10¹⁹ eV CMB photons … strip energy away (GZK limit), so the medium itself caps γ in practice."
  - The 3.2×10²⁰ eV Fly's Eye event (1991) and the 2.4×10²⁰ eV Amaterasu event (2021) have unknown primaries. Auger data favour a heavier composition at the highest energies, so "protons" is not established.
  - The observed flux suppression may be partly a source-energy cutoff rather than pure GZK.
  - γ for 5×10¹⁹ eV protons is 5.3×10¹⁰, but the medium tab (line 406) says pions start at "γ ≳ 10¹¹". These are inconsistent; use γ ≈ 5×10¹⁰ in both places.
  
  Fix: "Highest-energy cosmic rays: ~3×10²⁰ eV (primary type unknown; γ ≈ 3×10¹¹ if a proton)…" — [GZK limit overview (std ref)](https://en.wikipedia.org/wiki/Greisen%E2%80%93Zatsepin%E2%80%93Kuzmin_limit); [Telescope Array, Amaterasu, Science 382, 903 (2023) (std ref)](https://doi.org/10.1126/science.abo5095)
- **NIT, line 227.** The preset "LHC 6.8 TeV p" sets γ−1 = 6.8 TeV/mₚc² = 7247. 6.8 TeV is the total beam energy, so γ = 7248.4. That is 1 part in 7000.

### Inferences
- The γ−1 state design is sound. I found no overflow or precision loss anywhere from 1e-18 to 1e12. Above γ−1 ≈ 1e8, β displays as "1", but 1−β is still exact (5×10⁻²⁵ at 1e12).
- Velocity addition is mentioned only as "Rapidity φ … adds linearly" and has no calculator. If the brief expected one, it is missing, not wrong.

### Gaps
- No velocity-addition UI exists, so there was nothing to test.

## Sheet tab: t = t₀/Aᵏ and the h-limit error plots

### Takeaway
The algebra is correct, and the plotted points show the right error orders: O(h) truncation for a first-order forward difference, and ε/h round-off. **But the caption has left and right backwards.** The x-axis runs from 10⁻¹⁶ on the left to 10⁻¹ on the right, so round-off dominates on the left and truncation on the right. The dashed "theory" guide has unit coefficients, so it is only a slope guide, and it fails at k = 1 and k = 2. Several material-limit flags are overstated.

### Cited Findings
- **OK.** Checked: t = t₀/Aᵏ, V = t₀A¹⁻ᵏ, ρ = mAᵏ⁻¹/t₀, dρ/dA = (k−1)mAᵏ⁻²/t₀, ∂ρ/∂V = −m/V², dσ/dA = −m/A², ∂P/∂a = m/A, ∂P/∂A = −ma/A², ∂²P/∂A∂a = −m/A². All correct.
- **OK, verified headless.** The forward-difference errors behave as expected:
  - dσ/dA: relative error 0.091 at h/A = 10⁻¹, 1.0×10⁻⁴ at 10⁻⁴, 9.9×10⁻⁸ at 10⁻⁷, so slope 1 (for f ∝ 1/x the error is r/(1+r)). Then 8.3×10⁻⁸ at 10⁻¹⁰ and 8×10⁻⁴ at 10⁻¹³, so slope −1 (round-off).
  - Linear dρ/dm: 0 at 10⁻¹, then round-off only (2.3×10⁻¹³ at 10⁻⁴ up to 6.9×10⁻⁴ at 10⁻¹³).
  - At 10⁻¹⁶ every derivative returns an estimate of 0 (x+h = x) with error 1.
  - So "truncation ∝ h" and "round-off ∝ ε/h" are the right orders. — [Numerical differentiation (std ref)](https://en.wikipedia.org/wiki/Numerical_differentiation)
- **WRONG, line 122.** The caption says "The left side falls because truncation error ∝ h; the right side rises because round-off error ∝ ε/h". Line 341 sets the axis as `t:[-16,-1]`, and the rendered labels confirm 10⁻¹⁶ at x = 60 px (left) and 10⁻¹ at x = 615 px (right). The left part of the curve falls because of *round-off* as h grows, and the right part rises because of *truncation*. Fix: "Left (tiny h): round-off error ∝ ε/h falls as h grows. Right (large h): truncation error ∝ h rises. The minimum sits near h ≈ √ε ≈ 10⁻⁸."
- **CAVEAT, line 341.** The dashed guide is `max(r·(0 or 1), 2.2e-16/r)`. It assumes truncation coefficient 1 for every non-linear case and 0 only for the m and a variables. The real coefficients are:
  - (k−2)/2 for dρ/dA, which is −0.25 at the default k = 1.5
  - 1 for 1/x
  - 1.5γ²β² for p(v), which is ≈ 74 at 0.99c
  
  Edge cases:
  - k = 2 makes ρ(A) linear, so the points show zero truncation while the guide still draws an O(h) line.
  - k = 1 makes the exact derivative 0, and every relative error is NaN ("—").
  
  Fix: call the dashed line a "slope guide (unit coefficient)". Treat k = 2 as linear, and show absolute error when the exact value is 0.
- **NIT.** The caption "ε ≈ 2.2 × 10⁻¹⁶" is machine epsilon 2⁻⁵². The unit round-off is 1.1×10⁻¹⁶. Either is fine for a slope guide.
- **CAVEAT, line 331.** "ρ measured by medium observer γρ" is the *rest-mass* density. Energy (inertial) density scales as γ². "P for push along motion γ³ma/A" again needs a = coordinate acceleration.
- **OVERSTATED, line 334.** The flag says "ρ is past nuclear density (2.3 × 10¹⁷ kg/m³): neutron degeneracy fails next, then gravitational collapse."
  - Neutron-star cores reach several times nuclear density.
  - Collapse is set by total mass (the TOV limit, about 2.2–2.3 M☉), not by passing a density.
  
  Fix: "past nuclear density: only neutron-star matter (degeneracy plus nuclear repulsion) exists here, and above roughly 2–2.3 M☉ no static configuration exists." — [TOV limit (std ref)](https://en.wikipedia.org/wiki/Tolman%E2%80%93Oppenheimer%E2%80%93Volkoff_limit)
- **NIT, line 334.** "solids are about 10³–2 × 10⁴ kg/m³": lithium is 534 kg/m³ and osmium 22,590 kg/m³, so "5×10²–2.3×10⁴" is accurate. Graphene at 7.7×10⁻⁷ kg/m² is OK, and so is graphite interlayer spacing at 3.35×10⁻¹⁰ m.
- **NIT, line 324.** The DER entry for dp/dv computes `Math.sqrt(1-(x/c)**2)`, which cancels near c. The kinematics tab uses `(1-bb)*(1+bb)`, which is better. Use the same form here.

### Inferences
- The visual plot itself (V-shaped points) is correct. Only the words describing it are reversed. A reader who trusts the caption will learn the trade-off backwards.

### Gaps
- None.

## Interferometers: light clock, MM, KT, Sagnac, Michelson–Gale

### Takeaway
All the formulas are correct, and the default numbers reproduce the history:
- MM expected shift 0.4006 fringe with 11 m arms at 550 nm.
- Michelson–Gale predicted 0.2363 fringe.

**The brief's "0.40 fringe for 11 m, 500 nm" is itself slightly off.** At 500 nm the page gives 0.4406. The 1887 paper's 0.4 corresponds to D = 2×10⁷ wavelengths, i.e. λ ≈ 550 nm, which is the page default. One inconsistency stands out: the flag says "GPS corrects about 207 ns per one-way equatorial trip", while the "Equator loop (GPS)" preset displays 4AΩ/c² = 415 ns.

### Cited Findings
- **OK, MM formulas (line 347–353).** t∥ = 2Lγ²/c and t⊥ = 2Lγ/c. Turning the apparatus 90° gives N = 2γ(γ−1)(L₁+L₂)/λ ≈ (L₁+L₂)β²/λ. With contracted L₁/γ the shift is 0 for any L₁ and L₂ (verified algebraically: Δt = 2γ(L₁−L₂)/c before and after the turn). Page output: 0.4006 fringe at 550 nm. mpmath gives 0.40055 at 550 nm, 0.44061 at 500 nm and 0.37403 at 589 nm. Michelson and Morley wrote D = 11 m ≈ 2×10⁷ wavelengths and an expected 0.4 fringe, and observed "less than one-twentieth … probably less than one-fortieth" of that. That matches the flag's "under about 0.02 fringe" and the 0.01 sensitivity line. — [Michelson & Morley, Am. J. Sci. 34, 333 (1887) (std ref)](https://doi.org/10.2475/ajs.s3-34.203.333); [Shankland et al., Rev. Mod. Phys. 27, 167 (1955) (std ref)](https://doi.org/10.1103/RevModPhys.27.167)
- **OK.** "modern rotating resonators bound Δc/c to about 10⁻¹⁸": Nagel et al. 2015 report Δc/c ≈ 10⁻¹⁸. — [Nagel et al., Nat. Commun. 6, 8174 (2015) (std ref)](https://doi.org/10.1038/ncomms9174)
- **OK, KT (line 354, 357).** With contraction only, the shift between wind v and wind 0 is 2(γ−1)(L₁−L₂)/λ. When the source frequency also drops by 1/γ, the phase ν·Δt = (ν₀/γ)·2γ(L₁−L₂)/c is v-independent, so the result is 0. Correct. The conclusion "needs both contraction and time dilation" is the standard Robertson (1949) synthesis of MM, KT and Ives–Stilwell. The preset "Unequal arms 0.32/0.16 m, 546 nm" is a plausible KT-like configuration (16 cm arm difference, Hg green line). — [Kennedy & Thorndike, Phys. Rev. 42, 400 (1932) (std ref)](https://doi.org/10.1103/PhysRev.42.400); [Robertson, Rev. Mod. Phys. 21, 378 (1949) (std ref)](https://doi.org/10.1103/RevModPhys.21.378)
- **OK, Michelson–Gale.** The 1925 paper gives a 2010 ft × 1113 ft rectangle (≈ 2.078×10⁵ m²), latitude 41°46′, observed 0.230 ± 0.005 fringe and calculated 0.236 ± 0.002. The page computes 0.2363 with the preset (Ω⊕·sin 41.77°, λ = 570 nm). mpmath gives 0.23628. — [Michelson & Gale, ApJ 61, 140 (1925) (fetched)](https://articles.adsabs.harvard.edu/pdf/1925ApJ....61..140M). Wikipedia lists the prediction as 0.237. — [Wikipedia MGP (fetched)](https://en.wikipedia.org/wiki/Michelson%E2%80%93Gale%E2%80%93Pearson_experiment). That is a minor discrepancy with the paper's 0.236; the paper is primary.
  - NIT: the scanned paper's wavelength is garbled (OCR reads "5700/5770 ± …"). The paper's own 0.236 back-solves to λ ≈ 570 nm, consistent with the page.
  - NIT: the default state `sg.W: 4.861e-5` (line 218) differs slightly from the preset Ω⊕ sin 41.77° = 4.858e-5, giving 0.2364 vs 0.2363.
- **WRONG/inconsistent, line 358 vs the "Equator loop (GPS)" preset.** The flag says "GPS corrects about 207 ns per one-way equatorial trip". Ashby gives 207.4 ns as the lag for one *full eastward circuit* of the equator, relative to a non-rotating frame; that is 2AΩ/c². The page's Sagnac row is Δt = 4AΩ/c², the counter-propagating (east minus west) difference. For the equator preset it shows 4.148×10⁻⁷ s (414.8 ns). mpmath: 4AΩ/c² = 414.77 ns, 2AΩ/c² = 207.39 ns. "One-way equatorial trip" is also ambiguous. Fix the flag: "GPS: a signal or clock carried once round the equator eastward lags by 2AΩ/c² ≈ 207 ns (Ashby). The table's 4AΩ/c² ≈ 415 ns is the east-minus-west difference." Also label the Sagnac row "difference between the two directions". — [Ashby, Living Rev. Relativ. 6, 1 (2003) (fetched)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5253894); [Ashby, Physics Today 55(5), 41 (2002): "about 200 ns" per equatorial circuit (fetched)](https://physicstoday.aip.org/features/relativity-and-the-global-positioning-system)
- **OK.** The light clock (path γL per half tick, mirror travel 2βγL per tick, tick γ·2L/c) and the Sagnac fringe formula 4AΩN/(λc) are correct. "Sagnac … same in the medium picture and in relativity" holds at first order in ΩR/c.
- **CAVEAT, line 356.** "Both the contraction-only and the relativistic prediction (0) fit; so does Lorentz ether theory" is fine. Add that the contraction-only model is then *ruled out* by KT, which line 357 says. It would be clearer to say so in the same flag.

### Inferences
- The brief's "500 nm" figure should be corrected to 550 nm (or 0.44 fringe at 500 nm) in the report and in any companion page.

### Gaps
- I could not fetch the full KT 1932 text to confirm their exact arm lengths and fringe sensitivity. The preset values are plausible but unverified.

## Spinning-disk tab: Ehrenfest paradox

### Takeaway
The quantitative rows are right:
- πγ for C/D measured with co-rotating rulers
- rim clock rate 1/γ
- Sagnac 4πR²ωγ²/c² in the lab frame and /γ on the rim clock
- proper centripetal acceleration γ²v²/R
- burst speed √(σ/ρ)

Two statements are wrong or overstated:
- The Born-rigidity reason. The impossibility is the Herglotz–Noether theorem, a kinematic result, not "no signal faster than sound".
- The neutron-star mass-shedding threshold √(GM/R). It is Newtonian and about 1.75× too high in rim speed compared with GR-calibrated limits.

### Cited Findings
- **OK, verified headless at the default (R = 12 km, f = 716 Hz).** β = 0.18008 (mpmath 0.18008), γ = 1.016619, C/D = 3.193802. Co-rotating rulers measure 2πRγ while radial rulers do not contract: this is Einstein's standard resolution, giving non-Euclidean spatial geometry in the rotating frame. — [Ehrenfest paradox (std ref)](https://en.wikipedia.org/wiki/Ehrenfest_paradox)
- **WRONG reason, line 386.** The flag says "Born rigidity: a disk cannot be spun up while staying rigid, because no signal crosses it faster than sound (km/s, not c)." Even an ideal material with signals at c cannot go from rest to rotation Born-rigidly. The Herglotz–Noether theorem says Born-rigid motions with rotation have only three degrees of freedom, so no angular acceleration is possible. Sound speed limits real materials further, but it is not the reason. Fix: "No body can be spun up Born-rigidly at all (Herglotz–Noether theorem). Real materials are worse still: stress travels at sound speed…" — [Born rigidity / Herglotz–Noether (std ref)](https://en.wikipedia.org/wiki/Born_rigidity)
- **CAVEAT/WRONG threshold, line 385.** The flag says "a 1.4 M☉ star of this radius sheds mass from the equator above v ≈ √(GM/R) = 1.244×10⁸ m/s (β ≈ 0.42)". That is Newtonian Kepler for a non-rotating sphere. Full GR rotating models give f_max ≈ 1045 (M/M☉)^½ (10 km/R)^{3/2} Hz (Lattimer & Prakash 2004). For 1.4 M☉ and 12 km that is ≈ 941 Hz, i.e. rim β ≈ 0.24 rather than 0.42. Fix: use the empirical formula, or add "(Newtonian; GR and rotational flattening lower this to about 0.55–0.6 of it)". — [Lattimer & Prakash, Science 304, 536 (2004) (std ref)](https://doi.org/10.1126/science.1090720)
- **OK.** "Fastest known pulsar spins at 716 Hz" refers to PSR J1748−2446ad, and as far as I know it is still the fastest confirmed as of 2026. — [Hessels et al., Science 311, 1901 (2006) (std ref)](https://doi.org/10.1126/science.1123430)
- **OK.** The material numbers are right:
  - steel 2 GPa / 7850 kg/m³ gives 505 m/s
  - carbon fibre composite 3.5 GPa / 1600 kg/m³ gives 1479 m/s
  - graphene 130 GPa intrinsic / 2267 kg/m³ gives 7.57 km/s
  
  The thin-ring hoop stress is ρv². — [Lee et al., Science 321, 385 (2008), graphene 130 GPa (std ref)](https://doi.org/10.1126/science.1157996)
- **OK with a small caveat, line 387.** "rotor clock-rate experiments (Mössbauer, Kündig 1963 and Champeney 1965) found the rim clock rate 1/γ to a few percent". Kündig reported agreement to about 1%. Hay et al. (1960) came first. A later reanalysis by Kholmetskii et al. claims a small extra shift; this is disputed and worth a footnote only. — [Kündig, Phys. Rev. 129, 2371 (1963) (std ref)](https://doi.org/10.1103/PhysRev.129.2371)
- **OK.** "Real matter can never reach relativistic rim speeds… bonds… far weaker than ρc²" is reasonable. A strict bound (the dominant energy condition) only caps the burst speed at c.

### Inferences
- The gap drawing (rulers covering a fraction 1/γ of the rim) correctly depicts Ehrenfest's set-up, with rulers not bonded to each other. It is worth saying explicitly that a bonded rim would be under tension instead of showing gaps.

### Gaps
- None material.

## Near-light medium tab

### Takeaway
Every headline number in the brief is reproduced exactly at 0.99c with n = 1 cm⁻³: 5.713 GeV per proton, 2.104×10¹¹ cm⁻²s⁻¹, 1.926×10⁶ W/m², and the CMB ahead at 38.45 K. The CMB drag integral is correct. The page matches direct numerical integration to 4+ digits at 0.5c, 0.9c, 0.99c and 0.999c, and the large-γ limit (4/3)u₀γ² is right. Problems:
- The Local Bubble preset density is about 10× too high.
- The gas is treated as pure protons (helium adds about 40% to the mass flux).
- "CMB frame = natural preferred (ether) frame" is overstated.
- There is a γ-threshold inconsistency with the kinematics tab.

### Cited Findings
- **OK, verified.** Page values and mpmath at n = 1 cm⁻³:

| β | Ep (page / mpmath) | flux (cm⁻²s⁻¹) | heating (W/m²) | T ahead (K) | ram (Pa) | CMB drag (Pa) |
|---|---|---|---|---|---|---|
| 0.5 | 1.452e8 eV / 0.145151 GeV | 1.731e10 / 1.73085e10 | 4025 / 4025.23 | 4.721 / 4.7207 | 5.011e-5 / 5.0109e-5 | 3.015e-14 / 3.01513e-14 |
| 0.9 | 1.214e9 / 1.21427 GeV | 6.19e10 / 6.18994e10 | 1.204e5 / 120424 | 11.88 / 11.8802 | 6.409e-4 / 6.4087e-4 | 2.511e-13 / 2.51147e-13 |
| 0.99 | 5.713e9 / 5.71296 GeV | 2.104e11 / 2.10392e11 | 1.926e6 / 1.92576e6 | 38.45 / 38.4479 | 7.404e-3 / 7.4038e-3 | 2.755e-12 / 2.75543e-12 |
| 0.999 | 2.005e10 / 20.0474 GeV | 6.699e11 / 6.69853e11 | 2.152e7 / 2.15153e7 | 121.9 / 121.858 | 0.07505 / 0.075051 | 2.78e-11 / 2.78041e-11 |

  The body-frame flux is nγv (density boosted by γ), the energy per proton is (γ−1)mₚc², and the ram pressure is nγ²mₚv² (flux × γmₚv). All correct.
- **OK, CMB formulas.**
  - T(θ′) = T₀/(γ(1−β cos θ′)), so the ahead, behind and 90° (T₀/γ) values are right. At 0.99c the behind value is 0.1932 K.
  - The seen energy density u₀γ²(1+β²/3) is the boosted T⁰⁰ of isotropic radiation.
  - The drag on a two-sided black plate is (u₀/2γ⁴)∫sgn μ·μ²(1−βμ)⁻⁴dμ. Derivation: intensity ∝ D⁴ and u₀ = 4πI₀/c. It tends to (4/3)u₀γ² as β → 1; at γ−1 = 1e12 the page gives 5.566e10 Pa against 4/3·u₀γ² = 5.567e10 Pa. Note that at 0.5c the drag is only 0.41 of the asymptote, and the "→" in the label correctly signals this is a limit.
  - The ½-series branch for β < 0.5 and the closed form for β ≥ 0.5 agree with quadrature.
  - The CMB temperature T₀ = 2.7255 K is from FIRAS (Fixsen 2009). The dipole 3.36 mK = T₀β at 369.82 km/s (mpmath 3.3621 mK) matches Planck's 3362.08 µK and 369.82 km/s.
  
  — [Fixsen, ApJ 707, 916 (2009) (std ref)](https://arxiv.org/abs/0911.1955); [Planck 2018 I (std ref)](https://arxiv.org/abs/1807.06205)
- **WRONG preset, line 263.** `['Local Bubble',{n:0.05}]`. The Local Hot Bubble has n_e ≈ 4.7×10⁻³ cm⁻³ (Snowden et al. 2014, as used by Liu et al. 2017), with kT ≈ 0.1 keV. 0.05 is about 10× too high. Fix: n = 0.005. "Local cloud 0.3" is about right: the LIC has n(HI) ≈ 0.2 and n_e ≈ 0.07 cm⁻³. — [Liu et al., "The Structure of the Local Hot Bubble" (fetched)](https://arxiv.org/pdf/1611.05133); [Slavin & Frisch 2008 (search result, not opened)](https://arxiv.org/pdf/0805.2700)
- **CAVEAT, line 399.** The heating and drag use protons only. Real ISM has He/H ≈ 0.1 by number, giving a mean mass per H of about 1.4 mₚ. The kinetic energy per nucleon is the same, so heating and ram pressure for a given n_H are about 1.4× higher. Electrons add a negligible ~0.05%. Fix: multiply by μ ≈ 1.4, or label the input "nucleon-equivalent density". — [Interstellar medium composition (std ref)](https://en.wikipedia.org/wiki/Interstellar_medium)
- **OVERSTATED, line 170.** The lead says "The CMB rest frame is the natural candidate for a preferred (ether) frame". The CMB frame is a cosmologically defined rest frame (the frame where the dipole vanishes). Every local Lorentz-invariance test finds no physical effect tied to it, which is exactly what the MM, KT and Nagel bounds on the same page show. Fix: "The CMB rest frame is a natural cosmological reference frame; local experiments show no physics that singles it out."
- **NIT/inconsistency, line 406.** "for protons at γ ≳ 10¹¹ they make pions (GZK)" conflicts with line 308's 5×10¹⁹ eV (γ ≈ 5.3×10¹⁰). Also, kT understates the typical photon energy, since the mean blackbody photon energy is 2.70 kT. The pair threshold of 2mₑc² = 1.022 MeV is right.
- **CAVEAT, line 407.** "Over 10⁶ W/m², most materials need active cooling or ablate." A one-sided blackbody radiating 10⁶ W/m² sits at 2049 K (computed). Tungsten and carbon survive that, so "most materials" is fair; "all" would be wrong.
- **CAVEAT, line 408.** "Magnetic fields deflect charged particles only well below these energies": most warm ISM hydrogen is neutral, so magnetic deflection does not apply to it at all. Say so.
- **OK.** The 0.1 µm grain mass 1.26×10⁻¹⁷ kg (ρ = 3000 kg/m³), the TNT equivalence of 4.184 MJ/kg, and the 1% dust-to-gas ratio are standard.

### Inferences
- Because heating ∝ n, fixing the Local Bubble preset changes that preset's heating by 10×.

### Gaps
- I did not check the dust "hits per year" against observed interstellar dust flux data.

## Gravity tab: Schwarzschild clocks, Pound–Rebka, GPS, isotropic index

### Takeaway
The exact Schwarzschild expressions are right and numerically careful (log1p/expm1):
- static clock rate √(1−rₛ/r)
- the up-h ratio
- circular-orbit clock √(1−1.5rₛ/r)
- the isotropic-coordinate index n = (1+rₛ/4ρ)³/(1−rₛ/4ρ) with ρ = [r − rₛ/2 + √(r²−rrₛ)]/2

Pound–Rebka gives 2.458×10⁻¹⁵. GPS gives +38.5 µs/day, split as +45.72 gravitational and −7.21 velocity. **One factual error:** "Pound–Rebka (1960) … within 1%". The 1960 result was about ±10%; 1% came from Pound–Snider (1964–65). The "medium = metric, same numbers" claims need caveats.

### Cited Findings
- **OK.** PR preset: displayed 2.458×10⁻¹⁵, exact = weak; mpmath gh/c² = 2.4585×10⁻¹⁵ with g = GM/R² = 9.820 m/s².
- **WRONG, line 426.** The flag says "Pound–Rebka (1960, 22.5 m: 2.46 × 10⁻¹⁵) within 1%". Pound and Rebka (1960) measured −(2.56 ± 0.25)×10⁻¹⁵ for the combined up-and-down shift difference, about 10% precision. The 1% level came from Pound and Snider (1964; Phys. Rev. 140, B788, 1965). Fix: "Pound–Rebka (1960) to 10%; Pound–Snider (1965) to 1%." — [Wikipedia, Pound–Rebka (fetched)](https://en.wikipedia.org/wiki/Pound-Rebka_experiment); [Pound & Rebka, PRL 4, 337 (1960) (std ref)](https://doi.org/10.1103/PhysRevLett.4.337); [Pound & Snider, Phys. Rev. 140, B788 (1965) (std ref)](https://doi.org/10.1103/PhysRev.140.B788). Wikipedia also gives "anticipated ≈ 2.5×10⁻¹⁵" for one direction.
- **OK with caveat, GPS.** The page gives the orbit clock vs a static clock at R as 4.457×10⁻¹⁰, or 38.5 µs/day. mpmath with a = 26,561.75 km: gravitational +45.72, velocity −7.213, net +38.51 µs/day. Ashby's official net offset is 4.4645×10⁻¹⁰ (Physics Today) or 4.4647×10⁻¹⁰, i.e. 38.57 µs/day. That figure uses the geoid potential Φ₀/c² = 6.969290134×10⁻¹⁰, which includes Earth's rotation and J₂. The page instead uses a static clock at the 6.371 km mean radius, ignoring the ground clock's −v²/2c² of −0.10 µs/day. Fix: footnote "static ground clock, mean radius; the GPS design value is 4.465×10⁻¹⁰ ≈ 38.6 µs/day, using the rotating geoid." Also, "GPS check: +38.5 µs/day" (line 421) appears for every preset, e.g. the Earth surface preset shows "−3.007×10⁻⁵ s · GPS check" — confusing. Show it only for the GPS preset. Eccentricity term: about 23 ns amplitude for e = 0.01 (Ashby). — [Ashby LRR 2003 (fetched)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5253894); [Ashby, Physics Today 2002 (fetched)](https://physicstoday.aip.org/features/relativity-and-the-global-positioning-system)
- **OK with update, line 426.** "Gravity Probe A (1976) to about 10⁻⁴" is right (7×10⁻⁵). As of 2026 the best clock-redshift test is Galileo satellites 5 and 6 (2018) at about 2.5×10⁻⁵. "optical clocks resolve 1 mm of height (2022)": Bothwell et al. measured the redshift across a millimetre-scale atomic sample. OK. — [Vessot et al., PRL 45, 2081 (1980) (std ref)](https://doi.org/10.1103/PhysRevLett.45.2081); [Delva et al., PRL 121, 231101 (2018) (std ref)](https://doi.org/10.1103/PhysRevLett.121.231101); [Bothwell et al., Nature 602, 420 (2022) (std ref)](https://doi.org/10.1038/s41586-021-04349-7)
- **OK, isotropic index.** In isotropic coordinates g_tt = −[(1−q)/(1+q)]² and g_ij = (1+q)⁴δ_ij with q = rₛ/4ρ. The coordinate light speed is c(1−q)/(1+q)³, so n = (1+q)³/(1−q), and r = ρ(1+q)² inverts to the ρ formula above. Weak field: n ≈ 1 + 2GM/rc², dn/dr ≈ −2GM/c²r². Displayed for Earth: n−1 = 1.392×10⁻⁹. — [Isotropic coordinates (std ref)](https://en.wikipedia.org/wiki/Isotropic_coordinates)
- **CAVEAT, line 187 and line 426.** "In the medium picture, slower clocks and slower coordinate light go together" and "The medium reading (n) and the curved-metric reading give the same numbers" both need qualifying.
  - n ≈ 1 + 2Φ/c², but the clock rate is ≈ 1 + Φ/c². Clocks are not 1/n: they go as ≈ n^{−1/2}. Half of the light slowing comes from spatial curvature.
  - The scalar index reproduces light paths, bending and Shapiro delay only for static, spherically symmetric fields. Clock rates need g_tt separately. Rotating sources and gravitational waves need a tensor ("bi-anisotropic") medium (Plebanski 1960).
  - Since n is derived from the metric here, agreement is true by construction, not an independent confirmation.
  
  Fix: "For static fields the index n reproduces light propagation exactly; clock rates follow from g_tt (≈ n^{−1/2} in weak field); moving or rotating masses need an anisotropic medium." — [Plebanski, Phys. Rev. 118, 1396 (1960) (std ref)](https://doi.org/10.1103/PhysRev.118.1396)
- **CAVEAT, line 422.** "Light bending, grazing at r: 4GM/(rc²)" is weak-field only, but it is not labelled so. For the neutron-star preset (GM/rc² ≈ 0.17) it is far off. Label it "weak-field".
- **OK.** The flag "No stable circular orbit inside 3rₛ, and none at all inside 1.5rₛ" is correct; the code blanks orbit rows only at r ≤ 1.5rₛ. Also correct: escape speed, orbit speed, the −2GM/r³ tidal gradient and its h-check, and rₛ = 8.87 mm for Earth. Sirius B (1.018 M☉, 5.8×10⁶ m) is plausible.

### Inferences
- The tab's own lead (line 197) says "Formulas from the gravity-as-medium model being built in the project will be added". Any companion "Gravity as a medium" page must use the same n = 1 + 2GM/rc² (not 1 + GM/rc²) and must not equate the clock rate with 1/n.

### Gaps
- I did not read the companion pages ("Near-light bodies and space", HxEbqhKbtRmZW5GnVhWNib; "Gravity as a medium"). Values that should agree are listed below.

## Overstated "relativity causes X"-type UI text and cross-page consistency

### Takeaway
The page mostly avoids "relativity causes X" language and labels coordinate effects as such (the n(r) flag on line 427 is good). The overstated items are:
- the CMB "preferred (ether) frame" lead
- the derivative "stops existing" at c
- "medium reading … same numbers"
- the Born-rigidity cause
- the density-collapse sequence

### Cited Findings
- All items above are listed with line numbers. One small additional item: the footer says "constants CODATA 2018". As of December 2026, CODATA 2022 is current. The values used are rounded enough that nothing displayed changes (mₚ = 1.67262192e-27 agrees with both). — [NIST CODATA (std ref)](https://physics.nist.gov/cuu/Constants/)

### Inferences
Values the companion pages should match (computed here, constants as in the page):
- **Near-light bodies and space, at 0.99c:**
  - γ = 7.08881, γ−1 = 6.08881
  - φ = 2.64665
  - 5.713 GeV per proton
  - flux at 1 cm⁻³: 2.104×10¹¹ cm⁻²s⁻¹
  - heating 1.926×10⁶ W/m²
  - ram pressure 7.404×10⁻³ Pa
  - CMB 38.45 K ahead, 0.1932 K behind, 0.3845 K at 90°
  - CMB plate drag 2.755×10⁻¹² Pa
  
  Other speeds: γ = 22.366 at 0.999c and 2.2942 at 0.9c. Sun–CMB 369.82 km/s, dipole 3.362 mK. GZK onset ≈ 5×10¹⁹ eV, γ ≈ 5.3×10¹⁰. Local Hot Bubble n ≈ 0.005 cm⁻³, not 0.05.
- **Gravity as a medium:**
  - Earth surface n − 1 = 1.392×10⁻⁹
  - Pound–Rebka gh/c² = 2.458×10⁻¹⁵ (22.5 m)
  - GPS +45.72 / −7.21 / +38.51 µs/day for a static mean-radius ground clock; 38.57 µs/day (4.4647×10⁻¹⁰) for Ashby's geoid
  - Sagnac 207.4 ns per eastward equatorial circuit (2AΩ/c²), or 414.8 ns east-minus-west
  - Michelson–Gale 0.236 predicted, 0.230 ± 0.005 observed
  - MM 1887 0.40 fringe at 550 nm (0.44 at 500 nm)

### Gaps
- I did not open the companion pages, so I could not confirm whether they currently agree.
