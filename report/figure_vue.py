"""First-glance page of the report: the rack in the middle, one arrow from each part to the circuit behind it. Writes svg/vue.svg (needs svg/rack.png, 1920 x 924).
Run: uv run --no-project --with matplotlib --with pillow python report/figure_vue.py"""
import os, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.font_manager as fm, matplotlib.patheffects as pe
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch, Arc
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for f in os.listdir("fonts"):
    if f.endswith("ttf"): fm.fontManager.addfont("fonts/"+f)
plt.rcParams.update({"font.family": "Fira Sans", "font.size": 7.2, "svg.fonttype": "path"})
RE, BL, TE, INK, MU = "#c2313d", "#2a6fb0", "#00897b", "#1c1c1c", "#5b5a55"
W, H = 26.9, 16.05; fig = plt.figure(figsize=(W/2.54, H/2.54)); ax = fig.add_axes([0, 0, 1, 1]); ax.set(xlim=(0, W), ylim=(0, H)); ax.axis("off")
# ---- the interface
RW = 13.8; RH = RW*924/1920; RX, RY = (W-RW)/2, (H-RH)/2; K = RW/1920
ax.imshow(np.asarray(Image.open("svg/rack.png").convert("RGB")), extent=(RX, RX+RW, RY, RY+RH), interpolation="none", zorder=2); ax.set(xlim=(0, W), ylim=(0, H))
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
    x0, y0, x1, y1 = panel; ax.add_patch(Rectangle((X(x0), Y(y1)), (x1-x0)*K, (y1-y0)*K, fc="none", ec=col, lw=1.5, zorder=9)); h = [pe.Stroke(linewidth=3.6, foreground="white"), pe.Normal()]
    ax.plot(*zip(*pts[:-1], pts[-1]), color=col, lw=1.5, zorder=10, path_effects=h, solid_joinstyle="round"); ax.annotate("", pts[-1], pts[-2], arrowprops=dict(arrowstyle="-|>,head_length=.5,head_width=.24", color=col, lw=1.5, shrinkA=0, shrinkB=0), zorder=11); badge(*pts[0], n, col)
CW, CH, G = 6.2, 3.75, .7; T = H-CH-.05; B = .05; col = lambda k: .05+k*(CW+(W-.1-4*CW)/3); SW = 5.6; SH = 3.3
# ---- top: the oscillator, the mixer, the filter, the distortion
c = Card(3, col(0), T, CW, CH, "Oscillateur à 2,4 GHz", "ch. 7", "Résistance négative : l'oscillation démarre seule", RE)
y = 1.95; c.w((.45, y), (3.55, y)); c.pin(.45, y); c.t(.45, y+.27, "Vtune"); c.dot(.95, y); c.w((.95, y), (.95, .95)); c.D(.95, 1.45, "u"); c.C(.95, 1.62, True); c.gnd(.95, .95); c.t(.68, 1.45, "D1", "right"); c.C(1.55, y); c.t(1.55, y+.36, "C1"); c.L(2.45, y); c.t(2.45, y+.36, "L1"); c.Q(3.86, y)
c.w((3.99, y+.33), (3.99, 2.72), (5.0, 2.72)); c.pin(5.0, 2.72); c.t(5.12, 2.72, "2,4 GHz", "left", RE, weight="semibold"); c.w((3.99, y-.33), (3.99, .85)); c.dot(3.99, 1.45); c.C(3.99, 1.15, True); c.gnd(3.99, .85); c.t(3.72, 1.15, "C2", "right"); c.w((3.99, 1.45), (4.75, 1.45), (4.75, .85)); c.R(4.75, 1.15, .4, True); c.gnd(4.75, .85); c.t(4.95, 1.15, "Re", "left"); c.t(4.28, y, "BFP420", "left")
c = Card(5, col(1), T, CW, CH, "Mélangeur et diviseur", "ch. 3", "Note = (fréquence − 2,4 GHz) ÷ 4096", RE)
y = 2.0; c.ar((.3, y), (1.75, y)); c.t(.95, y+.24, "2,4018 GHz", c=RE); ax.add_patch(Circle((c.x+2.03, c.y+y), .28, fc="#f4f4f1", ec=INK, lw=1, zorder=6)); d = .17; c.w((2.03-d, y-d), (2.03+d, y+d)); c.w((2.03-d, y+d), (2.03+d, y-d)); c.ar((2.03, .95), (2.03, y-.28)); c.t(2.15, 1.05, "2,4 GHz fixe", "left", RE); c.ar((2.31, y), (3.75, y)); c.t(3.0, y+.24, "1,8 MHz"); c.box(3.75, y-.3, 1.0, .6, "÷ 4096"); c.ar((4.75, y), (5.8, y)); c.t(5.35, y+.24, "440 Hz", c=BL, weight="semibold")
c = Card(6, col(2), T, CW, CH, "Filtre en échelle de diodes", "ch. 10", "Un seul courant déplace toute la coupure", BL)
a, b = 2.35, 1.2; c.box(.62, b-.12, 1.03, a-b+.24, "paire\nd'entrée", fs=6.3); c.ar((.15, (a+b)/2), (.62, (a+b)/2)); c.w((1.65, a), (5.35, a), (5.35, b), (1.65, b))
for k in range(4):
    q = 2.0+.85*k; c.D(q, a, "l"); c.D(q, b, "l"); n = q+.42; c.w((n, a), (n, b)); c.C(n, (a+b)/2, True); [c.dot(n, z) for z in (a, b)]
c.w((5.35, (a+b)/2), (5.6, (a+b)/2)); c.t(5.72, (a+b)/2, "+", fs=8); c.ar((4.97, a), (4.97, 2.85), (1.15, 2.85), (1.15, a+.12), c=BL); c.t(3.1, 3.0, "résonance", c=BL, fs=6.6); c.ar((1.15, b-.12), (1.15, .62)); c.t(1.3, .8, "I", "left")
c = Card(9, col(3), T, CW, CH, "Distorsion", "ch. 10", "Un côté est écrêté plus tôt que l'autre", BL)
y = 2.05; c.ar((.3, y), (.85, y)); c.amp(.85, y, "gain"); c.w((1.8, y), (5.1, y)); c.R(2.4, y, .55); c.dot(3.15, y); c.dot(3.95, y); c.w((3.15, y), (3.15, .85)); c.w((3.95, y), (3.95, .85)); c.D(3.15, 1.45, "d"); c.D(3.95, 1.7, "u"); c.D(3.95, 1.2, "u"); c.gnd(3.15, .85); c.gnd(3.95, .85); c.pin(5.1, y)
u = np.linspace(0, 4*np.pi, 120); v = np.clip(1.6*np.sin(u), -1, .55); ax.plot(c.x+4.55+u*.1, c.y+2.72+v*.24, color=BL, lw=1.2, zorder=7)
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
y = 1.55; c.ar((.45, y), (1.9, y)); c.t(1.1, y+.24, "du filtre"); c.amp(1.9, y, "LM13700", 1.25, 1.5); c.ar((3.4, y), (4.9, y)); c.t(4.2, y+.24, "vers la distorsion", fs=6.4); c.ar((2.6, 2.55), (2.6, y+.33), c=BL); c.t(2.72, 2.38, "commande : note, accent", "left", BL, fs=6.6)
c = Card(2, xr, yB, SW, SH, "Boucle à verrouillage (PLL)", "ch. 9", "L'oscillateur est comparé sans cesse au quartz", RE)
y = 2.1; c.box(.12, y-.25, .76, .5, "quartz"); c.ar((.88, y), (1.12, y)); c.box(1.12, y-.3, 1.28, .6, "compare\nles phases", fs=6.2); c.ar((2.4, y), (2.65, y)); c.box(2.65, y-.25, .68, .5, "filtre"); c.ar((3.33, y), (3.9, y)); c.t(3.6, y+.4, "Vtune", fs=6.4); c.box(3.9, y-.25, .7, .5, "VCO", RE, "#fbeced"); c.ar((4.6, y), (5.4, y)); c.dot(4.9, y); c.t(5.0, y+.42, "2,4 GHz", c=RE); c.ar((4.9, y), (4.9, 1.0), (3.45, 1.0)); c.box(2.75, .77, .7, .46, "÷ N"); c.ar((2.75, 1.0), (1.77, 1.0), (1.77, y-.3)); c.t(3.65, .8, "N choisit la note", "left", MU, fs=6.2)
# ---- bottom: how to read, the sequencer, the envelope, the LFO
c = Card(1, col(1), B, CW, CH, "Séquenceur et arpège", "ch. 11", "Chaque note devient un nombre N", TE)
for k in range(8):
    on = k in (0, 2, 3, 5, 6); ax.add_patch(Rectangle((c.x+.25+k*.2, c.y+1.5+(.2*(k % 4) if on else 0)), .17, .17, fc=TE if on else "#d9e8e6", ec="none", zorder=6))
c.t(1.03, 1.27, "pas joués", c=MU, fs=6.4); c.ar((1.85, 1.8), (2.1, 1.8)); c.box(2.1, 1.3, 1.4, 1.0, "micro-\ncontrôleur", TE, "#e9f4f2"); c.ar((3.5, 2.08), (4.05, 2.08)); c.t(4.15, 2.08, "N, vers la PLL", "left", fs=6.6); c.ar((3.5, 1.52), (4.05, 1.52)); c.t(4.15, 1.52, "début et fin,\nvers l'enveloppe", "left", fs=6.6)
c = Card(7, col(2), B, CW, CH, "Enveloppe", "ch. 10", "Le condensateur se vide : t = 2,3 RC", BL)
y = 2.35; c.pin(.4, y); c.t(.4, y+.27, "+"); c.w((.46, y), (.9, y)); c.w((.9, y), (1.3, y+.24)); c.w((1.35, y), (3.5, y)); c.t(1.1, y+.5, "début de note", c=MU, fs=6.4); c.dot(1.85, y); c.dot(2.75, y)
c.w((1.85, y), (1.85, 1.0)); c.C(1.85, 1.7, True); c.gnd(1.85, 1.0); c.t(1.58, 1.7, "C", "right"); c.w((2.75, y), (2.75, 1.0)); c.R(2.75, 1.7, .6, True, True); c.gnd(2.75, 1.0); c.t(3.05, 1.6, "R", "left"); c.ar((3.5, y), (3.9, y))
u = np.linspace(0, 1, 60); c.w((4.1, 1.2), (4.1, 2.75), c=MU, lw=.7); c.w((4.1, 1.2), (5.95, 1.2), c=MU, lw=.7); ax.plot(c.x+np.r_[4.15, 4.25, 4.25+u*1.6], c.y+np.r_[1.2, 2.6, 1.2+1.4*np.exp(-3.2*u)], color=BL, lw=1.5, zorder=7); c.t(5.05, 1.0, "ouverture du filtre", c=MU, fs=6.4)
c = Card(10, col(3), B, CW, CH, "Oscillateur lent (LFO)", "ch. 11", "De 0,03 à 20 Hz : il fait bouger le son", TE)
u = np.linspace(0, 1, 100); ax.plot(c.x+.3+u*1.7, c.y+1.85+.5*np.sin(2*np.pi*1.5*u), color=TE, lw=1.6, zorder=7); c.w((2.15, 1.85), (2.55, 1.85)); c.w((2.55, 2.5), (2.55, 1.2)); c.dot(2.55, 1.85)
for y, m, n in ((2.5, "volume", "trémolo"), (1.85, "filtre", "wobble"), (1.2, "hauteur", "vibrato")): c.ar((2.55, y), (3.0, y)); c.box(3.0, y-.22, 1.15, .44, m, TE, "#e9f4f2"); c.t(4.3, y, n, "left", MU)
x = col(0)+.1; ax.text(x, B+CH-.3, "Comment lire cette page", weight="semibold", fontsize=9, va="center")
ax.text(x, B+CH-.65, "Les numéros suivent le trajet d'une note :\n1 choisir la note   2 régler la fréquence\n3 osciller   4 protéger   5 ramener au son\n6 et 7 former le timbre   8 doser   9 colorer\n10 fait bouger le son   11 joue les accords", fontsize=7.4, va="top", linespacing=1.12, color=INK)
for k, (q, m) in enumerate(((RE, "Partie à 2,4 GHz, cœur du projet"), (BL, "Partie audio"), (TE, "Partie numérique"))): ax.add_patch(Rectangle((x, B+.72-k*.32), .26, .2, fc=q, ec="none")); ax.text(x+.4, B+.82-k*.32, m, fontsize=7.2, va="center")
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
fig.savefig("svg/vue.svg"); print("vue")
