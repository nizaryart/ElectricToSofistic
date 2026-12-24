"""Why both an attenuator and an amplifier: how far the load moves the oscillator with nothing, the amplifier alone, the attenuator alone, and both. Transient, ngspice.
Run: uv run --no-project --with numpy python rf/tampon.py"""
import json
from osc import *
R = json.load(open("parcours.json"))["Rin"]; L = (25, 50, 200); V = dict(Vt=1.48, tstop=200)
C = {"nothing": [dict(RL=r) for r in L], "amplifier alone": [dict(RL=r, buf=1, Rse=1e-3, Rsh=1e9) for r in L], "attenuator alone": [dict(RL=x) for x in (R[0], 50.2, R[1])], "both": [dict(RL=r, buf=1) for r in L]}
q = many([{**V, **c} for v in C.values() for c in v]); O = {}
for k, n in enumerate(C):
    r = q[3*k:3*k+3]; F = [x["f"]/1e9 for x in r]; O[n] = [abs(F[2]-F[0])*1e3, *F]; print(f"{n:17} load 25 / 50 / 200 ohm: {F[0]:.4f} {F[1]:.4f} {F[2]:.4f} GHz, moves by {O[n][0]:.1f} MHz; settled within {max(abs(x['drift']) for x in r)/1e6:.2f} MHz")
json.dump(O, open("tampon.json", "w"))
