# Spring 2027 edition: repo and LibreTexts plan

Started 2026-12-28. Source of the new edition: Alexandra Aloia's Spring 2027 student manual, version v222 (Word), replaced on 2026-12-30 by her FINAL version. This file holds no answer keys or unknowns.

## Rules

- Student edition only. The Instructor Edition (keys, unknown codes, prep notes) never goes in this public repo or on LibreTexts. LibreTexts PDFs open without sign-in, even for a private book.
- `source/sp27/` is the one source for the new edition's Word, PDF, and LibreTexts versions. `source/src/` stays the source of the November 2026 edition until the new one replaces it.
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

Source: `source/sp27/additional/`. Every mention of an experiment number now follows the new order, and each lab it points to still covers that topic. Only the titles and those mentions changed; the Pre-Lab, Report Sheet, and Post-Lab parts keep the November 2026 format.

## Steps

1. Done: got the editable Word file for the student edition.
2. Done: every lab, workshop, appendix, and front matter section is in `source/sp27/`, with its figures and alt text. The rebuilt Word file matches v222 (`tools/same_docx.py`: 0 differences; 45,553 words, 195 tables, 216 figures, 9 equations). None of the open fixes are in yet.
3. Done 2026-12-30: her FINAL version is in `source/sp27/` (0 differences; 45,748 words, 197 tables) and in the LibreTexts pages. It stays as written unless a newer version arrives. Bench trials and safety office questions are still open.
4. Rebuild Word and PDF. Compare the text with the approved student PDF, word for word.
5. Done: `node libretexts/build.js sp27` writes the pages of this edition to `libretexts/sp27/` (109 pages: 12 experiments, 4 workshops, front matter, appendices, and the 4 complete additional labs; drafts and the paper chromatography version stay off LibreTexts). `libretexts/check_sp27.py` finds the same text, figures, tables, and equations as v222. One wording change online: "see page v" became "see Laboratory Safety." The figures load only after this branch is on the website.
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
