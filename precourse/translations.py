"""Manage the French and Portuguese translations of the preliminary learning book.

Translations are in precourse/translations/<language>/<file>. For each of them, the
English text it was translated from is kept in precourse/translations/source/<language>/,
so that changes made to the English text afterwards can be listed and shown.

Usage (from the root of the main repository):
    py precourse/translations.py init                  create missing translation files
                                                         (English text with a "translation in
                                                         progress" box)
    py precourse/translations.py status [--diff]       which files are not translated yet, under
                                                         review (box .translation-review) or out
                                                         of date; --diff shows the changes in the
                                                         English text
    py precourse/translations.py accept fr FILE|all    record that the French translation of
                                                         FILE is up to date with the English text
"""
import difflib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from export import TRANSLATED, TRANSLATIONS, english_sources, read, write  # noqa: E402

LANGS = ["fr", "pt"]
SOURCE = os.path.join(TRANSLATIONS, "source")
PENDING = "translation-pending"   # box in files that are not translated yet
REVIEW = "translation-review"     # box in draft translations awaiting review

TITLES = {
    "00a-prelim-r.qmd": {
        "fr": ("# P1 Introduction à R {#sec-r .unnumbered}", "*Apprentissage préliminaire — bases de R et RStudio*"),
        "pt": ("# P1 Introdução ao R {#sec-r .unnumbered}", "*Aprendizagem preliminar — noções básicas de R e RStudio*")},
    "00b-prelim-stats-epi.qmd": {
        "fr": ("# P2 Concepts statistiques et épidémiologiques {#sec-prelim-stats .unnumbered}",
               "*Apprentissage préliminaire — statistique et épidémiologie*"),
        "pt": ("# P2 Conceitos estatísticos e epidemiológicos {#sec-prelim-stats .unnumbered}",
               "*Aprendizagem preliminar — estatística e epidemiologia*")},
    "00c-prelim-maths.qmd": {
        "fr": ("# P3 Bases mathématiques {#sec-prelim-maths .unnumbered}",
               "*Apprentissage préliminaire — mathématiques pour la modélisation des maladies infectieuses*"),
        "pt": ("# P3 Fundamentos matemáticos {#sec-prelim-maths .unnumbered}",
               "*Aprendizagem preliminar — matemática para a modelação de doenças infecciosas*")},
    "glossary.qmd": {
        "fr": ("# Glossaire {#sec-glossary}", None),
        "pt": ("# Glossário {#sec-glossary}", None)},
    "setup.qmd": {
        "fr": ("# Installation de R et RStudio {#sec-setup}", None),
        "pt": ("# Instalação do R e do RStudio {#sec-setup}", None)},
}
NOTE = {
    "fr": "::: {.callout-warning .%s}\n## Traduction en cours\nCe chapitre n'a pas encore été traduit : le texte ci-dessous est la version anglaise.\n:::\n" % PENDING,
    "pt": "::: {.callout-warning .%s}\n## Tradução em curso\nEste capítulo ainda não foi traduzido: o texto abaixo é a versão inglesa.\n:::\n" % PENDING,
}
HELP = ("<!-- Translation of %s (%s). Translate the text only: keep the code, the labels\n"
        "     ({#sec-...}, {#fig-...}, #| label: ...) and file names unchanged. When the translation\n"
        "     is complete, remove the box marked .%s and run\n"
        "     py precourse/translations.py accept %s %s -->\n\n")


def skeleton(name, lang, english):
    lines = english.split("\n")
    title = TITLES.get(name, {}).get(lang)
    if title:
        lines[0] = title[0]
        if title[1] and len(lines) > 2 and lines[2].startswith("*"):
            lines[2] = title[1]
    # the "translation in progress" box after the title (and subtitle)
    at = 3 if (len(lines) > 2 and lines[2].startswith("*")) else 1
    lines[at:at] = ["", NOTE[lang].rstrip()]
    return HELP % (name, lang, PENDING, lang, name) + "\n".join(lines)


def init():
    english = english_sources()
    for lang in LANGS:
        for name in TRANSLATED:
            path = os.path.join(TRANSLATIONS, lang, name)
            if os.path.exists(path):
                continue
            write(path, skeleton(name, lang, english[name]))
            write(os.path.join(SOURCE, lang, name), english[name])
            print("created", os.path.relpath(path))


def status(show_diff):
    english = english_sources()
    for lang in LANGS:
        for name in TRANSLATED:
            path = os.path.join(TRANSLATIONS, lang, name)
            snap = os.path.join(SOURCE, lang, name)
            if not os.path.exists(path):
                state = "missing (run init)"
            else:
                text = read(path)
                pending = re.search(r"^:::+ *\{[^}]*\." + PENDING, text, flags=re.M) is not None
                review = re.search(r"^:::+ *\{[^}]*\." + REVIEW, text, flags=re.M) is not None
                old = read(snap) if os.path.exists(snap) else ""
                changed = old != english[name]
                state = ("not yet translated" if pending else
                         "translated, under review" if review else "translated and reviewed") + \
                        ("; English text changed since" if changed and not pending else "")
            print("%-3s %-26s %s" % (lang, name, state))
            if show_diff and os.path.exists(snap) and read(snap) != english[name]:
                diff = difflib.unified_diff(read(snap).split("\n"), english[name].split("\n"),
                                            "English at translation", "English now", lineterm="", n=1)
                print("\n".join("      " + d for d in diff))


def accept(lang, which):
    english = english_sources()
    names = TRANSLATED if which == "all" else [which]
    for name in names:
        write(os.path.join(SOURCE, lang, name), english[name])
        print("recorded: %s/%s is up to date with the English text" % (lang, name))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["init"]:
        init()
    elif args[:1] == ["status"]:
        status("--diff" in args)
    elif args[:1] == ["accept"] and len(args) == 3 and args[1] in LANGS:
        accept(args[1], args[2])
    else:
        print(__doc__)
