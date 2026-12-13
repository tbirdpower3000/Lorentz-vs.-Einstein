# Space physics simulator: audit fixes and worked calculations

Artifact: slug 0dee556a-054e-473d-af79-51f2a505a7e6. Before: version 1797176157-2ad9. After: **version 1797178606-7e96**, labelled "Audit fixes Dec 13".
Disk copy: /mnt/project-files/simulator/index.html, now 54,648 bytes and 448 lines.

**Disk and live match.** Before the edit, the disk copy and the live page had the same sha256 (59efadc3…cd1ca). After publishing, the live index.html has sha256 44005ea2…cbeaf, which is the disk file's sha256. I published the disk file itself, through a scratch copy, so the two cannot differ.

How I tested: I loaded this exact file headlessly with Playwright and Chromium. Every tab ran (#kinematics, #sheet, #interferometers, #disk-spin, #medium, #gravity) at v = 0, 0.5c, 0.9c, 0.99c and 0.999c. I clicked every preset button on every tab, ran all seven sheet derivatives at k = 1, 1.5 and 2, switched the helium toggle on, and tried the neutron-star disk at 716 Hz and at 1000 Hz. **There were 0 console errors and 0 page errors.** `node --check` also passes on the page script.
Scripts and output are in /tmp/claude-0/-home-claude/069ef5b7-669e-5b5f-81e1-50b692041bb6/scratchpad/fix/: apply.py (43 exact, count-checked replacements), test.js, out_new.txt and calc.py.

## Fixes applied (old → new)

| # | Tab | Old | New (code change in bold) |
|---|---|---|---|
| 1 | Gravity | "Pound–Rebka (1960 …) within 1%" | "Pound–Rebka (1960 …) to about 10%; Pound–Snider (1965) to about 1%". Adds Galileo 5/6 (2018, about 2.5×10⁻⁵) after GP-A |
| 2 | Sheet | Caption: "left side falls because truncation ∝ h; right side rises because round-off ∝ ε/h" | "Left (tiny h): round-off ∝ ε/h falls as h grows. Right (large h): truncation ∝ h rises. Minimum near h ≈ √ε ≈ 10⁻⁸" |
| 3 | Interferometers | "GPS corrects about 207 ns per one-way equatorial trip" | Flag explains 2AΩ/c² ≈ 207 ns for one eastward circuit (Ashby) and 4AΩ/c² ≈ 415 ns for east − west. **Sagnac row renamed "between the two directions (east − west)"; new row "One circuit with the rotation, vs non-rotating frame" = 2AΩN/c²; big tile labelled "east − west"** |
| 4 | Medium | Local Bubble preset n = 0.05 | **n = 0.005** |
| 5 | Kinematics | `const err=2*g1/(b*b)-1;` (NaN at v = 0) | **`const err=b>0?2*g1/(b*b)-1:0;`**. The flag now reads "0 %" at v = 0. **The "KE ratio 1 + 0" tile shows ¾β² when β < 10⁻⁴** |
| 6 | Gravity | "Light bending, grazing at r: 4GM/(rc²)" | Label "(weak-field)", formula "weak-field only". **Shows "weak-field formula not valid here" when GM/rc² > 0.1** |
| 7 | Gravity | "GPS check: +38.5 µs/day" on every preset | **Shown only when M, R and r match the GPS preset (`isGPS`)**. Otherwise "× 86 400 s" |
| 8 | Gravity | (no geoid note) | GPS check text: "static ground clock at mean radius; the GPS design value referenced to the rotating geoid is 4.4647×10⁻¹⁰ ≈ 38.57 µs/day, Ashby" |
| 9 | Kinematics | "floor near 10⁻⁸ relative" | "near √ε ≈ 10⁻⁸ at low speed; near c it rises roughly ∝ γ (about 10⁻⁶ at 0.999c)". **New live line: estimated floor max(2√(1.5γ²β²ε), ε) and the best forward-row error** (e.g. 0.99c: estimated 2.5×10⁻⁷, best 3.2×10⁻⁷) |
| 10 | Kinematics | "v + h can pass c and the difference quotient stops existing, which is the speed limit showing up inside the derivative" | "a forward step v + h can leave the domain v < c; use a backward step or h < c − v … The derivative γ³m itself exists for every v < c." **New backward-difference error column in the h-limit table. Rows outside the domain read "outside domain". The flag is a warning only when the 10⁻² step leaves the domain** |
| 11 | Disk | Born rigidity "because no signal crosses it faster than sound" | "no body can be spun up from rest while staying Born-rigid at all, even with signals at c (Herglotz–Noether theorem). Real materials are worse still: stress travels at sound speed". Adds a note that a bonded rim would be under tension |
| 12 | Disk | NS shedding at Newtonian √(GM/R), β ≈ 0.42 | **Computes f_max = 1045·√1.4·(10 km/R)^1.5 Hz = 940.6 Hz, rim β ≈ 0.24 (Lattimer & Prakash 2004). The flag turns red when f > f_max.** It still shows the Newtonian value, labelled as an overestimate |
| 13 | Medium | "CMB rest frame is the natural candidate for a preferred (ether) frame" | "a natural cosmological reference frame (the frame in which the CMB dipole vanishes); local experiments show no physics that singles it out" |
| 14 | Gravity | Lead "slower clocks and slower coordinate light go together"; flag "medium reading (n) and curved-metric reading give the same numbers" | Lead says clocks go as ≈ n^(−1/2), not 1/n, and the scalar index works only for static fields. Flag: "For static fields n reproduces light propagation exactly; clock rates follow from g_tt (≈ n^(−1/2) in weak field); moving or rotating masses need an anisotropic medium. Here n is derived from the metric, so the agreement is by construction." **New row "Clock rate from n" = n^(−1/2) − 1 next to 1/n − 1 (Earth: −6.961×10⁻¹⁰ against the static clock −6.961×10⁻¹⁰; 1/n − 1 = −1.392×10⁻⁹). In strong field the row says it departs from the exact value** |
| 15 | Sheet | "ρ past nuclear density: neutron degeneracy fails next, then gravitational collapse" | "only neutron-star matter … Collapse is set by total mass, not by density: above roughly 2–2.3 M☉ (TOV limit) no static star exists". Solids range is now 5×10²–2.3×10⁴ kg/m³ |
| 16 | Kinematics | "Measured record: cosmic-ray protons near 3×10²⁰ eV … GZK" | "Highest-energy cosmic rays about 3×10²⁰ eV (primary type unknown; γ ≈ 3×10¹¹ if a proton). Above about 5×10¹⁹ eV (γ ≈ 5.3×10¹⁰ for a proton) …; cut-off may be partly a limit of the sources". **Flag threshold changed from γ > 10¹¹ to γ > 5.3×10¹⁰; preset renamed "3 × 10²⁰ eV (if p)"** |
| 16b | Medium | "for protons at γ ≳ 10¹¹ they make pions" and k·T | "Protons above about 5×10¹⁹ eV (γ ≈ 5×10¹⁰) start making pions (GZK onset); head-on with a mean-energy photon needs γ ≈ 10¹¹". **The photon energy is now the mean, 2.70 kT** |
| 17 | Medium | Pure-proton gas | **New "Include helium" checkbox (He/H = 0.1, μ = 1.4) scales heating, ram pressure, drag, dust flux and the chart. New "Composition" row.** The input is relabelled "Hydrogen density n (H/cm³)". Default is off, so the canonical numbers are unchanged. The flag also says most warm-ISM H is neutral, so magnetic fields cannot deflect it |
| 18 | Kinematics/Sheet | "Acceleration a"; γ³ma | Input "Acceleration a, coordinate (medium frame)". Formula: "γ³ma, a = coordinate acceleration in the medium frame (… for proper acceleration α it is mα)". The sheet's P row is labelled the same way |
| 19 | Footer | "Version 1 … CODATA 2018" | "Version 2 … (audit fixes) … CODATA 2022". **Constants updated: G = 6.67430e-11, mₚ = 1.67262192595e-27, mₑ = 9.1093837139e-31** |
| 20 | Sheet | Dashed guide max(1·r or 0, ε/r) | **Guide is now \|c₁\|·r + ε/r, using each formula's own leading truncation coefficient: 0 for dρ/dm and ∂P/∂a; (k−2)/2 for dρ/dA, which is 0 at k = 2; −1 for 1/x forms; 1.5γ²β² for p(v), 73.9 at 0.99c. c₁ is shown under the table. At k = 1 the exact dρ/dA is 0, so the table and plot switch to absolute error.** Caption explains this |
| extra | Sheet | "ρ measured by medium observer γρ" | Relabelled rest-mass density. **New row: mass-energy density γ²ρ** |
| extra | Sheet | dp/dv DER uses √(1−(x/c)²) | **Uses √((1−β)(1+β))**, the cancellation-free form |
| extra | Kinematics | LHC preset γ−1 = E/mₚc² (γ = 7248.4) | **γ−1 = E/mₚc² − 1, so γ = 7247.36** (6.8 TeV taken as total energy) |
| extra | Interferometers | Default Ω 4.861e-5 | **Ω⊕·sin 41.77°**, the same as the preset |
| extra | Interferometers | MM flag | Adds "Kennedy–Thorndike (next flag) then rules out contraction alone" |
| extra | Disk | rotor experiments "to a few percent" | Adds "(Kündig: about 1%)" |
| extra | Medium | Dipole "369.8 km/s (observed)" | "369.82 km/s (Planck 2018)"; the lead uses 369.82 km/s |

## Skipped or partly done
- **"Version 1/2" header date:** kept as 13 December 2026, the audit date.
- **ε = 2.2×10⁻¹⁶ vs unit round-off 1.1×10⁻¹⁶ (NIT):** left as is. It is fine for a slope guide.
- **Sheet dp/dv row at h = 10⁻¹v, 0.99c:** still shows "undefined", because v + h > c. This is correct behaviour; the kinematics tab now explains the domain issue.
- **"Most materials need active cooling" (CAVEAT):** left as is. The audit judged "most" fair.
- **Velocity-addition calculator:** not added. The audit says it is missing, not wrong, and the brief did not ask for it.
- **Kholmetskii rotor re-analysis footnote:** skipped. The audit says it is disputed and worth a footnote at most.
- **Audit wording on the LHC preset:** the audit says "γ = 7248.4". That is the value the old preset displayed. The correct γ for 6.8 TeV total is 7247.36, and that is now what the page uses.

## Worked calculations: displayed vs independent Python

Independent values were computed with mpmath at 40 digits, using CODATA 2022 constants and the page's own body constants (M⊕ = 5.9722e24 kg, R⊕ = 6.371e6 m, M☉ = 1.98847e30 kg, Ω⊕ = 7.2921159e-5 rad/s).

| Scenario | Simulator input | Displayed | Python | Match |
|---|---|---|---|---|
| LHC proton 6.8 TeV: γ | LHC preset, m = mₚ | 7247.365 | 7247.3647 | yes |
| LHC: 1 − β | same | 9.519×10⁻⁹ | 9.5194×10⁻⁹ | yes |
| LHC: momentum | same | p = 3.634×10⁻¹⁵ kg·m/s; pc = 6.8×10¹² eV | 3.63411×10⁻¹⁵ kg·m/s; pc = 6.79999990×10¹² eV | yes |
| LHC: KE | same | 6.799×10¹² eV | 6.79906×10¹² eV | yes |
| Cosmic-ray muon, γ = 20, τ = 2.1969811 µs | γ = 20, m_μ, τ | β = 0.998749217772; lab lifetime 4.394×10⁻⁵ s; distance 13,160 m | β = 0.998749217772; 4.39396×10⁻⁵ s; 13,156.3 m (cτ alone: 658.6 m) | yes (4 significant figures) |
| Michelson–Morley 1887 | MM 1887 preset (11 m + 11 m, 550 nm, 30 km/s) | 0.4006 fringe; 0 with contraction | 0.400554 | yes |
| Michelson–Gale 1925 | MG preset | 0.2363 fringe | 0.236282 (paper: 0.236 ± 0.002 predicted, 0.230 ± 0.005 observed) | yes |
| GPS Sagnac, equator | Equator loop preset | east − west 4.148×10⁻⁷ s; one eastward circuit 2.074×10⁻⁷ s | 4.14772×10⁻⁷; 2.07386×10⁻⁷ s (Ashby: 207.4 ns) | yes |
| 0.99c ship in warm ISM, n = 1 cm⁻³ (H only) | 0.99c, n = 1 | 5.713×10⁹ eV/nucleon; flux 2.104×10¹¹ cm⁻²s⁻¹; 1.926×10⁶ W/m²; ram 0.007404 Pa; CMB 38.45 K ahead, 0.1932 K behind; plate drag 2.755×10⁻¹² Pa | 5.71296×10⁹; 2.10392×10¹¹; 1.92576×10⁶; 0.00740383; 38.4479; 0.19321; 2.75543×10⁻¹² | yes |
| Same, helium on | He toggle | 2.696×10⁶ W/m²; ram 0.01037 Pa | 2.69606×10⁶ (×1.4); 0.010365 | yes |
| 0.99c ship in Local Bubble, n = 0.005 cm⁻³ | 0.99c, n = 0.005 | flux 1.052×10⁹ cm⁻²s⁻¹; 9629 W/m²; ram 3.702×10⁻⁵ Pa | 1.05196×10⁹; 9628.78; 3.70192×10⁻⁵ | yes |
| Pound–Rebka, 22.5 m | Earth, Pound–Rebka preset | exact 2.458×10⁻¹⁵; weak 2.458×10⁻¹⁵ | exact 2.45847×10⁻¹⁵; gh/c² 2.45848×10⁻¹⁵ | yes |
| GPS clock offset | GPS orbit preset (r = 2.656e7 m) | 4.457×10⁻¹⁰; 3.85×10⁻⁵ s/day, GPS label shown | 4.45658×10⁻¹⁰ = 38.505 µs/day (+45.719 gravitational, −7.214 velocity). At a = 26,561.75 km: 38.506. Ashby geoid design value 4.4647×10⁻¹⁰ = 38.575 µs/day | yes. The page's +38.5 is a static mean-radius ground clock; the about 0.07 µs/day gap to 38.57 is the rotating-geoid reference, now footnoted |
| Neutron-star surface clock (1.4 M☉, 12 km) | NS preset | static clock −0.190405 (rate 0.8096); n − 1 = 0.5088; bending shows "not valid" | √(1−rₛ/R) − 1 = −0.190405; n − 1 = 0.508793; GM/Rc² = 0.1723 | yes |
| NS shedding limit (new code) | disk, NS material, 12 km | 940.6 Hz, β ≈ 0.24; red at 1000 Hz | 940.61 Hz, β = 0.2366 | yes |
| Kinematics h-limit floor (new code) | 0.5 / 0.9 / 0.99c | estimated 2.1×10⁻⁸ / 7.5×10⁻⁸ / 2.5×10⁻⁷; best 1.1×10⁻⁸ / 6.1×10⁻⁸ / 3.2×10⁻⁷ | audit measured 1.1×10⁻⁸ / 6.1×10⁻⁸ / 3.2×10⁻⁷ | yes (the estimate is order-of-magnitude, as intended) |

**There were no mismatches.** Every displayed value agrees with the independent value to the page's display precision, which is 4–7 significant figures.
