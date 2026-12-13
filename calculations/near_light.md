# Near-light bodies and space: audit fixes and worked calculations

Artifact: "Near-light bodies and space" (slug 894881f3-e9ef-4e31-92f0-f7a91a40a8a8).
Version before: 1797175091-f1fd. **Version after: 1797178628-fddc**, labelled "Audit fixes Dec 13", published 2026-12-13 with 36 exact replacements in one `edit_version` call. Read mode is still owner.
Inputs: "Space physics work audit.md" (page items and the cross-page canonical table) and research_notes/Space physics work audit/near_light.md.

## 1. Fixes applied (old → new)

| # | Item | Old | New |
|---|---|---|---|
| 1 | Wien peak at 0.999c | "122 K (peak around 12 µm, mid-infrared)" | "122 K (Wien peak around 24 µm, at the mid-/far-infrared boundary)". New **JS** column "Peak λ ahead" in the CMB table and a new readout "CMB peak wavelength ahead" (b/T) |
| 2 | CMB drag sentence | "10⁻¹¹ N/m², a billion times smaller" | "about 3×10⁻¹¹ N/m², a few billion times smaller" (computed 2.78×10⁻¹¹; ratio 2.7×10⁹) |
| 3 | GZK arithmetic | "2γ ≈ 2×10¹¹: proton energies near 5×10¹⁹ eV" | "2γ ≈ 2.3×10¹¹, γ ≈ 1.1×10¹¹: about 10²⁰ eV for a typical photon; photons in the blackbody's high-energy tail bring the effective threshold down to about 5×10¹⁹ eV (γ ≈ 5×10¹⁰), the GZK cutoff" |
| 4 | Composite-body threshold | "Any composite body has a lower threshold ... nuclear photodisintegration ... still needing γ ~ 10¹⁰" | Atomic and chemical bonds of 1–10 eV are reached at γ ≈ 4,000–8,000. γ ~ 10¹⁰ applies only to bare nuclei. The CMB stays weak, so the conclusion holds |
| 5 | Auger cutoff and composition | "above about 4×10¹⁹ eV ... composition data lean toward a mix" | "above about 5×10¹⁹ eV (10^19.7 eV) ... composition gets heavier, and apparently less mixed, toward the highest energies, which many read as sources reaching their maximum energy" |
| 6 | Unruh laser row | "10¹⁵ m/s², 4×10⁻⁶ K: Electron in a strong laser field, roughly" | "No practical system (an electron in a field of only about 6 kV/m)". New row: "~5×10²³ to 5×10²⁵ m/s², ~2×10³ to 2×10⁵ K: electron in a 10¹⁸–10²² W/cm² laser, order of magnitude (Chen–Tajima 1999 proposal)" |
| 7 | Bell–Leinaas row | "~400 K, Bunched electrons in storage rings" | "~10³ K, Electrons circulating in high-energy storage rings" (2.4×10²³ m/s² gives about 970 K) |
| 8 | Dose | Table had one "Dose (Gy/s)" column. Bullet: "takes tens of Gy per second" | **JS**: new `doseAll` = proton floor × (1 + 0.1·4 + 1.2·1.9/2) ≈ 2.54×. New table column "Dose with e⁻ and He" and a combined readout. The note explains that this is surface dose and that showers add more (about 30% of 5.7 GeV protons interact in 30 cm). Bullet: "about 70 Gy/s from protons at minimum ionization alone, roughly 100–200 Gy/s with the electrons and helium ..., and more from hadronic showers" |
| 9 | Electrons | "Electrons ... add little" | "add little heating or drag, but near minimum ionization they roughly double the surface dose" |
| 10 | Helium | none | Gas box note: "Hydrogen only: helium (about 1 atom in 10) adds about 40% to the energy flux and drag" |
| 11 | Pion threshold | "about 300 MeV per proton (β ≳ 0.65)" | "about 280 MeV per proton (β ≈ 0.64, the pp → ppπ⁰ threshold)" |
| 12 | α₁, α₂ bounds | "α₁ ≲ 10⁻⁵, α₂ ≲ 2×10⁻⁹ / Binary pulsars, solar spin alignment (Shao et al. 2013)" | "α₁ ≲ 4×10⁻⁵, α₂ ≲ 1.6×10⁻⁹ / α₁: binary pulsar J1738+0333 (Shao & Wex 2012); α₂: solitary millisecond pulsars (Shao et al. 2013); solar spin alignment gives only α₂ ≲ 2.4×10⁻⁷". Shao & Wex 2012 added to the sources |
| 13 | Quasar dipole | "(Secrest et al. 2021, about 5σ)" | "Secrest et al. 2021 reported 4.9σ; later analyses give 3–5σ depending on catalogue and on how clustering and systematics are treated, so it is unresolved" |
| 14 | LET and gravity | "Usually paired with a preferred-time gravity (shape dynamics, Hořava)" | "Lorentz's own theory had no theory of gravity; it can be paired with a preferred-time gravity (Einstein-aether, khronometric/Hořava, shape dynamics)" |
| 15 | Coleman–Glashow | "...from cosmic rays near the GZK range" | adds ", if the GZK suppression is due to photopion losses" |
| 16 | Starlight | "about 1 eV/cm³, roughly four times ... about 40%" | "about 0.5–1 eV/cm³, roughly two to four times the CMB energy density (0.26 eV/cm³) ... about 30–50%" |
| 17 | Zeeman | "is a Lorentz transformation" | "is an orthochronous Lorentz transformation" |
| 18 | Malament / HKM | "extend this to curved spacetimes" | "... to curved spacetimes that are past- and future-distinguishing" |
| 19 | Frames as an orbit | "Inertial frames are its orbit on unit timelike vectors u" | "Its orbit on future-pointing unit timelike vectors is the set of 4-velocities, that is, inertial rest frames up to a spatial rotation (SO⁺(1,3)/SO(3)); a frame with axes is an orthonormal tetrad, on which the group acts simply transitively" |
| 20 | Fixed-points heading | "Set theory: the body feels only what is not a fixed point of the boosts". Also "a moving body cannot feel it" and "invisible at any speed" | "at constant velocity, the body feels ..."; "a body moving at constant velocity cannot feel it (acceleration and gravity act even on invariant structures ...)"; "invisible at any constant speed" |
| 21 | Hoang et al. 2017 | "surface erosion and rare large grains" | "dust impacts (explosive evaporation and cratering) and track damage in the surface from heavy elements in the gas" |
| 22 | Typical dust size | none | "Grains of 1 µm and larger are rare ... grains of 0.25 µm and smaller dominate, so the 0.1 µm row is the typical case" |
| 23 | Slider maximum | slider max 3.30103 (β = 0.9995) while the text said 0.999c | Behaviour kept. Chart note now says the slider "runs from 0.5c to 0.9995c" |
| 24 | CMB drag geometry | "Drag (absorbing body, cross-section A)" | "absorbing sphere of cross-section A", with a note: exact for a sphere or an isotropic re-emitter; a flat black plate (the simulator's integral) gets 19% less at 0.5c, 5% less at 0.9c and under 0.5% less above 0.99c. Readout renamed "CMB drag (sphere)" |
| 25 | Cosmic-ray γ | "γ up to ~10¹¹ (Oh-My-God 3.2×10²⁰ eV ...)" | "γ ≈ 3.4×10¹¹ for the Oh-My-God particle (3.2×10²⁰ eV) if it was a proton (the primary is unknown)" |
| 26 | CMB velocity (canonical) | "369.8 km/s" | "369.82 ± 0.11 km/s ... (Planck 2018)" |
| 27 | Default area vs simulator | none | **Noted, not changed**: the chart note says the 10 m² default is 10× smaller than the simulator's 100 m², so totals are 10× lower and per-m² values agree. Ship mass (10⁶ kg) already matched |
| 28 | Gravity-kick readout | "Gravity kick factor γ(1+β²)" | "..., × Newtonian 2GM/(bv)". New **JS** readout "Sun flyby at 1 AU: ship deflection, sideways Δv" = 2GM☉(1+β²)/(bv²) and 2GM☉(1+β²)/(bv) |
| 29 | Number formatter (JS) | Values from 10³ to 10⁵ printed as "4.02e+4". Mantissas could round to "10.0×10ⁿ" | Scientific notation now starts at 10³ and the mantissa is renormalised. Shows "4.0×10⁴ W" and "1.5×10³ kJ" |
| 30 | Sources | none | Added Shao & Wex, CQG 29, 215018 (2012) and Chen & Tajima, PRL 83, 256 (1999) |

### Skipped or partial, and why
- **Helium in the energy flux and drag (JS):** added as a caveat only. P/A, F/A and shield T are still hydrogen-only, so they stay comparable with the audit's checked values and the simulator. Helium does enter the dose JS.
- **Slider range:** wording fixed, behaviour kept (max β = 0.9995). The tick labels and the 0.999 table rows were unaffected.
- **Default frontal area:** noted, not aligned to the simulator's 100 m². Changing it would change every displayed total and the audit's checked page numbers.
- **"Lorentz–Poincaré (1904–05)", γρ vs γ²ρ, Local Bubble 0.005 cm⁻³:** these canonical items belong to other pages. The near-light page already says 0.005 cm⁻³ and does not use the other two phrases.
- **Unverified citations:** per the audit's gaps list, Chen–Tajima, Shao & Wex, Olson–Guarino, DESI DR2, LHAASO and the set-theory papers were cited from standard knowledge. None was fetched this session.

## 2. Render check (Playwright, chromium headless)
I rendered the edited HTML with `chromium.launch()`, set the slider (`#beta`, x = −log₁₀(1−β)) to each speed and fired `input`. **Console errors and warnings: none. Page errors: none.** The rendered file was produced locally by applying the same 36 replacements to the version read before the edit. All 36 old strings matched uniquely on the server, and the live script section was re-read and matches the local file line for line (275 lines both).

Note: because of the slider step, "0.999c" is x = 3.00003, β = 0.99900007. So the readout's shield T is 4,414 K while the fixed table row shows 4,413 K.

## 3. Independent calculation (Python, CODATA 2022) vs displayed values
Constants: c exact; mₚ = 1.67262192595×10⁻²⁷ kg; mₚc² = 938.27208943 MeV; mₑc² = 0.51099895069 MeV; σ = 5.670374419×10⁻⁸; a = 4σ/c; b_Wien = 2.897771955×10⁻³ m·K; G = 6.67430×10⁻¹¹; GM☉ = 1.32712440018×10²⁰ m³ s⁻²; AU = 1.495978707×10¹¹ m; T₀ = 2.7255 K. Page defaults: n = 1 cm⁻³, A = 10 m², M = 10⁶ kg.

Dose models used:
- (a) The page's floor: 2 MeV cm²/g. PDG's 1.992 is 0.4% lower.
- (b) Bethe with the Sternheimer density effect for water (I = 75 eV) at the actual speed, for protons and α particles. Electrons use the ICRU 37 collision formula.
- "With e⁻+He" assumes He/H = 0.1 by number, one electron per H and two per He.

| Quantity | β = 0.5 calc / shown | β = 0.9 calc / shown | β = 0.99 calc / shown | β = 0.999 calc / shown | Match |
|---|---|---|---|---|---|
| γ | 1.1547 / 1.15 | 2.2942 / 2.29 | 7.0888 / 7.09 | 22.366 / 22.4 | yes |
| K per proton | 145.2 MeV / 145 MeV | 1.214 GeV / 1.21 GeV | 5.713 GeV / 5.71 GeV | 20.05 GeV / 20 GeV | yes |
| Flux (cm⁻² s⁻¹) | 1.731×10¹⁰ / 1.7×10¹⁰ | 6.190×10¹⁰ / 6.2×10¹⁰ | 2.104×10¹¹ / 2.1×10¹¹ | 6.699×10¹¹ / 6.7×10¹¹ | yes |
| P/A (W/m²) | 4,025 / 4.0×10³ | 1.204×10⁵ / 1.2×10⁵ | 1.926×10⁶ / 1.9×10⁶ | 2.152×10⁷ / 2.2×10⁷ | yes |
| Power on front, A = 10 m² (W) | 4.03×10⁴ / 4.0×10⁴ | 1.20×10⁶ / 1.2×10⁶ | 1.93×10⁷ / 1.9×10⁷ | 2.15×10⁸ / 2.2×10⁸ | yes |
| Shield T (K) | 516 / 516 | 1,207 / 1,207 | 2,414 / 2,414 | 4,414 / 4,413 (table), 4,414 (readout) | yes |
| Dose, protons, 2 MeV floor (Gy/s) | 5.55 / 5.55 | 19.8 / 19.8 | 67.4 / 67.4 | 214.6 / 215 | yes |
| Dose, e⁻+He, page's floor model (Gy/s) | 14.1 / 14.1 | 50.4 / 50.4 | 171 / 171 | 545 / 545 | yes (same model) |
| Dose, e⁻+He, floor with Bethe electrons (Gy/s) | 23.7 | 50.6 | 168.8 | 555 | within 2% above 0.9c |
| Dose, protons, Bethe (Gy/s) | 15.5 (S = 5.57) | 21.1 (2.13) | 69.0 (2.05) | 242 (2.26) | floor is low at 0.5c and 0.999c, as labelled |
| Dose, e⁻+He, all Bethe (Gy/s) | 37.6 | 52.5 | 171.4 | 594.5 | see note A |
| Electron K | 79 keV | 0.661 MeV | 3.11 MeV | 10.9 MeV | n/a |
| Gas drag F/A (N/m²) | 5.011×10⁻⁵ / 5.0×10⁻⁵ | 6.409×10⁻⁴ / 6.4×10⁻⁴ | 7.404×10⁻³ / 7.4×10⁻³ | 0.07505 / 0.0751 | yes |
| CMB T ahead / behind (K) | 4.721 / 1.574; shown 4.72 / 1.57 | 11.88 / 0.6253; shown 11.9 / 0.625 | 38.45 / 0.1932; shown 38.4 / 0.193 | 121.9 / 0.06096; shown 122 / 0.0610 | yes |
| CMB Wien peak ahead | 613.8 µm / 614 µm | 243.9 µm / 244 µm | 75.37 µm / 75.4 µm | **23.78 µm / 23.8 µm** | yes (old text said 12 µm) |
| Body T, CMB only (K) | 2.988 / 2.99 | 4.382 / 4.38 | 7.788 / 7.79 | 13.85 / 13.8 | yes |
| CMB drag, sphere (N/m²) | 3.711×10⁻¹⁴ / 3.7×10⁻¹⁴ | 2.637×10⁻¹³ / 2.6×10⁻¹³ | 2.769×10⁻¹² / 2.8×10⁻¹² | 2.782×10⁻¹¹ / 2.8×10⁻¹¹ | yes |
| CMB drag, flat plate (N/m²) | 3.015×10⁻¹⁴ (0.8125×) | 2.511×10⁻¹³ (0.9525×) | 2.755×10⁻¹² (0.9950×) | 2.780×10⁻¹¹ (0.9995×) | matches the new sphere/plate note |
| Gas / CMB drag | 1.35×10⁹ / 1.4×10⁹ | 2.43×10⁹ / 2.4×10⁹ | 2.67×10⁹ / 2.7×10⁹ | 2.70×10⁹ / 2.7×10⁹ | yes |
| Kick factor γ(1+β²) | 1.443 / 1.44 | 4.152 / 4.15 | 14.04 / 14 | 44.69 / 44.7 | yes |
| Sun flyby at 1 AU: ship deflection (rad) | 9.871×10⁻⁸ / 9.9×10⁻⁸ | 4.411×10⁻⁸ / 4.4×10⁻⁸ | 3.988×10⁻⁸ / 4.0×10⁻⁸ | 3.952×10⁻⁸ / 4.0×10⁻⁸ | yes |
| Sun flyby at 1 AU: ship sideways Δv (m/s) | 14.80 / 14.8 | 11.90 / 11.9 | 11.84 / 11.8 | 11.84 / 11.8 | yes |
| Sun's recoil from a 10⁶ kg ship at 1 AU (m/s) | 8.6×10⁻²⁴ | 1.37×10⁻²³ | 4.22×10⁻²³ | 1.33×10⁻²² | not displayed |
| Distance for γ to halve (ly) | 5.47×10⁹ / 5.5×10⁹ | 2.76×10⁹ / 2.8×10⁹ | 8.92×10⁸ / 8.9×10⁸ | 2.83×10⁸ / 2.8×10⁸ | yes |
| Proper time at 1 g (yr) | 0.532 / 0.532 | 1.426 / 1.43 | 2.564 / 2.56 | 3.681 / 3.68 | yes |
| Kinetic energy, 10⁶ kg (J) | 1.39×10²² / 1.4×10²² | 1.16×10²³ / 1.2×10²³ | 5.47×10²³ / 5.5×10²³ | 1.92×10²⁴ / 1.9×10²⁴ | yes |

**Result:** every displayed number matches the independent CODATA 2022 calculation to the displayed precision. The page's slightly rounded constants (c = 2.998×10⁸, eV = 1.602×10⁻¹⁹) cause differences under 0.1%. There are no computational mismatches.

**Note A (model, not a bug).** Both dose columns are floors because they use minimum-ionizing stopping powers.
- At 0.99c the floor and the full Bethe result agree: 171 vs 171 Gy/s. That supports the new "roughly 100–200 Gy/s" text.
- At 0.5c, 145 MeV protons sit well above minimum ionization (5.6 MeV cm²/g), and 79 keV electrons stop within about 0.1 mm. A Bethe surface dose is about 38 Gy/s against the displayed 14 Gy/s.
- At 0.999c the relativistic rise lifts the protons to 2.26 MeV cm²/g, giving about 595 Gy/s against 545.

The page labels these as floors, and its note already says the 145 MeV protons "deposit more". If more accuracy is wanted, the JS could use a Bethe stopping power per speed. I did not make that change.

The 0.99c values also reproduce the audit's reference figures: γ = 7.08881, 5.713 GeV, 2.104×10¹¹ cm⁻² s⁻¹, 1.926×10⁶ W/m², 7.404×10⁻³ Pa, 67.4 Gy/s, 38.45 K and 0.193 K, and plate drag 2.755×10⁻¹² Pa.

Scripts (scratchpad, session only): calc.py, edits.py, render.js.
