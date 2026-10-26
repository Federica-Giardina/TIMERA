"""Generate the compartmental-model diagrams of the TIMERA book as SVG files.

Run from the repository root:  py images/make_diagrams.py
All diagrams have a transparent background; labels use a serif (math) font.
"""
import math
from pathlib import Path

OUT = Path(__file__).parent

INK = "#2b2b2b"
ARROW = "#4a4a4a"
FILLS = {
    "S": "#dbe9f6", "E": "#fde9c8", "I": "#f8d3cf", "R": "#d8eed8",
    "M": "#e7dcf2", "P": "#e7dcf2", "W": "#d4ecee", "N": "#eeeeee",
}
STROKES = {
    "S": "#4f7cac", "E": "#c98a1a", "I": "#c0504d", "R": "#4d8f4d",
    "M": "#7b5ea7", "P": "#7b5ea7", "W": "#2e8b98", "N": "#888888",
}
MATH_FONT = "'Cambria Math','STIX Two Math','Latin Modern Math','Times New Roman',serif"
TEXT_FONT = "'Helvetica Neue',Arial,sans-serif"


class Diagram:
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.items = []
        self.boxes = {}

    # --- elements -----------------------------------------------------------
    def box(self, key, cx, cy, label, sub="", kind="S", w=110, h=64):
        self.boxes[key] = (cx, cy, w, h)
        x, y = cx - w / 2, cy - h / 2
        self.items.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="10" '
            f'fill="{FILLS[kind]}" stroke="{STROKES[kind]}" stroke-width="2"/>')
        dy = -4 if sub else 7
        self.items.append(
            f'<text x="{cx:.1f}" y="{cy + dy:.1f}" text-anchor="middle" '
            f'font-family="{MATH_FONT}" font-style="italic" font-size="24" fill="{INK}">{label}</text>')
        if sub:
            self.items.append(
                f'<text x="{cx:.1f}" y="{cy + 18:.1f}" text-anchor="middle" '
                f'font-family="{TEXT_FONT}" font-size="11.5" fill="{INK}">{sub}</text>')

    def text(self, x, y, s, size=17, anchor="middle", math=True, colour=INK, weight="normal"):
        font = MATH_FONT if math else TEXT_FONT
        self.items.append(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="{font}" '
            f'font-size="{size}" font-weight="{weight}" fill="{colour}">{s}</text>')

    def _edge(self, key, tx, ty):
        """Point on the border of box `key` in the direction of (tx, ty)."""
        cx, cy, w, h = self.boxes[key]
        dx, dy = tx - cx, ty - cy
        if dx == 0 and dy == 0:
            return cx, cy
        sx = (w / 2) / abs(dx) if dx else math.inf
        sy = (h / 2) / abs(dy) if dy else math.inf
        s = min(sx, sy)
        return cx + dx * s, cy + dy * s

    def _resolve(self, p, towards):
        if isinstance(p, str):
            return self._edge(p, *towards)
        return p

    def _centre(self, p):
        if isinstance(p, str):
            cx, cy, _, _ = self.boxes[p]
            return cx, cy
        return p

    def arrow(self, a, b, label=None, bend=0, dashed=False, lpos=0.5, loff=(0, -10),
              lsize=17, anchor="middle", colour=ARROW, gap=4):
        ca, cb = self._centre(a), self._centre(b)
        if bend:
            mx, my = (ca[0] + cb[0]) / 2, (ca[1] + cb[1]) / 2
            nx, ny = -(cb[1] - ca[1]), cb[0] - ca[0]
            norm = math.hypot(nx, ny)
            ctrl = (mx + bend * nx / norm, my + bend * ny / norm)
            p0 = self._resolve(a, ctrl)
            p1 = self._resolve(b, ctrl)
        else:
            p0 = self._resolve(a, cb)
            p1 = self._resolve(b, ca)
            ctrl = None
        # shorten the end a little so the arrowhead does not touch the box
        ex, ey = (ctrl if ctrl else p0)
        d = math.hypot(p1[0] - ex, p1[1] - ey)
        p1 = (p1[0] - gap * (p1[0] - ex) / d, p1[1] - gap * (p1[1] - ey) / d)
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        if ctrl:
            path = f"M{p0[0]:.1f},{p0[1]:.1f} Q{ctrl[0]:.1f},{ctrl[1]:.1f} {p1[0]:.1f},{p1[1]:.1f}"
            t = lpos
            lx = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * p1[0]
            ly = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * p1[1]
        else:
            path = f"M{p0[0]:.1f},{p0[1]:.1f} L{p1[0]:.1f},{p1[1]:.1f}"
            lx = p0[0] + lpos * (p1[0] - p0[0])
            ly = p0[1] + lpos * (p1[1] - p0[1])
        self.items.append(
            f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="2"{dash} '
            f'marker-end="url(#arrowhead)"/>')
        if label:
            self.text(lx + loff[0], ly + loff[1], label, size=lsize, anchor=anchor)

    def svg(self):
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}">\n'
            '<defs><marker id="arrowhead" viewBox="0 0 10 10" refX="9" refY="5" '
            'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{ARROW}"/></marker></defs>\n')
        return head + "\n".join(self.items) + "\n</svg>\n"

    def save(self, name):
        (OUT / name).write_text(self.svg(), encoding="utf-8")


def i(s):
    """Italic math variable."""
    return f'<tspan font-style="italic">{s}</tspan>'


def sub(s):
    return f'<tspan baseline-shift="sub" font-size="70%">{s}</tspan>'


# ---------------------------------------------------------------------------
# SIR
d = Diagram(620, 130)
d.box("S", 80, 65, "S", "Susceptible", "S")
d.box("I", 310, 65, "I", "Infectious", "I")
d.box("R", 540, 65, "R", "Recovered", "R")
d.arrow("S", "I", f"{i('λ')} = {i('β')}{i('I')}/{i('N')}", loff=(0, -12))
d.arrow("I", "R", i("γ"), loff=(0, -12))
d.save("sir.svg")

# SEIR
d = Diagram(800, 130)
d.box("S", 75, 65, "S", "Susceptible", "S")
d.box("E", 290, 65, "E", "Exposed", "E")
d.box("I", 505, 65, "I", "Infectious", "I")
d.box("R", 720, 65, "R", "Recovered", "R")
d.arrow("S", "E", f"{i('λ')} = {i('β')}{i('I')}/{i('N')}", loff=(0, -12))
d.arrow("E", "I", i("σ"), loff=(0, -12))
d.arrow("I", "R", i("γ"), loff=(0, -12))
d.save("seir.svg")

# SIWR (cholera)
d = Diagram(700, 290)
d.box("S", 90, 70, "S", "Susceptible", "S")
d.box("I", 380, 70, "I", "Infectious", "I")
d.box("R", 620, 70, "R", "Recovered", "R")
d.box("W", 380, 220, "W", "Vibrios in water", "W", w=130)
d.arrow("S", "I", f"{i('β')}{sub('I')} {i('I')}/{i('N')} + {i('β')}{sub('W')} {i('W')}", loff=(0, -12))
d.arrow("I", "R", i("γ"), loff=(0, -12))
d.arrow("I", "W", f"shedding  {i('ξ')}{i('I')}/{i('N')}", dashed=True, loff=(12, 4), anchor="start", lsize=15)
d.arrow("W", (235, 84), f"{i('β')}{sub('W')} {i('W')}", dashed=True, bend=40, loff=(-14, 10), anchor="end", lsize=15)
d.arrow("W", (590, 220), f"decay  {i('ξ')}{i('W')}", loff=(0, -10), lsize=15, lpos=0.55)
d.text(605, 226, "∅", size=18)
d.save("siwr.svg")

# Ross-Macdonald malaria model
d = Diagram(780, 400)
d.text(20, 30, "Humans", size=15, anchor="start", math=False, weight="bold")
d.text(20, 235, "Mosquitoes", size=15, anchor="start", math=False, weight="bold")
d.box("Sh", 170, 90, "1 − x", "Uninfected", "S", w=120)
d.box("Ih", 560, 90, "x", "Infected", "I", w=120)
d.box("Zm", 150, 300, "z", "Infectious", "I", w=120)
d.box("Em", 400, 300, "e", "Incubating (EIP)", "E", w=130)
d.box("Sm", 650, 300, "1 − e − z", "Uninfected", "S", w=130)
d.arrow((230, 80), (500, 80), f"{i('m a b z')}", loff=(0, -10))
d.arrow((500, 104), (230, 104), i("r"), loff=(0, 22))
d.arrow("Sm", "Em", f"{i('a c x')}", loff=(0, 24))
d.arrow("Em", "Zm", f"1/{i('n')}", loff=(0, -12))
d.arrow("Ih", (528, 290), "", dashed=True)
d.arrow("Zm", (300, 88), "", dashed=True)
for k in ("Zm", "Em", "Sm"):
    cx, cy, w, h = d.boxes[k]
    d.arrow((cx, cy + h / 2), (cx, cy + h / 2 + 38), i("g"), loff=(10, 6), anchor="start", lsize=16)
d.text(390, 392, "mosquito death at rate g, balanced by births into the uninfected class", size=11.5, math=False)
d.save("malaria.svg")

# RSV
d = Diagram(860, 270)
d.text(55, 132, "Births", size=14, math=False)
d.box("M", 220, 60, "M", "Maternal antibodies", "M", w=140)
d.box("P", 220, 200, "P", "Immunised", "P", w=140)
d.box("S", 450, 130, "S", "Susceptible", "S")
d.box("I", 620, 130, "I", "Infected", "I")
d.box("R", 790, 130, "R", "Immune", "R")
d.arrow((80, 120), "M", f"1 − {i('c')}", loff=(-8, -6), anchor="end", lsize=16)
d.arrow((80, 140), "P", i("c"), loff=(-6, 18), anchor="end", lsize=16)
d.arrow("M", "S", f"{i('ω')}{sub('M')}", loff=(6, -10), lsize=16)
d.arrow("P", "S", f"{i('ω')}{sub('P')}", loff=(8, 22), lsize=16)
d.arrow("S", "I", f"{i('λ')}({i('t')})", loff=(0, -12), lsize=16)
d.arrow("I", "R", i("γ"), loff=(0, -12), lsize=16)
d.arrow("R", "S", i("ω"), bend=-70, loff=(0, 22), lsize=16)
d.text(430, 262, "within each age group; all compartments also age to the next group", size=11.5, math=False)
d.save("rsv.svg")

# TB
d = Diagram(860, 360)
d.box("S", 80, 130, "S", "Uninfected", "S")
d.box("Lf", 300, 130, f"L{sub('f')}", "Recent latent", "E", w=120)
d.box("Ls", 300, 290, f"L{sub('s')}", "Remote latent", "E", w=120)
d.box("I", 560, 130, "I", "Active TB", "I")
d.box("R", 780, 130, "R", "Recovered", "R")
d.arrow("S", "Lf", i("λ"), loff=(0, -12))
d.arrow("Lf", "I", f"{i('ε')}{sub('f')}", loff=(0, -12))
d.arrow((290, 162), (290, 258), i("κ"), loff=(-10, 6), anchor="end")
d.arrow((315, 258), (315, 162), f"{i('x λ')}", dashed=True, loff=(10, 6), anchor="start", lsize=16)
d.arrow("Ls", "I", f"{i('ε')}{sub('s')}", loff=(16, 14), anchor="start")
d.arrow((615, 120), (725, 120), f"{i('θ')} + {i('δ')}", loff=(0, -10), lsize=16)
d.arrow((725, 145), (615, 145), i("ρ"), loff=(0, 20), lsize=16)
d.arrow("R", "Lf", f"{i('x λ')}", bend=130, dashed=True, loff=(0, -8), lsize=16)
d.arrow((560, 162), (560, 215), f"{i('μ')}{sub('TB')}", loff=(8, 4), anchor="start", lsize=16)
d.text(560, 233, "TB death", size=11.5, math=False)
d.save("tb.svg")

# Modelling cycle
steps = [
    ("Public health", "question"),
    ("Assumptions and", "model structure"),
    ("Parameters", "(literature, data)"),
    ("Implementation", "in R"),
    ("Calibration and", "validation"),
    ("Scenarios and", "interventions"),
    ("Communication", "to decision-makers"),
]
d = Diagram(760, 600)
cx, cy, rad = 380, 300, 232
n = len(steps)
for k, (a, b) in enumerate(steps):
    ang = -math.pi / 2 + 2 * math.pi * k / n
    x, y = cx + rad * math.cos(ang), cy + rad * math.sin(ang)
    d.boxes[f"s{k}"] = (x, y, 160, 56)
    d.items.append(
        f'<rect x="{x - 80:.1f}" y="{y - 28:.1f}" width="160" height="56" rx="10" '
        f'fill="{FILLS["S"]}" stroke="{STROKES["S"]}" stroke-width="2"/>')
    d.text(x, y - 4, a, size=14, math=False)
    d.text(x, y + 14, b, size=14, math=False)
for k in range(n):
    d.arrow(f"s{k}", f"s{(k + 1) % n}", bend=-22)
d.arrow("s4", "s1", dashed=True)
d.text(cx - 2, cy + 8, "revise if the model", size=13, anchor="end", math=False)
d.text(cx - 14, cy + 25, "does not fit the data", size=13, anchor="end", math=False)
d.save("modelling_cycle.svg")

# SIR with births and deaths
d = Diagram(700, 220)
d.text(30, 76, "Births", size=14, math=False)
d.box("S", 180, 70, "S", "Susceptible", "S")
d.box("I", 400, 70, "I", "Infectious", "I")
d.box("R", 620, 70, "R", "Recovered", "R")
d.arrow((60, 70), "S", f"{i('μ')}{i('N')}", loff=(0, -10), lsize=16)
d.arrow("S", "I", f"{i('λ')} = {i('β')}{i('I')}/{i('N')}", loff=(0, -12))
d.arrow("I", "R", i("γ"), loff=(0, -12))
for k in ("S", "I", "R"):
    cx, cy, w, h = d.boxes[k]
    d.arrow((cx, cy + h / 2), (cx, cy + h / 2 + 50), i("μ"), loff=(10, 6), anchor="start", lsize=16)
d.text(400, 205, "deaths at rate μ from every compartment", size=11.5, math=False)
d.save("sir_demog.svg")

# SIRS (waning immunity)
d = Diagram(640, 200)
d.box("S", 90, 70, "S", "Susceptible", "S")
d.box("I", 320, 70, "I", "Infectious", "I")
d.box("R", 550, 70, "R", "Recovered", "R")
d.arrow("S", "I", f"{i('λ')} = {i('β')}{i('I')}/{i('N')}", loff=(0, -12))
d.arrow("I", "R", i("γ"), loff=(0, -12))
d.arrow("R", "S", f"{i('ω')}  (waning immunity)", bend=-60, loff=(0, 24), lsize=16)
d.save("sirs.svg")

# SIR with routine vaccination of newborns
d = Diagram(720, 360)
d.text(32, 185, "Births", size=14, math=False)
d.box("S", 200, 110, "S", "Susceptible", "S")
d.box("I", 420, 110, "I", "Infectious", "I")
d.box("R", 640, 110, "R", "Recovered", "R")
d.box("V", 200, 270, "V", "Vaccinated", "R")
d.arrow((70, 170), "S", f"(1 − {i('v')}){i('μ')}{i('N')}", loff=(-8, -8), anchor="end", lsize=15)
d.arrow((70, 195), "V", f"{i('v')}{i('μ')}{i('N')}", loff=(-8, 22), anchor="end", lsize=15)
d.arrow("S", "I", f"{i('λ')} = {i('β')}{i('I')}/{i('N')}", loff=(0, -12))
d.arrow("I", "R", i("γ"), loff=(0, -12))
for k in ("I", "R"):
    cx, cy, w, h = d.boxes[k]
    d.arrow((cx, cy + h / 2), (cx, cy + h / 2 + 45), i("μ"), loff=(10, 6), anchor="start", lsize=16)
cx, cy, w, h = d.boxes["S"]
d.arrow((cx, cy - h / 2), (cx, cy - h / 2 - 40), i("μ"), loff=(10, 14), anchor="start", lsize=16)
cx, cy, w, h = d.boxes["V"]
d.arrow((cx, cy + h / 2), (cx, cy + h / 2 + 40), i("μ"), loff=(10, 6), anchor="start", lsize=16)
d.text(470, 300, "v: proportion of newborns effectively vaccinated (coverage × effectiveness)",
       size=11.5, math=False)
d.save("sir_vacc.svg")

# Ebola: community, hospital and funeral transmission
d = Diagram(900, 400)
d.box("S", 70, 110, "S", "Susceptible", "S")
d.box("E", 250, 110, "E", "Exposed", "E")
d.box("I", 450, 110, "I", "Infectious (community)", "I", w=150)
d.box("H", 450, 290, "H", "Hospitalised", "I", w=150)
d.box("R", 760, 110, "R", "Recovered", "R")
d.box("F", 760, 290, "F", "Funeral", "N")
d.arrow("S", "E", i("λ"), loff=(0, -12))
d.arrow("E", "I", i("σ"), loff=(0, -12))
d.arrow((450, 142), (450, 258), "hospitalisation", loff=(8, 4), anchor="start", lsize=13)
d.items[-1] = d.items[-1].replace(MATH_FONT, TEXT_FONT)
d.arrow((525, 100), (705, 100), "recovery", loff=(0, -10), lsize=13)
d.items[-1] = d.items[-1].replace(MATH_FONT, TEXT_FONT)
d.arrow((525, 270), (705, 130), "recovery", loff=(-26, -2), lsize=13, lpos=0.2)
d.items[-1] = d.items[-1].replace(MATH_FONT, TEXT_FONT)
d.arrow((525, 130), (705, 270), "death", loff=(26, 4), lsize=13, lpos=0.2)
d.items[-1] = d.items[-1].replace(MATH_FONT, TEXT_FONT)
d.arrow((525, 300), (705, 300), "death", loff=(0, 22), lsize=13)
d.items[-1] = d.items[-1].replace(MATH_FONT, TEXT_FONT)
d.arrow((815, 290), (875, 290), "", )
d.text(885, 270, "burial", size=13, anchor="end", math=False)
d.text(160, 330, f"{i('λ')} = ({i('β')}{sub('I')} {i('I')} + {i('β')}{sub('H')} {i('H')} + {i('β')}{sub('F')} {i('F')}) / {i('N')}",
       size=17)
d.text(160, 356, "transmission in the community, in hospital and at funerals", size=12, math=False)
d.save("ebola.svg")

# Age-structured SIR model with a contact matrix
ages = ["0–4", "5–17", "18–64", "65+"]
row_fill = ["#dbe9f6", "#e3f1dc", "#fbf0d2", "#ece3f4"]
d = Diagram(1180, 430)
x0, y0, cell = 70, 95, 70
d.text(x0 + 2 * cell, 32, "Contact matrix", size=18, math=False, weight="bold")
d.text(x0 + 2 * cell, 56, "age of contact (j)", size=12, math=False)
for j, a in enumerate(ages):
    d.items.append(f'<rect x="{x0 + j * cell}" y="{y0 - 30}" width="{cell}" height="30" fill="{row_fill[j]}" stroke="#ffffff"/>')
    d.text(x0 + j * cell + cell / 2, y0 - 10, a, size=12, math=False)
for r, a in enumerate(ages):
    d.items.append(f'<rect x="{x0 - 58}" y="{y0 + r * cell}" width="58" height="{cell}" fill="{row_fill[r]}" stroke="#ffffff"/>')
    d.text(x0 - 29, y0 + r * cell + cell / 2 + 4, a, size=12, math=False)
    for j in range(4):
        shade = "#a9cdee" if r == j else "#e6f0fa"
        d.items.append(f'<rect x="{x0 + j * cell}" y="{y0 + r * cell}" width="{cell}" height="{cell}" fill="{shade}" stroke="#ffffff" stroke-width="2"/>')
        d.text(x0 + j * cell + cell / 2, y0 + r * cell + cell / 2 + 6, f"{i('C')}{sub(f'{r + 1}{j + 1}')}", size=18)
d.text(x0 - 29, y0 + 4 * cell + 22, "age of participant (i)", size=12, math=False, anchor="start")
xm = 430
d.text(xm + 220, 32, "Age-structured SIR", size=18, math=False, weight="bold")
for r, a in enumerate(ages):
    yc = y0 + r * cell + cell / 2
    d.items.append(f'<rect x="{xm}" y="{y0 + r * cell + 4}" width="440" height="{cell - 8}" rx="8" fill="{row_fill[r]}" opacity="0.6"/>')
    d.text(xm + 30, yc + 5, a, size=13, math=False, weight="bold")
    d.box(f"S{r}", xm + 120, yc, f"S{sub(r + 1)}", "", "S", w=70, h=44)
    d.box(f"I{r}", xm + 260, yc, f"I{sub(r + 1)}", "", "I", w=70, h=44)
    d.box(f"R{r}", xm + 400, yc, f"R{sub(r + 1)}", "", "R", w=70, h=44)
    d.arrow(f"S{r}", f"I{r}", f"{i('λ')}{sub(r + 1)}", loff=(0, -8), lsize=15)
    d.arrow(f"I{r}", f"R{r}", i("γ"), loff=(0, -8), lsize=15)
xr = 900
d.text(xr + 130, 32, "Force of infection", size=18, math=False, weight="bold")
for r in range(4):
    yc = y0 + r * cell + cell / 2
    d.text(xr + 10, yc + 7,
           f"{i('λ')}{sub(r + 1)} = {i('q')} Σ{sub(i('j'))} {i('C')}{sub(f'{r + 1}{i(chr(106))}')} {i('I')}{sub(i('j'))} / {i('N')}{sub(i('j'))}",
           size=18, anchor="start")
d.text(590, 418, "each age group has its own S, I and R compartments; the contact matrix links the groups through the force of infection",
       size=12, math=False)
d.save("age_structured.svg")

print("diagrams written to", OUT)
