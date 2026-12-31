# Spring 2027 edition: source

The student manual in its new order. It started as an exact copy of Alexandra Aloia's Word version v222, and now matches her FINAL version (December 30, 2026). Student edition only: never add keys, unknown codes, or prep notes here.

| Where | What |
|---|---|
| `src/` | One file per part: front matter, 12 experiments, 4 workshops, appendices. Edit the wording here. |
| `additional/` | Labs that are not in the numbered order (4 complete, 1 alternate, 3 drafts), listed in `additional.json`. They use the older helpers in `../lablib.js` and the figures in `../fig/`. |
| `fig/`, `alt.json` | The figures, and the description of each one for screen readers |
| `parts.json`, `toc.json` | The order with running headers, and the Contents page numbers. Update `toc.json` from an exported PDF after any change in length. |
| `lib.js`, `kinds.json` | The building blocks (`h2`, `P`, `step`, `table`, ...) and their default layout |

```bash
cd source && npm install
node sp27/build.js              # the full manual, in sp27/out/
node sp27/build.js exp02        # one part, with the manual's header and page numbers
node sp27/build.js additional   # the additional labs, one file each
python3 sp27/tools/same_docx.py approved.docx sp27/out/CHEM3B_Lab_Manual_SP2027.docx
```

`same_docx.py` compares two Word versions: words, formatting, spacing, tables, figures, descriptions, equations, headers. It needs the Python package `lxml`.

**When a newer Word version arrives:** run `same_docx.py` with the old and new Word files to list what changed, then make those changes in `src/`. `tools/import_docx.py` rebuilds all of `src/` from a Word file and erases hand edits, so use it only if there are none.

**LibreTexts pages:** from the repo root, run `node libretexts/build.js sp27`, then `python3 libretexts/check_sp27.py manual.docx` to compare them with a Word file (build the additional labs first). Never edit `libretexts/sp27/pages/` by hand. The glossary is still the November 2026 one.
