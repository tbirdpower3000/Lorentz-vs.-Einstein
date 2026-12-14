# 3D figure kit

The 3D figures on the project pages are built from these files. Each page stays one self-contained HTML file: the kit and the figure scripts are inlined into it.

- `kit.js`: `Fig3.make(host, options, setup)`. It draws lines, glowing dots, glass balls, spheres, surfaces, labels and notes with three.js r128 (loaded from cdnjs, OrbitControls from jsDelivr). If those cannot load, or WebGL is off, a flat 2D canvas drawing of the same objects appears instead.
- `kit.css`: styles for the figure cards.
- `fig_*.js`: one script per figure. Each one reads the page's own functions and inputs, so the numbers shown in 3D match the page.
- `specs/*.json`: where each figure goes in its page (`anchor`), which scripts it needs, any one-line `patch` that exposes page functions to the figure, and a short addition to the page's search text.
- `inject.py page.html out.html specs/x.json`: inserts or replaces the figure blocks. Running it again replaces the old blocks and does not add duplicates.
- `shot.js page.html selector out.png [gl|2d] [waitms] [clicks]`: a Playwright screenshot for checking a figure in either mode. It needs `three.min.js` and `OrbitControls.js` (three@0.128.0) next to it.

| Page | Figure |
|---|---|
| How objects interact with space | Two light clocks in the medium |
| Derivatives and limits flow chart | Momentum surface p = γm₀v |
| Aether hypothesis notes | Turning Michelson–Morley interferometer, with and without contraction |
| Modern Lorentzian aether | Slices of "now" and light cones, relativity against a preferred frame |
| Near-light bodies | Ship moving through the CMB and gas |
| Gravity as a medium | Ray bending, clock-rate shells and c/n pulses |
| High-voltage experiments | Lifter in air and in vacuum |
| Alaska Geophysical Institute | Earth, field lines, auroral oval, HAARP beam, Poker Flat rocket |
| Space physics simulator | Spinning disk (Ehrenfest) |
| Tesla disc pump | Spinning disc stack with the fluid's spiral paths |
| Deriving the medium | Sine-Gordon wire and gravitational-wave rings |
| Seismograph of the forces | Layered proton that flattens with speed |
| Competing theories | 3D scorecard |
| Home cloud chamber | Tracks forming at the real sea-level muon rate |
| Bell tests, Grain size, Lagrangian, Vacuum energy | Two-lab Bell run, racing waves in a lattice, action landscape, settling valley (the snapshots of these pages are in their own open pull requests) |
