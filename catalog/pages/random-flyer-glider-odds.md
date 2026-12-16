---
row: 30
title: **Random flyer: balloon glider odds** (Monte Carlo)
live: https://claude.ai/artifact/E6jyaNMt3PDR9nz89yyAmZ
copy: simulations/random-flyer/
---
GEO-VR's balloon-drop mission run 10,000 times with seeded random wind, mass, drag, glide ratio, release height, climb rate and battery (method from GEO-VR's random wearer). Winter: home 55.6 % (95 % CI 54.2–56.9), wind strength alone explains 85 % of the spread; on days with winds at or below typical, 95 %. Summer: 99.9 % glide home with ~24 km of height to spare. A warm battery adds ~2 points, doubling it ~9: choosing the day beats any hardware change. Checks: independent Python rewrite (check_by_hand.py), Wilson intervals, bootstrap Spearman, binned Sobol indices, convergence.
