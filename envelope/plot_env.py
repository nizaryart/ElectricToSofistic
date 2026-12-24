"""Report figure 13. Run after check_env.py and voice_compare.py: uv run --no-project --with numpy --with matplotlib envelope/plot_env.py"""
import json, os, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); R = json.load(open("results.json")); V = json.load(open("voice.json"))
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c3c2b7", "font.size": 11, "axes.titleweight": "bold", "axes.titlelocation": "left"})
fig, ax = plt.subplots(1, 3, figsize=(18, 5), layout="constrained", width_ratios=[1.7, 1, 1])
t = np.array(V["t"]); a = ax[0]
for s, l, c in V["steps"]:
    if c: a.axvspan(s, s+l, color="#f0efec", lw=0)
a.plot(t, V["circuit"], color="#2a78d6", lw=2, label="circuit (ngspice)"); a.plot(t[:len(V["rack"])], V["rack"], color="#eb6834", lw=2, ls=(0, (4, 2)), label="rack")
a.set(title="Cutoff control on the acid bass line (grey: accents)", xlabel="Time (s)", ylabel="Octaves above the cutoff knob = V", ylim=(-1, 3.4)); a.legend(frameon=False, ncol=2, loc="upper right")
for acc, c, m, l in ((0, "#2a78d6", "o", "normal note"), (1, "#eb6834", "s", "accented note")):
    p = [(k["dec"]*1e3, f) for k, q, pk, ta, f in R["shape"] if "dec" in k and q == acc]; ax[1].loglog(*zip(*p), color=c, marker=m, ms=8, lw=2, label=l)
ax[1].set(title="Circuit: decay time", xlabel="Decay knob (ms)", ylabel="Time to fall to 10 % (ms)"); ax[1].legend(frameon=False)
for f in (ax[1].xaxis, ax[1].yaxis): f.set_major_formatter(lambda x, _: f"{x:g}"); f.set_minor_formatter("")
b = V["band"]; ax[2].bar(range(len(b)), list(b.values()), width=.55, color="#2a78d6"); ax[2].axhline(0, color="#52514e", lw=1); ax[2].set_xticks(range(len(b)), b.keys())
for i, v in enumerate(b.values()): ax[2].annotate(f"{v:+.1f}", (i, v), (0, 4 if v >= 0 else -14), textcoords="offset points", ha="center", fontsize=9)
ax[2].set(title="Sound: circuit minus rack, same loudness", xlabel="Octave band (Hz)", ylabel="Difference (dB)", ylim=(-6, 6))
for q in ax: q.grid(color="#e1e0d9"); q.set_axisbelow(True)
fig.savefig("../figures/13_envelope_check.png", dpi=110)
