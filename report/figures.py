"""French figures of the report, as vector files in svg/. Needs the Qucs-S datasets and envelope/voice.npz (envelope/voice_compare.py).
Run: uv run --no-project --with numpy --with scipy --with matplotlib --with scikit-rf --with schemdraw report/figures.py"""
import os, re, json, sys, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.font_manager as fm, skrf as rf
from matplotlib.patches import Patch
from matplotlib.colors import LinearSegmentedColormap
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); P = "/mnt/c/Users/pc/QucsWorkspace/Synth_prj/"
for f in os.listdir("fonts"):
    if f.endswith("ttf"): fm.fontManager.addfont("fonts/"+f)
BL, RE, TE, GR, INK, MU = "#2a6fb0", "#c2313d", "#00897b", "#8b8a84", "#1c1c1c", "#5b5a55"
plt.rcParams.update({"font.family": "Fira Sans", "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bdbcb4", "axes.titlesize": 9.5, "axes.titleweight": "semibold", "axes.titlelocation": "left", "axes.grid": True, "grid.color": "#e6e5df", "grid.linewidth": .6, "axes.axisbelow": True, "legend.frameon": False, "svg.fonttype": "path", "lines.linewidth": 1.5, "xtick.color": MU, "ytick.color": MU})
fr = lambda x, _=None: f"{x:g}".replace(".", ",").replace("-", "−")
def save(fig, n):
    for a in fig.axes:
        if a.axison:
            for ax in (a.xaxis, a.yaxis):
                if type(ax.get_major_formatter()).__name__ in ("ScalarFormatter", "LogFormatterSciNotation"): ax.set_major_formatter(fr); ax.set_minor_formatter("")
    fig.savefig(f"svg/{n}.svg"); plt.close(fig); print(n)
def data(n):
    t = open(P+n+".dat.ngspice").read(); return lambda k: np.array([float(re.match(r"[-+]?[\d.]+e[-+]\d+", x)[0]) for x in re.search(r"<(?:in)?dep "+re.escape(k)+r"[ >][^\n]*\n(.*?)\n</", t, re.S)[1].split()])
db = lambda x: 20*np.log10(abs(x)+1e-15)
# ---- system and the two small schematics: figures/draw.py with French words
s = open("../figures/draw.py").read().replace("OUT = os.path.dirname(os.path.abspath(__file__))", f'OUT = "{H}/svg"').replace('for x in ("png", "svg")', 'for x in ("svg",)')
for a, b in (('ax.text(.3, 7.25, "2.4 GHz arpeggiator: system architecture", size=16, weight="bold")', 'pass'), ("Graded part: designed with the module", "Cœur du projet : circuits conçus"), ("Simple block: already simulated in Python", "Bloc du système"), ('"Arpeggiator", "chord, pattern, BPM"', '"Séquenceur", "accord, motif, tempo"'), ('"shared reference"', '"référence commune"'), ('"PLL 1 control", "divider N + loop filter"', '"Commande PLL 1", "diviseur N + filtre"'), ('"2.4 GHz oscillator"', '"oscillateur 2,4 GHz"'), ('"Buffer amplifier", "matched to 50 Ω"', '"Amplificateur", "adapté à 50 Ω"'), ('"fixed 2.4 GHz"', '"2,4 GHz fixe"'), ('"Mixer", "keeps the difference"', '"Mélangeur", "garde la différence"'), ("feedback: VCO frequency ÷ N", "retour : fréquence du VCO ÷ N"), ("2.4 GHz\\n+ 0.9 to 2.7 MHz", "2,4 GHz\\n+ 0,9 à 2,7 MHz"), ('label="2.4 GHz"', 'label="2,4 GHz"'), ("gives 220 to 659 Hz", "donne 220 à 659 Hz"), ('"Filter", "shapes the tone"', '"Filtre", "forme le timbre"'), ('"Envelope", "shapes each note"', '"Enveloppe", "forme la note"'), ('"Speaker", "music"', '"Haut-parleur", "musique"'), ('label="0.9 to 2.7 MHz"', 'label="0,9 à 2,7 MHz"'), ("note on/off", "début et fin de note"), ("from\\npad", "atténuateur"), ("ylim=(0, 7.6)", "ylim=(0.1, 6.7)"), ("figsize=(14, 7.6)", "figsize=(14, 6.6)"), ('ax.axis("off")', 'ax.axis("off"); fig.subplots_adjust(0, 0, 1, 1)'), ("fontsize=12", "fontsize=13, font='Fira Sans'"), ('PALE, GREY = "#0b0b0b", "#52514e", "#2a78d6"', f'PALE, GREY = "#0b0b0b", "#52514e", "{RE}"'), ('"#e3eefb"', '"#fbe9ea"')):
    if a not in s: print("!! draw.py text not found:", a)
    s = s.replace(a, b)
s = s.replace("to pad", "vers\\natténuateur").replace("to mixer", "vers\\nmélangeur").replace('"Vtune"', '"Vtune"'); s = re.sub(r"(\d)\.(\d+)( (?:kΩ|pF|nH))", r"\1,\2\3", s)
exec(compile(s, "draw_fr", "exec"), {"__file__": H+"/svg/x.py"})
plt.rcParams.update({"font.family": "Fira Sans", "font.size": 8.5})
# ---- stability
n = rf.Network("../rf/bfp420_2V_20mA.s2p"); f = n.f; S = n.s; I = np.eye(2); w = 2*np.pi*f; i = int(np.argmin(abs(f-2.4e9)))
def add(S, Ze=0, Rb=0):
    Z = 50*np.linalg.solve(I-S, I+S)+np.reshape(Ze*np.ones(len(f)), (-1, 1, 1)); Z[:, 0, 0] += Rb; return np.array([(z/50-I)@np.linalg.inv(z/50+I) for z in Z])
def K(S): D = np.linalg.det(S); return (1-abs(S[:, 0, 0])**2-abs(S[:, 1, 1])**2+abs(D)**2)/(2*abs(S[:, 0, 1]*S[:, 1, 0]))
osc, amp = add(S, 1/(1/47+1j*w*1e-12)), add(S, 0, 10); m = f <= 6e9
def smith(a, c="#cfcec7"):
    rf.plotting.smith(ax=a, draw_labels=False); [p.set(edgecolor=c, linewidth=.6) for p in a.patches]; [l.set(color=c, lw=.6) for l in a.lines]
    a.add_patch(plt.Circle((0, 0), 1, fill=False, ec=MU, lw=1)); a.axis("off"); a.set(xlim=(-1.08, 1.08), ylim=(-1.08, 1.08), aspect="equal"); a.grid(False)
fig, ax = plt.subplots(1, 2, figsize=(6.7, 2.9), layout="constrained", width_ratios=[1.5, 1]); a = ax[0]
for q, c, l in ((S, GR, "transistor seul"), (amp, BL, "amplificateur : Rstab = 10 Ω"), (osc, RE, "oscillateur : C2 = 1 pF, Re = 47 Ω")): a.plot(f[m]/1e9, K(q)[m], color=c, label=l)
a.axhline(1, color=INK, lw=.8, ls="--"); a.axvline(2.4, color=GR, lw=.8, ls=":"); a.text(2.46, -1.35, "2,4 GHz", color=MU); a.text(6, .8, "K = 1", ha="right", color=MU); a.set(title="Facteur de Rollett K", xlabel="Fréquence (GHz)", ylim=(-1.5, 3)); a.legend(loc="upper left")
a = ax[1]; smith(a); x = np.linspace(-1, 1, 601); G = x[None]+1j*x[:, None]; q = osc[i]; u = np.where(abs(G) <= 1, abs(q[0, 0]+q[0, 1]*q[1, 0]*G/(1-q[1, 1]*G)), np.nan)
a.contourf(x, x, u, levels=[1, 1e9], colors=[RE], alpha=.18); a.contour(x, x, u, levels=[1], colors=[RE], linewidths=1.4); a.plot(0, 0, "o", color=INK, ms=4); a.text(.05, .06, "50 Ω", weight="semibold"); a.set_title("Oscillateur : plan de charge ΓL"); a.legend(handles=[Patch(fc=RE, alpha=.18, label="instable : |Γ1| > 1")], loc="lower center", bbox_to_anchor=(.5, -.14)); save(fig, "stabilite")
# ---- matching on the Smith chart (admittance / impedance paths of the real values)
W = 2*np.pi*2.4e9; s4 = amp[i]; D = np.linalg.det(s4)
def gm(a, b): B = 1+abs(a)**2-abs(b)**2-abs(D)**2; C = a-D*np.conj(b); return (B-np.sqrt(B*B-4*abs(C)**2))/(2*C)
GS, GL = gm(s4[0, 0], s4[1, 1]), gm(s4[1, 1], s4[0, 0]); g = lambda z: (z-50)/(z+50); k = np.linspace(0, 1, 80)
fig, ax = plt.subplots(1, 2, figsize=(6.7, 3.5), layout="constrained")
z1 = 1/(1/50+1j*W*1.3e-12*k); z2 = z1[-1]+1j*W*1.2e-9*k; y1 = 50+1j*W*1.8e-9*k; y2 = 1/(1/y1[-1]+1j*W*.2e-12*k)
for a, t, p1, l1, p2, l2, T, lt, o1, o2 in ((ax[0], "Entrée", z1, "C6 = 1,3 pF\n(parallèle)", z2, "L4 = 1,2 nH\n(série)", GS, "ΓS", (-.28, -.62), (-.95, -.02)), (ax[1], "Sortie", y1, "L5 = 1,8 nH\n(série)", y2, "C7 = 0,2 pF\n(parallèle)", GL, "ΓL", (.02, .42), (.3, .2))):
    smith(a); a.plot(g(p1).real, g(p1).imag, color=BL, lw=2.2); a.plot(g(p2).real, g(p2).imag, color=TE, lw=2.2); a.plot(0, 0, "o", color=INK, ms=4); a.text(.05, -.12, "50 Ω", weight="semibold")
    a.plot(T.real, T.imag, "*", color=RE, ms=11, zorder=5); a.text(*o1, l1, color=BL, weight="medium"); a.text(*o2, l2, color=TE, weight="medium"); a.set_title(t); e = g(p2[-1]); print(lt, "target", np.round(abs(T), 3), np.round(np.degrees(np.angle(T)), 1), "reached", np.round(abs(e), 3), np.round(np.degrees(np.angle(e)), 1))
ax[0].text(GS.real-.02, GS.imag-.17, "ΓS", color=RE, weight="semibold", ha="center"); ax[1].text(GL.real+.07, GL.imag-.1, "ΓL", color=RE, weight="semibold"); save(fig, "smith")
GT = abs(s4[1, 0]/s4[0, 1])*(K(amp)[i]-np.sqrt(K(amp)[i]**2-1)); print("GTmax %.2f dB, |S21|2 %.2f dB, with Rstab %.2f dB"%(10*np.log10(GT), db(S[i, 1, 0]), db(s4[1, 0])))
# ---- amplifier (Qucs-S dataset)
d = data("amplifier"); x = d("frequency")/1e9; fig, a = plt.subplots(figsize=(6.7, 2.7), layout="constrained")
for v, c, l in (("ac.gain_db", BL, "S21 (gain)"), ("ac.s11_db", RE, "S11 (entrée)"), ("ac.s22_db", TE, "S22 (sortie)")): a.plot(x, d(v), color=c, label=l)
a.axvline(2.4, color=GR, lw=.8, ls=":"); a.annotate("13,9 dB à 2,4 GHz", (2.4, 13.9), (6, 6), textcoords="offset points"); a.set(xlabel="Fréquence (GHz)", ylabel="Module (dB)", ylim=(-40, 28)); a.legend(loc="lower right", ncol=3); save(fig, "ampli")
print("amp Qucs at 2.4: ", [round(float(np.interp(2.4, x, d(v))), 2) for v in ("ac.gain_db", "ac.s11_db", "ac.s22_db", "ac.k")])
# ---- VCO
C = data("full_chain"); t = C("time")*1e9; vo = json.load(open("../rf/vco_curve.json")); fig, ax = plt.subplots(1, 2, figsize=(6.7, 2.6), layout="constrained")
d = data("oscillator"); to = d("time")*1e9; q = to < 10; ax[0].plot(to[q], d("tran.v(out)")[q], color=BL, lw=1); ax[0].set(title="Démarrage", xlabel="Temps (ns)", ylabel="Tension sur 50 Ω (V)")
V, F = np.array(vo["V"]), np.array(vo["F"])/1e9; ax[1].plot(V, F, color=BL, marker="o", ms=4); ax[1].plot([0, 1.48, 1.48], [2.4, 2.4, 2.26], color=GR, lw=.8, ls="--"); ax[1].text(1.58, 2.345, "2,4 GHz à 1,48 V\n103 MHz/V", va="center"); ax[1].set(title="Courbe d'accord", xlabel="Vtune (V)", ylabel="Fréquence (GHz)", xlim=(0, 3.1), ylim=(2.26, 2.58)); save(fig, "vco")
# ---- full chain
fig, ax = plt.subplots(1, 2, figsize=(6.7, 2.6), layout="constrained"); q = t > t[-1]-1.6; ax[0].plot(t[q]-t[q][0], C("tran.v(osc)")[q], color=RE, label="oscillateur"); ax[0].plot(t[q]-t[q][0], C("tran.v(out)")[q], color=BL, label="sortie"); ax[0].set(title="Régime établi", xlabel="Temps (ns)", ylabel="Tension (V)", ylim=(-1.1, 1.75)); ax[0].legend(ncol=2, loc="upper left")
x = C("frequency")/1e9; q = x < 8; ax[1].plot(x[q], C("ac.out_dbm")[q], color=BL, lw=1); ax[1].set(title="Spectre de sortie", xlabel="Fréquence (GHz)", ylabel="Puissance (dBm)", ylim=(-60, 20)); save(fig, "chaine")
# ---- filter
R = json.load(open("../filter/results.json")); fig, ax = plt.subplots(1, 2, figsize=(6.7, 2.7), layout="constrained")
for (r, (x, y)), c in zip(R["ac"].items(), ("#a9c9e8", "#6fa3d4", BL, "#1b4f82", "#0c2c4d")): ax[0].semilogx(x, y, color=c, label=f"{float(r)*100:.0f} %")
ax[0].set(title="Réponse, coupure à 0 V", xlabel="Fréquence (Hz)", ylabel="Gain (dB)", ylim=(-60, 20), xlim=(20, 40000)); ax[0].set_xticks([20, 100, 1000, 10000], ["20", "100", "1 000", "10 000"]); ax[0].minorticks_off(); ax[0].legend(title="Résonance", loc="upper right", handlelength=1.2)
cv, Fq, e = R["track"]; ax[1].bar(cv, e, width=.55, color=BL); ax[1].axhline(0, color=MU, lw=.8)
for a, b, z in zip(cv, Fq, e): ax[1].annotate(f"{b:.0f}" if b < 9999 else f"{b/1e3:.0f}k", (a, z), (0, 3 if z >= 0 else -10), textcoords="offset points", ha="center", fontsize=7.5)
ax[1].set(title="Erreur sur 1 V par octave (fréquence en Hz)", xlabel="Commande de coupure (V)", ylabel="Erreur (centièmes de demi-ton)", ylim=(-185, 60)); ax[1].set_xticks(range(-3, 6)); save(fig, "filtre")
# ---- envelope
d = data("envelope"); t = d("time")*1e3; fig, ax = plt.subplots(1, 2, figsize=(6.7, 2.7), layout="constrained")
for a in ax: [a.axvspan(b, b+80, color="#fbe9ea", lw=0) for b in (145, 270, 395)]
ax[0].plot(t, d("tran.v(env)"), color=BL); ax[0].set(title="Enveloppe (fond rose : accents)", xlabel="Temps (ms)", ylabel="Tension (V)", ylim=(0, 9)); ax[1].plot(t, d("tran.v(cx)"), color=RE, label="condensateur d'accent C2"); ax[1].plot(t, d("tran.v(cutoff_cv)"), color=BL, label="commande de coupure"); ax[1].set(title="L'accent s'accumule", xlabel="Temps (ms)", ylabel="Tension (V)", ylim=(-1, 6.2)); ax[1].legend(loc="upper left"); save(fig, "enveloppe")
Vc = json.load(open("../envelope/voice.json")); fig, ax = plt.subplots(1, 2, figsize=(6.7, 2.6), layout="constrained", width_ratios=[1.9, 1]); t = np.array(Vc["t"])
[ax[0].axvspan(s0, s0+l, color="#fbe9ea", lw=0) for s0, l, c in Vc["steps"] if c]; ax[0].plot(t, Vc["circuit"], color=BL, label="circuits (ngspice)"); ax[0].plot(t[:len(Vc["rack"])], Vc["rack"], color=RE, ls=(0, (4, 2)), lw=1.2, label="rack"); ax[0].set(title="Commande de coupure sur la ligne de basse", xlabel="Temps (s)", ylabel="Octaves", ylim=(-1, 3.5)); ax[0].legend(ncol=2, loc="upper right")
b = Vc["band"]; ax[1].bar(range(len(b)), b.values(), width=.6, color=BL); ax[1].axhline(0, color=MU, lw=.8); ax[1].set_xticks(range(len(b)), ["63", "125", "250", "500", "1k", "2k", "4k", "8k"]); ax[1].set(title="Écart circuits − rack", xlabel="Bande d'octave (Hz)", ylabel="Écart (dB)", ylim=(-6, 6)); ax[1].grid(axis="x", visible=False); save(fig, "comparaison")
# ---- PLL (pll/results.json)
J = json.load(open("../pll/results.json")); sys.path.insert(0, "../pll"); import pll as PL
fig, ax = plt.subplots(1, 2, figsize=(6.7, 2.7), layout="constrained"); a = ax[0]; f = np.logspace(2, 6, 400); G = PL.G(f, J["P"]); a.semilogx(f, db(G), color=BL, label="boucle ouverte"); a.semilogx(f, db(G/(1+G)), color=RE, label="boucle fermée"); a.axhline(0, color=GR, lw=.7); a.plot(J["nominal"]["fc"], 0, "o", color=INK, ms=4); a.annotate("18,9 kHz\nmarge de phase 54°", (J["nominal"]["fc"], 0), (-8, -34), textcoords="offset points", ha="right")
a.set(title="Stabilité de la boucle", xlabel="Fréquence", ylabel="Module (dB)", ylim=(-70, 85)); a.legend(loc="upper right"); a.xaxis.set_major_locator(matplotlib.ticker.FixedLocator([1e2, 1e3, 1e4, 1e5, 1e6])); a.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: {1e2: "100 Hz", 1e3: "1 kHz", 1e4: "10 kHz", 1e5: "100 kHz", 1e6: "1 MHz"}.get(x, "")))
h = J["hops"][1]; a = ax[1]; a.plot(np.array(h["t"])*1e6, (np.array(h["F"])-2.4e9)/1e6, color=BL, lw=1.1); a.set(title="Saut d'une octave (do, 262 à 523 Hz)", xlabel="Temps (µs)", ylabel="Écart à 2,4 GHz (MHz)", xlim=(0, 200)); save(fig, "pll")
# ---- VCA (vca/results.json)
J = json.load(open("../vca/results.json")); t, r, c, _ = J["contour"][1]; fig, a = plt.subplots(figsize=(6.7, 2.3), layout="constrained"); t = np.array(t); a.plot(t, r, color=GR, lw=2.6, label="volume voulu (synthétiseur jouable)"); a.plot(t, c, color=BL, lw=1.1, label="circuit simulé"); a.set(xlabel="Temps (s)", ylabel="Volume", xlim=(0, .9), ylim=(0, 1.75)); a.legend(loc="upper center", ncol=2)
for x, l in ((.16, "note"), (.41, "accent"), (.55, "note"), (.74, "accent")): a.text(x, .12, l, ha="center", color=MU)
save(fig, "vca")
# ---- mix
from scipy.io import wavfile; from scipy import signal
def curve(n): fs, x = wavfile.read("../out/"+n); f, p = signal.welch(x.mean(1)/32768 if x.ndim > 1 else x/32768, fs, nperseg=16384); c = 1000*2.0**np.arange(-5, 4.34, 1/3); return c, np.array([10*np.log10(p[(f >= q/2**(1/6)) & (f < q*2**(1/6))].sum()*f[1]+1e-12) for q in c])
fig, a = plt.subplots(figsize=(6.7, 2.5), layout="constrained"); a.axvspan(2000, 8000, color="#e8f3f2", lw=0); a.text(4000, -13, "zone de clarté", ha="center", color=TE)
for n_, c, l in (("mix_acid_before.wav", GR, "avant mixage"), ("mix_acid_after.wav", BL, "après mixage")): a.semilogx(*curve(n_), color=c, label=l)
a.set(xlabel="Fréquence (Hz)", ylabel="Niveau par tiers d'octave (dB)", xlim=(31, 18000), ylim=(-60, -10)); a.set_xticks([50, 100, 200, 500, 1000, 2000, 5000, 10000], ["50", "100", "200", "500", "1 000", "2 000", "5 000", "10 000"]); a.minorticks_off(); a.legend(loc="lower left"); save(fig, "mixage")
# ---- cover: spectrogram of the acid line played by the simulated circuits, drawn around a centre
c = np.load("../envelope/voice.npz")["c"]; x = np.tile(c, 3); fq, tt, Z = signal.spectrogram(x, 48000, nperseg=2048, noverlap=1792); fl = np.geomspace(45, 9000, 420); Z = np.array([np.interp(fl, fq, z) for z in Z.T]).T; Z = 10*np.log10(Z+1e-12); Z = np.clip((Z-np.percentile(Z, 22))/(np.percentile(Z, 99.6)-np.percentile(Z, 22)), 0, 1)
cm = LinearSegmentedColormap.from_list("c", ["#0f2a3d", "#14505a", "#178a80", "#7fb9ae", "#f3d9c0", "#e0705f", "#c2313d", "#7d1524"]); th = np.linspace(0, 2*np.pi, Z.shape[1]); r = np.linspace(.12, 1.75, len(fl))
fig = plt.figure(figsize=(3.6, 8.4)); a = fig.add_axes([0, 0, 1, 1]); T, Rr = np.meshgrid(th, r); a.pcolormesh(1.02+Rr*np.cos(T), 1.05+Rr*np.sin(T), Z, cmap=cm, shading="gouraud", rasterized=True); a.set_facecolor("#0f2a3d"); a.set(xlim=(0, 1), ylim=(0, 8.4/3.6), aspect="equal"); a.set_axis_off(); fig.patch.set_facecolor("#0f2a3d"); fig.savefig("svg/couverture.png", dpi=300); plt.close(fig)
# ---- Qucs-S schematics: French titles, cropped (x0, y0, x1, y1 in schematic units)
WORDS = {"DIODE LADDER (12 x BC547, matched pairs)": "ÉCHELLE DE DIODES (12 x BC547, paires triées)", "OUTPUT AMPLIFIER, gain 99": "AMPLIFICATEUR DE SORTIE, gain 99", "INPUT, +/-5 V": "ENTRÉE, ±5 V", "RESONANCE": "RÉSONANCE", "CUTOFF, 1 V per octave to exponential current": "COUPURE : 1 V par octave, courant exponentiel", "BIAS (op-amps run from +/-12 V)": "POLARISATION (amplis op. en ±12 V)", "saw, 110 Hz": "dent de scie, 110 Hz", "TRIGGER + LATCH: a rising gate starts the attack, 7.27 V on C1 ends it": "DÉCLENCHEMENT : la porte lance l'attaque, 7,27 V sur C1 l'arrête", "ATTACK / DECAY: C1 charges to 8 V, empties to 0 V": "ATTAQUE / DÉCROISSANCE : C1 se charge vers 8 V puis se vide", "BUFFER, 0 to 8 V": "SUIVEUR, 0 à 8 V", "ACCENT: C2 fills on accented notes, so accents in a row build up": "ACCENT : C2 se charge aux notes accentuées, l'effet s'accumule", "SUM, in volts per octave": "SOMME, en volts par octave", "8 V REFERENCE (78L08)": "RÉFÉRENCE 8 V (78L08)", "accent: faster": "accent : plus rapide", "second half of the": "deuxième piste du", "filter's resonance pot": "potentiomètre de résonance", "= filter input": "= entrée du filtre", "OSCILLATOR (2.4 GHz VCO)": "OSCILLATEUR (VCO 2,4 GHz)", "ATTENUATOR, 14.5 dB": "ATTÉNUATEUR, 14,5 dB", "BUFFER AMPLIFIER": "AMPLIFICATEUR TAMPON", "PLL: ADF4153 + LOOP FILTER + VCO.   1 V = 1 MHz above 2.4 GHz": "PLL : ADF4153, FILTRE DE BOUCLE, VCO.   1 V = 1 MHz au-dessus de 2,4 GHz", "A3 to A4: 0.901 to 1.802": "de 0,901 à 1,802", "DIVIDER /600 + PHASE DETECTOR": "DIVISEUR /600 ET DÉTECTEUR DE PHASE", "frequency error adds up into a phase error (V = turns)": "l'erreur de fréquence s'accumule en erreur de phase (V = tours)", "CHARGE PUMP, 0.625 mA": "POMPE DE CHARGE, 0,625 mA", "LOOP FILTER": "FILTRE DE BOUCLE", "VCO, 102.6 MHz per volt": "VCO, 102,6 MHz par volt", "VOLUME CONTOUR: gate, slow fade through C1, accent": "VOLUME VOULU : porte, baisse lente par C1, accent", "SMOOTHING: up in 1.5 ms, down in 6 ms": "LISSAGE : montée 1,5 ms, descente 6 ms", "VOLTAGE TO CURRENT": "TENSION EN COURANT", "AMPLIFIER: LM13700": "AMPLIFICATEUR : LM13700", "DISTORTION (its bypass switch chooses vca or dis)": "DISTORSION (un interrupteur choisit vca ou dis)", "TONE, LEVEL": "TIMBRE, NIVEAU", "SUPPLY": "ALIMENTATION"}
def crop(src, out, x0, y0, x1, y1):
    s = open(f"svg/{src}.raw.svg", encoding="utf8", errors="replace").read(); k, tx, ty = [float(v) for v in re.findall(r"matrix\(([\d.]+),0,0,[\d.]+,([-\d.]+),([-\d.]+)\)", s)[1]]
    o = {"diode_ladder": None}.get(src); s = s.replace("Segoe UI", "Fira Sans")
    for a, b in WORDS.items(): e = lambda z: z.replace("&", "&amp;").replace("'", "&apos;"); s = s.replace(">"+a+"<", ">"+b+"<").replace(">"+e(a)+"<", ">"+b+"<").replace(">"+a.replace("'", "&#39;")+"<", ">"+b+"<")
    first = [float(v) for v in ORG[src]]; ox, oy = tx-k*first[0], ty-k*first[1]
    s = re.sub(r'<svg width="[^"]*" height="[^"]*"', f'<svg width="{x1-x0}" height="{y1-y0}" viewBox="{x0*k+ox:.2f} {y0*k+oy:.2f} {(x1-x0)*k:.2f} {(y1-y0)*k:.2f}"', s, count=1); open(f"svg/{out}.svg", "w", encoding="utf8").write(s); left = [w for w in WORDS if ">"+w+"<" in s]; print(out, k, tx, ty, "untranslated:", left)
ORG = {"diode_ladder": (0, 0), "envelope": (0, 0), "full_chain": (0, 0), "pll": (0, 0), "vca": (0, 0), "amplifier_lignes": (0, 0)}
crop("diode_ladder", "echelle", 30, 30, 830, 763); crop("diode_ladder", "schema_filtre", 30, 30, 1544, 1140); crop("envelope", "schema_env", 30, 0, 2185, 1100); crop("full_chain", "schema_chaine", 30, -20, 2130, 520); crop("pll", "schema_pll", 30, 40, 1160, 560); crop("vca", "schema_vca", 30, 30, 1880, 920); crop("amplifier_lignes", "schema_lignes", 20, 30, 1190, 505)
