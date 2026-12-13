# Gravity as a medium: audit fixes and worked calculations (13 Dec 2026)

Artifact: ee31d1d8-0d0a-404a-9331-157f42495890 ("Gravity as a medium").
Before: version 1797176081-b8f4. After: **version 1797178690-98fe**, label "Audit fixes Dec 13". Read mode: owner (not shared).
Inputs: `reports/Space physics work audit.md` and `research_notes/Space physics work audit/gravity_medium.md`.
Method: 31 exact-text replacements were applied to a local copy of the page and tested in headless Chromium (Playwright), with KaTeX served from a local copy because the sandbox blocks the CDN. The identical edit list was then sent with edit_version. The live page was re-read afterwards: 434 lines, with the changed JS present and the same line structure as the tested copy.
Calculation script: `reports/calcs/gravity_medium_calcs.py` (Python with mpmath at 40 digits).

## 1. Fixes applied (old → new)

| # | Where | Old | New |
|---|---|---|---|
| 1 | Lede | "passes every weak-field test of gravity except two: frame dragging and the shape of gravitational waves … GR's equations written on a flat background, which is the Lorentzian picture." | Matches GR's γ, β, so passes the static weak-field tests (redshift, bending, Shapiro, perihelion, geodetic). With no g₀ᵢ it fails frame dragging **and every preferred-frame test (α₁ = −8 vs \|α₁\| ≲ 10⁻⁴; Watt & Misner 1999)**, and its waves are scalar. Flow + shear gives GR in flat-space (field-theory) form, whose background "has no preferred rest frame and cannot be observed, so it supports a flat-space reading of gravity, not a detectable aether frame." |
| 2 | Clock calculator intro | GR rate √(1−2GM/rc²−v²/c²); "agree to better than a part in 10¹⁸ anywhere in the solar system"; "38 µs/day" | GR rate √(1−2GM/Rc²)·√(1−v²/c²) with R = r(1+GM/2rc²)². The calculator converts r so both models describe the same clock. In matched coordinates the difference is u³/12: 8×10⁻¹⁹ (Sun), ~10⁻¹² (white dwarf), 4×10⁻⁴ (neutron star). GPS ≈38.5 µs/day (45.7, −7.2). |
| 3 | Clock calculator note | "Earth's rotation adds about −0.1 µs/day … matters only near neutron stars" | Speeds are local static-observer speeds. 465 m/s adds **+0.10 µs/day** at fixed r; the geoid bulge cancels most of it; geoid value ≈ **38.57 µs/day** (design 4.465×10⁻¹⁰ ≈ 38.6). Feeding the same r into both formulas would create a spurious u² offset (0.39 µs/day at the Sun's surface): a coordinate offset, not physics. |
| 4 | Calculator JS (behaviour) | GR branch `0.5*log1p(-2u-v²/c²)` with the same r as the medium (coordinate mismatch); "Model difference" = \|dTotM − dTotG\| | GR branch uses the isotropic-radius form ln[(1−u/2)/(1+u/2)] + ½ln(1−v²/c²), which is exactly √(1−2GM/Rc²) at R = r(1+u/2)². The model difference is computed without cancellation from the series u³/12 + u⁵/80 + u⁷/448 for u < 10⁻³, and labelled "(matched coordinates)". The GR readout label now gives the conversion. Mass inputs are rounded to 7 significant figures for display. |
| 5 | Scorecard title | "six models against seven tests" (the table had 8 test columns) | "six models against **nine** tests" (an α₁ column was added) |
| 6 | Scorecard intro | γ, β only | Adds α₁: no g₀ᵢ ⇒ α₁ = −4(1+γ); frame dragging ∝ ½(1+γ+α₁/4) = 0 for a still medium |
| 7 | Scorecard JS (behaviour) | No preferred-frame column | New "Preferred frame α₁" column. Observed: \|α₁\| ≲ 10⁻⁴. Values: Newton "— (not a metric theory)"; Nordström 0 (pass, since γ = −1 makes α₁ = 0); linear and self-coupled media **−8 (fail)**; spin-2 and GR 0 (pass). |
| 8 | Scorecard JS: deflection band | `near(fl,3e-4)` | `near(fl,6e-5)` (VLBI 1σ on (1+γ)/2). No verdict changes. |
| 9 | Scorecard JS: constants | G = 6.674e−11, M☉ = 1.98892e30 (G·M☉ 2.1×10⁻⁴ high), M⊕ = 5.9722e24 | GMS = 1.32712440018e20 and GME = 3.986004418e14 used directly; G = 6.6743e−11; MS = GMS/G, ME = GME/G. Perihelion now 42.98″ (was 42.99″). |
| 10 | Scorecard footnote | — | Adds the α₁ sources (LLR (−7±9)×10⁻⁵; pulsars \|α₁\| ≲ 4×10⁻⁵), the deflection band, a note on why redshift is green for every model, and the GM values |
| 11 | Step 2 | "η < about 10⁻¹⁵ (MICROSCOPE 2022)" | "\|η\| ≲ 3×10⁻¹⁵ (MICROSCOPE final result, 2022)" |
| 12 | Step 3 equation | ∇² ln K = (8πG/c²)ρ | **∇² ln K = −(8πG/c²)ρ** ⇒ K = e^{2GM/rc²} |
| 13 | Step 3 framing | "self-coupling, the same idea as Feynman's" | "chosen so that its vacuum solution is ln K = 2GM/rc² (Puthoff's choice…)" plus a caution: the standard self-coupled scalar (Freund–Nambu; Deser–Halpern 1970) gives Nordström (γ = −1); γ = 1 comes from ε, μ ∝ K, and β = 1 from the exponential choice. The line is noted as a simplification of Puthoff's full equation. |
| 14 | Step 4 | Frame dragging and waves only; "radiate as monopoles and dipoles" | Adds α₁ = −8 vs \|α₁\| ≲ 10⁻⁴ and the Watt & Misner "will necessarily fail" quote. Adds Ibison (2003): PV binaries radiate 2/3 of GR's power, vs Hulse–Taylor 0.9983 ± 0.0016. "Flow plus shear" is labelled a heuristic. The spin-2 background is unobservable, so no detectable rest frame. |
| 15 | 0.7 µas card | "0.7 µas … Checked with the ray tracer above … within reach of proposed laser missions" | "0.73 µas"; b is the invariant impact parameter; GR's own second-order term is 10.95 µas; "Computed by numerical quadrature (the canvas tracer … far too coarse)"; "LATOR-class laser mission (proposed, not funded)" |
| 16 | Shadow card | "EHT's M87* ring is measured to roughly 10%, so this is close to testable" | M87* ~17%; Sgr A* ~10% (δ = −0.04 +0.09/−0.10 Keck, −0.08 ± 0.09 VLTI); **+4.6% not yet excluded**; ~2% VLBI would test it; adds a non-rotating caveat |
| 17 | No-horizon card | "no Hawking-style absorption … ringdowns match … 10–20% level" | "no one-way absorbing surface". Early ringdown could look Kerr-like, with late echoes expected. **GW250114**: quadrupolar frequency within a few %, overtone tens of %. No horizonless exponential-metric merger has been computed. |
| 18 | Prior art | One "Yilmaz; Puthoff" row | Split into separate Yilmaz and Puthoff rows. Yilmaz cites **Misner 1995** ("Yilmaz cancels Newton"; disputed by Yilmaz's group). Puthoff cites **Puthoff's own "not addressed"** and **Ibison 2003** (2/3 power, excluded). New **Watt & Misner 1999** row (no g₀ᵢ, α₁ = −8). New **Rosen bimetric** row (dipole radiation, excluded by binary pulsars, Will & Eardley 1977). The table goes from 9 to 12 rows. |
| 19 | Prior art: Feynman–Deser row | "…the same issue as LET's hidden frame" | "supports a flat-space reading of GR (as LET reads special relativity) but supplies no detectable rest frame" |
| 20 | Open problems | "Both are testable." / aether-frame item | The no-horizon option is not yet decided by EHT or LVK data. A moving-medium version must bring α₁ from −8 to below ~10⁻⁴ (Einstein-aether and khronometric theories are named). |
| 21 | Footer units | "G = 6.674×10⁻¹¹" | "G = 6.6743×10⁻¹¹ (CODATA 2018) … masses set from GM☉ and GM⊕" |

## 2. Skipped or partial items, and why

- **Shapiro pass band** was not tightened to the Cassini 1σ (~1.2×10⁻⁵ on (1+γ)/2). The audit flagged only the deflection band, and the change would not alter any verdict.
- **Nordström geodetic shows −2,201 mas/yr** (factor (1+2γ)/3 = −1/3). This is left as is: it follows the page's PPN formula, and the cell is red either way.
- **No α₂ bound** was added. Only α₁ was audited and sourced; the α₂ numbers would be from memory.
- **Meta search description** (`claude:search`) was not edited. It is not visible text and contains no wrong claim.
- **Cross-page items** (first-order index, the GPS canonical figure on other pages) were not touched, because the rules say not to edit other artifacts.
- The calculator has no separate readout of the GR circumference radius R. The conversion is stated in the label and the note instead, to keep the 2×4 readout grid.

## 3. Rendering check (Playwright, Chromium headless)

- Console errors: **none**, with KaTeX served locally. Without that, the only errors are the CDN being blocked by the sandbox proxy (3 × ERR_TUNNEL_CONNECTION_FAILED). KaTeX: 73 formulas rendered, 0 `.katex-error`.
- All 5 clock presets and the GPS preset with v₁ = 465.1 m/s were exercised (values in the table below).
- Scorecard: 11 columns, 7 rows. The Mercury input was changed to a = 1 AU and the table recomputed (GR 4.007″).
- All 4 ray-lab models were clicked. The readouts were unchanged from before: the exponential photon sphere is at 2 with shadow 5.437; GR is at 1.866 with shadow 5.196.
- Prior-art table: 12 rows.

## 4. Independent calculations vs displayed values

Constants: GM☉ = 1.32712440018×10²⁰, GM⊕ = 3.986004418×10¹⁴ m³/s², c exact, R☉ = 6.957×10⁸ m, 1 day = 86400 s.

| Quantity | Independent (Python) | Displayed on page (after fixes) | Match |
|---|---|---|---|
| GPS gravity part (6371 km → 26561.75 km) | +45.719 µs/day | 45.72 µs | ✓ |
| GPS speed part (v = 3873.8 m/s) | −7.213 µs/day | −7.213 µs | ✓ |
| GPS net, medium / GR (matched) | 38.506 / 38.506 | 38.51 / 38.51 | ✓ |
| GPS model difference | ≈2×10⁻¹⁸ µs/day ((u₁³−u₂³)/12) | 2.4×10⁻¹⁸ µs | ✓ |
| GPS with ground speed 465.1 m/s | 38.610 (+0.104) | 38.61 | ✓ (the sign fix is confirmed) |
| GPS, geoid-referenced (W₀ = 62,636,856 m²/s²) | 60.215 − 21.639 = 38.575; design 4.465×10⁻¹⁰ = 38.58 | text "≈38.57", "≈38.6" | ✓ |
| Pound–Rebka gh/c² (22.5 m) | 2.4585×10⁻¹⁵ (2.124×10⁻⁴ µs/day) | scorecard 2.46×10⁻¹⁵; calculator 2.124×10⁻⁴ µs | ✓ |
| Mercury, Nordström (γ = −1, β = ½) | −7.163″/century | −7.163″ | ✓ |
| Mercury, linear K = 1+2u (β = 2) | 28.654″ | 28.65″ (text 28.7″) | ✓ |
| Mercury, exponential (γ = β = 1) | 42.981″ | 42.98″ | ✓ (was 42.99″ before the GM fix) |
| Mercury, GR | 42.981″ | 42.98″ | ✓ |
| Solar-limb deflection, 1st order (both) | 1.7512″ | 1.751″ | ✓ |
| 2nd-order coefficient, exponential | 4.000015π at b = 10⁶M (→ 4π) | 4π(M/b)² | ✓ |
| 2nd-order coefficient, GR | 3.750014π (→ 15π/4) | (15π/4)(M/b)² | ✓ |
| 2nd-order term at the limb: exponential / GR | 11.677 / 10.947 µas | GR "10.95 µas" | ✓ |
| Exponential − GR, 2nd order | 0.730 µas | "0.73 µas" | ✓ |
| Sgr A* shadow, EHT nominal M = 4.0×10⁶ M☉, D = 8.15 kpc (θ_g = 4.844 µas) | GR 50.35 µas; exponential 52.67 µas | not displayed in µas; ratio 2e/3√3 shown as +4.6% | ✓ (ratio 1.0463) |
| Sgr A* shadow, Keck prior (3.951×10⁶, 7.953 kpc) | GR 50.96; exponential 53.32 µas | — | n/a |
| Sgr A* shadow, VLTI prior (4.297×10⁶, 8.277 kpc) | GR 53.25; exponential 55.72 µas | — | n/a |
| Model difference, Sun surface, matched | Δln rate = 7.968×10⁻¹⁹ (= u³/12) → 6.9×10⁻⁸ µs/day | 6.9×10⁻⁸ µs | ✓ (old page showed 0.389, the unmatched u² artifact) |
| Model difference, Sirius B, matched | 1.421×10⁻¹² → 0.123 µs/day | 0.12 µs | ✓ (old: 5,724 µs) |
| Model difference, neutron star 1.4 M☉ / 12 km, matched | Δln = 4.280×10⁻⁴ (u³/12 = 4.261×10⁻⁴) → 4.39×10⁷ µs/day ≈ 44 s/day | 4.4×10⁷ µs | ✓ |
| Shapiro round trip (1.6 R☉, 7.4 AU) | 259.86 µs | 260 µs | ✓ |
| GP-B geodetic / frame drag (circular-orbit formula) | 6604.5 / 40.82 mas/yr | 6,604 / 40.8 | ✓ |
| α₁ for a static medium, γ = 1 | −4(1+γ) = −8 | −8 (red) | ✓ |

**Mismatches: none** after the fixes. The two mismatches before the fixes (the model-difference readout and the 42.99″ perihelion) are resolved.

## 5. Fairness note

The page still credits the exponential medium with everything it earns: γ = β = 1, all static weak-field tests, an exact Mercury value, and a +4.6% shadow that is not yet excluded and could be tested. The new text adds only the documented failures (α₁, frame dragging, PV's 2/3 radiation) and the Feynman–Deser framing correction. It keeps the legitimate point that spin-2 gravity on flat space is a valid flat-space reading of GR.
