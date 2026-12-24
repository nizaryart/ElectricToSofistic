"""Run: uv run --no-project --with matplotlib --with schemdraw figures/draw.py"""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import schemdraw, schemdraw.elements as e
OUT = os.path.dirname(os.path.abspath(__file__))
INK, MUT, BLUE, PALE, GREY = "#0b0b0b", "#52514e", "#2a78d6", "#e3eefb", "#f1f0ec"

# ---------- 1. system ----------
fig, ax = plt.subplots(figsize=(14, 7.6)); ax.set(xlim=(-.2, 14), ylim=(0, 7.6)); ax.axis("off")
def box(x, y, w, title, sub, core=False, h=1.15):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=.1", zorder=2,
                 fc=PALE if core else GREY, ec=BLUE if core else "#898781", lw=2.4 if core else 1.2))
    ax.text(x+w/2, y+h*.66, title, ha="center", va="center", weight="bold", size=11.5, color=INK, zorder=3)
    ax.text(x+w/2, y+h*.29, sub, ha="center", va="center", size=9.5, color=MUT, zorder=3)
def wire(*p, label=None, at=None, ha="center"):
    for a, b in zip(p[:-2], p[1:-1]): ax.plot(*zip(a, b), color=INK, lw=1.5, zorder=1, solid_capstyle="round")
    ax.annotate("", p[-1], p[-2], arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.5, shrinkA=0, shrinkB=0), zorder=1)
    if label: ax.text(*at, label, size=9.5, color=INK, ha=ha, va="center")
ax.text(.3, 7.25, "2.4 GHz arpeggiator: system architecture", size=16, weight="bold")
ax.add_patch(Rectangle((.3, .25), .32, .24, fc=PALE, ec=BLUE, lw=2)); ax.text(.75, .37, "Graded part: designed with the module", va="center", size=10.5)
ax.add_patch(Rectangle((5.1, .25), .32, .24, fc=GREY, ec="#898781")); ax.text(5.55, .37, "Simple block: already simulated in Python", va="center", size=10.5)
box(.3, 5.4, 2.4, "Arpeggiator", "chord, pattern, BPM")
box(.3, 3.4, 2.4, "Quartz", "shared reference")
box(3.8, 4.4, 2.5, "PLL 1 control", "divider N + loop filter")
box(7.5, 4.4, 2.2, "VCO", "2.4 GHz oscillator", True)
box(10.9, 4.4, 2.6, "Buffer amplifier", "matched to 50 Ω", True)
box(3.8, 2.3, 2.5, "PLL 2", "fixed 2.4 GHz")
box(10.9, 2.3, 2.6, "Mixer", "keeps the difference")
wire((2.7, 5.97), (4.6, 5.97), (4.6, 5.55), label="note → N", at=(3.6, 6.15))
wire((2.7, 3.97), (3.25, 3.97), (3.25, 4.97), (3.8, 4.97))
wire((3.25, 3.97), (3.25, 2.87), (3.8, 2.87))
wire((6.3, 4.97), (7.5, 4.97), label="Vtune", at=(6.9, 5.15))
wire((9.7, 4.97), (10.9, 4.97))
wire((10.2, 4.97), (10.2, 6.3), (5.6, 6.3), (5.6, 5.55), label="feedback: VCO frequency ÷ N", at=(7.9, 6.48))
ax.plot(10.2, 4.97, "o", color=INK, ms=5); ax.plot(3.25, 3.97, "o", color=INK, ms=5)
wire((12.2, 4.4), (12.2, 3.45), label="2.4 GHz\n+ 0.9 to 2.7 MHz", at=(12.05, 3.93), ha="right")
wire((6.3, 2.87), (10.9, 2.87), label="2.4 GHz", at=(8.6, 3.05))
box(9.3, .75, 1.9, "÷ 4096", "gives 220 to 659 Hz"); box(6.7, .75, 1.9, "Filter", "shapes the tone")
box(4.1, .75, 1.9, "Envelope", "shapes each note"); box(1.5, .75, 1.9, "Speaker", "music")
wire((12.2, 2.3), (12.2, 1.32), (11.2, 1.32), label="0.9 to 2.7 MHz", at=(12.3, 1.8), ha="left")
for a, b in ((9.3, 8.6), (6.7, 6.0), (4.1, 3.4)): wire((a, 1.32), (b, 1.32))
wire((.3, 5.97), (-.1, 5.97), (-.1, 2.1), (5.05, 2.1), (5.05, 1.9), label="note on/off", at=(.05, 2.3), ha="left")
for x in ("png", "svg"): fig.savefig(f"{OUT}/1_system.{x}", dpi=130, bbox_inches="tight", facecolor="white")

# ---------- 2. circuits ----------
def circuit(name, title, osc):
    with schemdraw.Drawing(file=f"{OUT}/{name}.svg", show=False) as d:
        d.config(fontsize=12, unit=2.4, color=INK, bgcolor="white", margin=.5)
        if osc:
            d += e.Dot(open=True).label("Vtune", "left")
            d += e.Resistor().right().label("Rt\n2.2 kΩ")
            d += (a := e.Dot())
            d += e.Varactor().down().reverse().label("D1\nSMV1231", "bottom"); d += e.Ground()
            d += e.Capacitor().right().at(a.center).label("C1\n5.6 pF")
            d += e.Inductor2().right().label("L1\n8.2 nH", "bottom")
        else:
            d += e.Dot(open=True).label("from\npad", "left")
            d += e.Capacitor().right().label("C5\n10 pF")
            d += (a := e.Dot())
            d += e.Capacitor().down().label("C6\n1.3 pF", "bottom"); d += e.Ground()
            d += e.Inductor2().right().at(a.center).label("L4\n1.2 nH")
            d += e.Resistor().right().label("Rstab\n10 Ω", "bottom")
        d += (b := e.Dot())
        d += e.Resistor().up().at(b.center).label("Rb1\n3.6 kΩ" if osc else "Rb2\n6.8 kΩ"); d += e.Vdd().label("3 V")
        d += e.Line().right().at(b.center).length(1.2)
        d += (q := e.BjtNpn(circle=True).anchor("base"))
        d += e.Label().at((q.center[0]+.75, q.center[1])).label(("Q1" if osc else "Q2")+"\nBFP420", "right")
        if osc:
            d += e.Line().down().at(q.emitter).length(.5); d += (m := e.Dot())
            d += e.Capacitor().down().label("C2\n1 pF", "top"); d += e.Ground()
            d += e.Line().right().at(m.center).length(1.7)
            d += e.Resistor().down().label("Re\n47 Ω", "bottom"); d += e.Ground()
        else:
            d += e.Line().down().at(q.emitter).length(.5); d += e.Ground()
        d += e.Line().up().at(q.collector).length(.9); d += (c := e.Dot())
        d += e.Inductor2().up().label("Lc1\n22 nH" if osc else "Lc2\n22 nH", "bottom")
        if not osc: d += e.Resistor().up().label("Rc\n47 Ω", "bottom")
        d += e.Vdd().label("3 V")
        d += e.Line().right().at(c.center).length(2 if osc else 3.4)
        if osc:
            d += e.Capacitor().right().label("C4\n10 pF")
            d += e.Dot(open=True).label("to pad\n50 Ω", "right")
        else:
            d += (n := e.Dot())
            d += e.Capacitor().down().label("C7\n0.2 pF", "bottom"); d += e.Ground()
            d += e.Inductor2().right().at(n.center).label("L5\n1.8 nH")
            d += e.Capacitor().right().label("C8\n10 pF")
            d += e.Dot(open=True).label("to mixer\n50 Ω", "right")
circuit("2_oscillator", "", True); circuit("3_amplifier", "", False)
