#!/usr/bin/env python3
"""Build the generated parts of README.md from the small files in catalog/.

Why: every page used to edit the same lines of README.md (the page table and
the changelog), so parallel pull requests kept conflicting. Now each page,
folder and change is its own file, and this script writes the three tables.

    python3 tools/build_readme.py            # rewrite README.md
    python3 tools/build_readme.py --check    # exit 1 if README.md is stale
    python3 tools/build_readme.py --validate # check catalog files only

Entry files are Markdown with a short header of `key: value` lines between
`---` lines; the text after the header is the summary. No packages needed.

An entry may list `requires: path[, path]`. It is left out of README.md until
every listed path exists, so an entry can be added before the page it
describes is merged.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "catalog")
README = os.path.join(ROOT, "README.md")

REQUIRED = {
    "pages": ["row", "title", "live", "copy"],
    "folders": ["order", "path"],
    "changes": ["date"],
}


class CatalogError(Exception):
    pass


def read_entry(path):
    with open(path, encoding="utf-8") as f:
        text = f.read().replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    if not m:
        raise CatalogError(f"{rel(path)}: must start with a --- header --- block")
    meta = {}
    for line in m.group(1).split("\n"):
        if not line.strip():
            continue
        if ":" not in line:
            raise CatalogError(f"{rel(path)}: header line without 'key:': {line!r}")
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip()
    body = " ".join(m.group(2).split())  # one table cell: no line breaks
    if not body:
        raise CatalogError(f"{rel(path)}: summary text after the header is empty")
    if "|" in body.replace("\\|", ""):
        raise CatalogError(f"{rel(path)}: write a literal | as \\| (it breaks the table)")
    meta["_body"] = body
    meta["_file"] = os.path.basename(path)
    return meta


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def load(kind):
    folder = os.path.join(CATALOG, kind)
    entries = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md") or name.startswith("_"):
            continue
        e = read_entry(os.path.join(folder, name))
        missing = [k for k in REQUIRED[kind] if not e.get(k)]
        if missing:
            raise CatalogError(f"catalog/{kind}/{name}: missing {', '.join(missing)}")
        entries.append(e)
    return entries


def ready(e):
    """True once every path in `requires:` exists in the repo."""
    req = [p.strip() for p in e.get("requires", "").split(",") if p.strip()]
    return all(os.path.exists(os.path.join(ROOT, p)) for p in req)


def row_key(row):
    m = re.match(r"(\d+)(.*)", row)
    return (int(m.group(1)), m.group(2)) if m else (10**9, row)


def pages_table(entries):
    shown = [e for e in entries if ready(e)]
    seen = {}
    for e in shown:
        if e["row"] in seen:
            raise CatalogError(
                f"row {e['row']} is used by both catalog/pages/{seen[e['row']]} "
                f"and catalog/pages/{e['_file']}: give one of them the next free number")
        seen[e["row"]] = e["_file"]
        if not os.path.exists(os.path.join(ROOT, e["copy"])):
            raise CatalogError(f"catalog/pages/{e['_file']}: copy {e['copy']} does not exist")
    out = ["| # | Page | Live link | Copy in repo | One-line summary |",
           "|---|------|-----------|--------------|------------------|"]
    for e in sorted(shown, key=lambda e: row_key(e["row"])):
        out.append(f"| {e['row']} | {e['title']} | [open]({e['live']}) | "
                   f"[{e['copy']}]({e['copy']}) | {e['_body']} |")
    return out


def folders_table(entries):
    shown = [e for e in entries if ready(e)]
    out = ["| Folder | What is in it |", "|--------|---------------|"]
    for e in sorted(shown, key=lambda e: (float(e["order"]), e["_file"])):
        out.append(f"| [{e['path']}]({e['path']}) | {e['_body']} |")
    return out


def changes_table(entries):
    for e in entries:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", e["date"]):
            raise CatalogError(f"catalog/changes/{e['_file']}: date must be YYYY-MM-DD")
    shown = [e for e in entries if ready(e)]
    out = ["| Date | Change |", "|------|--------|"]
    # newest first: by date, then by file name (YYYY-MM-DD-NN-...) within a day
    for e in sorted(shown, key=lambda e: (e["date"], e["_file"]), reverse=True):
        out.append(f"| {e['date']} | {e['_body']} |")
    return out


def build(readme_text):
    tables = {
        "pages": pages_table(load("pages")),
        "folders": folders_table(load("folders")),
        "changes": changes_table(load("changes")),
    }
    for name, table in tables.items():
        # The table is every line starting with "|" right after the marker.
        # There is no end marker on purpose: lines added at the end of a
        # table by an older branch then still merge without a conflict.
        pattern = re.compile(rf"(<!-- GENERATED {name}[^\n]*-->\n)((?:\|[^\n]*\n)*)")
        if not pattern.search(readme_text):
            raise CatalogError(f"README.md has no '<!-- GENERATED {name} ... -->' marker")
        readme_text = pattern.sub(
            lambda m: m.group(1) + "\n".join(table) + "\n", readme_text, count=1)
    return readme_text


def main(argv):
    mode = argv[1] if len(argv) > 1 else "--write"
    try:
        with open(README, encoding="utf-8") as f:
            old = f.read()
        new = build(old)
    except CatalogError as err:
        print(f"catalog error: {err}", file=sys.stderr)
        return 1
    if mode == "--validate":
        print("catalog OK")
        return 0
    if mode == "--check":
        if new != old:
            print("README.md is out of date: run python3 tools/build_readme.py", file=sys.stderr)
            return 1
        print("README.md is up to date")
        return 0
    if new != old:
        with open(README, "w", encoding="utf-8", newline="\n") as f:
            f.write(new)
        print("README.md rewritten")
    else:
        print("README.md already up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
