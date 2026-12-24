"""Final VCO: start-up, tuning curve, load pulling with and without the buffer.
Run: uv run --no-project --with numpy --with matplotlib rf/final_osc.py"""
import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from osc import *
V = np.round(np.arange(0.25, 3.01, 0.25), 2)
r = many([dict(Vt=v, tstop=300) for v in V]); F = np.array([x["f"] for x in r])
print("Vtune  f GHz   dBm"); [print(f"{v:4.2f}  {x['f']/1e9:.4f}  {x['dbm'][0]:.1f}") for v, x in zip(V, r)]
print("largest drift MHz", max(abs(x["drift"]) for x in r)/1e6)
V0 = float(np.interp(2.4e9, F, V)); K = float(np.interp(V0+.1, V, F)-np.interp(V0-.1, V, F))/.2
print(f"2.4 GHz at Vtune {V0:.3f} V, Kvco {K/1e6:.0f} MHz/V")
a = sim("mid", Vt=V0, tstop=300); print("at 2.4 GHz:", f"{a['f']/1e9:.4f} GHz", "harmonics dBm", np.round(a["dbm"], 1), "op", a["op"], f"I {a['ic']*1e3:.1f} mA")
RL = (25, 50, 100, 200)
d = many([dict(Vt=V0, RL=x) for x in RL]); b = many([dict(Vt=V0, RL=x, buf=1) for x in RL])
print("load   direct GHz   via pad+buffer GHz   buffer out dBm (1st,2nd,3rd)")
for x, p, q in zip(RL, d, b): print(f"{x:4}  {p['f']/1e9:.4f}  {q['f']/1e9:.4f}  {np.round(q['dbm'],1)}")
tol = many([dict(Vt=v, L1=8.2*l, C1=5.6*c, C2=c, tstop=150) for l, c in ((.95, .95), (1.05, 1.05)) for v in (0.25, 3.0)])
print("tuning range, parts -5%:", [round(x["f"]/1e9, 3) for x in tol[:2]], " +5%:", [round(x["f"]/1e9, 3) for x in tol[2:]])
json.dump(dict(V=V.tolist(), F=F.tolist()), open("vco_curve.json", "w"))
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c3c2b7", "font.size": 11, "axes.titleweight": "bold", "axes.titlelocation": "left"})
fig, ax = plt.subplots(1, 2, figsize=(14, 5), layout="constrained"); t = a["t"]*1e9; m = t < 8
ax[0].plot(t[m], a["v"][m], color="#2a78d6", lw=1.3); ax[0].set(title="Oscillator start-up", xlabel="Time (ns)", ylabel="Output voltage on 50 Ω (V)")
ax[1].plot(V, F/1e9, color="#2a78d6", lw=2, marker="o", ms=6); ax[1].plot([0, V0, V0], [2.4, 2.4, F.min()/1e9-.02], color="#898781", lw=1, ls="--")
ax[1].annotate(f"2.4 GHz at {V0:.2f} V\n{K/1e6:.0f} MHz/V", (V0, 2.4), (12, -34), textcoords="offset points")
ax[1].set(title="VCO tuning curve", xlabel="Vtune (V)", ylabel="Frequency (GHz)", xlim=(0, 3.1), ylim=(F.min()/1e9-.02, None))
for x in ax: x.grid(color="#e1e0d9")
fig.savefig("../figures/6_oscillator.png", dpi=120)
