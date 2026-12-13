# Flow chart: audit fixes and worked calculations

Page: "Derivatives and limits flow chart" (artifact c97d4b8d-8c46-4447-af95-24bdba72dfc5)
Base version 1797175123-ade2 → new version **1797178393-d922** (label "Audit fixes Dec 13"), 13 December 2026.
Inputs: `/mnt/project-files/reports/Space physics work audit.md` (flow chart rows, cross-page canonical table, alignment items) and `/home/claude/research_notes/Space physics work audit/flow_chart.md`.

## Fixes applied (37 replacements, one atomic edit_version call)

| # | Section | Old | New |
|---|---|---|---|
| 1 | Relativity reality check | "Classical error is about v²/2c²" | "The classical momentum is off by about v²/2c²" |
| 2 | Momentum reality check | "about 0.999999991c (γ ≈ 7,000 at the LHC). Each extra bit of speed costs more momentum and energy, exactly as γ³ predicts." | "The LHC pushes protons to about 0.9999999905c (γ ≈ 7,250 for 6.8 TeV beams). Machine design built on p = γm₀v works at γ ≈ 7,000: speed saturates just below c while momentum and energy keep rising, as relativistic kinematics predicts. Accelerators measure momentum and energy, not dp/dv directly." |
| 3 | γ³ table (JS) | 0.9c: 12.08 | 12.07 (γ³ = 12.0745) |
| 4 | Density reality check | "Squeeze harder and the mass collapses into a black hole" | "...if the total mass exceeds the neutron-star maximum (about 2 to 3 solar masses), it collapses to a black hole... A small mass cannot be crushed this way by its own gravity." |
| 5 | Density relativity note | rest-mass density γρ only | Added: mass-energy density goes as γ²ρ (row A's formula with P = 0); σ grows by γ only for in-plane motion |
| 6 | Sheet physics flag | "Only k = 1 matches stretching a real sheet of fixed mass" | "...made of incompressible material (real solids gain a little volume under tension, so effectively k is slightly below 1)" |
| 7 | Sheet physics flag | "about 0.1 to 0.3 nm" | "about 0.1 to 0.35 nm" |
| 8 | Surface density reality check | graphene as universal floor; "before it tears into separate atoms" | "A single atomic layer sets a floor for each material. For a graphene sheet ... the limit is σ ≈ 7.7 × 10⁻⁷ kg/m² ... as a continuous sheet. Other materials have their own monolayer floor, and sparse nets or meshes can go lower." |
| 9 | Pressure limit box | "the order does not matter here" | "For the a-derivative, limit and derivative can be swapped..." |
| 10 | Pressure reality check | "Coasting sheet: nothing touches it ... P = 0" | "Coasting sheet in vacuum: ... In air, ambient pressure (about 10⁵ Pa) presses on both faces: the net push is zero, but P is not." |
| 11 | Pressure relativity note | F = γ³m₀a | added "with a = dv/dt the coordinate acceleration in the frame where v is measured" |
| 12 | "Four ways" lead | "They fit a Lorentz-aether reading: space as a medium (rows A and B)..." | "Rows B and D are medium-style pictures compatible with a Lorentz-aether reading ... Rows A and C describe a 'substance' of space ... that is itself Lorentz-invariant and has no preferred frame, so they cannot supply the rest frame a Lorentz aether needs." |
| 13 | Row A tag | "Measured, not explained" | "Inferred, not explained" |
| 14 | Row A reality check | "Measured: ... 5.9 × 10⁻²⁷ kg/m³ (about 3 hydrogen atoms) ... Planck 2018 gives w = −1.03 ± 0.03" | "Inferred (in ΛCDM): ... 5.8 × 10⁻²⁷ kg/m³ (about 3.5 hydrogen atoms) ... Planck 2018 combined with supernova and BAO data gives w = −1.03 ± 0.03 (assuming constant w)" |
| 15 | Row A open | "about 10¹²⁰"; "would make the medium detectable after all" | "roughly 10¹²⁰ (60 to 120 orders depending on cutoff)"; DESI "2.8 to 4.2σ, below 5σ"; "would give the dark-energy component its own rest frame (the cosmic frame), though not a violation of local Lorentz symmetry" |
| 16 | Row B formula note | "(weak field). Exact form:" | Canonical wording: first-order (weak-field) index only; r is the isotropic radius; half the coefficient from time curvature, half from space curvature (PPN γ = 1); clock-only medium gives 1 + GM/rc² and half the bending; linear form taken literally at second order gives β = 2 and wrong Mercury precession; "Exact isotropic form:" |
| 17 | Row B limit | "would give only n = 2 at r = r_s" | "(isotropic) coordinates ... gives n = 2 against the exact 2.60" |
| 18 | Row B reality check | "Cassini spacecraft (2003) matched to about 2 parts in 10⁵" | "(2002 solar conjunction, published 2003) matched GR to about 2 parts in 10⁵ (γ − 1 = (2.1 ± 2.3) × 10⁻⁵)"; flag adds: static/stationary fields only, coordinate-dependent, non-dispersive |
| 19 | Row C formula | "with about one per Planck 4-volume" | "usually assumed to be about one per Planck 4-volume ... (the scale is a free parameter of the theory)" |
| 20 | Row C reality check | "Prediction that came true ... Sorkin predicted this order of magnitude" | "Heuristic anticipation ... Sorkin estimated that Λ should fluctuate with magnitude about 1/√N ... The sign and the detailed dynamics are not predicted; current 'everpresent Λ' models fit supernova data in rare realisations but struggle with the CMB." |
| 21 | Row C open | GRB limits do not rule it out | Added "(Lorentz-invariant in every realisation)" and "The price is fundamental non-locality, and causal-set effects such as momentum 'swerves' have their own constraints." |
| 22 | Row D derivative note | "...the medium's own equation" | added "which is itself Lorentz-invariant with c_s as the invariant speed" |
| 23 | Row D reality check | "obey this equation exactly. Laub et al. (1995) imaged them contracting by γ" | "obey a perturbed sine-Gordon equation (with small damping and bias-current terms) to good approximation. Laub et al. (1995) imaged the fluxon–antifluxon collision region, which shrank as γ predicts" |
| 24 | Row D floor | Lorentz/Bell case | added "This shows contraction can arise dynamically. It is an analogy, not evidence that space is such a medium." |
| 25 | Graph 3 caption | "the thinnest a real sheet can be" | "the one-atom-thick floor for a carbon sheet (other materials have their own floor)" |
| 26 | Stress test, GR assumptions | "a smooth, curved surface" | "a smooth, curved four-dimensional manifold (spacetime geometry)" |
| 27 | Confirmed list | (no caveat) | Added "Fairness note: These confirm Lorentz symmetry. They do not distinguish SR from an empirically equivalent Lorentz ether theory." |
| 28 | Summary row density | "then black-hole collapse" | "above ~2–3 solar masses, black-hole collapse" |
| 29 | Summary row surface | "(graphene ≈ 0.77 mg/m²)" | "(graphene floor ≈ 0.77 mg/m²; other materials differ)" |
| 30 | Summary row vacuum | "w = −1.03 ± 0.03 measured" | "w = −1.03 ± 0.03 (Planck + SNe + BAO)" |
| 31 | Summary row optical | "Optical space n = 1 + 2GM/rc²" | "... (first order)" |
| 32 | Summary row causal set | "Λ ~ 10⁻¹²² predicted" | "Λ ~ 10⁻¹²² order anticipated (heuristic)" |
| 33 | Summary row kink | "Seen in Josephson fluxons" | "... (perturbed sine-Gordon)" |
| 34 | Summary row pressure | "All → 0, order of limits irrelevant"; "Coasting sheet has P = 0 exactly" | "All → 0; limit and ∂/∂a can be swapped"; "Coasting sheet in vacuum has P = 0 exactly" |
| 35 | Confirmed: clocks | "Moving clocks run slow: ..."; Hafele–Keating "as predicted" | "Observed: fast-moving clocks show the dilation γ predicts..."; "...to about 10% precision" |
| 36 | Confirmed: GPS | "+38 µs/day (+45.9 from weaker gravity, −7.2 from speed), or positions drift by kilometres" | Canonical: "Observed: ... run fast by ≈38.5–38.6 µs a day ... GR predicts +45.7 (gravitational potential) and −7.2 (orbital speed); the 38.5 figure assumes a static clock at Earth's mean radius, and the GPS design value, referenced to the rotating geoid, is 4.465 × 10⁻¹⁰ ≈ 38.6 µs a day. The clocks are pre-adjusted; uncorrected, range errors would grow by about 10 km a day." |
| 37 | Confirmed: Mercury; Open: Hubble; footer | "exactly GR's value"; "disagree by about 8%"; "Version 1" | "matching GR's 43″ within the measurement error"; "by up to about 8% (about 5σ for the Cepheid distance ladder); some newer distance-ladder analyses find a smaller gap"; footer notes Version 2 with audit fixes |

"Relativity causes" wording: none remained; the GPS and clock items now read "Observed X; GR predicts Y".

## Audit items deliberately skipped

- Nuclear density "about 2 × 10¹⁷" (graph line 2.3 × 10¹⁷) vs computed 2.7 × 10¹⁷: audit rated it ACCEPTABLE as order of magnitude (footer allows); left.
- Graphene 7.7 × 10⁻⁷ vs computed 7.6 × 10⁻⁷ kg/m²: audit ACCEPTABLE (widely quoted 0.77 mg/m²); left.
- Row C wording nit ("fluctuation in N shows up as a fluctuation in Λ" vs "Λ is conjugate to 4-volume"): audit called it acceptable as a summary; left.
- E = mc² "1 part in a million", LIGO 2015, one-way speed convention, "no adjustable parameters": audit found correct/fair; unchanged.
- Light bending "1.75″": correct (1.7512″ with IAU nominal R☉; audit's 1.7516″ used a slightly smaller radius); unchanged.

## Render check

Live HTML (sha256 682e4686…) saved via read_file and rendered headless with Playwright/Chromium. The cdnjs KaTeX host is blocked in this sandbox, so KaTeX 0.16.9 (same version) was served locally for those URLs and Google Fonts stubbed. Result: 85 KaTeX elements, 0 KaTeX errors, 0 console errors, 0 uncaught exceptions; 7 confirmed-list items, 8 summary rows, 10 graph paths; γ³ table shows 1.015 / 1.54 / 12.07 / 356.2.

## Worked calculations (Python, CODATA 2022: c, G, ħ, mₑ, mₚ, mₙ, u; GM☉ = 1.32712440041e20, R☉ = 6.957e8 m; GM⊕ = 3.986004418e14; H₀ = 67.4, Ω_Λ = 0.685)

| # | Example | Independent result | Page states / displays | Verdict |
|---|---|---|---|---|
| 1 | Electron at 0.9c | γ = 2.29416, γ³ = 12.0745; p = γmₑv = 5.639 × 10⁻²² kg·m/s; dp/dv = γ³mₑ = 1.100 × 10⁻²⁹ kg | γ 2.294, γ³ 12.08 (old) → 12.07 (new) | Match (old value was a rounding slip, fixed) |
| 1b | γ table 0.1c / 0.5c / 0.99c | 1.00504/1.01519; 1.15470/1.53960; 7.08881/356.222 | 1.005/1.015; 1.155/1.540; 7.089/356.2 | Match |
| 1c | Car at 30 m/s; 0.1c | v²/2c² = 5.007 × 10⁻¹⁵; γ − 1 = 0.504%; γ³ − 1 = 1.52% | 5 × 10⁻¹⁵; 0.5%; "about 1.5%" | Match |
| 1d | Graph readout at default (v = 0.746c, m₀ = 1 kg) | γ³m₀ = 3.390 kg | renders "3.39" | Match |
| 2 | LHC proton, 6.8 TeV | γ = E/mₚc² = 7247.4; 1 − β = 9.52 × 10⁻⁹ (β = 0.9999999905); p = 6800.0 GeV/c; γ³ = 3.81 × 10¹¹, dp/dv = 6.37 × 10⁻¹⁶ kg | γ ≈ 7,250; 0.9999999905c | Match (old "0.999999991c / γ ≈ 7,000" was rounding; updated) |
| 3 | Block, ρ₀ = 1000 kg/m³, moving at 0.99c | rest-mass density γρ₀ = 7,089 kg/m³; mass-energy density γ²ρ₀ = 50,251 kg/m³ | formulas γρ and (new) γ²ρ | Match (formulas; page gives no number) |
| 4 | Light bending at solar limb from n = 1 + 2GM/rc² | n − 1 at limb = 4.245 × 10⁻⁶; α = 4GM/(R☉c²) = 1.7512″; clock-only index gives 0.8756″ | 1.75″; "half the bending" | Match |
| 5 | ρ_Λ and vacuum pressure | ρ_crit = 8.533 × 10⁻²⁷; ρ_Λ = 5.845 × 10⁻²⁷ kg/m³ = 3.49 H atoms/m³; P = −5.253 × 10⁻¹⁰ Pa | 5.8 × 10⁻²⁷ (was 5.9), 3.5 H atoms (was 3), −5.3 × 10⁻¹⁰ Pa | Match after fix |
| 5b | Λ in Planck units vs Sorkin | Λℓ_P² = 2.85 × 10⁻¹²²; age = 8.07 × 10⁶⁰ t_P; N = 10²⁴³·⁶; 1/√N = 1.54 × 10⁻¹²² | 2.9 × 10⁻¹²²; 10⁶¹; 10²⁴⁴; ~10⁻¹²² | Match |
| 6 | GPS clock offset (r⊕ = 6371 km, a = 26,561.75 km) | gravity +45.72, velocity −7.21, net +38.51 µs/day; geoid design 4.465 × 10⁻¹⁰ = 38.58 µs/day; 38.5 µs × c = 11.5 km/day | +45.7, −7.2, ≈38.5–38.6, ~10 km/day | Match (old +45.9 replaced with canonical 45.7) |

No mismatches remain in the published version.
