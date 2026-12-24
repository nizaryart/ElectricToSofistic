"""Checks of the envelope + accent circuit. Writes results.json. Run: uv run --no-project --with numpy envelope/check_env.py"""
import json
from env import *
R = {}
def fall(t, v): i = v.argmax(); w = v[i:]; k = np.flatnonzero(w <= v[i]*.1); return (t[i:][k[0]]-t[i])*1e3 if len(k) else np.nan
def shape(a):
    n, kw, acc = a; p = {**P0, **kw}; t, (e, cv, cx, c) = sim([(.01, 9, acc)], .03+p["atk"]*1.8+p["dec"]*1.25, f"s{n}", **kw); i = e.argmax(); return e.max(), (t[i]-.01)*1e3, fall(t, e), e[-1]
K = [(dict(atk=.001), 0), (dict(atk=.03), 0), (dict(atk=.3), 0)]+[(dict(dec=d), a) for d in (.05, .2, .4, 1, 2) for a in (0, 1)]
print("shape of one note:"); R["shape"] = []
for (kw, a), (pk, ta, fl, en) in zip(K, par(shape, [(i, k, a) for i, (k, a) in enumerate(K)])): print(f"  {kw} accent {a}: peak {pk:.2f} V after {ta:.1f} ms, falls to 10 % in {fl:.0f} ms"); R["shape"].append([kw, a, pk, ta, fl])
S = [(.02+i*.125, .08, int(i in (2, 3, 4, 5))) for i in range(8)]
t, (e, cv, cx, c) = sim(S, 1.02, "p", acc=1., res=.7); tr, F, O = rack(S, 1.02, True, acc=1., res=.7); R["pattern"] = [t[::20].tolist(), e[::20].tolist(), cv[::20].tolist(), cx[::20].tolist(), O[::96].tolist(), tr[::96].tolist()]
q = lambda t, v: [round(float(v[(t >= a) & (t < a+.12)].max()), 2) for a, _, _ in S]
d = np.interp(tr, t, cv)-O; m = tr > .02; print("8 steps, accents on 3 to 6, peak cutoff push in octaves: circuit", q(t, cv), "rack", q(tr, O), f"rms difference {np.sqrt(np.mean(d[m]**2)):.3f} oct")
t, (e, cv, cx, c) = sim([(.02, .15, 0), (.15, .1, 0), (.4, .08, 0)], .6, "t"); u = lambda a, b: e[(t >= a) & (t < b)].max(); print(f"slide: just before the tied note {np.interp(.149, t, e):.2f} V, max after it {u(.151, .39):.2f} V (no restart); next normal note {u(.4, .6):.2f} V")
for g in (10, 8, 5, 3.3):          # how far must the envelope have fallen before a new gate restarts it?
    o = []
    for w in (.01, .03, .06, .1, .15, .2, .3, .5): t, (e, cv, cx, c) = sim([(.02, .004, 0), (.02+w, .004, 0)], .03+w, "g", gate=g); o.append(f"{np.interp(.0199+w, t, e)/8*100:.0f}% {'yes' if e[t > .021+w].max() > 7.9 else 'no'}")
    print(f"gate {g} V, envelope level when the next note comes, restarts?", ", ".join(o))
def mc(a):
    n, kw = a; t, (e, cv, cx, c) = sim([(.01, 9, 0)], .5, f"m{n}", **kw); t2, (e2, cv2, cx2, _) = sim([(.01, 9, 1)], .3, f"n{n}", env=0, acc=1., res=1., **kw); return e.max(), fall(t, e), cv.max(), cv2.max(), fall(t2, e2), cv[0]
rng = np.random.default_rng(5); names = "Rth1 Rth2 Rh Ra0 Rd0 Rad Rb1 Rb2 Ras Rac Rg1 Rg2 Rs1 Rs2 Ro1 Ro2 Rf1 Rf2".split()
M = [dict(V8=8*rng.uniform(.96, 1.04), swing=rng.uniform(9, 10.5), tol={**{k: rng.uniform(.99, 1.01) for k in names}, "C1": rng.uniform(.95, 1.05), "C2": rng.uniform(.95, 1.05)}) for _ in range(30)]
x = np.array(par(mc, list(enumerate(M)))); n0 = mc(("z", {})); R["mc"] = x.tolist(); print("30 builds (R 1 %, C 5 %, regulator 4 %, op-amp swing 9 to 10.5 V):")
for l, i in (("envelope peak V", 0), ("decay ms", 1), ("cutoff push octaves", 2), ("accent push octaves", 3), ("accent decay ms", 4), ("rest level octaves", 5)): print(f"  {l}: nominal {n0[i]:.2f}, from {x[:,i].min():.2f} to {x[:,i].max():.2f}")
for T in (5, 45): y = mc(("y", dict(T=T))); print(f"{T} C (transistors and diodes only):", " ".join(f"{v:.2f}" for v in y))
t, (i8, ib, l) = sim([(.01, 1, 1)], .1, "i", save=("i(v8)", "i(vg)", "v(l)"), atk=.001); print(f"current from the 8 V regulator: at rest {-i8[100]*1e3:.1f} mA, peak {-i8.min()*1e3:.0f} mA with the shortest attack")
json.dump(R, open("results.json", "w"))
