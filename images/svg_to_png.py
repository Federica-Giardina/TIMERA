"""Create PNG copies of the SVG flow diagrams, used in the Word version of the book.

Run after make_diagrams.py:  py images/svg_to_png.py
Requires Typst; the copy bundled with Quarto/RStudio is used if typst is not on the PATH.
"""
import os
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TYPST = shutil.which("typst") or r"C:\Program Files\RStudio\resources\app\bin\quarto\bin\tools\x86_64\typst.exe"

for name in sorted(f for f in os.listdir(HERE) if f.endswith(".svg")):
    svg = os.path.join(HERE, name)
    png = os.path.join(HERE, name[:-4] + ".png")
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(svg, os.path.join(tmp, name))
        doc = os.path.join(tmp, "page.typ")
        with open(doc, "w", encoding="utf8") as f:
            f.write('#set page(width: auto, height: auto, margin: 6pt, fill: white)\n')
            f.write('#image("%s")\n' % name)
        subprocess.run([TYPST, "compile", "--root", tmp, "--format", "png", "--ppi", "220", doc, png], check=True)
    print("written", os.path.relpath(png, HERE))
