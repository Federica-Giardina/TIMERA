# TIMERA — Infectious Disease Modelling for Epidemic Response

Course book (Quarto) for the **Training Initiative for Modelling Epidemic Response in Africa (TIMERA)**: lecture notes and hands-on R exercises for Modules 1 and 2 and the case-study days.



## Build

Requires R (≥ 4.4) with the packages listed in `A-setup.qmd`, and Quarto (bundled with RStudio).

```bash
quarto render
```

This produces the HTML book and the Word version in `_book/`. For internal use only (sharing drafts and requesting feedback), a short Word version (text, equations and figures of the lectures, without code, practicals, exercises and solutions) is produced afterwards in `_internal/`, which is not published:

```bash
py render-short-docx.py
```

The preliminary learning chapters are also exported as a stand-alone book in English, French and Portuguese; see `preparatory/README.md`.

## Data

See `A-setup.qmd` for sources and licences of the files in `data/`.
