"""Report figure: the Acid mix before and after, and all styles. Data: recordings of the rack in out/."""
import os, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.io import wavfile; from scipy import signal
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out"))
def curve(n):
    fs, x = wavfile.read(n); f, p = signal.welch(x.mean(1)/32768 if x.ndim > 1 else x/32768, fs, nperseg=16384)
    c = 1000*2.0**np.arange(-5, 4.34, 1/3); return c, np.array([10*np.log10(p[(f >= q/2**(1/6)) & (f < q*2**(1/6))].sum()*f[1]+1e-12) for q in c])
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c3c2b7", "font.size": 11, "axes.titleweight": "bold", "axes.titlelocation": "left"})
fig, ax = plt.subplots(1, 2, figsize=(14, 5), layout="constrained", sharey=True)
for n, c, l in (("mix_acid_before.wav", "#898781", "before"), ("mix_acid_after.wav", "#2a78d6", "after")): ax[0].semilogx(*curve(n), color=c, lw=2.2, label=l)
ax[0].axvspan(2000, 8000, color="#2a78d6", alpha=.08, lw=0); ax[0].text(4000, -12, "clarity region", ha="center", color="#52514e"); ax[0].set_title("Acid mix, before and after")
for n, c, l in (("acid", "#2a78d6", "Acid"), ("wave", "#eb6834", "Synthwave"), ("house", "#1baf7a", "House"), ("techno", "#eda100", "Techno")): ax[1].semilogx(*curve(f"mix_{n}_after.wav"), color=c, lw=2, label=l)
ax[1].set_title("All styles after mixing")
for a in ax: a.set(xlabel="Frequency (Hz)", xlim=(31, 18000), ylim=(-60, -10)); a.grid(color="#e1e0d9"); a.legend(frameon=False, loc="lower left"); a.set_xticks([50, 100, 200, 500, 1000, 2000, 5000, 10000], ["50", "100", "200", "500", "1k", "2k", "5k", "10k"]); a.minorticks_off()
ax[0].set_ylabel("Level per third octave (dB)")
fig.savefig("../figures/9_mix.png", dpi=120)
