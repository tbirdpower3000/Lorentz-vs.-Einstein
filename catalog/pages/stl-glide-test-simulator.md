---
row: 28
title: **STL glide test simulator**
live: https://claude.ai/artifact/JWQtyBX8TKaU1jTxyCHRDh
copy: simulations/glide-sim/
---
Drop a glider STL in and get its glide polar: the mesh is sliced into wing, body and winglets, a vortex-lattice model gives lift, moment and induced drag, and a low-Reynolds drag model fitted to NeuralFoil gives the rest. Reports glide ratio, sink, stall, neutral point, static margin and elevon trim. Checked against AeroSandbox (lift slope 0.6 %, neutral point 0.5 mm). Finding: the balloon glider's planned balance point sits almost on the neutral point; move it about 15 mm forward (9 mm on the 60 % test model).
