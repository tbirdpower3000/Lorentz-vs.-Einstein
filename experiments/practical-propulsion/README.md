# Practical propulsion builds

Numbers and Pi code behind [pages/34-practical-propulsion.html](../../pages/34-practical-propulsion.html).

- `build_numbers.py` -> `build_results.json`: every figure on the page (lifter, DBD strip, electrospray, sunlight torsion balance, Faraday disc, magnetorquer and reaction wheel, PPT, Hall, CubeSat thruster, stand resolution).
- `stand_logger.py`: Raspberry Pi HX711 load-cell logger (calibrate and on/off run modes). Not yet tested on hardware.
- `analyze_stand.py`: on/off differencing -> thrust with error bar, photon multiple and mN/kW.
- `test_stand.py`: fake runs with drift, ringing and noise; known thrusts recovered inside 2 standard errors in 43-44 of 50 runs. PASS.

Run: `python3 build_numbers.py && python3 test_stand.py`
