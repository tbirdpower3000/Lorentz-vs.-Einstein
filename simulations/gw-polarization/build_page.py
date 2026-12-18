"""Assemble index.html = head + style_built.part + body.part."""
head = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gravitational-wave shapes of the medium</title>
<meta name="claude:search" content="Polarization test of a space-as-a-medium model against LIGO, Virgo and KAGRA data. The page works out which of the six possible gravitational-wave shapes (plus, cross, two vector, breathing, longitudinal) each medium version makes: elastic-solid ether, still index medium and flowing medium fail; the GR-equivalent workbook medium, Einstein-aether and Horava pass. It shows a moving ring-of-beads animation of each shape, GWTC-4.0 Bayes factors, the GW170817 speed bound on c13, and a mode-speed calculator for the ether's stiffness numbers.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
'''
open('index.html', 'w').write(head + open('style_built.part').read() + open('body.part').read())
print('ok')
