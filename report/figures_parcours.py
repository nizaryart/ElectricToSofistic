"""French figures for the path of the report (matrices, line section, oscillation condition, buffer), as vector files in svg/.
Needs rf/parcours.json, ligne.json, condition.json, tampon.json (same names .py). Run: uv run --no-project --with numpy --with matplotlib --with scikit-rf python report/figures_parcours.py"""
import os, json, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.font_manager as fm, skrf as rf
from matplotlib.patches import Rectangle, FancyArrowPatch
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
for f in os.listdir("fonts"):
    if f.endswith("ttf"): fm.fontManager.addfont("fonts/"+f)
BL, RE, TE, GR, INK, MU = "#2a6fb0", "#c2313d", "#00897b", "#8b8a84", "#1c1c1c", "#5b5a55"
plt.rcParams.update({"font.family": "Fira Sans", "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bdbcb4", "axes.titlesize": 9.5, "axes.titleweight": "semibold", "axes.titlelocation": "left", "axes.grid": True, "grid.color": "#e6e5df", "grid.linewidth": .6, "axes.axisbelow": True, "legend.frameon": False, "svg.fonttype": "path", "lines.linewidth": 1.5, "xtick.color": MU, "ytick.color": MU, "mathtext.fontset": "custom", "mathtext.rm": "Fira Sans", "mathtext.it": "Fira Sans:italic"})
fr = lambda x, _=None: f"{x:g}".replace(".", ",").replace("-", "−")
def save(fig, n):
    for a in fig.axes:
        if a.axison:
            for ax in (a.xaxis, a.yaxis):
                if type(ax.get_major_formatter()).__name__ == "ScalarFormatter": ax.set_major_formatter(fr)
    fig.savefig(f"svg/{n}.svg"); plt.close(fig); print(n)
J = lambda n: json.load(open(f"../rf/{n}.json")); P, L, C, T = J("parcours"), J("ligne"), J("condition"), J("tampon"); rad = np.radians; W = 2*np.pi*2.4e9
def smith(a, c="#cfcec7"):
    rf.plotting.smith(ax=a, draw_labels=False); [p.set(edgecolor=c, linewidth=.6) for p in a.patches]; [l.set(color=c, lw=.6) for l in a.lines]
    a.add_patch(plt.Circle((0, 0), 1, fill=False, ec=MU, lw=1)); a.axis("off"); a.set(xlim=(-1.08, 1.08), ylim=(-1.08, 1.08), aspect="equal"); a.grid(False)
# ---- the same transistor, one impedance added in two different places
fig, ax = plt.subplots(1, 2, figsize=(6.7, 2.15)); fig.subplots_adjust(0.01, 0.02, .99, .9, .08)
def box(a, x, y, w, h, t, c=INK, fc="white", s=9.5): a.add_patch(Rectangle((x, y), w, h, fc=fc, ec=c, lw=1.4)); a.text(x+w/2, y+h/2, t, ha="center", va="center", color=c, fontsize=s, weight="semibold")
wire = lambda a, *p: a.plot(*zip(*p), color=INK, lw=1.2, solid_capstyle="round")
for a, t in zip(ax, ("Amplificateur : une résistance dans la base", "Oscillateur : une impédance dans l'émetteur")): a.set(xlim=(0, 10), ylim=(0, 4.6)); a.axis("off"); a.set_title(t, color=BL if t[0] == "A" else RE)
a = ax[0]; wire(a, (.6, 3.1), (1.7, 3.1)); box(a, 1.7, 2.75, 1.7, .7, "10 Ω", BL, "#eaf1f8"); wire(a, (3.4, 3.1), (4.4, 3.1)); box(a, 4.4, 1.7, 2.2, 2, "[Z]\nBFP420"); wire(a, (6.6, 3.1), (9.2, 3.1)); wire(a, (.6, .8), (9.2, .8)); wire(a, (5.5, 1.7), (5.5, .8))
a.text(.3, 1.95, "entrée", color=MU, rotation=90, va="center"); a.text(9.5, 1.95, "sortie", color=MU, rotation=90, va="center"); a.text(5, .15, "10 Ω s'ajoute à Z11 seulement : K = 1,49", ha="center", color=BL, weight="medium")
a = ax[1]; wire(a, (.6, 3.4), (4.4, 3.4)); box(a, 4.4, 2.1, 2.2, 2, "[Z]\nBFP420"); wire(a, (6.6, 3.4), (9.2, 3.4)); wire(a, (.6, .8), (9.2, .8)); wire(a, (5.5, 2.1), (5.5, 1.85)); wire(a, (5.5, 1.15), (5.5, .8)); box(a, 4.1, 1.15, 2.8, .7, "47 Ω // 1 pF", RE, "#fbe9ea")
a.text(.3, 2.1, "entrée", color=MU, rotation=90, va="center"); a.text(9.5, 2.1, "sortie", color=MU, rotation=90, va="center"); a.text(5, .15, "Ze s'ajoute aux quatre termes : K = −0,28", ha="center", color=RE, weight="medium"); save(fig, "quadripoles")
# ---- TP1's transistor and ours on the Smith chart
fig, ax = plt.subplots(1, 2, figsize=(6.7, 3.05), layout="constrained", width_ratios=[1, 1.15]); a = ax[0]; smith(a); g = lambda m, d: m*np.exp(1j*rad(d))
for z, c, l, o in ((g(.848, -102.5), GR, "S11", (.05, -.05)), (g(.805, -.7), GR, "S22", (-.1, .09)), (g(.454, 160.5), BL, "S11", (-.1, .1)), (g(.115, -74.2), BL, "S22", (.06, -.1))): a.plot(z.real, z.imag, "o", color=c, ms=6, zorder=5); a.text(z.real+o[0], z.imag+o[1], l, color=c, weight="semibold")
a.plot(0, 0, "+", color=INK, ms=8); a.set_title("Position sur l'abaque"); a.set_ylim(-1.32, 1.08); a.text(-1.02, -1.27, "gris : TEC du TP1", color=MU); a.text(1.02, -1.27, "bleu : BFP420", color=BL, ha="right")
a = ax[1]; q = P["steps"]; g1, g0, g2, _ = json.load(open("../rf/cours.json"))["gain"]
for y, v, n in ((1, (2.94, 5.51, 4.54), "TEC du TP1\n11 GHz"), (0, (g0, g1, g2), "BFP420 + 10 Ω\n2,4 GHz")):
    x = 0
    for k, (w, c) in enumerate(zip(v, (INK, BL, TE))): a.barh(y, w, left=x, color=c, height=.45, ec="white", lw=1); x += w
    a.text(x+.25, y, f"{sum(v):.1f} dB".replace(".", ","), va="center", weight="semibold")
a.set_yticks([1, 0], ["TEC du TP1\n11 GHz", "BFP420 + 10 Ω\n2,4 GHz"]); a.set(title="D'où vient le gain maximal (dB)", xlim=(0, 17.5), ylim=(-.5, 1.75)); a.grid(axis="y", visible=False)
a.legend(handles=[Rectangle((0, 0), 1, 1, fc=c, label=l) for c, l in ((INK, "transistor, G0"), (BL, "adaptation d'entrée, G1"), (TE, "de sortie, G2"))], loc="upper left", ncol=3, handlelength=1, columnspacing=1, bbox_to_anchor=(-.02, 1.02), fontsize=7.8); save(fig, "tp1")
# ---- matching with a line
fig, ax = plt.subplots(1, 2, figsize=(6.7, 3.45), layout="constrained"); k = np.linspace(0, 1, 120); gy = lambda y: (1-y)/(1+y)
for a, t, s, b, th, GT, l1, l2, p1, p2, n in ((ax[0], "Entrée", 1, P["line"]["inputC"][0], P["line"]["inputC"][1], g(.3443, -158.3), "0,97 pF\n(parallèle)", "ligne de 24,1°", (.02, -.42), (-.98, -.45), "ΓS"), (ax[1], "Sortie", -1, P["line"]["outputL"][0], P["line"]["outputL"][1], g(.199, 56.8), "8,2 nH\n(parallèle)", "ligne de 22,3°", (-.68, .14), (-.1, .34), "ΓL")):
    smith(a); p = gy(1+1j*s*b*k); r = p[-1]*np.exp(-2j*rad(th)*k); a.add_patch(plt.Circle((0, 0), abs(GT), fill=False, ec=GR, lw=.9, ls=(0, (3, 3)))); a.plot(p.real, p.imag, color=BL, lw=2.3); a.plot(r.real, r.imag, color=TE, lw=2.3); a.plot(0, 0, "o", color=INK, ms=4); a.text(.05, -.12 if s < 0 else .06, "50 Ω", weight="semibold"); a.plot(GT.real, GT.imag, "*", color=RE, ms=11, zorder=5); a.text(*p1, l1, color=BL, weight="medium"); a.text(*p2, l2, color=TE, weight="medium"); a.text(GT.real+(-.13 if s > 0 else .09), GT.imag+(.06 if s > 0 else -.03), n, color=RE, weight="semibold"); a.set_title(t); print(t, "reaches", round(abs(r[-1]), 3), round(np.degrees(np.angle(r[-1])), 1))
save(fig, "lignes")
fig, a = plt.subplots(figsize=(6.7, 2.45), layout="constrained"); x = np.array(L["f"])/1e9
for i, (c, l) in enumerate(((BL, "S21"), (RE, "S11"), (TE, "S22"))): a.plot(x, L["coils"][i], color=c, lw=1, ls=(0, (4, 2.5))); a.plot(x, L["lines"][i], color=c, label=l+", lignes")
a.plot([], [], color=GR, lw=1, ls=(0, (4, 2.5)), label="version à inductances"); a.axvline(2.4, color=GR, lw=.8, ls=":"); a.set(xlabel="Fréquence (GHz)", ylabel="Module (dB)", ylim=(-40, 32)); a.legend(loc="upper right", ncol=2, columnspacing=1.2); save(fig, "lignes_reponse")
# ---- oscillation condition and start
fig, ax = plt.subplots(1, 2, figsize=(6.7, 2.75), layout="constrained"); a = ax[0]; f = np.array(C["f"])/1e9; m = (f > 1.99) & (f < 2.91); a.plot(f[m], np.array(C["X"])[m], color=BL, label="réactance totale"); a.plot(f[m], np.array(C["R"])[m], color=RE, label="résistance totale"); a.axhline(0, color=INK, lw=.8); F0 = C["F0"]/1e9; a.plot(F0, 0, "o", color=INK, ms=4.5)
a.annotate("2,43 GHz : la réactance\ns'annule, la résistance\nreste négative", (F0, 0), (2.5, -58), arrowprops=dict(arrowstyle="-", color=MU, lw=.7), color=INK, va="center"); a.set(title="Condition d'oscillation, calculée", xlabel="Fréquence (GHz)", ylabel="Ω", ylim=(-80, 75)); a.legend(loc="upper left")
a = ax[1]; t, y = map(np.array, C["start"]); b, lo = C["fit"]; a.plot(t, y, color=BL, lw=1); u = np.linspace(.6, 1/b*np.log(1.35)-lo/b*1, 50); u = np.linspace(.6, (np.log(1.3)-lo)/b, 60); a.plot(u, np.exp(b*u+lo), color=RE, lw=1.4, label="exp(t / 1,08 ns)"); a.plot(u, -np.exp(b*u+lo), color=RE, lw=1.4); a.set(title="Démarrage, simulé", xlabel="Temps (ns)", ylabel="Tension sur 50 Ω (V)", xlim=(0, 10), ylim=(-1.6, 1.9)); a.legend(loc="upper right"); save(fig, "condition")
fig, a = plt.subplots(figsize=(6.7, 2.35), layout="constrained"); a.plot(C["V"], np.array(C["hand"])/1e9, color=GR, ls=(0, (4, 2.5)), marker="s", ms=3.5, label="calcul (petit signal)"); a.plot(C["V"], np.array(C["sim"])/1e9, color=BL, marker="o", ms=4, label="simulation temporelle (régime établi)"); a.plot([0, 1.48, 1.48], [2.4, 2.4, 2.26], color=MU, lw=.8, ls=":"); a.text(1.53, 2.285, "2,4 GHz à 1,48 V ; 103 MHz/V"); a.set(xlabel="Vtune (V)", ylabel="Fréquence (GHz)", xlim=(0, 3.1), ylim=(2.26, 2.6)); a.legend(loc="upper left"); save(fig, "accord")
# ---- why the attenuator and the amplifier
fig, a = plt.subplots(figsize=(6.7, 1.95), layout="constrained"); N = (("nothing", "rien", GR), ("amplifier alone", "amplificateur seul", BL), ("attenuator alone", "atténuateur seul", TE), ("both", "les deux", RE))
for j, (n, l, c) in enumerate(N): v = T[n][0]; a.barh(-j, v, color=c, height=.62); a.text(v*1.08, -j, f"{v:.0f} MHz", va="center", weight="semibold")
a.set_xscale("log"); a.set(xlim=(5, 1700), xlabel="Déplacement de fréquence quand la charge passe de 25 à 200 Ω (échelle logarithmique)"); a.set_yticks([0, -1, -2, -3], [n[1] for n in N]); a.set_xticks([10, 100, 1000], ["10 MHz", "100 MHz", "1 000 MHz"]); a.minorticks_off(); a.grid(axis="y", visible=False); save(fig, "tampon")
