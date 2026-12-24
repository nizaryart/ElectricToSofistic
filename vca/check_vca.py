"""Checks of the VCA and distortion. Writes results.json. Run: uv run --no-project --with numpy vca/check_vca.py"""
from vca import *
S = [(.01, .3, 0), (.36, .1, 1), (.52, .06, 0), (.64, .2, 1)]; R = {}
src = lambda p, v="0", s=S, e=.9: head(p)+f"VG g 0 {pwl(s,'gate',e)}\nVA ac 0 {pwl(s,'acc',e)}\nVI in 0 {v}\n"+vca(p)
def j_contour(a):
    acc = a; p = {**P0, "acc": acc}; d, _ = run(src(p), "tran 20u 0.9 0 20u", ("v(c)",), f"c{acc}"); t, r = contour(S, .9, acc); c = np.interp(t, d[:, 0], d[:, 1])/4.18; return t[::20].tolist(), r[::20].tolist(), c[::20].tolist(), float(np.sqrt(np.mean((c-r)**2)))
def j_tone(a):                                     # steady note: gain, harmonics
    A, kw = a; p = {**P0, **kw}; b = src(p, f"sin(0 {A} 500)", [(.001, 1, 0)], .1); d, _ = run(b, "tran 5u 0.1 0.04 5u", ("v(vca)",), f"t{abs(hash(str(a)))%10**8}", p["T"]); t = np.arange(.05, .09, 5e-6); y = np.interp(t, d[:, 0], d[:, 1]); h = [abs(np.mean(y*np.exp(-2j*np.pi*500*k*t)))*2 for k in range(1, 8)]; return h[0]/A, 100*np.sqrt(sum(x*x for x in h[1:]))/h[0]
def j_thump(kw): p = {**P0, **kw}; d, _ = run(src(p), "tran 20u 0.33 0 20u", ("v(vca)",), f"h{abs(hash(str(kw)))%10**8}"); y = d[d[:, 0] > .009, 1]; return float(y.max()-y.min())*1e3
def j_noise(_):
    p = P0; b = src(p, "dc 0 ac 1").replace(f"VG g 0 {pwl(S,'gate',.9)}", "VG g 0 10"); d, o = run(b, "noise v(vca) VI dec 20 20 20k\nsetplot noise2\nprint onoise_total\nac dec 20 20 20k\nprint vm(vca)[40]", (), "n"); return float(o.split("onoise_total =")[1].split()[0])
def j_curve(d): p = {**P0, "dist": d, "tone": 1.}; x, _ = run(head(p)+"VI vca 0 0\n"+dist(p), "dc VI -4 4 0.02", ("v(dis)", "v(k3)"), f"d{d}"); return x[:, 0].tolist(), x[:, 1].tolist()
if __name__ == "__main__":
    rng = np.random.default_rng(2); names = dict(R1=.01, R2=.01, R3=.01, R4=.01, R5=.01, R6=.01, Rin=.01, Ra1=.01, Ra2=.01, Rd=.01, Rf=.01, C1=.1, C2=.05, Cp=.05, Cin=.1)
    J = [("contour", j_contour, [0., .5, 1.]), ("tone", j_tone, [(.1, {}), (.3, {}), (1., {}), (2., {}), (3., {})]), ("temp", j_tone, [(.3, dict(T=x)) for x in (5., 45.)]), ("builds", j_tone, [(.3, dict(tol={k: 1+rng.uniform(-v, v) for k, v in names.items()})) for _ in range(12)]),
         ("thump", j_thump, [dict(vos=0.), dict(vos=2e-3), dict(vos=2e-3, trim=-2.0)]), ("noise", j_noise, [0]), ("curve", j_curve, [.2, .34, .6, 1.])]
    flat = par(lambda x: x[0](x[1]), [(f, a) for _, f, l in J for a in l]); i = 0
    for n, f, l in J: R[n] = flat[i:i+len(l)]; i += len(l)
    print("contour, rms difference from the rack:", [round(x[3], 3) for x in R["contour"]], "of 1"); print("gain and THD at 0.1, 0.3, 1, 2, 3 V peak in:", [(round(g, 2), round(h, 2)) for g, h in R["tone"]])
    print("gain at 5 and 45 C:", [round(g, 3) for g, _ in R["temp"]]); g = [x[0] for x in R["builds"]]; print(f"12 builds: gain {min(g):.2f} to {max(g):.2f}")
    print("click of a silent note (mV): perfect, 2 mV offset, trimmed:", [round(x, 1) for x in R["thump"]]); print(f"noise at the output, note held: {R['noise'][0]*1e6:.0f} uV, {20*np.log10(3/R['noise'][0]):.0f} dB below 3 V rms (op-amp noise not included)")
    json.dump(R, open("results.json", "w"))
