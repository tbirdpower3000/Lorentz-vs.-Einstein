"""Assemble index.html from head.part + style.part (shared family style) + body.part,
inserting the scorecard section and calculator with data from scorecard.json."""
import json
d = json.load(open('scorecard.json'))
body = open('body.part').read()
body = body.replace('__SCOREPART__', open('scorecard.part').read())
js = open('scorecard_js.part').read().replace('__SCDATA__', json.dumps(d).replace('</', '<\\/'))
body = body.replace('__SCOREJS__', js)
assert '__' not in body.replace('__proto__', '')
open('index.html', 'w').write(open('head.part').read() + open('style.part').read() + body)
print('ok', len(body))
