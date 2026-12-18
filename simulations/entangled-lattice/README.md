# Entangled lattice as a medium detector

Sizing study: can a fine-grained lattice of entangled atoms or photons detect a physical medium (preferred-frame sidereal signal, grain/dispersion, Valentini non-equilibrium)?

- `lattice_detector.py` — numpy only. Exact state vectors up to 16 qubits (area law, Fisher information of product / GHZ / cluster / random states, no-signalling over 200 random measurement settings), GHZ-vs-unentangled dephasing optimum, detector sizing against Lorentz-violation targets, grain reach, non-equilibrium trial counts. Writes `results.json` and asserts the key checks.
- `build_page.py` + `page.part.html` — fill the page template with numbers from `results.json` → `index.html` (snapshot: `pages/26-entangled-lattice-detector.html`).

```
python3 lattice_detector.py   # prints all numbers, ends with ALL CHECKS PASSED
python3 build_page.py
```

Key results: GHZ F = N², cluster lattice F = N (no gain for a uniform phase); no-signalling holds to 7e-16 (rounding); with local dephasing GHZ and unentangled atoms tie (ratio 1.000, Huelga 1997); reaching ε = 1e-30 in one year needs ~6.5e21 unentangled atoms, 9.2e19 with the best measured squeezing, or a perfect 8.1e10-atom GHZ state (record: 120 qubits); lab atoms see grain only above ~1e-20 m vs the 1.8e-36 m cosmic-ray bound.
