"""Full chain (oscillator + pad + amplifier): tuning curve, then the note hops with no PLL.
Run: uv run --no-project --with numpy rf/final_chain.py"""
import json
from osc import *
V = np.round(np.arange(0.25, 3.01, 0.25), 2)
r = many([dict(Vt=v, buf=1, tstop=300) for v in V]); F = np.array([x["f"] for x in r])
for v, x in zip(V, r): print(f"{v:4.2f} V  {x['f']/1e9:.4f} GHz  {x['dbm'][0]:.1f} dBm")
json.dump(dict(V=V.tolist(), F=F.tolist()), open("chain_curve.json", "w"))
W = np.array([1.46, 1.49, 1.52, 1.55]); G = np.array([x["f"] for x in many([dict(Vt=v, buf=1, tstop=300) for v in W])])
K, c = np.polyfit(W, G, 1); V0 = (2.4e9-c)/K; print(f"2.4 GHz at {V0:.4f} V, {K/1e6:.1f} MHz/V")
hop = dict(ref=0, A3=.901e6, C4=1.072e6, E4=1.350e6, A4=1.802e6)
q = many([dict(Vt=V0+d/K, buf=1, tstop=300) for d in hop.values()])
for (n, d), x in zip(hop.items(), q):
    h = x["f"]-q[0]["f"]; print(f"{n:4} {1e3*(V0+d/K):8.2f} mV  hop {h/1e6:6.3f} MHz, wanted {d/1e6:.3f}" + (f", {1200*np.log2(h/d):+.0f} cents" if d else ""))
