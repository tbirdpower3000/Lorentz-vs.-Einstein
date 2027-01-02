# Lorentz vs. Einstein: how objects interact with space

This repository is the home of an independent study of one question: **is space a physical medium, or a geometry with no preferred frame?** It collects every page, report, calculation and experiment plan from the project in one place, so nothing gets lost.

**How to use this file.** Start with the hypothesis below, then pick a page from the table. New to the project, or stuck on a symbol? The **Glossary and reading map** ([open](https://claude.ai/artifact/K3KDMiTZxyiajwG9PCTYNF), copy in [glossary/](glossary/)) shows which page to read in what order and defines every term used across the pages. Each page opens with a plain-language layer (analogies, every symbol defined) and then gives the technical detail with worked numbers.

**Tags used everywhere:** *measured* (seen in experiments), *predicted* (follows from well-tested theory but not directly observed), *speculative* (an open idea). Wording rule: we never say "relativity causes X". We say what was observed, then what each model predicts.

---

## AI use and responsibility

This project is written with an AI assistant (Claude, by Anthropic). It follows the 4D AI Fluency framework (Dakan, Feller and Anthropic, 2025, CC BY-NC-SA 4.0).

- **What Claude does:** drafts the pages, derivations, check scripts and simulations; searches and summarizes papers; runs math reviews; prepares repo snapshots and pull requests.
- **What the project owner does:** chooses the questions and the working framework, sets the kill criteria, makes every safety, legal and spending decision, reviews each page before it is filed here, and decides what is published.
- **How the work is checked:** numbers are worked in scripts or written checks in calculations/ that anyone can rerun; each page cites its sources; two project-wide math reviews have been run (26 and 13 fixes). A hand-check list (row 26) gives one number per page to recompute by hand; not every row has been hand-checked yet.
- **Limits:** AI output can be wrong while sounding confident, and none of this is peer reviewed. Treat the pages as a worked notebook, not as established results. If you find an error, please open an issue.
- **Responsibility:** the project owner takes responsibility for what is published here. Any prediction sent to a physicist is written by the owner, with AI used only to check it.

---

## 1. Scientific statement

**Research question.** How do material objects interact with space, especially at speeds approaching the speed of light (c) and near large masses? Is space better described as a physical medium (a Lorentz-type aether) or as a geometry with no preferred frame (Einstein)?

**Working hypothesis (sentence locked December 13, 2026; six parts now at v3, January 1, 2027).**

> Space is a physical medium, described by Lorentz ether theory extended with modern quantum-field and gravitational additions.

Motion effects (shorter rulers, slower clocks) and gravity effects (clocks running at different rates at different heights, light bending) are read as physical responses of matter and clocks to that medium. The medium has measurable properties: an energy density, a tension (about −5×10⁻¹⁰ Pa) and an effective refractive index near mass.

### The model's six parts (v3, locked January 1, 2027)

Version 3 changes parts 1 and 2 to remove three contradictions inside v2: see **Where the ether theories contradict** ([open](https://claude.ai/artifact/5eFWvARZqNgNCHEyKbcYBq)). Earlier reasons, costs and numbers are on **Upgrading the medium from research** ([open](https://claude.ai/artifact/N2raY6gq99tkHYM9goA4vb)). Dark energy was left open on purpose.

| # | Part | In plain words | Status |
|---|------|----------------|--------|
| 1 | Quantum fields make the medium | Particles are ripples in the medium's fields. Gravity's strength G is a measured input. Whether the medium's fields could produce it (Sakharov) is an open question, because a grain that does so at rest in the medium would also leak into matter. | *open* |
| 2 | Gravity is a stretch-and-squeeze (spin-2) field | Its waves are the two-shape (+, ×) gravitational waves, and its self-coupling builds up to GR. The river (flow plus twist) and the index n(r) = e^(2GM/rc²) are maps of this field, not motions of the medium. | *same predictions as GR* |
| 3 | Vacuum energy cancels; dark energy open | A self-sustained medium at rest has zero vacuum energy (Volovik). Whether the leftover is a constant Λ or evolves (DESI + DES hint at about 3σ) is left open. | *open* |
| 4 | One field sets "now" and the rest frame | A time field (khronon): its level surfaces are the preferred "now" for quantum mechanics, its normal is the ether frame; causal-order structure lives here. Bounds: c₁₄ ≤ 1.8×10⁻⁵, \|β′\| ≲ 10⁻¹⁵, α₂ ≲ 10⁻⁷. | *testable* |
| 5 | The CMB frame as candidate rest frame | The Sun moves at 369.82 km/s relative to the cosmic microwave background, the natural candidate for the khronon frame. The CMB alone does not prove a medium exists. | CMB motion *measured* |
| 6 | Matter sees only the metric | The grain lives in the gravity sector below about 10¹¹ GeV, or has no rest frame, so particles keep Lorentz symmetry to better than 10⁻²⁰. Without this rule particle speeds would differ by 0.04–0.6 %. | *required rule* |

Version 2 (December 18) had the fields produce G and the medium literally flow into mass. Previous parts (December 13): quantum fields as medium; gravity as index n(r); a frame with effects (Einstein-aether/SME); a preferred "now" for QM; CMB frame candidate; set and geometry structure.

### Assumptions

- Relativity's equations are a well-tested starting point, not settled fact. We are free to poke holes in them.
- A theory is a map of nature, not nature itself. Observation decides.
- Every claim carries a tag: measured, predicted or speculative.

### Three testable predictions

| Prediction | What the medium says | Where it stands |
|-----------|----------------------|-----------------|
| **Direction signal** | If the medium's rest frame has physical effects, lab experiments should show a small change that repeats every sidereal day (23 h 56 min). | *Null so far.* Coupling must be below about 10⁻³⁰. A null at higher precision weakens the "dynamical medium" version. |
| **Strong gravity (black-hole shadow)** | The v3 model gives the general-relativity shadow, **50.4 µas** for Sgr A*, with the ether correction below 3×10⁻⁶ µas. The older scalar-only medium predicted **52.7 µas** (+4.6%) and no horizon. | *Open.* Today's errors are about 10%; about 1.5% precision would rule the scalar-only version in or out, if mass and distance are known to 0.5%. |
| **Energy-dependent light speed** | A grainy medium would make high-energy photons arrive late. | *Linear version ruled out* by gamma-ray burst GRB 090510 up to the Planck energy. A quadratic effect is still allowed. |

### Kill criteria

A kill criterion is a result, decided in advance, that would make us drop a part of the model. Writing them down now keeps the hypothesis honest: if one is met, that part goes, and we say so.

| # | Part at risk | It is out if... | Status now |
|---|--------------|-----------------|------------|
| K1 | Static scalar gravity medium (part 2) | The Sgr A* or M87* shadow matches general relativity and rules out the medium's +4.6% larger size at 3σ. | *Open.* Needs about 1.5% precision, with mass and distance known independently to about 0.5%. |
| K2 | Any gravity version of the medium (part 2) | It cannot reproduce the frame dragging measured by Gravity Probe B (37.2 ± 7.2 mas/yr, GR predicts 39.2) or the tensor-type gravitational-wave polarization that LIGO/Virgo data favor. | *The still (static scalar) medium already fails*, confirmed on the GPU lattice: it turns a gyroscope by 0 ([simulations/lattice](simulations/lattice/README.md), Step 6). A flowing medium turns it at 1.007 × the GR rate, with the flow strength coming from Fresnel drag of the light-bending index (the lattice medium produces Fresnel drag to 0.05%, Step 7). Wave polarization not yet tested. |
| K3 | A frame that does something (part 3) | Once the theory's equations (its Lagrangian) fix the size of the direction signal ε, experiments push the bound below that value. If ε must be below about 10⁻³⁰ with no reason why, this part shrinks to hidden Lorentz ether theory, which cannot be tested. | *Null so far*, bound about 10⁻³⁰. No Lagrangian yet fixes ε. |
| K4 | A grainy medium (light speed depends on energy) | Any first-order effect, scaling as E/E_Planck, is already out. | *Excluded* by GRB 090510. Only a second-order (E/E_Planck)² effect is still allowed. |
| K5 | A preferred "now" for quantum mechanics (part 4) | Bounds on the speed of the entanglement "influence" exceed what the model allows, or "before-before" experiments rule out its frame. | *Open.* Current bound: faster than about 10⁴ c (Yin et al. 2013). |
| K6 | The CMB frame as the rest frame (part 5) | A preferred-frame signal is found but points away from the CMB dipole. Then we drop only the CMB part, not the medium. | *No signal found yet.* |

**Overall rule.** If the finished theory reproduces general relativity plus the Standard Model exactly, with no free parameter that experiments could measure, we label it an *interpretation* of physics, not a competing theory.

### Scope and limits

- Pure Lorentz ether theory gives exactly the same predictions as special relativity, so no experiment can separate them. This project tests only the versions of the medium that have physical effects (parts 2 and 3).
- Gravity needs a complete medium theory, including frame dragging and the type of gravitational waves. That is still open.

---

## 2. Pages

The live pages are private artifacts on claude.ai (the links work only for the project owner when signed in). The copies in this repo are snapshots taken December 13, 2026; **the live artifact is the current version** if the two differ. To read a copy, download the `.html` file and open it in any web browser.

<!-- GENERATED pages: built from catalog/pages/ by tools/build_readme.py; edit those files, not these lines -->
| # | Page | Live link | Copy in repo | One-line summary |
|---|------|-----------|--------------|------------------|
| 1 | **How objects interact with space** (combined big picture) | [open](https://claude.ai/artifact/P7JpRmnM8y89mYBwqaKAZS) | [pages/01-big-picture.html](pages/01-big-picture.html) | The hub: the locked hypothesis, Maxwell as the laws of the medium, motion, what space is made of, gravity as a medium, how to tell the two maps apart, and a concept map linking everything. |
| 2 | Derivatives and limits flow chart | [open](https://claude.ai/artifact/Rt5ve3YBidnT13eQyeQFja) | [pages/02-flow-chart.html](pages/02-flow-chart.html) | Momentum, density, surface density and pressure, each differentiated from the h-limit definition, pushed to extreme limits, and checked against real physics. |
| 3 | Aether hypothesis notes | [open](https://claude.ai/artifact/K3FcJqkR3CiWQg8a4ceXPW) | [pages/03-aether-notes.html](pages/03-aether-notes.html) | History and math of the aether: every aether that predicted a measurable "wind" failed; Lorentz's version survives because it predicts the same things as special relativity. |
| 4 | Modern Lorentzian aether | [open](https://claude.ai/artifact/PbUyPzmX28LwtbJ9CNJcoF) | [pages/04-modern-lorentzian.html](pages/04-modern-lorentzian.html) | Today's neo-Lorentzian positions (Bell, Brown, Craig), the CMB frame, quantum nonlocality, superfluid vacuum, and the decisions you face if you build on Lorentz. |
| 5 | Near-light bodies and space | [open](https://claude.ai/artifact/HxEbqhKbtRmZW5GnVhWNib) | [pages/05-near-light.html](pages/05-near-light.html) | What a body at 0.5c to 0.999c actually meets (gas, dust, CMB, vacuum, gravity), worked with real numbers and a set-theory reading. |
| 6 | Gravity as a medium | [open](https://claude.ai/artifact/WQyHzycXzAYnuDoAKF82zB) | [pages/06-gravity-medium.html](pages/06-gravity-medium.html) | A vacuum whose refractive index rises near mass passes the static weak-field tests but fails frame dragging; includes a light-ray simulator and clock calculator. |
| 7 | Tesla, frequency and gravity | [open](https://claude.ai/artifact/SZyMptZWhSUHi8K6nAxCRH) | [pages/07-tesla-frequency.html](pages/07-tesla-frequency.html) | Gravity read as a frequency gradient: clocks run faster by 1.09×10⁻¹⁶ per metre of height, and that gradient gives g. What Tesla said, and where his views break. |
| 8 | High-voltage experiments and space | [open](https://claude.ai/artifact/DzCQPR3QpkJMBEXkSCtmLc) | [pages/08-high-voltage.html](pages/08-high-voltage.html) | A century of high-voltage work confirmed γ and E = mc²; every claimed thrust or anti-gravity effect vanished under controls. Space itself breaks down only near 1.3×10¹⁸ V/m. |
| 9 | Alaska Geophysical Institute experiments | [open](https://claude.ai/artifact/5HPPm7QZP9XSSmjjPNtUT1) | [pages/09-alaska-gi.html](pages/09-alaska-gi.html) | HAARP, Poker Flat rockets, aurora and magnetometers: fields pushing on a real medium (the ionosphere), with the numbers and the claims checked. |
| 10 | Space physics simulator | [open](https://claude.ai/artifact/2imx1KwB73XR9dfWttPq2m) | [pages/10-simulator.html](pages/10-simulator.html) | Interactive calculator: relativistic motion, thin-sheet limits, light clock and Sagnac, spinning disk, gravity index, muons, aether direction test, black-hole shadow. |
| 11 | Home cloud chamber | [open](https://claude.ai/artifact/Sg48myVX1iA1VsqNRXHRBC) | [experiments/cloud-chamber.html](experiments/cloud-chamber.html) | Build a $70 to $130 chamber, read particle tracks, and count muons as a home-made time-dilation measurement. Includes safety and a data sheet. |
| 11a | Cloud chamber logger (tool) | [open](https://claude.ai/artifact/DZbeoEPRrkvrKB98RAF1WZ) | [experiments/cloud-chamber-logger.html](experiments/cloud-chamber-logger.html) | Tap-to-count logger for the chamber: keeps every run with the data sheet columns and works out rate ± √N, efficiency against 0.66/cm²/min, a χ² constant-rate test, rate against altitude (vs the no-dilation e^(Δh/659 m)) and pressure (vs about −0.15%/hPa), the cosⁿθ law from track lengths (maximum-likelihood n), and a randomness check from tap times. Exports CSV. The repo copy saves runs in your browser only. |
| 12 | Experiments: home and Stony Brook | [open](https://claude.ai/artifact/NwjPx6nEzG5hLiziP89WsV) | [experiments/home-and-stony-brook.html](experiments/home-and-stony-brook.html) | Sixteen home builds (Michelson, cosmic-ray telescope with a 3D view, barometric muon test, Foucault, Cavendish, fiber Sagnac, GPU-lattice pairings, Fermi GRB and Pantheon+ data fits, Bell warm-up, frequency ladder and more) plus the Stony Brook PHY 445/515 lab and Brookhaven programs. |
| 13 | Tesla disc pump study | [open](https://claude.ai/artifact/HmPK5D7r4q2UKHcAM8oosJ) | [pages/11-tesla-disc-pump.html](pages/11-tesla-disc-pump.html) | Tesla's bladeless pump moves fluid by viscosity alone. Includes a calculator, measured efficiency against the claims (rotor high, whole machine about 25 to 40%), a bench test of the boundary layer δ = √(ν/ω), and what it says by contrast about empty space. |
| 14 | **Deriving the medium** (workbook) | [open](https://claude.ai/artifact/3WkokEdfNhUvRHipR5YvAF) | [pages/12-deriving-the-medium.html](pages/12-deriving-the-medium.html) | Start from one springy wave field and derive contraction, slower clocks, E = γmc², an effective geometry and gravity-like attraction. Also kink–antikink annihilation (φ⁴), a tensor (shear) medium, and the medium's stiffness (Young's, shear and bulk moduli; why push waves must vanish) giving Maxwell, the two gravitational-wave polarizations and GP-B frame dragging. Ends with the three free parameters that make it your theory, mapped onto the kill criteria. |
| 15 | **Seismograph of the forces** | [open](https://claude.ai/artifact/2oSfDZWDY99q6r4HCVCo9Q) | [pages/13-seismograph-of-the-forces.html](pages/13-seismograph-of-the-forces.html) | Each force as its own channel of one medium, like P, S and surface waves. Centrepiece: tomography of the proton (charge radius 0.84 fm, gluon core 0.47 to 0.76 fm, pressure about 10³⁵ Pa with the zero crossing near 0.6 fm, shear stress, the bag-model vacuum pressure 9.2 × 10³³ Pa, spin and mass splits, boosted pancake with the Heaviside and Lorentz contraction argument read both ways). Interactive seismogram with real strengths, ranges, group delays and particle decay; running couplings (near-meeting at 10¹⁶ GeV only with supersymmetry); Weinberg mixing, neutrino oscillation, confinement, the GW150914 chirp; what a single medium must explain. |
| 16 | Free-thinker research path | [open](https://claude.ai/artifact/W6Q57A57Limkd2ywTayci6) | [pages/14-research-path.html](pages/14-research-path.html) | Where a working physicist would push the medium idea next: one shared speed limit (analogue gravity), quantum nonlocality and a preferred "now", one prediction relativity doesn't make, vacuum energy, and the Lagrangian toolkit. Each has a plain-language box, a staged reading list of verified papers, and a next step; ends with a 12-week plan. |
| 17 | **Competing theories of space** (comparison) | [open](https://claude.ai/artifact/Tm7kgVaVB1H85eNWRRebc4) | [pages/15-competing-theories.html](pages/15-competing-theories.html) | Nine theories side by side: special and general relativity, Lorentz ether theory, Einstein-aether, Hořava gravity, the SME, analogue/emergent gravity, Bohmian mechanics with a preferred frame, and the medium model. Each with core claim, what differs, current limits and status, plus a log-scale chart of how tightly relativity is tested. |
| 18 | **Bell tests and a preferred now** | [open](https://claude.ai/artifact/27hwK9c6sE9hQPJu7trBn9) | [pages/16-bell-preferred-now.html](pages/16-bell-preferred-now.html) | How a medium with one real "now" (Bohmian mechanics on a preferred foliation) reproduces Bell-test correlations. CHSH math (local ceiling 2, quantum 2√2), eleven real experiments from 1972 to 2023, a two-lab simulator, why the link must be instantaneous and not a wave (Bancal 2012), speed-bound calculator including the 63 ns CMB-frame offset, what the model needs, comparison with standard QM, and a proposed fix to K5. Checks: [calculations/bell_verify.py](calculations/bell_verify.py). |
| 19 | **Grain-size prediction** | [open](https://claude.ai/artifact/Hn1YEKSAKnA2c341r2pmYx) | [pages/17-grain-size-prediction.html](pages/17-grain-size-prediction.html) | One real prediction: a cubic grain of size ℓ makes high-energy light lag as E² (GR: no lag). Planck grain: 6.5×10⁻¹⁵ s lag for GRB 221009A, but a Planck grain felt by matter is ruled out by cosmic rays (\|η\| 0.083 vs ≤ 10⁻³). Largest grain: 9.3×10⁻²⁸ m light-only, 1.8×10⁻³⁶ m if matter feels it. Interactive grain-size dial; numbers from `calculations/grain_prediction.py`. |
| 20 | **Vacuum energy test** | [open](https://claude.ai/artifact/VaW41goK9arD6o4ePRe9m3) | [pages/18-vacuum-energy-test.html](pages/18-vacuum-energy-test.html) | Can the medium cancel its own 10¹²⁰ vacuum energy the way Volovik's superfluid does? Yes: a settled grain medium has ε − μn = −P = 0, shown in an interactive grain chain (zero-point energy absorbed by a 4.8% spacing change). No: the leftover. Matter residue gives 2.6×10⁻⁵ of the measured 5.25×10⁻¹⁰ J/m³, a fixed share of critical density is ruled out, and Klinkhamer–Volovik relaxation gives 0.36 of it but behaves like matter. Also shows the workbook's "tension" must be a stiffness. Includes a relaxation simulator and DES/DESI evolving dark-energy hints. Numbers from `calculations/vacuum_energy_verify.py`. |
| 21 | **The medium as a Lagrangian** (starter workbook) | [open](https://claude.ai/artifact/JJ7cdpC3Eo9ehD35kBvsD7) | [pages/19-medium-as-lagrangian.html](pages/19-medium-as-lagrangian.html) | The Lagrangian toolkit from a thrown ball up (action, Euler–Lagrange, Noether, field Lagrangians), then the medium rewritten in it: wave field, Maxwell, gravity index, river flow, grain term. The flow is exactly the shift of Hořava gravity, and u = √(2GM/r) follows from one constraint. Ends side by side with GR, Einstein-aether and Hořava. 22 sympy checks in `calculations/lagrangian_workbook_verify.py`. |
| 22 | **Circle and square of c** | [open](https://claude.ai/artifact/9tWF7CBqQ4JS4mUuAR222t) | [pages/20-circle-and-square.html](pages/20-circle-and-square.html) | Built from a hand sketch (circle of radius c in a square, with E = mc² and 1/c² = μ0ε0). Read as a speed circle, v² + (c/γ)² = c² exactly: the light clock seen from the medium. Scaling it gives the energy triangle E² = (pc)² + (mc²)²; the Gudermannian links its angle to rapidity on the Minkowski hyperbola. True lengths (chord c√2, arc πc/2), the square as forbidden states, and μ0ε0 setting the circle's size, which shrinks to c/n in the gravity-medium model. Checks in [calculations/circle_square_verify.py](calculations/circle_square_verify.py). |
| 23 | **Balloon-launched return glider** (design) | [open](https://claude.ai/artifact/UX2uEX5mowCxHf1MSuvybe) | [experiments/balloon-glider/balloon-glider.html](experiments/balloon-glider/balloon-glider.html) | From a hand sketch: a latex balloon lifts a 1.56 kg autonomous glider to 25–28 km through the Pfotzer maximum (muon pair, Geiger, pressure, magnetometer); it releases and glides or motors home. Δx of the ascent 44–129 km east; still-air glide 321 km from 30 km; home in summer winds, 12–49 km short in winter (50 Wh motor covers ~19 km into 8 m/s). Balloon sizing, budgets, parts (~$1,500–2,500), FAA Part 101/107/108 and ham rules, GEO-VR aircraft spec. Model: glider_calc.py. |
| 24 | **Rockoon propellant study** (paper only) | [open](https://claude.ai/artifact/68ciEoE9tpiutk54keWHfw) | [experiments/rockoon/rockoon.html](experiments/rockoon/rockoon.html) | A small rocket fired from the balloon at 28 km: a 5 kg rocket reaches ~140 km on a hobby solid (APCP) and 115–137 km on hypergolics (tank mass cuts the propellant share), against 5–10 km from the ground. Hypergolic toxicity limits, freezing points, availability; FAA Part 101 rocket classes and the balloon package limit. No build or handling steps. Model: rockoon_calc.py. |
| 25 | **Who does what** (delegation plan) | [open](https://claude.ai/artifact/JtWuVTRHXVYaU9Vp8WXxBw) | [pages/21-delegation-plan.html](pages/21-delegation-plan.html) | Which jobs Claude does (calculations, GPU simulations, pages, paper searches, code, CAD), which only the researcher can do (builds, flights, licences, lab access, buying, reading, deciding the theory), and the shared loops between them. Includes decisions waiting now, an RTX 3060 memory and speed budget (largest float32 cube about 940³; 512³ step 10 ms measured vs 4.5 ms bandwidth floor), a simulation queue, a reading ladder and a 12-week split. Numbers from [calculations/delegation_gpu_budget.py](calculations/delegation_gpu_budget.py). |
| 26 | **Using AI well: the 4Ds** | [open](https://claude.ai/artifact/5u83bGEfWcJD9JEHWsPgbr) | [pages/22-ai-fluency.html](pages/22-ai-fluency.html) | The AI Fluency framework (Delegation, Description, Discernment, Diligence; Dakan, Feller and Anthropic 2025) applied to this project: decisions the AI must not make (physics verdicts, framework, kill criteria, safety, legal, money, what goes public, the prediction card), a request template for new studies, a five-minute check, one hand-check number per page with its source, kill criteria K1–K7 tied to checkable numbers, and the AI-use note above. Numbers from [calculations/ai_fluency_verify_boxes.py](calculations/ai_fluency_verify_boxes.py). |
| 27 | **A sonic black hole, simulated** (free-thinker direction 1) | [open](https://claude.ai/artifact/1RVrbSfdqdmAgD1gwggEc4) | [pages/23-analogue-black-hole.html](pages/23-analogue-black-hole.html) | Analogue gravity carried out. The acoustic metric derived from continuity + Bernoulli in full 3+1 D (10 exact sympy checks), including where it breaks (conformal factor ρ/c ∝ r^-3/2, outside force needed). A 1+1 D sonic-horizon simulation with a grain term reproduces Hawking's thermal spectrum within 2.6% (fitted T 99.8% of κ/2π; κ = 0.5 gives 99.9%); a coarse grain cuts emission off above ω_max instead of shifting T. Lab numbers (water flume, Rb-87 condensate 0.35 nK), notes on unification (universality stays open) and propulsion (momentum bill, black-hole drive table). Code (NumPy, or CuPy on a GPU) in [simulations/analogue-black-hole/](simulations/analogue-black-hole/). |
| 28 | **STL glide test simulator** | [open](https://claude.ai/artifact/JWQtyBX8TKaU1jTxyCHRDh) | [simulations/glide-sim/](simulations/glide-sim/) | Drop a glider STL in and get its glide polar: the mesh is sliced into wing, body and winglets, a vortex-lattice model gives lift, moment and induced drag, and a low-Reynolds drag model fitted to NeuralFoil gives the rest. Reports glide ratio, sink, stall, neutral point, static margin and elevon trim. Checked against AeroSandbox (lift slope 0.6 %, neutral point 0.5 mm). Finding: the balloon glider's planned balance point sits almost on the neutral point; move it about 15 mm forward (9 mm on the 60 % test model). |

---

## 3. Reports and calculations

<!-- GENERATED folders: built from catalog/folders/ by tools/build_readme.py; edit those files, not these lines -->
| Folder | What is in it |
|--------|---------------|
| [reports/space-physics-audit.md](reports/space-physics-audit.md) | Full math and physics audit of the first seven pages (December 13). The math held up; about 26 wrong statements were found and fixed on the pages. |
| [reports/math-review-dec14.md](reports/math-review-dec14.md) | Math review of all 24 pages (December 14). 13 statements on 10 pages were wrong or out of date; all fixed on the live pages and in these snapshots. |
| [reports/audit-notes/](reports/audit-notes/) | The audit's detailed notes, one file per page. |
| [calculations/](calculations/) | Per-page fix logs and worked-calculation checks, plus [worked-calculations-summary.md](calculations/worked-calculations-summary.md) and the Python script used for the gravity-medium numbers, and [medium_workbook_verify.py](calculations/medium_workbook_verify.py), the sympy checks for the derivation workbook (plus medium_workbook_collisions.py for the collision runs). |
| [experiments/](experiments/) | Experiment plans and build guides (pages 11 and 12 above). |
| [simulations/lattice/](simulations/lattice/) | **GPU lattice of the medium** (up to 512³ points on an RTX 3060). Checks the solver against known 1D results, then measures in 3D: the wave rule on a grain (the speed circle bends inward and matter gets a top speed 1 − v ≈ m a/2), moving walls contracting by γ until they are about two grains thin, a moving 3D clock (oscillon) ticking slower by γ to about 1%, and a collapsing bubble annihilating into massive ripples. Results and plots in its README. |
| [simulations/analogue-black-hole/](simulations/analogue-black-hole/) | **Sonic black hole** (row 27). Acoustic-metric sympy checks, the 1+1 D Hawking-spectrum simulation with a grain term (NumPy or CuPy), lab numbers and saved results. |
| [simulations/glide-sim/](simulations/glide-sim/) | **STL glide test simulator** (row 28). The browser page and its JavaScript core (vortex lattice + fitted drag), check scripts against AeroSandbox, and the full-size and 60 % glider meshes. |
| [tools/3d-kit/](tools/3d-kit/) | The kit used to add the interactive 3D figures (three.js) to the pages, with one figure script and spec per page. |
| [glossary/](glossary/) | Glossary and reading map: a reading order for every page and plain definitions of the terms. |
| [pages/](pages/) | Snapshot copies of the theory pages, studies, workbook and simulator. |
| [catalog/](catalog/) | One small file per row of the page table, folder table and changelog in this README. [tools/build_readme.py](tools/build_readme.py) builds the tables from them, so parallel pull requests add files instead of editing the same lines. How to add a page: [catalog/README.md](catalog/README.md). |

**Reference values used across the project (from the audit):** Sun's speed relative to the CMB 369.82 ± 0.11 km/s toward galactic l = 264.021°, b = 48.253° (Planck 2018); GPS clock offset about 38.5 to 38.6 µs/day (45.7 from gravity, −7.2 from speed); vacuum tension −5.25×10⁻¹⁰ Pa; n = 1 + 2GM/rc² is the first-order form only.

---

## 4. Open questions and next steps

**Open questions**

1. **Frame dragging and gravitational waves (K2).** A still medium cannot produce frame dragging (measured by Gravity Probe B and LAGEOS) or the tensor-type gravitational waves. The workbook shows a flowing, swirling medium reproduces the Schwarzschild black hole exactly, so it passes the motion part of K2. What is missing is the *tensor step*: a law for how the medium flows that also produces tensor waves (two polarizations) and frame dragging around spinning bodies.
2. **The three free parameters.** The workbook leaves three numbers or laws that decide whether the medium is a new theory or an interpretation:
   - **Grain size ξ** (K4). A linear grain is already excluded. A quadratic, superfluid-like grain is still allowed if it is smaller than about 10⁻²⁶ m (a rough estimate from GRB 090510).
   - **Detectable frame ε** (K3). Bounds put it below about 10⁻³⁰. The model has to predict a value for this to be a test.
   - **Flow law** (K2). How the medium's flow responds to mass and spin. Without it, the flowing version is identical to GR.
3. **Which rest frame?** The CMB frame is the natural candidate, but the matter (quasar) dipole disagrees with it at 3 to 5σ. Is there one cosmic rest frame?
4. **Preferred-frame tests.** A static scalar gravity medium also fails the α₁ preferred-frame tests. Which version of the medium survives them?
5. **What does the medium explain that relativity doesn't?** Nonlocality and absolute time are the usual answers; neither gives a measurable difference yet.
6. **Strong gravity.** Does the black-hole shadow come out at 52.7 µas (medium) or 50.4 µas (GR) as precision improves?
7. **Vacuum energy leftover.** A settled medium cancels its zero-point energy exactly, but no worked disturbance yet gives the measured 5.25×10⁻¹⁰ J/m³ staying constant (see row 20). A proposed K7 is on that page, not yet adopted.

**Next steps**

- [ ] **Do your own muon measurement.** Count cosmic-ray muons with the cloud chamber (or a CosmicWatch counter) and compare the rate with what you'd expect with and without time dilation, using the simulator's muon tab and the cloud chamber data sheet. Log runs in the cloud chamber logger (row 11a).
- [ ] Run the other first home experiments: microwave speed of light, sound Doppler, phone magnetometer log.
- [ ] **Tensor step for K2:** write a flow law for the medium that gives tensor gravitational waves and frame dragging (Einstein-aether is the starting point), then check it against Gravity Probe B and LIGO/Virgo.
- [ ] Pin down the three free parameters: predict ε from the model's equations, tighten the grain-size bound ξ, and state the flow law.
- [ ] Optional next workbook: the 3D version of the medium (MacCullagh's 1839 elastic solid, which gives Maxwell's equations for light).
- [ ] Look into access to the Stony Brook PHY 445/515 muon lifetime setup and Brookhaven programs.
- [ ] Follow Event Horizon Telescope results on the Sgr A* shadow size.
- [ ] Keep the live pages and these copies in sync; log each change as a file in catalog/changes/ (see section 6).

---

## 5. Changelog

<!-- GENERATED changes: built from catalog/changes/ by tools/build_readme.py; edit those files, not these lines -->
| Date | Change |
|------|--------|
| 2026-12-16 | Added the STL glide test simulator (row 28) in simulations/glide-sim/ with its model, check scripts and the full-size and 60 % glider meshes. |
| 2026-12-15 | Added A sonic black hole, simulated (row 27, page file 23): acoustic-metric derivation script, Hawking-spectrum simulation with grain scan, lab numbers, results. |
| 2026-12-15 | Moved the page table, folder table and changelog into one file per row under catalog/, built into this README by tools/build_readme.py and a GitHub Action, so pull requests running at the same time stop conflicting on README.md. Added section 6 on how to add a page. Fixed the grain-size row, whose \|η\| split the table cell. |
| 2026-12-15 | Added an "AI use and responsibility" section at the top and the Using AI well (4Ds) page (row 26; rows 23 to 25 are in open PRs) with its hand-check script. |
| 2026-12-14 | Added the Who does what delegation plan (row 25) and its GPU budget script. |
| 2026-12-14 | Added the Rockoon propellant study (row 24) in experiments/rockoon/ with its model script; the glider page links to it. |
| 2026-12-14 | Added the Balloon-launched return glider design (row 23) in experiments/balloon-glider/ with its model script and a GEO-VR aircraft spec. The live Experiments page now links to it from the muon card. |
| 2026-12-14 | Math review of all pages ([report](reports/math-review-dec14.md)): 13 fixes on 10 pages (Cavendish G formula factor 2, neutron-star redshift 0.808 vs 0.810, vacuum mismatch 10¹²⁰–10¹²³, proton split 33/37%, grain bounds harmonized to 9.3×10⁻²⁸ m, seismograph crossover, Tajmar, muon rate, circle arc, grain units). Re-snapshotted those 10 pages from the live versions. |
| 2026-12-14 | Merged PRs 7 to 17. Renumbered the new rows (18 Bell, 19 grain size, 20 vacuum energy, 21 Lagrangian, 22 circle and square) and removed a duplicate experiments row. Re-snapshotted the Bell, grain-size, vacuum energy and Lagrangian pages and the combined and cloud chamber pages from the live versions, so they include their 3D figures. |
| 2026-12-14 | Added the Bell tests and a preferred now page (row 18) and its check script. Re-snapshotted the combined page, which now links to it (and corrects the Yin 2013 baseline to 15.3 km). Flagged that K5 cannot be triggered by a speed bound alone; a rewording is proposed on the new page. |
| 2026-12-14 | Added the Grain-size prediction page (row 19) and its check script. Corrects the quadratic grain bound to 9.3×10⁻²⁸ m for a cubic lattice (research-path page used 2.9×10⁻²⁸ m without the lattice factor). |
| 2026-12-14 | Added the Glossary and reading map in glossary/: a reading order for every page (core line plus hands-on, claims and frontier branches) and 168 terms, each with a plain definition, value, and links to the pages that use it. Includes the Bell tests (PR 7) and grain-size prediction (PR 8) pages. |
| 2026-12-14 | Added the Cloud chamber logger (row 11a) and re-snapshotted the cloud chamber page, which now links to it. |
| 2026-12-14 | Added the Lagrangian starter workbook (row 21) and its sympy check script. Result: with λ = 1 and no grain, the medium's flow part is general relativity in Painlevé–Gullstrand slicing, so it is a competing theory only through λ − 1, the aether constants c₁…c₄ or a grain ξ. |
| 2026-12-14 | Added the Vacuum energy test page (row 20) and its check script. Uses the 9.3×10⁻²⁸ m light-only grain limit from the Grain-size prediction page. |
| 2026-12-14 | Added the Circle and square of c page (row 22; speed circle, energy triangle, rapidity, wave rule and grain, gravity map of circles, muon point, force carriers) and its check script. Re-snapshotted the simulator, which gains a Speed circle tab. |
| 2026-12-14 | Deriving the medium workbook: added Step 8, stiffness of the medium (Young's, shear and bulk moduli, Green and Kelvin push-wave fixes, c⁴/8πG). Re-snapshotted and extended its sympy checks. |
| 2026-12-14 | Added interactive 3D figures to 17 pages (three.js, with a flat 2D fallback) and re-snapshotted the 14 changed pages on main. Fixed the Alaska page's power bars: the aurora energy fluxes were shown 1000 times too high (100 erg/cm²/s is 0.1 W/m²). The figure kit is in tools/3d-kit. |
| 2026-12-14 | Updated Experiments: home and Stony Brook (row 12): five new home experiments (pressure, GPU lattice pairing, public GRB and supernova data, Bell warm-up, frequency ladder), links to the logger, speed circle, Bell, vacuum and frequency pages, and a 3D muon telescope. |
| 2026-12-14 | Added the Competing theories of space comparison page (row 17). |
| 2026-12-14 | Added the Free-thinker research path page (page 16). |
| 2026-12-13 | Revised the Seismograph of the forces page after an independent review: nine corrections (gravity's strength with energy, strong coupling at 1 GeV, mass-radius attribution, clock tests), W, Z and Higgs decay added to the seismogram, and new material on contraction, bag pressure, shear and kill criteria. |
| 2026-12-13 | Added the Seismograph of the forces page (proton tomography by channel, multi-channel seismogram, running couplings, phase relationships). Re-snapshotted the combined page, which now links to it. |
| 2026-12-13 | Updated the "Deriving the medium" workbook snapshot (annihilation and tensor steps) and added its sympy and collision scripts. |
| 2026-12-13 | Added the Tesla disc pump study and the Deriving the medium workbook. Re-snapshotted the combined page and the experiments page. Updated open questions (tensor step for K2, the three free parameters) and next steps (your own muon measurement). |
| 2026-12-13 | Added kill criteria (K1 to K6 and the overall rule) after the testable predictions. |
| 2026-12-13 | Hypothesis locked: "Space is a physical medium, described by Lorentz ether theory extended with modern quantum-field and gravitational additions." Experiments page (home and Stony Brook) and cloud chamber page finished. |
| 2026-12-13 | Audit of the first seven pages completed; fixes applied to every page. |
| 2026-12-13 | Repository created. Added this index, snapshot copies of all 12 pages, the audit report and notes, and the worked calculations. |

---

## 6. How to add a page or log a change

The page table, folder table and changelog above are built from one small file per row in [catalog/](catalog/), so pull requests running at the same time no longer edit the same lines. To add a page: add its copy under `pages/` or `experiments/`, add `catalog/pages/<slug>.md` and `catalog/changes/<date>-<NN>-<slug>.md`, and leave the tables in this file alone. After a merge to main, the "README index" GitHub Action runs `tools/build_readme.py` and updates them. Full steps and the file format are in [catalog/README.md](catalog/README.md).
