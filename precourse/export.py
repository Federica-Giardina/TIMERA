"""Export the preliminary learning chapters as a stand-alone Quarto book in English,
French and Portuguese.

The English chapters P1-P3 are maintained in the main course repository; their
translations are in precourse/translations/<language>/. This script copies them,
with the files they need, into a separate folder (by default ../TIMERA-precourse,
a clone of the repository shared with participants) and adds the configuration that
turns them into a book with one Quarto profile per language.

Usage (from the root of the main repository):
    py precourse/export.py [target folder]

Cross-references to chapters of the main course book are replaced by their titles
in italics (filter prep-refs.lua, generated below).
"""
import os
import re
import shutil
import sys

MAIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(MAIN, "precourse")
TRANSLATIONS = os.path.join(HERE, "translations")

LANGUAGES = ["en", "fr", "pt"]
CHAPTERS = ["00a-prelim-r.qmd", "00b-prelim-stats-epi.qmd", "00c-prelim-maths.qmd"]
# files of the book that are translated: chapters, welcome page, installation and glossary
TRANSLATED = ["index.qmd"] + CHAPTERS + ["setup.qmd", "glossary.qmd"]
COPY = ["_common.R", "references.bib", "styles.css", "docx-compat.lua", "short-docx.lua",
        "render-short-docx.py", "images/timera-logo.png", "images/timera-icon.png",
        "images/funder-logos.png"]
TEMPLATES = {"_quarto-base.yml": "_quarto.yml", "_quarto-en.yml": "_quarto-en.yml",
             "_quarto-fr.yml": "_quarto-fr.yml", "_quarto-pt.yml": "_quarto-pt.yml",
             "_render.py": "render.py", "_README.md": "README.md", "_gitignore": ".gitignore"}
REFERENCES_TITLE = {"en": "References", "fr": "Références", "pt": "Referências"}
COURSE_BOOK = {"en": "course book: ", "fr": "livre du cours : ", "pt": "livro do curso: "}
SITE_URL = "https://federica-giardina.github.io/TIMERA-precourse/"
DATASETS_URL = SITE_URL + "datasets/TIMERA-datasets.zip"


def read(path):
    with open(path, encoding="utf8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write(text)


def localised(name, lang):
    """File name in the stand-alone book: 00a-prelim-r.qmd -> 00a-prelim-r.fr.qmd."""
    return name if lang == "en" else name[:-4] + "." + lang + ".qmd"


def setup_text():
    """Installation instructions: the R/RStudio and package sections of the setup appendix."""
    setup = read(os.path.join(MAIN, "A-setup.qmd"))
    setup = setup[:setup.index("## Course materials")].rstrip() + "\n\n"
    setup = setup.replace("# Installation of R, RStudio and the course materials {#sec-setup}",
                          "# Installation of R and RStudio {#sec-setup}")
    setup = setup.replace("used in this book", "used in the course")
    setup += ("## Course materials\n\n"
              "The materials of the course itself are available at "
              "<https://github.com/Federica-Giardina/TIMERA> (*Code → Download ZIP*). After unzipping, "
              "the folder should be opened as an RStudio Project (*File → New Project → Existing Directory*). "
              "This repository is private; it is shared individually with enrolled participants.\n\n"
              "## Datasets\n\n"
              "All datasets used in Module 1 are available as CSV files, together with a description "
              "of each dataset and its source. The CSV files can be opened in R, Excel or any "
              "statistical software.\n\n"
              "[<i class=\"bi bi-download\"></i> Download the datasets](%s){download=\"\"}\n" % DATASETS_URL)
    return setup


def english_sources():
    """Current English text of each translated file, as used in the stand-alone book."""
    src = {name: read(os.path.join(MAIN, name)) for name in CHAPTERS}
    src["index.qmd"] = read(os.path.join(HERE, "_index.qmd"))
    src["setup.qmd"] = setup_text()
    src["glossary.qmd"] = read(os.path.join(MAIN, "C-glossary.qmd"))
    return src


def section_titles(text):
    """Map section ids to heading titles, e.g. {'sec-cfr': 'Severity: the case fatality ratio'}."""
    titles = {}
    for m in re.finditer(r"^#+ +(.*?) *\{#(sec-[A-Za-z0-9-]+)[^}]*\}", text, flags=re.M):
        titles[m.group(2)] = m.group(1).strip()
    return titles


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def refs_filter(own):
    """Lua filter: links between P1-P3 (per language), titles for chapters of the course book."""
    course = {}
    for name in sorted(os.listdir(MAIN)):
        if name.endswith(".qmd") and name not in CHAPTERS:
            for k, v in section_titles(read(os.path.join(MAIN, name))).items():
                if k not in own:
                    course.setdefault(k, v)
    prelim = {"sec-r": ("P1", "00a-prelim-r"), "sec-prelim-stats": ("P2", "00b-prelim-stats-epi"),
              "sec-prelim-maths": ("P3", "00c-prelim-maths")}
    lines = ["-- Generated by precourse/export.py in the main TIMERA repository: do not edit.",
             "",
             "local lang = 'en'",
             "local course_label = {"]
    lines += ["  %s = %s," % (k, lua_str(v)) for k, v in COURSE_BOOK.items()]
    lines += ["}", "",
              "-- The chapters P1-P3 are unnumbered; references to them become links to the",
              "-- chapter in the same language (HTML) or internal links (Word).",
              "local prelim = {"]
    lines += ["  [%s] = { %s, %s }," % (lua_str(k), lua_str(lbl), lua_str(f)) for k, (lbl, f) in prelim.items()]
    lines += ["}", "", "-- Chapters and sections of the TIMERA course book (not part of this book).",
              "local course = {"]
    lines += ["  [%s] = %s," % (lua_str(k), lua_str(course[k])) for k in sorted(course)]
    lines += ["}", "",
              "local function cite(el)",
              "  if #el.citations ~= 1 then return nil end",
              "  local id = el.citations[1].id",
              "  local p = prelim[id]",
              "  if p then",
              "    local suffix = (lang == 'en') and '' or ('.' .. lang)",
              "    local target = FORMAT:match('html') and (p[2] .. suffix .. '.html') or ('#' .. id)",
              "    return pandoc.Link({ pandoc.Str(p[1]) }, target)",
              "  end",
              "  local title = course[id]",
              "  if title then",
              "    return pandoc.Emph(pandoc.Inlines((course_label[lang] or course_label.en) .. title))",
              "  end",
              "end",
              "",
              "return {",
              "  { Meta = function(meta) if meta.lang then lang = pandoc.utils.stringify(meta.lang):sub(1, 2) end end },",
              "  { Cite = cite }",
              "}", ""]
    return "\n".join(lines)


def main():
    target = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(MAIN, "..", "TIMERA-precourse"))
    os.makedirs(target, exist_ok=True)

    for name in COPY:
        os.makedirs(os.path.dirname(os.path.join(target, name)), exist_ok=True)
        shutil.copy2(os.path.join(MAIN, name), os.path.join(target, name))
    for src, dst in TEMPLATES.items():
        shutil.copy2(os.path.join(HERE, src), os.path.join(target, dst))

    english = english_sources()
    own = set()
    for lang in LANGUAGES:
        for name in TRANSLATED:
            if lang == "en":
                text = english[name]
            else:
                path = os.path.join(TRANSLATIONS, lang, name)
                if not os.path.exists(path):
                    sys.exit("Missing translation %s; run: py precourse/translations.py init" % path)
                text = read(path)
            write(os.path.join(target, localised(name, lang)), text)
            own |= set(section_titles(text))
        write(os.path.join(target, localised("references.qmd", lang)),
              "# %s {.unnumbered}\n\n::: {#refs}\n:::\n" % REFERENCES_TITLE[lang])

    write(os.path.join(target, "prep-refs.lua"), refs_filter(own))

    # datasets of Module 1 (archive and description), published with the book
    os.makedirs(os.path.join(target, "datasets"), exist_ok=True)
    for name in ["TIMERA-datasets.zip", "README.md"]:
        shutil.copy2(os.path.join(MAIN, "datasets", name), os.path.join(target, "datasets", name))
    print("Exported the preliminary learning book (en, fr, pt) to", target)


if __name__ == "__main__":
    main()
