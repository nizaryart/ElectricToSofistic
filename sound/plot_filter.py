"""Report figure: filter curves (from test_voice.mjs) and the PLL slide.
Run: node sound/test_voice.mjs && uv run --no-project --with numpy --with matplotlib sound/plot_filter.py"""
import json, os, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.chdir(os.path.dirname(os.path.abspath(__file__))); d = json.load(open("filter.json"))
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c3c2b7", "font.size": 11, "axes.titleweight": "bold", "axes.titlelocation": "left"})
fig, ax = plt.subplots(1, 2, figsize=(14, 5), layout="constrained")
for (r, c), col in zip(sorted(d.items(), key=lambda q: float(q[0])), ("#9ec5f4", "#5598e7", "#256abf", "#0d366b")):
    x, y = np.array(c).T; ax[0].semilogx(x, y, color=col, lw=2, label=f"{float(r)*100:.0f} %")
ax[0].set(title="Diode ladder model, cutoff 1 kHz", xlabel="Frequency (Hz)", ylabel="Level relative to open filter (dB)", ylim=(-70, 12), xlim=(50, 12000)); ax[0].legend(title="Resonance", frameon=False)
def step(t, wn, z):
    if z < 1: q = np.sqrt(1-z*z); return 1-np.exp(-z*wn*t)*(np.cos(wn*q*t)-z/q*np.sin(wn*q*t))
    q = np.sqrt(z*z-1); a, b = np.exp((q-z)*wn*t), np.exp((-q-z)*wn*t); return 1-((a+b)-z/q*(a-b))/2
t = np.linspace(-.02, .15, 3000); p = np.maximum(t, 0)
for wn, z, c, l in ((5e4, .8, "#898781", "normal step: fast loop"), (.25/.06, 6, "#eb6834", "slide: slow loop (60 ms)")):
    ax[1].plot(t*1e3, np.where(t < 0, 0, step(p, wn, z))*.225+.225, color=c, lw=2, label=l)
ax[1].set(title="Slide, A1 to A2: the PLL loop filter makes the glide", xlabel="Time (ms)", ylabel="Offset from 2.398 GHz (MHz)"); ax[1].legend(frameon=False, loc="lower right")
for a in ax: a.grid(color="#e1e0d9")
fig.savefig("../figures/8_sound.png", dpi=120)
