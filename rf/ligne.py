"""Output and input matching with a line section instead of the coils: ngspice, compared with the coil version; effect of stray capacitance and tolerances.
Run: uv run --no-project --with numpy --with scikit-rf python rf/ligne.py"""
import json, os, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__))); NG = "/mnt/c/Program Files/Qucs-S/bin/ngspice_con.exe"; F0 = 2.4e9; W = 2*np.pi*F0
db = lambda x: 20*np.log10(abs(x)+1e-15)
def tl(n, a, b, deg, z0=50): return f"T{n} {a} 0 {b} 0 z0={z0} td={deg/360/F0:.6e}\n"
def net(kind, par=0, C6=None, L4=1.2, C7=.2, L5=1.8, t1=24.1, t2=22.3, Lp=8.2, z=50, q=40):
    """par: stray capacitance on the collector (pF). kind: coils | lines"""
    bias = "Rb2 vcc b 6800\nX1 b c 0 BFP420\nVCC vcc 0 3\nRc vcc vm 47\nLc2 vm c 22n\n"+(f"Cs c 0 {par}p\n" if par else "")
    r = lambda L: W*L*1e-9/q
    if kind == "coils": return f"C5 p1 a 10p\nC6 a 0 {C6 or 1.3}p\nL4 a x {L4}n\nRL4 x y {r(L4)}\nRstab y b 10\n"+bias+f"C7 c 0 {C7}p\nL5 c u {L5}n\nRL5 u v {r(L5)}\nC8 v p2 10p\n"
    return f"C5 p1 a 10p\nC6 a 0 {C6 or 0.9}p\n"+tl(1, "a", "y", t1, z)+"Rstab y b 10\n"+bias+tl(2, "c", "u", t2, z)+f"C8 u p2 10p\nL5 p2 g {Lp}n\nRL5 g 0 {r(Lp)}\n"
def sim(a):
    k, (kind, kw) = a; o = f"_l{k}"; open(o+".cir", "w").write("x\n.include bfp420.lib\nV1 p1 0 dc 0 ac 1 portnum 1 z0 50\nV2 p2 0 dc 0 ac 0 portnum 2 z0 50\n"+net(kind, **kw)+f".control\nsp lin 119 0.1g 6g\nwrdata {o}.txt S_1_1 S_1_2 S_2_1 S_2_2\n.endc\n.end\n")
    p = subprocess.run([NG, "-b", o+".cir"], capture_output=True, text=True, errors="replace")
    if not os.path.exists(o+".txt"): raise SystemExit(p.stdout[-800:]+p.stderr[-800:])
    d = np.loadtxt(o+".txt"); os.remove(o+".txt"); os.remove(o+".cir"); c = lambda m: d[:, 3*m+1]+1j*d[:, 3*m+2]; S = np.array([[c(0), c(1)], [c(2), c(3)]]).transpose(2, 0, 1); f = d[:, 0]
    D = np.linalg.det(S); K = (1-abs(S[:, 0, 0])**2-abs(S[:, 1, 1])**2+abs(D)**2)/2/abs(S[:, 0, 1]*S[:, 1, 0]); return f, S, K, abs(D)
def many(L):
    with ThreadPoolExecutor(6) as ex: return list(ex.map(sim, enumerate(L)))
def row(r): f, S, K, D = r; j = int(np.argmin(abs(f-F0))); return [float(db(S[j, 1, 0])), float(db(S[j, 0, 0])), float(db(S[j, 1, 1])), float(K[j]), float(K.min()), float(D.max()), float(f[K.argmin()]/1e9)]
if __name__ == "__main__":
    fmt = lambda v: f"gain {v[0]:.2f} dB, S11 {v[1]:.1f}, S22 {v[2]:.1f} dB, K {v[3]:.2f}, lowest K {v[4]:.2f} at {v[6]:.1f} GHz, highest |D| {v[5]:.2f}"
    base = many([("coils", {}), ("lines", {}), ("lines", dict(t2=20)), ("lines", dict(t2=25)), ("lines", dict(C6=1.0)), ("lines", dict(t1=22)), ("lines", dict(t1=27))])
    for t, r in zip(("coils", "lines", "lines t2 20", "lines t2 25", "lines C6 1.0", "lines t1 22", "lines t1 27"), base): print(f"{t:14}", fmt(row(r)))
    P = [0, .1, .2, .3, .4]; q = many([(k, dict(par=p)) for k in ("coils", "lines") for p in P]); T = {k: [row(r)[2] for r in q[j*5:j*5+5]] for j, k in enumerate(("coils", "lines"))}
    print("S22 with 0 to 0.4 pF of stray capacitance on the collector:", {k: np.round(v, 1).tolist() for k, v in T.items()})
    rng = np.random.default_rng(1); u = lambda x, p: x*(1+rng.uniform(-p, p)); cap = lambda x: x+rng.uniform(-.1, .1)     # real tolerances: small capacitors are sold at +/-0.1 pF, coils 5 %, etched lines 3 %
    A = [("coils", dict(C6=cap(1.3), C7=max(.02, cap(.2)), L4=u(1.2, .05), L5=u(1.8, .05))) for _ in range(30)]; B = [("lines", dict(C6=cap(0.9), t1=u(24.1, .03), t2=u(22.3, .03), Lp=u(8.2, .05), z=u(50, .04))) for _ in range(30)]
    m = many(A+B); tol = {}
    for k, x in (("coils", m[:30]), ("lines", m[30:])): v = np.array([row(r) for r in x]); tol[k] = [float(v[:, 0].min()), float(v[:, 0].max()), float(v[:, 1].max()), float(v[:, 2].max()), float(v[:, 4].min())]; print(f"30 builds, {k}: gain {v[:,0].min():.2f} to {v[:,0].max():.2f} dB, worst S11 {v[:,1].max():.1f}, worst S22 {v[:,2].max():.1f} dB, lowest K {v[:,4].min():.2f}")
    f, S, K, _ = base[1]; json.dump(dict(rows=dict(coils=row(base[0]), lines=row(base[1])), stray=dict(P=P, **T), tol=tol, f=f.tolist(), lines=[db(S[:, a, b]).tolist() for a, b in ((1, 0), (0, 0), (1, 1))], coils=[db(base[0][1][:, a, b]).tolist() for a, b in ((1, 0), (0, 0), (1, 1))], K=K.tolist()), open("ligne.json", "w"))
