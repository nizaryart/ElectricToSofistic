"""Architecture of the pad: figure 16, or the French version for the report with "fr". Run: uv run --no-project --with matplotlib pad/draw_arch.py [fr]"""
import os, sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import FancyBboxPatch, Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); FR = sys.argv[1:] == ["fr"]; OUT = HERE+("/../report/svg/pad.svg" if FR else "/../figures/16_pad_architecture.png")
if FR:
    import matplotlib.font_manager as fm; F = HERE+"/../report/fonts/"; [fm.fontManager.addfont(F+f) for f in os.listdir(F) if f.endswith("ttf")]; plt.rcParams["font.family"] = "Fira Sans"
L = lambda en, fr: fr if FR else en
INK, MUT = "#0b0b0b", "#52514e"
K = dict(done=("#e3eefb", "#2a78d6", 2.2, "-"), todo=("#fdf1dc", "#b87a14", 2.2, "-"), buy=("#f1f0ec", "#898781", 1.3, "--"))
fig, ax = plt.subplots(figsize=(11, 4.7) if FR else (15, 7.2)); ax.set(xlim=(0, 15), ylim=(.3, 6.4) if FR else (0, 7.2)); ax.axis("off")
def box(x, y, w, t, s, k, h=1.3):
    f, e, l, st = K[k]; ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=.1", fc=f, ec=e, lw=l, ls=st, zorder=2)); ax.text(x+w/2, y+h*.7, t, ha="center", va="center", weight="bold", size=11.5, color=INK, zorder=3); ax.text(x+w/2, y+h*.3, s, ha="center", va="center", size=9.5, color=MUT, zorder=3)
def wire(*p, label=None, at=None, ha="center"):
    for a, b in zip(p[:-2], p[1:-1]): ax.plot(*zip(a, b), color=INK, lw=1.5, zorder=1, solid_capstyle="round")
    ax.annotate("", p[-1], p[-2], arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.5, shrinkA=0, shrinkB=0), zorder=1)
    if label: ax.text(*at, label, size=9.5, color=INK, ha=ha, va="center")
if not FR: ax.text(.2, 6.85, "The pad: one 2.4 GHz source, six notes", size=16, weight="bold")
box(4.6, 4.9, 5.4, L("Microcontroller", "Microcontrôleur"), L("knobs, chords, 6 envelopes, LFO, filter movement", "réglages, accords, 6 enveloppes, LFO"), "todo")
box(.2, 2.6, 2.2, L("2.4 GHz source", "Source 2,4 GHz"), L("oscillator + PLL", "oscillateur + PLL"), "done"); box(3.0, 2.6, 1.9, "÷ 600", L("inside the PLL chip", "dans la PLL"), "done"); box(5.5, 2.6, 2.5, L("Note generator", "Générateur"), L("FPGA: 6 × (÷ n), waves", "FPGA : 6 × (÷ n), ondes"), "todo"); box(9.1, 2.6, 2.3, L("6 volume controls", "6 volumes"), L("3 × LM13700", "3 × LM13700"), "done"); box(12.3, 2.6, 2.4, L("Diode ladder filter", "Échelle de diodes"), L("shared by the 6 notes", "pour les 6 notes"), "done")
box(12.3, .5, 2.4, "Ensemble", L("3 delay chips", "3 lignes à retard"), "buy"); box(9.1, .5, 2.3, L("Mixer, reverb", "Mélangeur"), L("with lead, bass, drums", "avec les autres sons"), "buy")
wire((2.4, 3.25), (3.0, 3.25)); wire((4.9, 3.25), (5.5, 3.25)); ax.text(5.2, 2.35, L("4 MHz", "4 MHz"), size=9.5, ha="center"); wire((8.0, 3.25), (9.1, 3.25), label="6 notes", at=(8.55, 3.45)); wire((11.4, 3.25), (12.3, 3.25), label=L("chord", "accord"), at=(11.85, 3.45))
wire((6.1, 4.9), (6.1, 3.9), label=L("n of each note", "n de chaque note"), at=(6.0, 4.42), ha="right"); wire((9.6, 4.9), (9.6, 3.9), label=L("6 envelopes,\ntremolo", "6 enveloppes,\ntrémolo"), at=(9.75, 4.42), ha="left"); wire((10.0, 5.55), (13.5, 5.55), (13.5, 3.9), label=L("cutoff: envelope, wobble", "coupure : enveloppe, LFO"), at=(11.8, 5.75))
wire((13.5, 2.6), (13.5, 1.8)); wire((12.3, 1.15), (11.4, 1.15))
for x, k, t in ((.2, "done", L("Designed with real parts", "Conçu et simulé")), (3.0, "todo", L("Still to design", "À concevoir")), (5.0, "buy", L("Bought chip or effect", "Circuit du commerce"))): ax.add_patch(Rectangle((x, .55), .3, .22, fc=K[k][0], ec=K[k][1], lw=1.6, ls=K[k][3])); ax.text(x+.42, .66, t, va="center", size=10.5)
fig.savefig(OUT, dpi=125, bbox_inches="tight", facecolor="white")
