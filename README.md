# TIMERA — Infectious Disease Modelling for Epidemic Response

Course book (Quarto) for the **Training Initiative for Modelling Epidemic Response in Africa (TIMERA)**: lecture notes and hands-on R exercises for Modules 1 and 2 and the case-study days.



## Build

Requires R (≥ 4.4) with the packages listed in `A-setup.qmd`, and Quarto (bundled with RStudio).

```bash
quarto render
```

This produces the HTML book and the Word version in `_book/`. The Word version is for internal use only (sharing drafts and requesting feedback) and is not linked from the website. A short Word version (text, equations and figures of the lectures, without code, practicals, exercises and solutions) is produced afterwards in `_internal/`, which is not published:

```bash
py render-short-docx.py
```

The preliminary learning chapters are also exported as a stand-alone book in English, French and Portuguese; see `precourse/README.md`.

## Data

See `A-setup.qmd` for sources and licences of the files in `data/`. All datasets used in Module 1, including those of the R package `outbreaks`, are also available as CSV files in `datasets/`, with a description of each dataset (`datasets/README.md`) and a single archive for download (`datasets/TIMERA-datasets.zip`). The folder is generated with:

```bash
Rscript datasets/make_datasets.R
```
