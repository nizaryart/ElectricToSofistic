"""VCA + distortion module, +/-12 V. vca() and dist() write the circuits, run() simulates.
Gate and accent 0/10 V as for the envelope; audio in = output of the filter; the distortion follows and has a bypass switch."""
import os, sys, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D+"/../envelope"); import env as E; os.chdir(D)
from env import pwl, par, NG
P0 = dict(acc=.6, dist=0., tone=.6, T=26.85, tol=None, vos=0., trim=0., Rin=10e3, Rf=120e3)
def vca(p):
    t = p["tol"] or {}; R = lambda n, v: f"{v*t.get(n, 1):.6g}"; a = min(max(p["acc"], 1e-4), 1-1e-4)
    return f"""* volume contour: gate, gate through C1 (slow fade), accent
Rgs g gg 1k
R1 gg p {R('R1',1e6)}
C1 gg x {R('C1',3.3e-6)}
R2 x p {R('R2',820e3)}
D1 0 x D4148
Rap1 ac aw {1e4*(1-a)+1:.6g}
Rap2 aw 0 {1e4*a+1:.6g}
R3 aw p {R('R3',680e3)}
R4 p 0 {R('R4',620e3)}
Cp p 0 {R('Cp',6.8e-9)}
* peak follower: rises in about 1.5 ms, falls through R6 with 6 ms
XA p c d OPS
D2 d dr D4148
R5 dr c {R('R5',4.7e3)}
C2 c 0 {R('C2',220e-9)}
* voltage to current: the emitter of Q1 is held at 0 V
R6 c e {R('R6',27e3)}
XB 0 e b OPS
Rb b bb 1k
Q1 abc bb e BC557
Cb b e 1n
* amplifier: LM13700 with linearizing diodes, then current to voltage
Cin in i1 {R('Cin',1e-6)}
Rin i1 im {R('Rin',p['Rin'])}
Ra1 im 0 {R('Ra1',1e3)}
Ra2 ip0 0 {R('Ra2',1e3)}
Vos ip ip0 {p['vos']}
Rtr trw ip0 1000k
Vtr trw 0 {p['trim']}
Rd vp db {R('Rd',22e3)}
XO ip im o abc db vp vn OTA
XC 0 o vca OPS
Rf o vca {R('Rf',p['Rf'])}
Cf o vca 33p
"""
def dist(p, i="vca"):
    d = p["dist"]; r = 60e3*d*d; tn = 10e3*(2**(-4.3*p["tone"]))
    return f"""* distortion: level down, gain 1 to 61, one diode against two, tone, level up
Rk1 {i} k1 {p.get('Rk1',75e3)}
Rk2 k1 0 {p.get('Rk2',8.2e3)}
XD k1 k2 k3 OPS
Rg1 k2 0 1k
Rg2 k2 k3 {r+1:.6g}
Cg k2 k3 22p
Rs k3 k4 {p.get('Rs',2.2e3)}
D3 k4 0 D4148
D4 0 k5 D4148
D5 k5 k4 D4148
XT k4 k6 k6 OPS
Rt k6 k7 {tn*3.183:.6g}
Ct k7 0 10n
XU k7 k8 dis OPS
Rm1 k8 0 10k
Rm2 k8 dis {p.get('Rm2',33e3)}
"""
def head(p): return f"VCA\n.include ../filter/parts.lib\n.include ota.lib\n"+E.lib({**E.P0}).replace(".include ../filter/parts.lib\n", "").replace("parts_env.lib", "../envelope/parts_env.lib")+"VP vp 0 12\nVN vn 0 -12\n"
def run(body, cmds, save=(), tag="t", T=26.85, opt="reltol=1e-4 method=gear"):
    f = f"_{tag}"; open(f+".cir", "w").write(body+f".options temp={T} {opt}\n.control\nset wr_vecnames\n{cmds}\n"+(f"wrdata {f}.txt {' '.join(save)}\n" if save else "")+".endc\n.end\n")
    r = subprocess.run([NG, "-b", f+".cir"], capture_output=True, text=True, errors="replace"); d = None
    if save:
        if not os.path.exists(f+".txt"): raise SystemExit(r.stdout[-3000:]+r.stderr[-1500:])
        d = np.loadtxt(f+".txt", skiprows=1); os.remove(f+".txt")
    os.remove(f+".cir"); return d, r.stdout
def contour(steps, end, acc=.6, sr=48000):         # the rack's volume contour (sound/voice.js)
    rc = lambda t: 1-np.exp(-1/(max(t, .0003)*sr)); ku, kr, kv = rc(.0015), rc(.006), rc(1.2)*.35; n = int(end*sr); o = np.zeros(n); ae = va = 0.; g = 0; ia = 0; off = -1; q = sorted(steps)
    for i in range(n):
        t = i/sr
        while q and q[0][0] <= t: s = q.pop(0); va = va if g else 1.; g = 1; ia = s[2]; off = s[0]+s[1]
        if g and t >= off: g = 0
        va -= va*kv; ae += (((.62+.38*va)*(1+ia*acc*.7) if g else 0)-ae)*(ku if g else kr); o[i] = ae
    return np.arange(n)/sr, o
