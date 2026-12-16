"""Inline glidesim-core.js into index.src.html -> index.html (single-file page; samples load from models/)."""
import pathlib
d = pathlib.Path(__file__).parent
src = (d / 'index.src.html').read_text(); core = (d / 'glidesim-core.js').read_text()
assert src.count('/*CORE*/') == 1
(d / 'index.html').write_text(src.replace('/*CORE*/', core))
print('index.html', len(src) + len(core), 'bytes')
