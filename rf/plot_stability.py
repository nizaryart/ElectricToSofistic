"""Run after analyse.py: uv run --no-project --with numpy --with matplotlib --with scikit-rf rf/plot_stability.py"""
import numpy as np, skrf as rf, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, os
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
os.chdir(os.path.dirname(os.path.abspath(__file__)))
n = rf.Network("bfp420_2V_20mA.s2p"); f = n.f; S = n.s; I = np.eye(2); w = 2*np.pi*f
def add(S, Ze=0, Rb=0):
    Z = 50*np.linalg.solve(I - S, I + S) + np.reshape(Ze*np.ones(len(f)), (-1, 1, 1)); Z[:, 0, 0] += Rb
    return np.array([(z/50 - I) @ np.linalg.inv(z/50 + I) for z in Z])
def K(S):
    D = np.linalg.det(S); return (1 - abs(S[:,0,0])**2 - abs(S[:,1,1])**2 + abs(D)**2)/(2*abs(S[:,0,1]*S[:,1,0]))
i = int(np.argmin(abs(f - 2.4e9))); C2 = 1/(1j*w*1e-12)
print("oscillator, C2 = 1 pF, |S11| (50 ohm load) at 2.4 GHz:")
for R in (22, 47, 100, 220): print(f"  Re {R} direct: {abs(add(S, C2*R/(C2+R))[i,0,0]):.3f}")
for L in (10e-9, 22e-9, 47e-9): y = 47 + 1j*w*L; print(f"  Re 47 + {L*1e9:.0f} nH choke: {abs(add(S, C2*y/(C2+y))[i,0,0]):.3f}")
osc, amp = add(S, C2), add(S, 0, 10)
BL, OR = "#2a78d6", "#eb6834"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c3c2b7",
                     "axes.titleweight": "bold", "axes.titlelocation": "left", "font.size": 11})
fig, ax = plt.subplots(1, 3, figsize=(16, 5.6), layout="constrained", width_ratios=[1.15, 1, 1])
m = f <= 6e9
for s, c, l in ((S, "#898781", "transistor alone"), (amp, BL, "amplifier: Rstab = 10 Ω"), (osc, OR, "oscillator: C2 = 1 pF")):
    ax[0].plot(f[m]/1e9, K(s)[m], color=c, lw=2, label=l)
ax[0].axhline(1, color="#0b0b0b", lw=1, ls="--"); ax[0].text(5.95, .86, "K = 1", ha="right")
ax[0].axvline(2.4, color="#c3c2b7", lw=1); ax[0].text(2.45, -1.35, "2.4 GHz"); ax[0].grid(color="#e1e0d9")
ax[0].set(title="Rollett factor K", xlabel="Frequency (GHz)", ylabel="K", ylim=(-1.5, 3)); ax[0].legend(frameon=False, loc="upper left")
x = np.linspace(-1, 1, 801); G = x[None, :] + 1j*x[:, None]
for a, s, t in ((ax[1], osc[i], "Oscillator: load plane ΓL"), (ax[2], amp[i], "Amplifier: load plane ΓL")):
    g1 = abs(s[0,0] + s[0,1]*s[1,0]*G/(1 - s[1,1]*G)); u = np.where(abs(G) <= 1, g1, np.nan)
    rf.plotting.smith(ax=a, draw_labels=True)
    a.contourf(x, x, u, levels=[1, 1e9], colors=[OR], alpha=.25)
    if np.nanmin(u) < 1 < np.nanmax(u): a.contour(x, x, u, levels=[1], colors=[OR], linewidths=2)
    a.plot(0, 0, "o", color="#0b0b0b", ms=7); a.annotate("50 Ω", (0, 0), (8, 8), textcoords="offset points", weight="bold")
    a.set_title(t); a.axis("off"); a.set(xlim=(-1.15, 1.15), ylim=(-1.15, 1.15))
    print(t, f"unstable share of chart: {100*np.nansum(u > 1)/np.sum(abs(G) <= 1):.0f} %")
ax[1].legend(handles=[Patch(fc=OR, alpha=.25, label="unstable: |Γ1| > 1")], loc="lower center", frameon=False, bbox_to_anchor=(.5, -.08))
ax[2].text(0, -1.2, "no unstable zone at 2.4 GHz", ha="center")
fig.savefig("../figures/4_stability.png", dpi=120, facecolor="white")
