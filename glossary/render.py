# python3 render.py  -> index.html from template.html + terms.json
import os, datetime
d = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(d, 'template.html'), encoding='utf8').read()
data = open(os.path.join(d, 'terms.json'), encoding='utf8').read().replace('</', '<\\/')
open(os.path.join(d, 'index.html'), 'w', encoding='utf8').write(t.replace('__DATA__', data).replace('__DATE__', 'December 14, 2026'))
