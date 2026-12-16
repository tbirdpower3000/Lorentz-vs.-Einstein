# Random flyer: odds that the balloon glider gets home

A Monte Carlo study (live page: https://claude.ai/artifact/E6jyaNMt3PDR9nz89yyAmZ). GEO-VR's balloon-drop mission
sums (`hab/`, copied unchanged from github.com/tbirdpower3000/geo-vr at commit ca45271) are run 5,000 times per season
with seeded random draws of 11 unknowns: wind strength, direction, turning with height, random wind per height, mass,
glide ratio, drag area, release height (balloon burst scatter), climb rate, battery left after the cold, and motor
efficiency. The method comes from GEO-VR's "random wearer" tester: a seeded mulberry32 generator, so any run can be replayed.

| Result (seed 20261216, 5,000 runs each) | Winter | Summer |
|---|---|---|
| Home (within 200 m), 95% Wilson interval | 55.6% (54.2–56.9) | 99.96% (99.85–99.99) |
| Glided home without the motor | 46.2% | 99.9% |
| Share of margin variance from wind strength alone (η²) | 85% | 15% (29% of height over home) |
| Winds at or below typical strength | 95.0% home | 100% |
| Battery kept warm / doubled to 100 Wh | 57.7% / 64.4% | 100% |
| Median miss when short | 52 km (95th percentile 181 km) | n/a |

All ranges are labelled assumptions (see `UNKNOWNS` in `random_flyer.mjs`); the wind spread (log-normal, 1 sigma 30%)
drives the answer. Model limits: typical wind profiles scaled rather than climatology, a fixed straight-home flight plan,
flat ground, an assumed low-Reynolds drag penalty, compressibility ignored above about Mach 0.3 (95% of runs under 0.32).

```
node random_flyer.mjs --n 5000 --seed 20261216   # writes results.json (about 6 MB, not committed), ~12 min on 4 cores
python3 stats.py                                  # stats.json for the page (NumPy, SciPy)
python3 check_by_hand.py                          # independent Python rewrite of the nominal flights
```

Hand check (nominal flights, GEO-VR code vs separate Python): winter drift 128.8 / 128.8 km, glide ends 7.2 / 7.1 km
short, motor reach 24.4 / 24.4 km; summer drift 43.8 / 43.8 km, height over home 24.4 / 24.4 km.
