#!/usr/bin/env python3
"""Inject the Fig3 kit and one page's 3D figures into a page.
usage: inject.py page.html out.html spec.json
spec: {"figs":[{"anchor":"...","where":"after|before","html":"..."}], "js":["fig_x.js",...]}
Idempotent: kit CSS/JS live between markers and are replaced on re-run; figure blocks carry data-f3 ids and are replaced too."""
import json, os, re, sys
K = os.path.dirname(os.path.abspath(__file__))
src, out, specf = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
spec = json.load(open(specf, encoding='utf-8'))
css = open(os.path.join(K, 'kit.css'), encoding='utf-8').read()
kit = open(os.path.join(K, 'kit.js'), encoding='utf-8').read()
CDN = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>\n'
       '<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>\n')
NOTE = ('<p class="f3n">3D view: three.js r128 loaded from cdnjs and jsDelivr. If those can\'t load, or WebGL is off, '
        'a flat 2D drawing of the same scene appears instead.</p>')

def strip_block(s, a, b):
    return re.sub(re.escape(a) + r'.*?' + re.escape(b) + r'\n?', '', s, flags=re.S)

s = strip_block(s, '/*f3-css*/', '/*/f3-css*/')
s = strip_block(s, '<!--f3-js-->', '<!--/f3-js-->')
s = re.sub(r'<div class="f3" data-f3="[^"]+">.*?<!--/f3fig-->\n?', '', s, flags=re.S)
# CSS into the last </style> of the head
i = s.find('</head>'); j = s.rfind('</style>', 0, i)
assert j > 0, 'no style in head'
s = s[:j] + '/*f3-css*/\n' + css + '/*/f3-css*/\n' + s[j:]
add = spec.get('search_add')
if add:
    m = re.search(r'<meta name="claude:search" content="([^"]*)"', s)
    if m and add not in m.group(1):
        c = (m.group(1).rstrip() + ' ' + add).strip()
        if len(c) > 598: print('WARN search meta too long', len(c))
        s = s[:m.start(1)] + c + s[m.end(1):]
for old, new in spec.get('patch', []):
    if new in s: continue
    assert s.count(old) == 1, f'patch anchor found {s.count(old)} times: {old[:80]!r}'
    s = s.replace(old, new)
for f in spec['figs']:
    a = f['anchor']; n = s.count(a)
    assert n == 1, f'anchor found {n} times: {a[:80]!r}'
    block = f['html'].replace('<!--NOTE-->', NOTE) + '<!--/f3fig-->\n'
    k = s.find(a)
    s = s[:k + len(a)] + '\n' + block + s[k + len(a):] if f.get('where', 'after') == 'after' else s[:k] + block + s[k:]
js = ''.join('<script>\n' + open(os.path.join(K, x), encoding='utf-8').read() + '\n</script>\n' for x in spec['js'])
body_end = s.rfind('</body>')
s = s[:body_end] + '<!--f3-js-->\n' + CDN + '<script>\n' + kit + '\n</script>\n' + js + '<!--/f3-js-->\n' + s[body_end:]
open(out, 'w', encoding='utf-8').write(s)
print('ok', out, len(s))
