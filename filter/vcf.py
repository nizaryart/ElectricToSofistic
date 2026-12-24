"""Diode ladder filter module, +/-12 V, Eurorack levels. net() writes the circuit, run() simulates it."""
import os, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
NG = "/mnt/c/Program Files/Qucs-S/bin/ngspice_con.exe"
P0 = dict(cv=0.0, res=0.0, C=33, C1=18, Rin=82, Rfb=3.3, Cfb=470, Rs1=4.7, Rs2=100, Rg=1, Rd=47, Rref=1000, Rdiv=53.9, T=26.85, tc=3300, vin="dc 0 ac 1", mm=None)
def net(p):
    m = p["mm"] or {}; q = lambda n: f"area={m[n]:.5f}" if n in m else ""
    dio = lambda n, a, k: f"Q{n} {a} {a} {k} BC547 {q(n)}"
    r = min(max(p["res"], 1e-4), 1-1e-4)
    return f"""* supplies and bias: 3 V for the input pair, 8 V for the top of the ladder
VP vp 0 12
VN vn 0 -12
Rb1 vp vb 10k
Rb2 vb 0 3.3k
Cb1 vb 0 47u
Rt1 vp vt 2.2k
Rt2 vt 0 4.7k
Ct1 vt 0 47u
* input: 5 V audio becomes about 50 mV on the pair
VIN in 0 {p['vin']}
Cin in i1 1u
Rin i1 b1 {p['Rin']}k
Rq1 b1 vb 1k
Rq2 b2 vb 1k
Q1 a1 b1 e BC547 {q('1')}
Q2 c1 b2 e BC547 {q('2')}
* ladder: two strings of diode-connected transistors, capacitors across
C1 a1 c1 {p['C1']}n
{dio('3','a2','a1')}
{dio('4','c2','c1')}
C2 a2 c2 {p['C']}n
{dio('5','a3','a2')}
{dio('6','c3','c2')}
C3 a3 c3 {p['C']}n
{dio('7','a4','a3')}
{dio('8','c4','c3')}
C4 a4 c4 {p['C']}n
{dio('9','vt','a4')}
{dio('10','vt','c4')}
* instrumentation amplifier, gain about 99
XA c4 g1 o1 OPA
XB a4 g2 o2 OPA
Rf1 o1 g1 10k
Rf2 o2 g2 10k
Rg g1 g2 {p['Rg']}k
Rd1 o1 m1 10k
Rd2 m1 out {p['Rd']}k
Rd3 o2 m2 10k
Rd4 m2 0 {p['Rd']}k
XC m2 m1 out OPA
* resonance: output (plus a little input, to keep the bass) -> pot -> buffer -> back to the pair
Rs1 out s {p['Rs1']}k
Rs2 in s {p['Rs2']}k
Rp1 s w {100*(1-r)}k
Rp2 w 0 {100*r}k
XD w fb fb OPA
Cfb fb f1 {p['Cfb']}n
Rfb f1 b1 {p['Rfb']}k
* cutoff: 1 V per octave to exponential current
VCV cv 0 {p['cv']}
Rcv cv n1 100k
Rcf n1 y 100k
XE 0 n1 y OPA
Rdv y bx {p['Rdiv']}k
Rtc bx 0 1k tc1={p['tc']}e-6
Rref vp cr {p['Rref']}k
Q11 cr bx ee BC547 {q('11')}
XF 0 cr oe OPA
Ccf oe cr 100p
Ree oe ee 4.7k
Q12 e 0 ee BC547 {q('12')}
"""
def run(cmds, tag="t", save=(), **kw):
    p = {**P0, **kw}; f = f"_{tag}"
    open(f+".cir", "w").write("VCF\n.include parts.lib\n"+net(p)+f".options temp={p['T']} reltol=1e-4\n.control\nset wr_vecnames\n{cmds}\n"+(f"wrdata {f}.txt {' '.join(save)}\n" if save else "")+".endc\n.end\n")
    r = subprocess.run([NG, "-b", f+".cir"], capture_output=True, text=True, errors="replace"); d = None
    if save:
        if not os.path.exists(f+".txt"): raise SystemExit(r.stdout[-2500:]+r.stderr[-1500:])
        d = np.loadtxt(f+".txt", skiprows=1); os.remove(f+".txt")
    os.remove(f+".cir"); return d, r.stdout
def par(fn, args):
    with ThreadPoolExecutor(6) as ex: return list(ex.map(fn, args))
def ac(tag, lo=5, hi=50e3, **kw):
    d, _ = run(f"ac dec 60 {lo} {hi}", tag, ("v(out)",), **kw); return d[:, 0], d[:, 1]+1j*d[:, 2]
