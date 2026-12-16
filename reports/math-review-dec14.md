# Math review of all project pages (14 December 2026)

Scope: all 24 live pages (21 content pages, the simulator, the glossary and the data logger). Every equation, number and unit was recomputed by hand or by script, and numbers that appear on more than one page were compared. The 7 pages audited on 13 December were re-checked against that audit's canonical values.

**Result: the math is right almost everywhere. 13 statements on 10 pages were wrong or out of date, plus one nit. All are fixed on the live pages (versions labelled "Math review fixes Dec 14").** No page uses a formula past the point where real physics breaks it without already flagging that.

## Findings, most serious first

| # | Page | What was wrong | Fix applied | Check |
|---|---|---|---|---|
| 1 | Free-thinker research path | Called neutron-star redshift "0.842 vs 0.810" a live test window | 0.808 vs 0.810 at the same measured radius; the two differ only at third order, too small to test | Isotropic vs areal radius; the Tesla-frequency page already carried this correction |
| 2 | Competing theories (Medium card) | Same 0.842 vs 0.810 claim | Same fix | as above |
| 3 | Experiments (Cavendish) | G = 2π² dθr²/(MT²) is off by a factor of 2 | G = 4π² dθr²/(MT²), with a worked check | I = 2md², κ = 4π²I/T², θ = 2Fd/κ gives G = 4π²dθr²/(MT²); the page's own numbers then give 6.6×10⁻¹¹ |
| 4 | Big picture (Real contradictions) | "10¹¹³ J/m³ … mismatch about 10¹²⁰" did not divide out (10¹¹³ / 5×10⁻¹⁰ = 10¹²³) | 10¹¹¹ to 10¹¹³ J/m³, mismatch 10¹²⁰ to 10¹²³ | Research page: 2.9×10¹¹¹ gives 5.6×10¹²⁰; 4.6×10¹¹³ gives 8.8×10¹²² |
| 5 | Competing theories (Medium card) | Quadratic grain bound 2.9×10⁻²⁸ m disagreed with the grain page's lattice spacing | Lattice spacing below about 9.3×10⁻²⁸ m (ξ ≈ 2.7–2.9×10⁻²⁸ m) | ℓ = √12 ξ |
| 6 | Deriving the medium (Step 5a and the K4 row) | "ξ ≲ 10⁻²⁶ m" from 2009 data shown as the current bound | LHAASO 2024: ℓ < 9.3×10⁻²⁸ m (ξ < 2.7×10⁻²⁸ m), linked to the grain page | Grain page |
| 7 | Free-thinker research path | Quadratic grain row and number checks had no lattice factor | Added: cubic lattice spacing ≈ 9.3–9.9×10⁻²⁸ m | √12 × 2.9×10⁻²⁸ = 9.9×10⁻²⁸ |
| 8 | Seismograph | Weak overtakes EM "below 3.6×10⁻³ fm", which ignores the page's own (1 + r/λ) factor | About 7×10⁻³ fm (r ≈ 2.8 λ_W) | Solve (1+x)e⁻ˣ = 1/4.33 with λ_W = 2.455×10⁻³ fm: 6.9×10⁻³ fm |
| 9 | Big picture (proton mass) | Quark motion ~32%, gluons ~36% (preprint values) | 33% and 37% (published values; matches the Tesla-frequency page) | Yang et al., PRL 121, 212001 (2018) |
| 10 | High voltage (Tajmar) | "at least 5 orders of magnitude" under corona wind | At least 4 orders (about 16,000 times) under his 163 mN estimate | 0.163 N / 10 µN = 1.6×10⁴ |
| 11 | Cloud chamber | "1 per cm² per min … 8 to 10 per second" through a 30×30 cm plate | 0.66 to 1 per cm² per min, so 10 to 15 per second | 900 cm² × (0.66 to 1) / 60 s |
| 12 | Circle and square of c | "The last 6° of arc hold everything from 0.99c up" | 8° (90° − 81.9°) | arcsin 0.99 = 81.89° |
| 13 | Grain-size prediction | Proton dispersion missing c², and a units slip, (pℓ/ħc)² | −(A/12) c²ℓ²p⁴/ħ², and (pℓ/ħ)² | Units only; the 64,000 result was already right |
| nit | Big picture (phone gyro) | "about 100 times larger" | 25 to 250 times (0.1–1 °/s vs 0.0042 °/s) | |

## Left as they are (noted, not errors)

- The LHAASO quadratic limit appears as 6.9×10¹¹ GeV (research path, theories: the paper's 95% subluminal table value) and 7.3×10¹¹ GeV (Lagrangian, grain: 6×10⁻⁸ E_Pl from the abstract). Both are honest; they differ by 6%.
- α₂ is quoted as 2.4×10⁻⁷ (near-light), 4×10⁻⁷ (circle, solar spin) and 1.6–2×10⁻⁹ (modern Lorentzian, theories, pulsars). These come from different experiments, and each page names its source.

## Pages checked with no errors found

Flow chart, aether notes, modern Lorentzian, near-light, gravity medium, Tesla frequency, Alaska, Tesla disc pump, Bell tests, Lagrangian workbook, vacuum energy test, simulator text, glossary and data logger (including its cosⁿθ track-length estimator), plus every other number on the 10 corrected pages.

## Repo

Corrected snapshots of the 10 pages are in the pull request from branch `claude/project-thread-jlq1nt`. The experiments copy is stripped of personal sections as before.
