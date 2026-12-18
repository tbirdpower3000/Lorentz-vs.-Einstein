"""Assemble index.html from head.part + style.part (shared family style) + body.part."""
open('index.html','w').write(open('head.part').read()+open('style.part').read()+open('body.part').read())
print('ok')
