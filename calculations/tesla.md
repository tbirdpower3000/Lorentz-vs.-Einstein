# Tesla, frequency and gravity: audit fixes and worked calculations

Page: "Tesla, frequency and gravity" (artifact cf0effe8-d63b-41b3-bc65-7936d0f2cc94, https://claude.ai/artifact/SZyMptZWhSUHi8K6nAxCRH)
Date: 2026-12-13. Base version 1797176823-8098, new live version **1797178368-e403** (label "Audit fixes Dec 13"). Read mode: owner (private).
Inputs: reports/Space physics work audit.md (items 16-19, the page-by-page caveat table, the canonical-values table) and research_notes/Space physics work audit/tesla.md.

## Fixes applied (old -> new)

| # | Where | Old | New |
|---|---|---|---|
| 1 | Header h1 | "Near Earth, gravity is measured as a gradient in frequency" | "Near Earth, gravity shows up as a gradient in clock frequency" |
| 2 | Header lede | "...gives the free-fall acceleration g exactly." | "...gives the free-fall acceleration g (to a part in 10⁹)." |
| 3 | Plain §1 | "no notes for it have ever been found" | "no manuscript, notes or equations for it have been published or reported from his papers" |
| 4 | Plain §2 (quote origin) | "It first shows up decades after his death." | "Its earliest known source is a much later web page by Ralph Bergstresser claiming a 1942 conversation; no record from Tesla's lifetime has been found, and no dated first appearance is known." |
| 5 | Plain §3 definitions (meaning of ν) | (none) | Added: both frequencies are each clock's rate as compared with one common reference clock (e.g. via light signals); each clock checked locally always reads ν₀. |
| 6 | Plain §4 (quantum caveat) | "Quantum physics shows that every object... behaves like a wave. So objects bend their path toward where clocks run slower" | "One way to picture it: every object... also behaves like a wave (a result of quantum physics)... The picture is optional, not required: the same result follows from the clock-rate map alone, with no quantum physics, because a free object follows the path along which its own clock ticks the most." |
| 7 | Plain §6 | "slow clocks and slow light, much like glass does. A medium model that does both matches every weak-gravity test so far. Whether one can also explain stronger effects, like the orbit of Mercury or gravitational waves..." | "slow clocks and shrink rulers by the same factor, which together slow light twice as much, like glass. ...matches the redshift, free-fall, light-bending and time-delay tests. Mercury's orbit is also a weak-gravity test, but it needs the next-order clock term to be exactly right as well (β = 1), and gravitational waves need the medium to have its own dynamics." |
| 8 | Technical bottom line | "so it must also change light speed (a refractive index)"; "no version of his gravity theory has ever been found" | "so it must also shrink rulers by the same factor, which together act like a refractive index for light"; "...has been published or reported" |
| 9 | Tesla table, 1891 row | Tagged "Primary", year "1891, AIEE lecture" | "Attributed to the 1891 AIEE lecture", note that it is not located in the 20 May 1891 text, tag **"Unverified attribution"** |
| 10 | Tesla table, new row | (none) | 1900 New York Herald, 30 Dec, "Nikola Tesla Shows How Men of Future May Become as Gods": matter is "merely whirling ether", refers to the Vedas (Interview) |
| 11 | "Man's Greatest Achievement" row | (no caveat) | Added: "c. 1907, printed 1930" dating is commonly repeated but not checked here |
| 12 | 1937 row (ether paraphrase) | could not be understood "without recognizing the existence of the ether" | "all attempts to explain the workings of the universe without recognizing the existence of the ether" are futile |
| 13 | "After 1943" row | "No manuscript, equation or derivation... has surfaced, in his papers or anywhere else." | None published or reported; OAP seizure Jan 1943; John G. Trump's assessment ("primarily of a speculative, philosophical, and somewhat promotional character"); papers to Belgrade 1952, Nikola Tesla Museum, no full public catalogue |
| 14 | Quote section | "written decades later... in keeping with his 1891 and 1907 writing" | "The page is undated and apparently much later... in keeping with his 1900 and later writing about the ether" (1891 dropped because now unverified) |
| 15 | Math section (meaning of ν) | (none) | Added: ν is a clock's frequency compared with a common reference clock, not its locally measured value (always ν₀) |
| 16 | Correction section, lead | "The conclusion is right, but the reason needs tightening, because both parts are the same size" | "The 10⁻⁹ figure is right for the space part of the metric (g_rr), and the conclusion is right. What needs tightening is the reason: the time and space parts are the same size, so the time part dominates only because of how it enters the motion" |
| 17 | Correction section | "The time part and the space part are each bent by 7 × 10⁻¹⁰." | "The time and space parts of the metric (h₀₀ and h_rr) are each perturbed by 2\|Φ\|/c² ≈ 1.39 × 10⁻⁹. Equivalently, clock rates and ruler lengths each change by \|Φ\|/c² ≈ 7 × 10⁻¹⁰." (v/c)² argument and 3 × 10⁻¹⁶ kept. |
| 18 | Light table row 1 | "Clock rate only, light speed unchanged" / 0.88″ / "Soldner 1801, Einstein 1911" | "Clock rate only (rulers unchanged): effective index n = 1 + GM/(rc²), PPN γ = 0" / 0.875″ / "Same number as Soldner 1801 (published ≈0.84″, from Newtonian particles, not a clock-rate medium) and Einstein 1911 (≈0.83″, from the equivalence principle alone); 0.875″ is the theoretical half value" |
| 19 | Light table rows 2-3 | (no PPN labels) | Added PPN γ = −1 (Nordström) and γ = 1 (GR / optical medium) |
| 20 | Under light table | (none) | "In every row, light speed measured locally with local clocks and rulers is always c. The rows differ only in the coordinate (far-away) light speed." |
| 21 | Lorentz-ether paragraph (ruler sign) | "slows clocks (factor 1 + Φ/c²) and slows light, or equivalently shrinks rulers (factor 1 − Φ/c²)" | "slows clocks by the factor 1 + Φ/c² and shrinks rulers by the same factor 1 + Φ/c² (= 1 − GM/rc²). Together these make the coordinate speed of light c(1 + 2Φ/c²), so... n = 1 − 2Φ/c²" |
| 22 | Lorentz-ether paragraph | "A Lorentz-type ether does this naturally, because Lorentz already had the medium change both clock rates and rod lengths for motion." | "A Lorentz-type ether can do this if it is assumed to change rods and clocks by the same factor near mass (PPN γ = 1), by analogy with what Lorentz assumed for motion; this has to be postulated, not derived." |
| 23 | Scorecard, Mercury row | "Mercury's perihelion (second order)" / "No" | "Mercury's perihelion (weak-field, first post-Newtonian; needs β = 1)" / "No (1/3 of observed)" |
| 24 | Text under scorecard | "With an index added it matches all weak-field tests." | "...matches the redshift, free-fall, light-bending and time-delay tests (PPN γ = 1). Mercury's perihelion is also a weak-field test, but it additionally needs β = 1." |
| 25 | Source 2 | Label "Man's Greatest Achievement, c. 1907, printed 1930" linked to the 1900 article | Link relabelled to its real target: "Nikola Tesla Shows How Men of Future May Become as Gods", New York Herald, 30 Dec 1900. "Man's Greatest Achievement" kept as text only, dating flagged unverified, no link |
| 26 | Sources | (none) | Added PBS "Tesla: Master of Lightning", Missing Papers (for the 1943 seizure and the Trump assessment) |

All 25 replacements went through in one atomic edit_version call. I re-read the live version and found every new string in place.

## Skipped or partial, and why

- **Link to the 1930 "Man's Greatest Achievement" text was not added.** I have no verified URL for it, and the audit could not confirm the c. 1907/1930 dating. The quote row stays tagged "Primary" with a dating caveat. Someone should check it against a 1930 printing.
- **The 1891 quote is kept, but downgraded** to "Unverified attribution" rather than deleted. The verified 1900 "whirling ether" line was added as a new row next to it.
- **Plain-language §6 still says "0.88 arc-seconds... 1.75, exactly double".** These are rounded plain-language figures; the technical table now gives 0.875″. Left unchanged.
- **Footer still says "CODATA 2018 constants".** h, c and g_n are exact and unchanged in CODATA 2022, and every page value agrees at the precision shown (see below), so I left it.
- **The canonical "n = 1 + 2GM/rc² is first-order only" note** from the cross-page table is mainly aimed at the flow chart and simulator. On this page, the light-table row already writes "n ≈". No extra note was added.

## Render check

Playwright (chromium.launch) at 1280 px and 390 px. The test used a condensed local copy of the live HTML: the head script, the KaTeX includes, the wave-drawing script, all 11 display equations and every edited table and sub/sup markup verbatim, with prose and CSS trimmed. The sandbox blocks cdnjs, so KaTeX 0.16.9 was served from a local npm copy. Results: 11/11 equations rendered, 0 KaTeX errors, 3/3 SVG wave paths drawn, stacked-table labels applied, **no console or page errors**. The only failed request was Google Fonts, which I aborted on purpose (the host is blocked here). At 390 px the pre-existing nowrap tag "Only if second-order terms are fixed (β = 1)" is wider than the screen. On the real page it sits inside a horizontally scrolling `.scroll` container.

## Worked calculations (Python/mpmath, 40 digits, CODATA 2022)

Constants: c = 299792458 m/s, h = 6.62607015e-34 J s (exact), G = 6.67430e-11, m_e = 9.1093837139e-31 kg, u = 1.66053906892e-27 kg, m(Cs-133) = 132.905451961 u (AME2020), g_n = 9.80665 m/s², GM_E = 3.986004418e14 m³/s², R_E = 6.371e6 m, GM_sun = 1.32712440041e20 m³/s², R_sun = 6.957e8 m. The script is in the session scratchpad (calc/calc.py).

| Quantity | Method | Computed | Page | Verdict |
|---|---|---|---|---|
| g from a = c² d(ln ν)/dr at Earth's surface (ν = Schwarzschild lapse, coordinate r) | numerical derivative | 9.82025 m/s² | "gives g (to a part in 10⁹)" | Match. Equals GM/R² to 1.39e-9 |
| Same, static-observer proper acceleration (proper-distance gradient) | ×√(1−2GM/rc²) | differs from GM/R² by 6.96e-10 | "a part in 10⁹" | Match |
| \|Φ\|/c² at surface | GM/(R c²) | 6.961e-10 | 6.96e-10 | Match |
| h₀₀, h_rr = 2\|Φ\|/c² | | 1.392e-9 | 1.39e-9 (new text) | Match |
| Clock shift per metre | g_n/c² | 1.0911e-16 (exact lapse at R_E: 1.0927e-16) | 1.09e-16 | Match |
| Clock shift per cm | | 1.0911e-18 | 1.09e-18 | Match |
| Pound–Rebka, 22.5 m | g_n h/c² | 2.4551e-15 (2.4585e-15 with GM/R²) | 2.46e-15 | Match |
| (v/c)² at 5 m/s | | 2.78e-16 | "about 3 × 10⁻¹⁶" | Match |
| Light bending, GR (PPN γ = 1) | (1+γ)/2 · 4GM/(R c²) | 1.7512″ | 1.75″ | Match |
| Light bending, clock-only (γ = 0) | half | 0.8756″ | 0.875″ (table), 0.88″ (plain text) | Match |
| Light bending, Nordström (γ = −1) | zero | 0″ | 0″ | Match |
| Compton frequency, electron | m_e c²/h | 1.2356e20 Hz | 1.236e20 Hz | Match |
| Compton frequency, Cs-133 | m_Cs c²/h | 2.9935e25 Hz | 2.993e25 Hz | Match |
| Cs Compton shift for 1 m | ν_C · g_n/c² | 3.266 GHz | ≈3.3 GHz | Match |
| Zitterbewegung frequency | 2 m_e c²/h | 2.4712e20 Hz | 2.47e20 Hz | Match |
| ħ/(2 m_e c) | | 1.9308e-13 m | 1.93e-13 m | Match |
| Mercury, clock-only medium | (2+2γ−β)/3 with γ = 0, β = 1 | 1/3 of GR | "No (1/3 of observed)" | Match |

**No mismatches.** All page numbers agree with the CODATA 2022 calculation at the precision the page shows. The change from CODATA 2018 to 2022 (m_e, u) moves nothing at four significant figures.
