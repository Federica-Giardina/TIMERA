# Preliminary learning as a separate book

The preliminary learning chapters (P1 Introduction to R, P2 Statistical and epidemiological concepts, P3 Mathematical background) are part of this course book and are also shared with participants as a stand-alone book in the repository `TIMERA-preparatory`.

The chapters are edited **only here**, in `00a-prelim-r.qmd`, `00b-prelim-stats-epi.qmd` and `00c-prelim-maths.qmd`. To update the stand-alone book:

1. Run, from the root of this repository:

   ```
   py preparatory/export.py
   ```

   This copies the chapters, the installation instructions (from `A-setup.qmd`), references and styles to `../TIMERA-preparatory` (another folder can be given as argument), and generates the filter `prep-refs.lua`, which replaces references to chapters of the course book by their titles in italics.
2. Render and publish the stand-alone book from `../TIMERA-preparatory` (`quarto render`, then commit and push).

Files in this folder whose names start with `_` are templates for the stand-alone book (configuration, welcome page, README, .gitignore); Quarto does not render them as part of the course book.
