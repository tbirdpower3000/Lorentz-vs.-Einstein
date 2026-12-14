# Glossary and reading map

`index.html` is a snapshot of the live page (https://claude.ai/artifact/K3KDMiTZxyiajwG9PCTYNF): a reading map of every project page in order, and a searchable glossary of every symbol and term with links to the pages that use it.

To add a page or a term:

1. Edit `terms.py`: add the page to `PAGES`, and new terms to `TERMS` (term, symbol, topic, plain definition, value, search pattern).
2. If the page needs a station on the reading map, add it to `LINES` in `template.html`.
3. Run `python3 glossary/build.py .` from the repo root (writes `terms.json`, the "appears in" lists found by searching each page's text), then `python3 glossary/render.py` (writes `index.html`).
