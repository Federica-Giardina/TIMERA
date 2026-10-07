# TIMERA — Infectious Disease Modelling for Epidemic Response

Course book (Quarto) for the **Training Initiative for Modelling Epidemic Response in Africa (TIMERA)**: lecture notes and hands-on R exercises for Modules 1 and 2 and the case-study days.

## Structure

| Part | Chapters |
|---|---|
| Module 1 — Foundations | 01 introduction · 02 R for modellers (AAU) · 03 SIR · 04 SEIR, demography, vaccination · 05 fitting · 06 outbreak analytics · 07 project design · 08 adding realism |
| Module 2 — Applied | 09 interventions · 10 sensitivity & uncertainty · 11 Bayesian fitting · 12 from models to policy |
| Case studies | 13 malaria · 14 RSV · 15 TB (KNCV) |
| Appendices | A setup · B project guide & templates · C glossary · references |

## Build

Requires R (≥ 4.4) with the packages listed in `A-setup.qmd`, and Quarto (bundled with RStudio).

```bash
quarto render
```

Output goes to `_book/`. Code results are cached in `_freeze/` (`freeze: auto`), so commit `_freeze/` to avoid re-running all models when publishing.

## Data

See `A-setup.qmd` for sources and licences of the files in `data/`.
