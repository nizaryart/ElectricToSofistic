"""2.4 GHz VCO: BFP420 + SMV1231. sim() runs a transient in ngspice and measures frequency and power.
Run: uv run --no-project --with numpy --with matplotlib rf/osc.py"""
import os, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
NG = "/mnt/c/Program Files/Qucs-S/bin/ngspice_con.exe"
BASE = dict(L1=8.2, C1=5.6, C2=1, Re=47, Rb=3600, Lc=22, C4=10, Vt=1.5, Vcc=3.0, RL=50, QL=40, tstop=150, step=4, C3=0, buf=0, Rt=2200, tol=1e-4, T=26.85, Rsh=75, Rse=130)
def sim(tag="t", **kw):
    p = {**BASE, **kw}; rl = 2*np.pi*2.4e9*p["L1"]*1e-9/p["QL"]; o = f"_{tag}"
    tail = f"C4 c out {p['C4']}p\nRL out 0 {p['RL']}"
    if p["buf"]: tail = f"""C4 c o1 {p['C4']}p
Rp1 o1 0 {p['Rsh']}
Rp2 o1 i1 {p['Rse']}
Rp3 i1 0 {p['Rsh']}
C5 i1 g1 10p
C6 g1 0 1.3p
L4 g1 g2 1.2n
R4 g2 g3 10.45
Rb2 vcc g3 6.8k
XQ2 g3 c2 0 BFP420
Rc2 vcc d2 47
Lc2 d2 c2 22n
C7 c2 0 0.2p
L5 c2 h1 1.8n
R5 h1 h2 0.68
C8 h2 out 10p
RL out 0 {p['RL']}"""
    open(o+".cir", "w").write(f"""VCO
.include bfp420.lib
.include smv1231.lib
Vt vt 0 {p['Vt']}
Rt vt k {p['Rt']}
XD 0 k SMV1231
C1 k a {p['C1']}p
L1 a a1 {p['L1']}n
RL1 a1 b {rl}
Rb vcc b {p['Rb']}
XQ b c e BFP420
C2 e 0 {p['C2']}p
Re e 0 {p['Re']}
VCC vcc 0 {p['Vcc']}
VS vcc vm 0
Lc vm c {p['Lc']}n
C3 c 0 {max(p['C3'],1e-6)}p
{tail}
Ik 0 b pulse(0 0.1m 0.2n 0.1n 0.1n 0.1n)
.options reltol={p['tol']} temp={p['T']}
.control
op
print i(VS) v(b) v(e) v(c)
tran {p['step']}p {p['tstop']}n 0 {p['step']}p
linearize v(out) i(VS)
wrdata {o}.txt v(out) i(VS)
.endc
.end
""")
    r = subprocess.run([NG, "-b", o+".cir"], capture_output=True, text=True, errors="replace")
    if not os.path.exists(o+".txt"): raise SystemExit(r.stdout[-1500:]+r.stderr[-1500:])
    d = np.loadtxt(o+".txt"); os.remove(o+".txt"); os.remove(o+".cir")
    t, v, i = d[:, 0], d[:, 1], d[:, 3]
    m = t > t[-1]*.8; T, V = t[m], v[m] - v[m].mean()
    z = np.flatnonzero((V[:-1] < 0) & (V[1:] >= 0)); tz = T[z] - V[z]*(T[z+1]-T[z])/(V[z+1]-V[z])
    f = (len(tz)-1)/(tz[-1]-tz[0]) if len(tz) > 5 else np.nan
    # harmonic content by projection over an integer number of periods
    if f == f:
        w = (T >= tz[0]) & (T < tz[-1]); h = [2*abs(np.mean(V[w]*np.exp(-2j*np.pi*n*f*T[w]))) for n in (1, 2, 3)]
    else: h = [1e-9]*3
    dbm = [10*np.log10(max(x, 1e-9)**2/2/p["RL"]*1e3) for x in h]
    op = {l.split("=")[0].strip(): float(l.split("=")[1]) for l in r.stdout.splitlines() if l.startswith(("i(vs)", "v(b)", "v(e)", "v(c)")) and "=" in l}
    # f in the 4th fifth of the run: has it settled?
    m2 = (t > t[-1]*.6) & (t < t[-1]*.8); V2 = v[m2]-v[m2].mean(); T2 = t[m2]; z2 = np.flatnonzero((V2[:-1] < 0) & (V2[1:] >= 0))
    f2 = (len(z2)-1)/(T2[z2[-1]]-T2[z2[0]]) if len(z2) > 5 else np.nan
    return dict(f=f, drift=f-f2, dbm=dbm, op=op, ic=i[m].mean(), t=t, v=v)
def many(cfgs):
    with ThreadPoolExecutor(6) as ex: return list(ex.map(lambda a: sim(f"o{a[0]}", **a[1]), enumerate(cfgs)))
