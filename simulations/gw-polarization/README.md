# Gravitational-wave shapes of the medium

Which of the six possible gravitational-wave polarizations (plus, cross, vector x/y, breathing, longitudinal) each version of the medium makes, checked against LIGO/Virgo/KAGRA polarization tests (GW170814, GWTC-4.0) and the GW170817 speed bound.

| Medium version | Shapes it makes | Verdict |
|---|---|---|
| Elastic-solid ether (displacement waves) | vector x, vector y, longitudinal | fails (no plus/cross) |
| Still index medium, n = e^(2U) | breathing + longitudinal (equal) | fails: pure scalar log10 B = -14.72 |
| Flowing medium (GPU run, PR 33; Poisson flow law) | flow is instant, no wave; breathing + longitudinal from U | fails |
| same, if the flow were a retarded wave | adds vector x, y | fails: vector+scalar log10 B = -5.21 |
| Workbook medium, lambda = 1 (= GR in PG slicing) | plus, cross at c | passes (no new prediction) |
| Einstein-aether | plus, cross; vector strain x beta1 <= 1.2e-14; scalar <= 1.26e-5 of tensor | passes |
| Horava / khronometric | plus, cross, scalar (no vector) | passes |

Key numbers (all from `gw_polarization.py`):

- GW170817 (-3e-15 < cT - 1 < 7e-16) gives -6.0e-15 < c13 < 1.3e-15.
- Allowed Einstein-aether region scanned (54,361 points): c_S from 1 to thousands of c (645 c at c14 = 2e-7, c2 = 0.095), c_V from 1 to ~22,000 c.
- Scalar/tensor strain (edge-on quadrupole, sensitivity term left out): (c14 + 2 alpha2)/(2 - c14) <= 1.26e-5. Longitudinal = breathing x (1 + 1/cS^2).
- Seeing it at SNR 5 needs tensor SNR ~6.9e5, about 8,600 x GW250114 (SNR 80).
- Breathing and longitudinal responses of an L-shaped detector are exactly opposite (checked to 3e-16).

Run: `pip install sympy numpy matplotlib && python gw_polarization.py`. `build_page.py` assembles the page snapshot from `style_built.part` + `body.part` (the head is inside the script).

Sources: LVK GWTC-4.0 TGR I (arXiv:2603.19019) Table 9; GW170814 (arXiv:1709.09660); GW170817/GRB 170817A (arXiv:1710.05834); GW250114 (arXiv:2509.08054); Oost, Mukohyama, Wang 2018 (arXiv:1802.04303); Hou and Gong 2018 (arXiv:1806.02564); Schumacher et al. 2023 (arXiv:2304.06801).
