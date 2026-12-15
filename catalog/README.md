# catalog/: one small file per page, folder and change

`README.md` at the top of the repo has three tables that used to be edited by hand: the page table (section 2), the folder table (section 3) and the changelog (section 5). When several pull requests each added a row, they all edited the same lines and conflicted.

Now each row is its own file here, and `tools/build_readme.py` writes the tables. Two pull requests that add two pages add two different files, so they never touch the same lines.

| Folder | One file per | Sorted by |
|--------|--------------|-----------|
| `pages/` | row of the page table | `row` (1, 2, ..., 11, 11a, 12, ...) |
| `folders/` | row of the folder table | `order` (10, 20, ...; use 15 to go between 10 and 20) |
| `changes/` | changelog line | `date`, newest first, then file name |

## File format

A short header of `key: value` lines between `---` lines, then the one-line summary as plain Markdown. Line breaks in the summary are joined into one line. Write a literal `|` as `\|`, or it splits the table cell.

`catalog/pages/bell-tests-and-a-preferred-now.md`:

```
---
row: 18
title: **Bell tests and a preferred now**
live: https://claude.ai/artifact/27hwK9c6sE9hQPJu7trBn9
copy: pages/16-bell-preferred-now.html
---
How a medium with one real "now" ... Checks: [calculations/bell_verify.py](calculations/bell_verify.py).
```

`catalog/folders/015-math-review-dec14.md`: keys `order` and `path`.

`catalog/changes/2026-12-15-01-added-the-foo-page.md`: key `date`. Name the file `YYYY-MM-DD-NN-short-slug.md`, with `NN` one higher than the highest number already used that day (any number works; it only orders lines within a day).

Optional on any entry: `requires: path[, path]`. The row stays out of README.md until those paths exist on the branch, so an entry can be filed before its page is merged.

## Adding a page (checklist for people and Claude threads)

1. Add the page copy, for example `pages/23-my-page.html`, and any check scripts.
2. Add `catalog/pages/<short-slug>.md`. For `row`, take the next number after the highest row on main **and** in open pull requests. If two pull requests pick the same number, the check on the second one fails and names both files.
3. Add `catalog/changes/<date>-<NN>-<short-slug>.md` with one line saying what changed.
4. A new folder? Add `catalog/folders/<order>-<slug>.md`.
5. **Do not edit the tables in README.md.** After the merge, the "README index" GitHub Action rebuilds them on main. To preview locally, run `python3 tools/build_readme.py`, but leave README.md out of the commit.

The hand-written parts of README.md (hypothesis, kill criteria, open questions, next steps) are still edited directly. They change rarely; if two pull requests do edit the same paragraph, resolve it by hand.

## Commands

```
python3 tools/build_readme.py             # rewrite the tables in README.md
python3 tools/build_readme.py --check     # exit 1 if README.md is out of date
python3 tools/build_readme.py --validate  # only check catalog/ (duplicate rows, missing files, bad dates)
```

No packages are needed beyond Python 3.
