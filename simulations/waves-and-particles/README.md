# Waves and particles in the medium

Scripts behind the page [Waves and particles in the medium](../../pages/33-waves-and-particles.html).

```
pip install numpy scipy
python3 wave_particle_numbers.py   # about 30 s, writes wave_particle_results.json
python3 build_page.py              # checks the quoted numbers, writes index.html from template.html
```

What the script computes:

| Part | Result |
|---|---|
| Moving sine-Gordon breather (the workbook's clock), evolved by leapfrog and fitted | phase wave number k = γωv to within 0.01% in 4 runs, so λ = h_eff/p with h_eff = 2πE₀/ω |
| de Broglie-Bohm double slit, 20,000 particles (RK4, exact Gaussian waves) | landing pattern matches \|ψ\|² (KS 0.0064 vs noise 0.0071); 0 paths cross the centre line |
| Faraday wave of a walking-droplet bath, 20 cSt oil, 7.4 mm deep, 80 Hz | λ_F = 4.75 mm (Pucci et al. measured 4.75 mm); stroke 0.16 mm at 4.2 g |
| Refraction of any wave by weak gravity, Δk/k = −Φ(1/v² + 1/c²) | neutron 1.3e-6 /m, Na cluster 3.8e-4 /m, light 2.2e-16 /m; COW phase 57 rad for A = 10 cm² |
| Grainy medium seen by the 172 kDa matter-wave interferometer (Pedalino et al., Nature 2026) | phase ≤ 6e-29 rad (matter-felt grain limit), 5e-27 rad (Planck grain) |
| Laser double slit at home | 7.8 mm stripes (0.25 mm, 3 m); one photon in flight needs optical density 8.2 on 5 mW |
