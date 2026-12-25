"""First-glance pages of the report: the rack in the middle, one arrow from each part to the circuit behind it. Lead, bass, pad: svg/vue.svg, vue_basse.svg, vue_nappe.svg.
Needs svg/rack.png, rack_basse.png, rack_nappe.png (1920 x 924, same window size: the frames below are in pixels of those pictures).
Run: uv run --no-project --with matplotlib --with pillow python report/figure_vue.py
With "en" at the end: the same pictures in English (vue_en.py) for the README, figures/21_glance_lead.png, 22_glance_bass.png, 23_glance_pad.png."""
import os, sys, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.font_manager as fm, matplotlib.patheffects as pe
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch, Arc
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for f in os.listdir("fonts"):
    if f.endswith("ttf"): fm.fontManager.addfont("fonts/"+f)
plt.rcParams.update({"font.family": "Fira Sans", "font.size": 7.2, "svg.fonttype": "path"})
ANGLAIS = sys.argv[1:] == ["en"]
if ANGLAIS: from vue_en import en
else: en = lambda m: m
RE, BL, TE, INK, MU = "#c2313d", "#2a6fb0", "#00897b", "#1c1c1c", "#5b5a55"
W, H = 26.9, 16.05; RW = 13.8; RH = RW*924/1920; RX, RY = (W-RW)/2, (H-RH)/2; K = RW/1920
def page(png):
    global fig, ax
    fig = plt.figure(figsize=(W/2.54, H/2.54)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); t = ax.text; ax.text = lambda x, y, m, **k: t(x, y, en(m).replace("'", "’"), **k)
    ax.imshow(np.asarray(Image.open(f"svg/{png}.png").convert("RGB")), extent=(RX, RX+RW, RY, RY+RH), interpolation="none", zorder=2); ax.set(xlim=(0, W), ylim=(0, H))
def done(n):
    if ANGLAIS: fig.savefig("../figures/" + dict(vue="21_glance_lead", vue_basse="22_glance_bass", vue_nappe="23_glance_pad")[n] + ".png", dpi=190)
    else: fig.savefig(f"svg/{n}.svg")
    plt.close(fig); print(n)
def frame(col, *p): ax.add_patch(Rectangle((X(p[0]), Y(p[3])), (p[2]-p[0])*K, (p[3]-p[1])*K, fc="none", ec=col, lw=1.5, zorder=9))
X = lambda px: RX+px*K; Y = lambda py: RY+RH-py*K
# ---- small drawing tools, in centimetres from the corner (o) of a card
class Card:
    def __init__(s, n, x, y, w, h, title, ch, foot, col):
        s.x, s.y, s.c = x, y, col
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=.12", fc="white", ec=col, lw=1.1, zorder=5))
        badge(x+.36, y+h-.36, n, col); ax.text(x+.68, y+h-.37, title, weight="semibold", fontsize=8.4, va="center", color=INK, zorder=7)
        ax.text(x+w-.18, y+h-.37, ch, fontsize=6.8, va="center", ha="right", color=MU, zorder=7); ax.text(x+w/2, y+.27, foot, fontsize=7.2, va="center", ha="center", color=col, weight="medium", zorder=7)
    def w(s, *p, lw=1, c=INK): ax.plot([s.x+a for a, _ in p], [s.y+b for _, b in p], color=c, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=6)
    def ar(s, *p, c=INK): s.w(*p[:-1], (p[-1]), c=c); ax.annotate("", (s.x+p[-1][0], s.y+p[-1][1]), (s.x+p[-2][0], s.y+p[-2][1]), arrowprops=dict(arrowstyle="-|>,head_length=.35,head_width=.16", color=c, lw=1, shrinkA=0, shrinkB=0), zorder=6)
    def t(s, x, y, m, ha="center", c=INK, fs=6.9, **k): ax.text(s.x+x, s.y+y, m, ha=ha, va="center", color=c, fontsize=fs, zorder=8, **k)
    def dot(s, x, y): ax.add_patch(Circle((s.x+x, s.y+y), .05, fc=INK, ec="none", zorder=7))
    def pin(s, x, y): ax.add_patch(Circle((s.x+x, s.y+y), .06, fc="white", ec=INK, lw=1, zorder=7))
    def box(s, x, y, w, h, m, c=INK, fc="#f4f4f1", fs=6.9): ax.add_patch(Rectangle((s.x+x, s.y+y), w, h, fc=fc, ec=c, lw=1, zorder=6)); s.t(x+w/2, y+h/2, m, c=c, fs=fs)
    def gnd(s, x, y): [s.w((x-d, y-k*.07), (x+d, y-k*.07)) for k, d in enumerate((.17, .11, .05))]
    def R(s, x, y, l=.62, v=False, var=False):          # centre
        a, b = (.2, l) if v else (l, .2); ax.add_patch(Rectangle((s.x+x-a/2, s.y+y-b/2), a, b, fc="white", ec=INK, lw=1, zorder=7))
        if var: ax.annotate("", (s.x+x+.27, s.y+y+.27), (s.x+x-.27, s.y+y-.27), arrowprops=dict(arrowstyle="-|>,head_length=.25,head_width=.12", color=INK, lw=.8, shrinkA=0, shrinkB=0), zorder=8)
    def C(s, x, y, v=False):
        ax.add_patch(Rectangle((s.x+x-(.2 if v else .055), s.y+y-(.055 if v else .2)), .4 if v else .11, .11 if v else .4, fc="white", ec="none", zorder=6.5))
        for d in (-.055, .055): ax.plot(*(([s.x+x-.19, s.x+x+.19], [s.y+y+d]*2) if v else ([s.x+x+d]*2, [s.y+y-.19, s.y+y+.19])), color=INK, lw=1.3, zorder=7)
    def L(s, x, y, n=4, r=.1):
        ax.add_patch(Rectangle((s.x+x-n*r, s.y+y-.04), 2*n*r, .3, fc="white", ec="none", zorder=6.5))
        for k in range(n): ax.add_patch(Arc((s.x+x-n*r+r+2*k*r, s.y+y), 2*r, 2.4*r, theta1=0, theta2=180, color=INK, lw=1, zorder=7))
    def D(s, x, y, d, r=.13, fc=INK):                   # d: direction of the current
        u = dict(r=(1, 0), l=(-1, 0), u=(0, 1), d=(0, -1))[d]; n = (-u[1], u[0]); P = lambda a, b: (s.x+x+a*u[0]+b*n[0], s.y+y+a*u[1]+b*n[1])
        ax.add_patch(Polygon([P(-r, -r), P(-r, r), P(r, 0)], fc=fc, ec=INK, lw=.8, zorder=7)); ax.plot(*zip(P(r, -r), P(r, r)), color=INK, lw=1.3, zorder=7)
    def Q(s, x, y):                                     # base on the left at (x-.3, y); collector (x+.13, y+.33), emitter (x+.13, y-.33)
        ax.add_patch(Circle((s.x+x, s.y+y), .31, fc="white", ec=INK, lw=1, zorder=5.5)); s.w((x-.31, y), (x-.1, y)); ax.plot([s.x+x-.1]*2, [s.y+y-.17, s.y+y+.17], color=INK, lw=1.8, zorder=7); s.w((x-.1, y+.07), (x+.13, y+.22), (x+.13, y+.33)); s.ar((x-.1, y-.07), (x+.13, y-.22)); s.w((x+.13, y-.2), (x+.13, y-.33))
    def amp(s, x, y, m, h=.95, w=.95, fs=6.2): ax.add_patch(Polygon([(s.x+x, s.y+y-h/2), (s.x+x, s.y+y+h/2), (s.x+x+w, s.y+y)], fc="#f4f4f1", ec=INK, lw=1, zorder=6)); s.t(x+w*.34, y, m, fs=fs)
def badge(x, y, n, col): ax.add_patch(Circle((x, y), .22, fc=col, ec="white", lw=1, zorder=12)); ax.text(x, y-.012, str(n), color="white", weight="bold", fontsize=7.6, ha="center", va="center", zorder=13)
def link(n, col, panel, pts):
    frame(col, *panel); h = [pe.Stroke(linewidth=3.6, foreground="white"), pe.Normal()]
    ax.plot(*zip(*pts[:-1], pts[-1]), color=col, lw=1.5, zorder=10, path_effects=h, solid_joinstyle="round"); ax.annotate("", pts[-1], pts[-2], arrowprops=dict(arrowstyle="-|>,head_length=.5,head_width=.24", color=col, lw=1.5, shrinkA=0, shrinkB=0), zorder=11); badge(*pts[0], n, col)
CW, CH, G = 6.2, 3.75, .7; T = H-CH-.05; B = .05; col = lambda k: .05+k*(CW+(W-.1-4*CW)/3); SW = 5.6; SH = 3.3
def ladder(c):
    a, b = 2.35, 1.2; c.box(.62, b-.12, 1.03, a-b+.24, "paire\nd'entrée", fs=6.3); c.ar((.15, (a+b)/2), (.62, (a+b)/2)); c.w((1.65, a), (5.35, a), (5.35, b), (1.65, b))
    for k in range(4):
        q = 2.0+.85*k; c.D(q, a, "l"); c.D(q, b, "l"); n = q+.42; c.w((n, a), (n, b)); c.C(n, (a+b)/2, True); [c.dot(n, z) for z in (a, b)]
    c.w((5.35, (a+b)/2), (5.6, (a+b)/2)); c.t(5.72, (a+b)/2, "+", fs=8); c.ar((4.97, a), (4.97, 2.85), (1.15, 2.85), (1.15, a+.12), c=BL); c.t(3.1, 3.0, "résonance", c=BL, fs=6.6); c.ar((1.15, b-.12), (1.15, .62)); c.t(1.3, .8, "I", "left")
def clipper(c):
    y = 2.05; c.ar((.3, y), (.85, y)); c.amp(.85, y, "gain"); c.w((1.8, y), (5.1, y)); c.R(2.4, y, .55); c.dot(3.15, y); c.dot(3.95, y); c.w((3.15, y), (3.15, .85)); c.w((3.95, y), (3.95, .85)); c.D(3.15, 1.45, "d"); c.D(3.95, 1.7, "u"); c.D(3.95, 1.2, "u"); c.gnd(3.15, .85); c.gnd(3.95, .85); c.pin(5.1, y)
    u = np.linspace(0, 4*np.pi, 120); v = np.clip(1.6*np.sin(u), -1, .55); ax.plot(c.x+4.55+u*.1, c.y+2.72+v*.24, color=BL, lw=1.2, zorder=7)
def vca(c):
    y = 1.55; c.ar((.45, y), (1.9, y)); c.t(1.1, y+.24, "du filtre"); c.amp(1.9, y, "LM13700", 1.25, 1.5); c.ar((3.4, y), (4.9, y)); c.t(4.2, y+.24, "vers la distorsion", fs=6.4); c.ar((2.6, 2.55), (2.6, y+.33), c=BL); c.t(2.72, 2.38, "commande : note, accent", "left", BL, fs=6.6)
def envelope(c):
    y = 2.35; c.pin(.4, y); c.t(.4, y+.27, "+"); c.w((.46, y), (.9, y)); c.w((.9, y), (1.3, y+.24)); c.w((1.35, y), (3.5, y)); c.t(1.1, y+.5, "début de note", c=MU, fs=6.4); c.dot(1.85, y); c.dot(2.75, y)
    c.w((1.85, y), (1.85, 1.0)); c.C(1.85, 1.7, True); c.gnd(1.85, 1.0); c.t(1.58, 1.7, "C", "right"); c.w((2.75, y), (2.75, 1.0)); c.R(2.75, 1.7, .6, True, True); c.gnd(2.75, 1.0); c.t(3.05, 1.6, "R", "left"); c.ar((3.5, y), (3.9, y))
    u = np.linspace(0, 1, 60); c.w((4.1, 1.2), (4.1, 2.75), c=MU, lw=.7); c.w((4.1, 1.2), (5.95, 1.2), c=MU, lw=.7); ax.plot(c.x+np.r_[4.15, 4.25, 4.25+u*1.6], c.y+np.r_[1.2, 2.6, 1.2+1.4*np.exp(-3.2*u)], color=BL, lw=1.5, zorder=7); c.t(5.05, 1.0, "ouverture du filtre", c=MU, fs=6.4)
def lfo(c, rows=((2.5, "volume", "trémolo"), (1.85, "filtre", "wobble"), (1.2, "hauteur", "vibrato"))):
    u = np.linspace(0, 1, 100); ax.plot(c.x+.3+u*1.7, c.y+1.85+.5*np.sin(2*np.pi*1.5*u), color=TE, lw=1.6, zorder=7); c.w((2.15, 1.85), (2.55, 1.85)); c.w((2.55, rows[0][0]), (2.55, rows[-1][0])); c.dot(2.55, 1.85)
    for y, m, n in rows: c.ar((2.55, y), (3.0, y)); c.box(3.0, y-.22, 1.15, .44, m, TE, "#e9f4f2"); c.t(4.3, y, n, "left", MU)
# ==================== page 1: the lead
page("rack")
# ---- top: the oscillator, the mixer, the filter, the distortion
c = Card(3, col(0), T, CW, CH, "Oscillateur à 2,4 GHz", "ch. 7", "Résistance négative : l'oscillation démarre seule", RE)
y = 1.95; c.w((.45, y), (3.55, y)); c.pin(.45, y); c.t(.45, y+.27, "Vtune"); c.dot(.95, y); c.w((.95, y), (.95, .95)); c.D(.95, 1.45, "u"); c.C(.95, 1.62, True); c.gnd(.95, .95); c.t(.68, 1.45, "D1", "right"); c.C(1.55, y); c.t(1.55, y+.36, "C1"); c.L(2.45, y); c.t(2.45, y+.36, "L1"); c.Q(3.86, y)
c.w((3.99, y+.33), (3.99, 2.72), (5.0, 2.72)); c.pin(5.0, 2.72); c.t(5.12, 2.72, "2,4 GHz", "left", RE, weight="semibold"); c.w((3.99, y-.33), (3.99, .85)); c.dot(3.99, 1.45); c.C(3.99, 1.15, True); c.gnd(3.99, .85); c.t(3.72, 1.15, "C2", "right"); c.w((3.99, 1.45), (4.75, 1.45), (4.75, .85)); c.R(4.75, 1.15, .4, True); c.gnd(4.75, .85); c.t(4.95, 1.15, "Re", "left"); c.t(4.28, y, "BFP420", "left")
c = Card(5, col(1), T, CW, CH, "Mélangeur et diviseur", "ch. 3", "Note = (fréquence − 2,4 GHz) ÷ 4096", RE)
y = 2.0; c.ar((.3, y), (1.75, y)); c.t(.95, y+.24, "2,4018 GHz", c=RE); ax.add_patch(Circle((c.x+2.03, c.y+y), .28, fc="#f4f4f1", ec=INK, lw=1, zorder=6)); d = .17; c.w((2.03-d, y-d), (2.03+d, y+d)); c.w((2.03-d, y+d), (2.03+d, y-d)); c.ar((2.03, .95), (2.03, y-.28)); c.t(2.15, 1.05, "2,4 GHz fixe", "left", RE); c.ar((2.31, y), (3.75, y)); c.t(3.0, y+.24, "1,8 MHz"); c.box(3.75, y-.3, 1.0, .6, "÷ 4096"); c.ar((4.75, y), (5.8, y)); c.t(5.35, y+.24, "440 Hz", c=BL, weight="semibold")
c = Card(6, col(2), T, CW, CH, "Filtre en échelle de diodes", "ch. 10", "Un seul courant déplace toute la coupure", BL)
ladder(c)
c = Card(9, col(3), T, CW, CH, "Distorsion", "ch. 10", "Un côté est écrêté plus tôt que l'autre", BL)
clipper(c)
# ---- left: the pad, the buffer. Right: the volume, the PLL
yT, yB = H/2+.12, H/2-SH-.12
c = Card(11, .05, yT, SW, SH, "Nappe : six notes", "ch. 10", "Une seule source (générateur à concevoir)", BL)
y = 1.7; c.t(.52, y+.27, "2,4 GHz", c=RE); c.ar((.15, y), (.95, y)); c.box(.95, y-.28, .8, .56, "÷ 600"); c.w((1.75, y), (2.05, y)); c.w((2.05, y+.68), (2.05, y-.68)); c.dot(2.05, y)
for d, m in ((.68, "÷ n1"), (0, "÷ n2"), (-.68, "÷ n6")): c.ar((2.05, y+d), (2.4, y+d)); c.box(2.4, y+d-.2, .75, .4, m, fs=6.6); c.w((3.15, y+d), (3.55, y+d))
c.t(2.78, y-.34, "···", fs=7); c.w((3.55, y+.68), (3.55, y-.68)); c.dot(3.55, y); c.ar((3.55, y), (3.9, y)); c.box(3.9, y-.28, .85, .56, "filtre"); c.ar((4.75, y), (5.4, y))
c = Card(4, .05, yB, SW, SH, "Tampon : deux cellules", "ch. 6, 8, 9", "Presque sans perte à l'aller, fermé au retour", RE)
y = 2.0; c.w((.2, y), (3.0, y)); c.pin(.2, y); [c.dot(q, y) for q in (.75, 2.2)]; c.R(1.48, y, .7); c.t(1.48, y+.27, "130 Ω")
for q in (.75, 2.2): c.w((q, y), (q, .95)); c.R(q, 1.45, .6, True); c.gnd(q, .95)
c.t(.95, 1.45, "75 Ω", "left"); c.t(2.4, 1.45, "75 Ω", "left"); c.amp(3.0, y, "BFP420", 1.1, 1.25); c.ar((4.25, y), (5.0, y)); c.t(5.22, y, "× 2", c=RE, weight="semibold", fs=8); c.t(1.48, .78, "", fs=6.4); c.t(1.48, .66, "atténuateur", c=MU, fs=6.4); c.t(3.98, 1.13, "amplificateur\nadapté à 50 Ω", c=MU, fs=6.4)
xr = W-SW-.05; c = Card(8, xr, yT, SW, SH, "Volume (VCA)", "ch. 10", "Le gain suit un courant de commande", BL)
vca(c)
c = Card(2, xr, yB, SW, SH, "Boucle à verrouillage (PLL)", "ch. 9", "L'oscillateur est comparé sans cesse au quartz", RE)
y = 2.1; c.box(.12, y-.25, .76, .5, "quartz"); c.ar((.88, y), (1.12, y)); c.box(1.12, y-.3, 1.28, .6, "compare\nles phases", fs=6.2); c.ar((2.4, y), (2.65, y)); c.box(2.65, y-.25, .68, .5, "filtre"); c.ar((3.33, y), (3.9, y)); c.t(3.6, y+.4, "Vtune", fs=6.4); c.box(3.9, y-.25, .7, .5, "VCO", RE, "#fbeced"); c.ar((4.6, y), (5.4, y)); c.dot(4.9, y); c.t(5.0, y+.42, "2,4 GHz", c=RE); c.ar((4.9, y), (4.9, 1.0), (3.45, 1.0)); c.box(2.75, .77, .7, .46, "÷ N"); c.ar((2.75, 1.0), (1.77, 1.0), (1.77, y-.3)); c.t(3.65, .8, "N choisit la note", "left", MU, fs=6.2)
# ---- bottom: how to read, the sequencer, the envelope, the LFO
c = Card(1, col(1), B, CW, CH, "Séquenceur et arpège", "ch. 11", "Chaque note devient un nombre N", TE)
for k in range(8):
    on = k in (0, 2, 3, 5, 6); ax.add_patch(Rectangle((c.x+.25+k*.2, c.y+1.5+(.2*(k % 4) if on else 0)), .17, .17, fc=TE if on else "#d9e8e6", ec="none", zorder=6))
c.t(1.03, 1.27, "pas joués", c=MU, fs=6.4); c.ar((1.85, 1.8), (2.1, 1.8)); c.box(2.1, 1.3, 1.4, 1.0, "micro-\ncontrôleur", TE, "#e9f4f2"); c.ar((3.5, 2.08), (4.05, 2.08)); c.t(4.15, 2.08, "N, vers la PLL", "left", fs=6.6); c.ar((3.5, 1.52), (4.05, 1.52)); c.t(4.15, 1.52, "début et fin,\nvers l'enveloppe", "left", fs=6.6)
c = Card(7, col(2), B, CW, CH, "Enveloppe", "ch. 10", "Le condensateur se vide : t = 2,3 RC", BL)
envelope(c)
c = Card(10, col(3), B, CW, CH, "Oscillateur lent (LFO)", "ch. 11", "De 0,03 à 20 Hz : il fait bouger le son", TE)
lfo(c)
x = col(0)+.1; ax.text(x, B+CH-.3, "Comment lire cette page", weight="semibold", fontsize=9, va="center")
ax.text(x, B+CH-.65, "Les numéros suivent le trajet d'une note :\n1 choisir la note   2 régler la fréquence\n3 osciller   4 protéger   5 ramener au son\n6 et 7 former le timbre   8 doser   9 colorer\n10 fait bouger le son   11 joue les accords", fontsize=7.4, va="top", linespacing=1.12, color=INK)
for k, (q, m) in enumerate(((RE, "Partie à 2,4 GHz, cœur du projet"), (BL, "Partie audio"), (TE, "Partie numérique"), (None, "Pas de circuit : batterie, écho, réverbération"))): q and ax.add_patch(Rectangle((x, B+.98-k*.32), .26, .2, fc=q, ec="none")); ax.text(x+(.4 if q else 0), B+1.08-k*.32, m, fontsize=7.2, va="center")
# ---- arrows: (panel in pixels of the picture), then the path in centimetres
t0, b0 = T, B+CH; up, dn = (RY+RH+T)/2, (RY+B+CH)/2
link(3, RE, (231, 77, 468, 377), [(X(420), Y(97)), (X(420), up), (4.6, up), (4.6, t0)])
link(5, RE, (477, 77, 771, 377), [(X(640), Y(97)), (X(640), t0)])
link(6, BL, (781, 77, 1370, 377), [(X(1120), Y(97)), (X(1120), t0)])
link(9, BL, (1379, 77, 1649, 377), [(X(1590), Y(97)), (X(1590), up), (22.3, up), (22.3, t0)])
link(11, BL, (9, 281, 222, 375), [(RX-.24, Y(328)), (.05+SW, Y(328))])
link(4, RE, (9, 550, 222, 608), [(RX-.24, Y(579)), (.05+SW, Y(579))])
link(8, BL, (1658, 77, 1914, 377), [(RX+RW+.24, Y(227)), (xr, Y(227))])
link(2, RE, (1401, 618, 1914, 774), [(RX+RW+.24, Y(696)), (xr, Y(696))])
link(1, TE, (9, 618, 1392, 917), [(X(500), Y(900)), (X(500), b0)])
link(7, BL, (829, 386, 1240, 609), [(X(1074), Y(596)), (X(1074), b0)])
link(10, TE, (1249, 386, 1914, 609), [(X(1396.5), Y(596)), (X(1396.5), dn), (21.6, dn), (21.6, b0)])
frame(TE, 231, 386, 820, 609); done("vue")
# ==================== page 2: the bass
page("rack_basse"); seqy = 718
c = Card(2, col(0), T, CW, CH, "PLL et oscillateur", "ch. 7, 9", "Même circuit que pour l'arpège", RE)
y = 2.15; c.box(.2, y-.27, .85, .54, "quartz"); c.ar((1.05, y), (1.45, y)); c.box(1.45, y-.27, .85, .54, "PLL"); c.ar((2.3, y), (3.0, y)); c.t(2.62, y+.24, "Vtune", fs=6.4); c.box(3.0, y-.27, .95, .54, "VCO", RE, "#fbeced"); c.ar((3.95, y), (5.9, y)); c.t(4.95, y+.25, "2,398225 GHz", c=RE); c.dot(4.3, y); c.ar((4.3, y), (4.3, 1.05), (1.87, 1.05), (1.87, y-.27)); c.box(2.65, .8, .95, .5, "÷ N"); c.t(3.12, .64, "N = 599 + 2225/4000", c=MU, fs=6.4)
c = Card(5, col(1), T, CW, CH, "Diviseur et formes d'onde", "ch. 10", "Les bits du compteur dessinent l'onde", BL)
y = 1.95; c.ar((.12, y), (1.13, y)); c.t(.6, y+.24, "0,225 MHz", c=RE, fs=6.2); c.box(1.13, y-.35, 1.02, .7, "compteur\n÷ 4096", fs=6.2); c.w((2.15, y), (2.35, y)); c.w((2.35, y+.75), (2.35, y-.75)); c.dot(2.35, y)
for d, m in ((.75, "dent de scie"), (0, "carré"), (-.75, "sous-octave")): c.ar((2.35, y+d), (2.75, y+d)); c.t(4.5, y+d, m, "left", MU, 6.6)
k = np.linspace(0, 1, 200); f = lambda v, d: ax.plot(c.x+2.9+k*1.4, c.y+y+d+.2*v, color=BL, lw=1.2, zorder=7)
f(2*((k*4) % 1)-1, .75); f(np.where((k*4) % 1 < .5, 1, -1), 0); f(np.where((k*2) % 1 < .5, 1, -1), -.75)
c = Card(6, col(2), T, CW, CH, "Filtre en échelle de diodes", "ch. 10", "Beaucoup de résonance : le son « acid »", BL); ladder(c)
c = Card(10, col(3), T, CW, CH, "Distorsion", "ch. 10", "Un côté est écrêté plus tôt que l'autre", BL); clipper(c)
c = Card(4, .05, yT, SW, SH, "Tampon : éviter l'accrochage", "ch. 9", "Sans la seconde cellule, la note se perd", RE)
o, y, z = 2.75, 1.35, 2.35/620; ax.add_patch(Rectangle((c.x+o-560*z, c.y+y), 1120*z, .55, fc="#f6d9dc", ec="none", zorder=6)); ax.add_patch(Rectangle((c.x+o-8*z, c.y+y), 16*z, .8, fc=RE, ec="none", zorder=7)); c.ar((.15, y), (5.45, y)); c.w((o+225*z, y), (o+225*z, y+.95), c=BL, lw=1.6)
c.t(o+225*z+.1, y+.98, "note : + 225 kHz", "left", BL, 6.2); c.t(o-.12, y+1.02, "référence", "right", RE, 6.4); c.t(o-1.2, y+.28, "1 cellule", c=RE, fs=6.4); c.t(o, y-.22, "2,398 GHz", fs=6.4); c.t(o, y-.52, "1 cellule : ± 560 kHz      2 cellules : ± 8 kHz", c=MU, fs=6.4)
c = Card(1, .05, yB, SW, SH, "Notes, accents, glissés", "ch. 11", "Trois informations pour chaque pas", TE)
for r, (m, on) in enumerate((("note", (1, 1, 1, 1, 0, 1, 1, 1)), ("accent", (1, 0, 0, 1, 0, 0, 0, 1)), ("glissé", (0, 0, 1, 0, 0, 0, 0, 1)))):
    q = 2.3-.45*r; c.t(.15, q, m, "left", fs=6.4); [ax.add_patch(Rectangle((c.x+.85+j*.2, c.y+q-.09), .17, .18, fc=TE if v else "#d9e8e6", ec="none", zorder=6)) for j, v in enumerate(on)]
c.ar((2.45, 1.85), (2.65, 1.85)); c.box(2.65, 1.4, 1.25, .9, "micro-\ncontrôleur", TE, "#e9f4f2", 6.4)
for q, m in ((2.17, "N : la PLL"), (1.85, "enveloppe"), (1.53, "accent")): c.ar((3.9, q), (4.25, q)); c.t(4.33, q, m, "left", fs=6.4)
c = Card(9, xr, yT, SW, SH, "Volume (VCA)", "ch. 10", "Le gain suit un courant de commande", BL); vca(c)
c = Card(3, xr, yB, SW, SH, "Une référence pour elle seule", "ch. 9", "Basse et arpège ne se croisent jamais", RE)
y, o, z = 1.15, .75, .42; c.ar((.15, y), (5.45, y)); [(c.w((o+z*g, y), (o+z*g, y+1.2), c=GR, lw=2), c.t(o+z*g-.3, y+1.36, m, "left", fs=6.4)) for g, m in ((0, "2,398"), (2, "2,400 GHz"))] if (GR := "#8b8a84") else 0
for a, b, q, m, p in ((.17, 1.27, "#d95926", "basse", 1.0), (2.54, 8.6, BL, "arpège", 5.4)): ax.add_patch(Rectangle((c.x+o+z*a, c.y+y), z*(b-a), .75, fc=q, alpha=.3, ec="none", zorder=6)); c.t(o+z*p, y+.38, m, c=q, fs=6.4, weight="semibold")
c.t(2.8, y-.22, "fréquence des oscillateurs", c=MU, fs=6.4)
c = Card(11, col(0), B, CW, CH, "Glissement entre deux notes", "ch. 9", "La PLL suit une suite de petits sauts", RE)
u = np.linspace(0, 1, 13); v = 1-np.exp(-3.2*u); c.w((.5, 1.05), (.5, 2.85), c=MU, lw=.7); c.w((.5, 1.05), (4.3, 1.05), c=MU, lw=.7); ax.step(c.x+np.r_[.5, 1.0+u*2.6, 4.2], c.y+1.2+1.4*np.r_[0, v, v[-1]], where="post", color=RE, lw=1.4, zorder=7); w = np.linspace(0, 1, 80); ax.plot(c.x+1.0+w*2.6, c.y+1.2+1.4*(1-np.exp(-3.2*w)), color=INK, lw=.8, ls=(0, (3, 2)), zorder=6)
c.t(.62, 2.85, "fréquence", "left", MU, 6.4); c.t(2.4, .82, "temps", c=MU, fs=6.4); c.t(4.45, 2.35, "N est réécrit\ntoutes les\n50 µs", "left", RE, 6.6)
c = Card(8, col(1), B, CW, CH, "Accent", "ch. 10", "Des accents rapprochés ouvrent plus le filtre", BL)
y = 2.35; c.ar((.25, y), (.75, y)); c.t(.5, y+.25, "accent", c=MU, fs=6.4); c.D(.95, y, "r"); c.w((.75, y), (2.9, y)); c.R(1.55, y, .5); c.dot(2.2, y); c.w((2.2, y), (2.2, 1.05)); c.C(2.2, 1.7, True); c.gnd(2.2, 1.05); c.t(1.93, 1.7, "C2", "right"); c.ar((2.9, y), (3.2, y))
k = np.linspace(0, 3, 300); e, q = 0, []
for t_ in k: e += ((1-e)*6 if t_ % 1 < .35 else -e*1.1)*.01; q.append(e)
c.w((3.45, 1.2), (3.45, 2.8), c=MU, lw=.7); c.w((3.45, 1.2), (5.95, 1.2), c=MU, lw=.7); ax.plot(c.x+3.5+k*.8, c.y+1.2+np.array(q)*1.55, color=BL, lw=1.5, zorder=7); c.t(4.7, 1.0, "trois accents de suite", c=MU, fs=6.4)
c = Card(7, col(2), B, CW, CH, "Enveloppe", "ch. 10", "Le condensateur se vide : t = 2,3 RC", BL); envelope(c)
c = Card(12, col(3), B, CW, CH, "Oscillateur lent (LFO)", "ch. 11", "De 0,03 à 20 Hz : il fait bouger le son", TE); lfo(c)
link(2, RE, (231, 77, 468, 377), [(X(420), Y(97)), (X(420), up), (4.6, up), (4.6, t0)]); link(5, BL, (477, 77, 771, 377), [(X(640), Y(97)), (X(640), t0)]); link(6, BL, (781, 77, 1370, 377), [(X(1210), Y(97)), (X(1210), t0)]); link(10, BL, (1379, 77, 1649, 377), [(X(1590), Y(97)), (X(1590), up), (22.3, up), (22.3, t0)])
link(4, RE, (9, 550, 222, 608), [(RX-.36, Y(579)), (RX-.36, yT+.55), (.05+SW, yT+.55)]); link(1, TE, (9, 682, 1392, 756), [(RX-.36, Y(718)), (.05+SW, Y(718))]); link(9, BL, (1658, 77, 1914, 377), [(RX+RW+.24, Y(227)), (xr, Y(227))]); link(3, RE, (1401, 618, 1914, 774), [(RX+RW+.24, Y(696)), (xr, Y(696))])
link(11, RE, (231, 386, 744, 609), [(X(458), Y(596)), (X(458), dn), (5.0, dn), (5.0, b0)]); link(8, BL, (148, 713, 1381, 731), [(X(767), Y(722)), (X(767), b0)]); link(7, BL, (753, 386, 1214, 609), [(X(1074), Y(596)), (X(1074), b0)]); link(12, TE, (1223, 386, 1914, 609), [(X(1396.5), Y(596)), (X(1396.5), dn), (21.6, dn), (21.6, b0)]); done("vue_basse")
# ==================== page 3: the pad
page("rack_nappe"); TODO = "#b36b00"
def todo(c, m="à concevoir"): c.t(5.98, 2.98, m, "right", TODO, 6.6, weight="semibold")
c = Card(4, col(0), T, CW, CH, "De 2,4 GHz à une note", "ch. 10", "Des divisions entières, sans PLL par note", RE)
y = 2.35; c.ar((.15, y), (1.15, y)); c.t(.62, y+.24, "2,4 GHz", c=RE); c.box(1.15, y-.28, .95, .56, "÷ 600"); c.ar((2.1, y), (3.3, y)); c.t(2.7, y+.24, "4 MHz"); c.box(3.3, y-.28, 1.15, .56, "÷ 20 408"); c.ar((4.45, y), (5.9, y)); c.t(5.2, y+.24, "196 Hz (sol)", c=BL, weight="semibold", fs=6.6)
c.t(3.1, 1.45, "Les 4 notes de l'image :", c=MU, fs=6.6); c.t(3.1, 1.08, "n = 32 396   27 242   22 908   20 408", fs=6.9)
c = Card(5, col(1), T, CW, CH, "Générateur de notes", "ch. 10", "Ce bloc, répété pour chacune des 6 notes", TE); todo(c)
for q, m, s in ((2.45, "÷ n", "scie"), (1.85, "÷ m", "scie désaccordée"), (1.25, "÷ 2n", "sous-octave")): c.ar((.35, q), (.75, q)); c.box(.75, q-.21, .85, .42, m, TE, "#e9f4f2"); c.t(1.72, q+.15, s, "left", MU, 6.1); c.w((1.6, q), (3.55, q))
c.w((.35, 2.45), (.35, 1.25)); c.w((.1, 1.85), (.35, 1.85)); c.dot(.35, 1.85); c.w((3.55, 2.45), (3.55, 1.25)); c.dot(3.55, 1.85); ax.add_patch(Circle((c.x+3.95, c.y+1.85), .22, fc="#f4f4f1", ec=INK, lw=1, zorder=6)); c.t(3.95, 1.84, "+", fs=9); c.w((3.55, 1.85), (3.73, 1.85)); c.ar((4.17, 1.85), (4.45, 1.85)); c.box(4.45, 1.55, .95, .6, "sortie\n1 bit + RC", fs=6); c.ar((5.4, 1.85), (5.95, 1.85))
c = Card(7, col(2), T, CW, CH, "Un filtre pour six notes", "ch. 10", "Accord complet : passage à vérifier", BL); ladder(c); c.t(.32, 2.18, "6\nnotes", c=BL, fs=6.2)
c = Card(8, col(3), T, CW, CH, "Ensemble", "ch. 10", "Circuit du commerce : trois lignes à retard", BL)
y = 1.9; c.w((.2, y), (.6, y)); c.w((.6, y+.7), (.6, y-.7)); c.dot(.6, y); k = np.linspace(0, 1, 80)
for j, d in enumerate((.7, 0, -.7)): c.ar((.6, y+d), (1.0, y+d)); c.box(1.0, y+d-.2, 1.0, .4, "retard", fs=6.6); ax.plot(c.x+2.25+k*1.1, c.y+y+d+.15*np.sin(2*np.pi*(1.2*k+j/3)), color=TE, lw=1.2, zorder=7); c.w((2.0, y+d), (2.15, y+d)); c.w((3.45, y+d), (3.75, y+d))
c.w((3.75, y+.7), (3.75, y-.7)); c.dot(3.75, y); c.ar((3.75, y), (4.3, y)); c.t(4.4, y, "son large,\nen stéréo", "left", BL, 6.6)
c = Card(11, .05, yT, SW, SH, "Six voix", "ch. 10", "Le circuit en joue 6, l'interface jusqu'à 14", TE)
for j in range(6):
    v = 1 if j < 4 else (.55, .3)[j-4]; ax.add_patch(Rectangle((c.x+.4+j*.5, c.y+1.0), .36, 1.35, fc="#e4efed", ec="none", zorder=6)); ax.add_patch(Rectangle((c.x+.4+j*.5, c.y+1.0), .36, 1.35*v, fc=TE, alpha=1 if j < 4 else .55, ec="none", zorder=7)); c.t(.58+j*.5, .78, str(j+1), c=MU, fs=6.4)
c.t(3.55, 2.05, "4 notes tenues", "left", TE, 6.8); c.t(3.55, 1.35, "2 notes de\nl'accord précédent\nqui s'éteignent", "left", MU, 6.4)
c = Card(2, .05, yB, SW, SH, "Séquence de la nappe", "ch. 11", "Tenir ou relancer l'accord à chaque pas", TE)
for j in range(8): v = {0: TE, 4: TE, 7: "#e4efed"}.get(j, "#8cc4be"); ax.add_patch(Rectangle((c.x+.3+j*.27, c.y+1.65), .24, .4, fc=v, ec="none", zorder=6))
c.t(1.35, 1.38, "jouer, tenir, éteindre", c=MU, fs=6.4); c.ar((2.55, 1.85), (2.9, 1.85)); c.box(2.9, 1.4, 1.25, .9, "micro-\ncontrôleur", TE, "#e9f4f2", 6.4); c.ar((4.15, 2.05), (4.45, 2.05)); c.t(4.52, 2.05, "les n", "left", fs=6.6); c.ar((4.15, 1.65), (4.45, 1.65)); c.t(4.52, 1.65, "volumes", "left", fs=6.6)
c = Card(9, xr, yT, SW, SH, "Mélange final", "ch. 11", "Circuit du commerce", BL)
for q, m in ((2.35, "arpège"), (1.95, "basse"), (1.55, "nappe"), (1.15, "batterie")): c.t(1.35, q, m, "right", BL if m == "nappe" else INK, 6.8, weight="semibold" if m == "nappe" else "normal"); c.w((1.5, q), (1.8, q)); c.R(2.1, q, .55); c.w((2.38, q), (2.9, q))
c.w((2.9, 2.35), (2.9, 1.15)); c.dot(2.9, 1.75); c.ar((2.9, 1.75), (3.3, 1.75)); c.amp(3.3, 1.75, "+", 1.0, 1.0, 9); c.ar((4.3, 1.75), (5.3, 1.75)); c.t(4.85, 1.98, "sortie")
c = Card(3, xr, yB, SW, SH, "Une source partagée", "ch. 9, 10", "La nappe n'ajoute aucun oscillateur", RE)
y = 1.75; c.box(.2, y-.4, 1.6, .8, "PLL fixe\n2,4 GHz", RE, "#fbeced"); c.w((1.8, y), (2.3, y)); c.w((2.3, y+.45), (2.3, y-.45)); c.dot(2.3, y); c.ar((2.3, y+.45), (2.8, y+.45)); c.t(2.9, y+.45, "mélangeur de l'arpège", "left", fs=6.8); c.ar((2.3, y-.45), (2.8, y-.45)); c.t(2.9, y-.45, "÷ 600, vers la nappe", "left", BL, 6.8, weight="semibold")
c = Card(1, col(1), B, CW, CH, "Accord dans la gamme", "ch. 11", "Toujours juste : 7 notes possibles", TE)
for j, m in enumerate(("la", "si", "do", "ré", "mi", "fa", "sol")): on = m in ("si", "ré", "fa", "sol"); c.box(.25+j*.52, 1.95, .46, .5, m, TE, TE if on else "#e9f4f2", 6.8); c.t(.48+j*.52, 2.2, m, c="white" if on else TE, fs=6.8)
c.t(2.07, 2.72, "accord de sol, avec la 7e", c=MU, fs=6.6); c.ar((3.95, 2.2), (4.3, 2.2)); c.t(4.4, 2.2, "4 nombres n", "left", fs=6.8); c.ar((2.07, 1.85), (2.07, 1.45)); c.t(2.07, 1.2, "les voix bougent le moins possible", c=MU, fs=6.4)
c = Card(6, col(2), B, CW, CH, "Six volumes", "ch. 10", "Une commande numérique, un son analogique", BL)
y = 1.35; c.box(.2, 2.25, 1.15, .62, "micro-\ncontrôleur", TE, "#e9f4f2", 6.2); c.w((1.35, 2.56), (3.75, 2.56)); c.R(2.15, 2.56, .5); c.dot(2.8, 2.56); c.w((2.8, 2.56), (2.8, 2.0)); c.C(2.8, 2.25, True); c.gnd(2.8, 1.98); c.ar((3.75, 2.56), (3.75, y+.3)); c.t(3.9, 2.5, "courant de\ncommande", "left", MU, 6.2); c.ar((.9, y), (3.2, y)); c.t(1.75, y-.24, "une note", fs=6.6); c.amp(3.2, y, "LM13700", 1.1, 1.3); c.ar((4.5, y), (5.2, y)); c.t(5.55, y, "× 6", c=BL, weight="semibold", fs=8)
c = Card(10, col(3), B, CW, CH, "Oscillateur lent (LFO)", "ch. 11", "De 0,03 à 20 Hz : il fait bouger le son", TE); lfo(c, ((2.65, "volume", "trémolo"), (2.1, "filtre", "wobble"), (1.55, "hauteur", "vibrato"), (1.0, "largeur", "de l'impulsion")))
x = col(0)+.1; ax.text(x, B+CH-.3, "Où en est la nappe", weight="semibold", fontsize=9, va="center")
for q, m, d in ((B+2.95, "Conçu et simulé", "les six volumes (6)"), (B+2.12, "Déjà conçu pour les autres voix", "la source (3) et le filtre (7)"), (B+1.29, "À concevoir", "le générateur de notes (5)"), (B+.46, "Circuits du commerce", "l'ensemble (8) et le mélange (9)")): ax.text(x, q, m, fontsize=7.4, weight="semibold", va="center", color=TODO if m[0] == "À" else INK); ax.text(x, q-.34, d, fontsize=7.2, va="center", color=MU)
link(4, RE, (231, 77, 468, 377), [(X(420), Y(97)), (X(420), up), (4.6, up), (4.6, t0)]); link(5, TE, (477, 77, 771, 377), [(X(640), Y(97)), (X(640), t0)]); link(7, BL, (781, 77, 1370, 377), [(X(1120), Y(97)), (X(1120), t0)]); link(8, BL, (1379, 77, 1673, 377), [(X(1590), Y(97)), (X(1590), up), (22.3, up), (22.3, t0)])
link(11, TE, (9, 281, 222, 375), [(RX-.24, Y(328)), (.05+SW, Y(328))]); link(2, TE, (9, 762, 1392, 790), [(RX-.24, Y(775)), (.05+SW, Y(775))]); link(9, BL, (1683, 77, 1914, 377), [(RX+RW+.24, Y(227)), (xr, Y(227))]); link(3, RE, (1401, 618, 1914, 774), [(RX+RW+.24, Y(696)), (xr, Y(696))])
link(1, TE, (231, 386, 795, 609), [(X(767), Y(596)), (X(767), b0)]); link(6, BL, (804, 386, 1315, 609), [(X(1074), Y(596)), (X(1074), b0)]); link(10, TE, (1324, 386, 1914, 609), [(X(1396.5), Y(596)), (X(1396.5), dn), (21.6, dn), (21.6, b0)]); done("vue_nappe")
