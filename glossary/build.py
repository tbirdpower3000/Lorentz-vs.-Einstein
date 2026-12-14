# Usage: python3 build.py <repo_dir>   -> writes terms.json (term list with "Appears in" page keys)
import re, sys, json, html, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terms import PAGES, TERMS
repo = sys.argv[1]
texts = {}
for key, title, url, path in PAGES:
    fp = os.path.join(repo, path)
    if not os.path.exists(fp) and os.environ.get('EXTRA'): fp = os.path.join(os.environ['EXTRA'], path)
    s = open(fp, encoding='utf8').read()
    s = re.sub(r'(?s)<style[^>]*>.*?</style>', ' ', s)
    s = re.sub(r'<[^>]+>', ' ', s); s = html.unescape(s)
    texts[key] = re.sub(r'\s+', ' ', s)
out = []
for t, sym, cat, d, v, rx in TERMS:
    r = re.compile(rx, re.I)
    hits = [(k, len(r.findall(texts[k]))) for k, *_ in PAGES]
    out.append(dict(t=t, s=sym, c=cat, d=d, v=v, p=[k for k, n in hits if n], n={k: n for k, n in hits if n}))
json.dump(dict(pages=[dict(k=k, t=t, u=u, f=f) for k, t, u, f in PAGES], terms=out),
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'terms.json'), 'w'), ensure_ascii=False)
for o in out:
    print(f"{len(o['p']):2d} {o['t'][:40]:40s} {' '.join(o['p'])}")
print(len(out), 'terms')
