"""Final amplifier: check, tolerance and response plot.
Run: uv run --no-project --with numpy --with scikit-rf --with matplotlib rf/final_amp.py"""
import numpy as np, io, contextlib, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from match_amp import sim
V = dict(C6=1.3, L4=1.2, C7=.2, L5=1.8)
O = dict(Rb=6800, Q=40, Lc=22, Cb=10)
f, T = sim("FINAL", **V, **O)
j = int(np.argmin(abs(f-2.4e9))); db = lambda x: 20*np.log10(abs(x))
print("  max|Delta| 0.1-6 GHz:", abs(np.linalg.det(T)).max().round(3))
g = db(T[:, 1, 0]); print("  gain 2.3-2.5 GHz:", g[(f >= 2.29e9) & (f <= 2.51e9)].round(2))
rng = np.random.default_rng(0); r = []
for _ in range(40):
    with contextlib.redirect_stdout(io.StringIO()):
        _, t = sim("", **{k: v*(1+rng.uniform(-.1, .1)) for k, v in V.items()}, **O)
    De = np.linalg.det(t); K = (1-abs(t[:,0,0])**2-abs(t[:,1,1])**2+abs(De)**2)/(2*abs(t[:,0,1]*t[:,1,0]))
    r.append((db(t[j,1,0]), db(t[j,0,0]), db(t[j,1,1]), K.min()))
r = np.array(r); print(f"  +/-10% on matching parts, 40 runs: gain {r[:,0].min():.2f} to {r[:,0].max():.2f} dB, worst S11 {r[:,1].max():.1f}, worst S22 {r[:,2].max():.1f} dB, min K {r[:,3].min():.2f}")
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c3c2b7", "font.size": 11})
fig, a = plt.subplots(figsize=(9, 5), layout="constrained")
for (p, q), c, l in (((1, 0), "#2a78d6", "S21 (gain)"), ((0, 0), "#eb6834", "S11 (input)"), ((1, 1), "#1baf7a", "S22 (output)")):
    a.plot(f/1e9, db(T[:, p, q]), color=c, lw=2, label=l)
a.axvline(2.4, color="#898781", lw=1, ls="--"); a.annotate(f"{g[j]:.1f} dB at 2.4 GHz", (2.4, g[j]), (10, 8), textcoords="offset points")
a.set(xlabel="Frequency (GHz)", ylabel="dB", ylim=(-40, 28)); a.set_title("Buffer amplifier, standard values, inductor Q = 40", loc="left", weight="bold")
a.grid(color="#e1e0d9"); a.legend(frameon=False, loc="lower right"); fig.savefig("../figures/5_amplifier_response.png", dpi=120)
