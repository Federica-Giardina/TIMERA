# Preliminary learning as a separate book (English, French, Portuguese)

The preliminary learning chapters (P1 Introduction to R, P2 Statistical and epidemiological concepts, P3 Mathematical background) are part of this course book and are also shared with participants as a stand-alone book in the repository `TIMERA-preparatory`, in English, French and Portuguese.

## Where things are edited

| What | Where |
|---|---|
| English chapters | `00a-prelim-r.qmd`, `00b-prelim-stats-epi.qmd`, `00c-prelim-maths.qmd` (root of this repository) |
| English welcome page of the stand-alone book | `preparatory/_index.qmd` |
| Installation instructions | generated from `A-setup.qmd` |
| French and Portuguese versions of all of these | `preparatory/translations/fr/`, `preparatory/translations/pt/` |
| Configuration of the stand-alone book | `preparatory/_quarto-base.yml` (shared), `_quarto-en.yml`, `_quarto-fr.yml`, `_quarto-pt.yml` (one profile per language) |

Files whose names start with `_` are templates; Quarto does not render them as part of the course book.

## Updating the stand-alone book

From the root of this repository:

```
py preparatory/export.py
```

This copies the chapters in the three languages, the installation instructions, references, styles and filters to `../TIMERA-preparatory` (another folder can be given as argument), and generates the filter `prep-refs.lua`, which replaces references to chapters of the course book by their titles in italics. Then, in `../TIMERA-preparatory`:

```
py render.py
```

renders, for each language, the HTML book and the Word version into `docs/en`, `docs/fr` and `docs/pt`, copies the datasets archive to `docs/datasets` and writes a language page `docs/index.html`. Commit and push to publish: the folder `docs/` is served by GitHub Pages at <https://federica-giardina.github.io/TIMERA-preparatory1/> (enabled once in the repository settings: *Settings → Pages → Deploy from a branch → `main`, `/docs`*). For internal use (sharing drafts and requesting feedback), it also produces a short Word version of each language (text, equations and figures only) in `_internal/`, which is not published.

## Datasets

`datasets/` (in the root of this repository) contains all datasets of Module 1 as CSV files, with descriptions in `datasets/README.md` and an archive `TIMERA-datasets.zip`. It is generated with `Rscript datasets/make_datasets.R`; the export copies the archive and its description to the stand-alone book, from which participants can download it.

## Translations

Each translated file starts as a copy of the English text with a "translation in progress" box (`.translation-pending`). Draft translations carry a "draft translation, under review" box (`.translation-review`), which the reviewers remove when the review is complete. Translators translate the text only; code, labels (`{#sec-...}`, `#| label:`) and file names stay unchanged. For each translation, the English text it was based on is kept in `preparatory/translations/source/<language>/`.

```
py preparatory/translations.py status          # translated / not yet translated / English changed since
py preparatory/translations.py status --diff   # also shows what changed in the English text
py preparatory/translations.py accept fr 00b-prelim-stats-epi.qmd   # after updating a translation
py preparatory/translations.py init            # create files that are missing (e.g. a new chapter)
```

Translators who do not use Git can work on the Word version (`_book/fr/...docx`); their changes are then transferred to the `.qmd` files.
