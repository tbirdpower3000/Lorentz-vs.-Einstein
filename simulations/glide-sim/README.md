# STL glide test simulator

Live page: https://claude.ai/artifact/JWQtyBX8TKaU1jTxyCHRDh

Drop the STL of an assembled glider into the page and it reports glide ratio, best-glide speed,
minimum sink, stall speed, neutral point, static margin and elevon trim, with the glide polar.
One standard bench for every design: the same slicing, lift model and drag data.

## How it works
1. Read the STL, find span / up / nose axes and units (all can be overridden).
2. Slice the half span at 72 stations; each outline gives chord, leading edge, twist, thickness and a
   four-term sine fit of the camber line. Body and winglets are found by jumps in the planform.
3. Vortex-lattice model (horseshoe vortices, 20 × 8 panels per half wing, camber + twist + dihedral +
   elevon in the boundary condition). Lift and moment by Kutta–Joukowski, induced drag in the Trefftz plane.
4. Body pitch moment from the Gilruth–White chart (Raymer fig. 16.14); body and fin drag from turbulent
   skin friction and form factors.
5. Section drag from a model fitted to NeuralFoil polars of six 9–12 % airfoils (Re 50k–800k, rms 14 %).
6. Trim (lift = weight·cos γ, zero moment about the CG) at each lift coefficient; stall at the first wing
   strip to reach its section cl,max.

## Files
- `glidesim-core.js`: the model; the page and the node tests run this same file.
- `index.src.html` + `build.py` → `index.html` (page with the core inlined; samples load from `models/` as base64 JSON on the live page).
- `verify_glidesim.py`: AeroSandbox VLM on the balloon glider from its design numbers vs the simulator on its STL; NeuralFoil drag vs the model.
- `fit_cd.py`: fits the section-drag constants.
- `tests/`: synthetic wings (`make_wings.py`), node runner (`run_node.js file.stl mass_kg [scale]`), elliptic-wing check, AeroSandbox check.
- `models/`: assembled STLs of the full-size and 60 % balloon glider (metres, glTF axes).

## Checks (Dec 2026)
| Test | Simulator | Independent | Gap |
|---|---|---|---|
| Rect. wing AR 6, lift slope | 4.276 /rad | 4.297 (AeroSandbox) | 0.5 % |
| Rect. wing AR 20, lift slope | 5.474 /rad | 5.494 | 0.4 % |
| Elliptic wing AR 6, e | 1.014–1.031 | 1.000 | 1.5–3 % |
| Balloon glider STL vs design numbers: area | 0.2889 m² | 0.2882 m² | 0.3 % |
| same: lift slope | 4.050 /rad | 4.074 | 0.6 % |
| same: wing-only neutral point | 364.95 mm | 365.46 mm | 0.5 mm |
| Section drag of the glider airfoil | model | NeuralFoil | −10 to +14 % |

## Results for the balloon glider (sea level, smooth finish, model estimates)
| | Full size, 1,668 g | 60 % PLA test, 373 g |
|---|---|---|
| Best glide ratio | 15.3 | 13.0 |
| Best-glide speed | 15.4 m/s | 11.4 m/s |
| Minimum sink | 0.88 m/s | 0.77 m/s |
| Stall | 9.7 m/s | 7.9 m/s |
| Neutral point behind root LE | 175 mm | 105 mm |
| Static margin at the design balance point (174 / 104 mm) | 0.4 % | 0.9 % |
| Balance point for 5–10 % margin | 150–163 mm | 90–98 mm |

The design balance point sits almost on the neutral point once the pod is counted (wing alone: about 4–5 %
margin). The pod term is an empirical chart, good to about ±50 %, but either way the balance point should
move forward. Glide ratios are ±15 % (±20 % for the small model): low-Reynolds drag is the weak link.

## Limits
Linear lift (no viscous stall), longitudinal only (no roll/yaw stability yet), steady still-air glide,
no ground effect, low speed only. Needs the assembled aircraft, not print-posed parts.
