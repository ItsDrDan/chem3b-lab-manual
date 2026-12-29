# Spring 2027 edition: repo and LibreTexts plan

Started 2026-12-28. Source of the new edition: Alexandra Aloia's Spring 2027 student manual (v213). This file holds no answer keys or unknowns.

## Rules

- Student edition only. The Instructor Edition (keys, unknown codes, prep notes) never goes in this public repo or on LibreTexts. LibreTexts PDFs open without sign-in, even for a private book.
- `source/src/*.js` stays the one source for the Word, PDF, and LibreTexts versions.
- The website keeps the November 2026 edition until the new one is approved.

## New order

| New | Title | Starts from (November 2026) |
|---|---|---|
| Workshop | Organic Molecules | new; draws on Exps 1 and 2 |
| 1 | Essential Lab Skills | new |
| 2 | Hydrocarbons | Exp 3 |
| 3 | Alcohols | Exp 4 |
| 4 | Amines and Amides | Exp 7 |
| 5 | Aldehydes and Ketones | Exp 5 |
| 6 | Carboxylic Acids and Esters | Exp 6 |
| 7 | Tests for Carbohydrates | Exp 8 |
| 8 | Lipids | Exp 9 |
| 9 | Aspirin and Analgesics | Exp 10 |
| 10 | Nucleic Acids and DNA Extraction | Exp 15 |
| 11 | Peptides and Proteins | Exp 12 |
| 12 | Vitamins | Exp 14 |
| Workshop | Types of Carbohydrates | same |
| Workshop | Chirality Stations | same |
| Workshop | Carbohydrate Stations | new |
| Appendices | A to F | same letters, revised |

## Additional labs

Kept in the repo and listed after the main labs, without experiment numbers.

| Lab | Status |
|---|---|
| Functional Groups (was Exp 1) | complete |
| Structures of Alkanes (was Exp 2) | complete |
| Amino Acids, TLC (was Exp 11) | complete |
| Enzymes (was Exp 13) | complete |
| Amino Acids, paper chromatography | alternate version, in `drafts/` |
| Soap; Digestion of Foods; Urinalysis | drafts; need a bench trial and safety review |

These labs mention old experiment numbers, so check every cross-reference when they move.

## Steps

1. Get the editable Word file (or source) and the figure files for the student edition.
2. Bring each lab into `source/src/`, with its figures and alt text.
3. Apply the agreed fixes.
4. Rebuild Word and PDF. Compare the text with the approved student PDF, word for word.
5. Rebuild `libretexts/pages` with `libretexts/build.js`. Labs now end with "Apply What You Learned," not a Post-Lab Report, so the page split needs updating.
6. Update the private LibreTexts draft, then check pages on a phone and check the full PDF.
7. Update README, `index.html`, and the textbook's "In the Lab" boxes with the new numbers.

## Before publishing

- [ ] Both authors approve the text
- [ ] Safety office answers on waste
- [ ] Bench trials finished
- [ ] Course outline topics checked
- [ ] Working-draft label removed
- [ ] Request to Publish sent from the LibreTexts Commons project
- [ ] Public pages compared with our copies after LibreTexts moves the book to the campus shelf
