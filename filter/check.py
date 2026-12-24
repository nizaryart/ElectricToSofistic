"""Checks of the filter circuit. Writes results.json. Run: uv run --no-project --with numpy filter/check.py"""
import json
from vcf import *
db = lambda h: 20*np.log10(abs(h)); R = {}
I0 = 1.2427e-5
def whistle(a):          # resonance at maximum, no audio: measure the self-oscillation
    n, kw, fe = a; T = 1/fe; st, end = T/80, max(160*T, .06)
    d, _ = run(f"tran {st} {end} 0 {st}", f"w{n}", ("v(out)",), **{"res": 1, "vin": f"pulse(0 2 {T/5} {T/50} {T/50} {T/2})", **kw}); t, v = d[:, 0], d[:, 1]
    g = np.arange(end*.6, end, st); w = np.interp(g, t, v); amp = np.ptp(w)/2; w = w-w.mean(); z = np.flatnonzero((w[:-1] < 0) & (w[1:] >= 0))
    if len(z) < 8 or amp < 1e-3: return 0., amp
    zt = g[z]-w[z]*st/(w[z+1]-w[z]); return (len(zt)-1)/(zt[-1]-zt[0]), amp
print("resonance:"); R["ac"] = {}
for r in (0, .3, .6, .85, .95):
    f, h = ac("a", res=r, lo=20, hi=20e3); m = (f > 350); i = np.argmax(np.where(m, abs(h), 0)); R["ac"][r] = [f.tolist(), db(h).tolist()]
    print(f"  {r}: 100 Hz {np.interp(100,f,db(h)):.1f} dB, max above 350 Hz {db(h)[i]:.1f} dB at {f[i]:.0f} Hz, 2k->4k {np.interp(4e3,f,db(h))-np.interp(2e3,f,db(h)):.1f} dB/oct, 4k->8k {np.interp(8e3,f,db(h))-np.interp(4e3,f,db(h)):.1f}")
def peak(a):             # frequency of the resonance peak (small signal), resonance at 70 %
    n, kw, fe = a; f, h = ac(f"p{n}", res=.7, lo=fe/2.5, hi=fe*2.5, **kw); y = db(h); i = int(np.argmax(y[3:-3]))+3
    c = np.polyfit(np.log2(f[i-2:i+3]), y[i-2:i+3], 2); return 2**(-c[1]/2/c[0])
cv = np.arange(-3, 5.01, 1.); F = np.array(par(peak, [(i, dict(cv=c), 750*2**c) for i, c in enumerate(cv)])); i0 = 3
e = 1200*(np.log2(F/F[i0])-(cv-cv[i0])); R["track"] = [cv.tolist(), F.tolist(), e.tolist()]
print("1 V/octave (error against a perfect scale through 0 V):"); [print(f"  {c:+.0f} V  {f:8.1f} Hz  {x:+.0f} cents") for c, f, x in zip(cv, F, e)]
T = [10, 20, 26.85, 35, 45]
for tc, l in ((0, "plain 1k"), (3300, "tempco 1k")):
    for c in (-3, 0, 3):
        x = np.array(par(peak, [(i, dict(T=t, tc=tc, cv=c), 750*2.**c) for i, t in enumerate(T)])); q = 1200*np.log2(x/x[2]); R[f"temp_{tc}_{c}"] = [T, q.tolist()]
        print(f"temperature, {l}, CV {c:+} V: {np.polyfit(T, q, 1)[0]:+.1f} cents per C")
def off(a): _, o = run("op\nprint v(out)", f"o{a[0]}", **a[1]); return float(o.split("v(out) =")[1].split()[0])
for mv, l in ((2, "random transistors (2 mV rms)"), (.3, "sorted transistors (0.3 mV rms)")):
    rng = np.random.default_rng(3); M = [dict(mm={str(k): float(np.exp(rng.normal(0, mv/25.85))) for k in range(1, 13)}) for _ in range(30)]
    x = np.array(par(peak, [(i, m, 750) for i, m in enumerate(M)])); z = par(off, list(enumerate(M))); R[f"mm_{mv}"] = [x.tolist(), z]
    print(f"{l}, 30 builds: cutoff {x.min():.0f} to {x.max():.0f} Hz, output offset {min(z):.2f} to {max(z):.2f} V")
w = whistle(("k", dict(cv=2), 3000)); print("whistle at CV +2 V, resonance 100 %:", w)
_, o = run("noise v(out) VIN dec 20 20 20k\nsetplot noise2\nprint onoise_total", "n", res=.3); print("output noise 20 Hz-20 kHz:", [l for l in o.splitlines() if "onoise" in l])
json.dump(R, open("results.json", "w"))
