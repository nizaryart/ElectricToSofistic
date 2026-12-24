"""Envelope + accent module, +/-12 V. Gate and accent inputs 0/10 V, ENV output 0 to 8 V, CUTOFF CV output in volts per octave.
net() writes the circuit, run() simulates it, rack() is the same thing computed by the live rack's equations."""
import os, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
NG = "/mnt/c/Program Files/Qucs-S/bin/ngspice_con.exe"
# knobs as in the rack: atk and dec in seconds, env in octaves (0 to 5), acc and res 0 to 1
P0 = dict(atk=.003, dec=.4, env=3., acc=.6, res=.5, T=26.85, V8=8.0, swing=10.5, tol=None, gate=10.)
def knobs(p):
    ra = max(p["atk"]*1.2/2.4/1e-6-470, 1); rd = max(p["dec"]/2.3026/1e-6-22e3, 1)
    return ra, rd
def net(p):
    t = p["tol"] or {}; ra, rd = knobs(p); R = lambda n, v: f"{v*t.get(n, 1):.6g}"
    e = min(max(p["env"]/5, 1e-4), 1-1e-4); a = min(max(p["acc"], 1e-4), 1-1e-4); al = p["res"]*(2-p["res"]); al = min(max(al, 1e-4), 1-1e-4)
    return f"""* 78L08 regulator, reference of the whole module
V8 r8 0 {p['V8']}
* latch: a rising gate sets it, the capacitor reaching 7.27 V resets it
Rgd g 0 100k
Ct g t1 4.7n
Rt t1 0 47k
Dt t1 th D4148
Rth1 r8 th {R('Rth1',22e3)}
Rth2 th 0 {R('Rth2',220e3)}
Dh th h1 D4148
Rh h1 l {R('Rh',15e3)}
XL th c l OPS
* switches: attack from 8 V (PNP), decay to 0 V (NPN)
Rl l b1 47k
Dl 0 b1 D4148
Q1 q1 b1 0 BC547
Rbe r8 pb 4.7k
Rpb pb q1 2.2k
Q2 pc pb r8 BC557
Ra0 pc a1 {R('Ra0',470)}
Ra a1 c {ra:.6g}
C1 c 0 {R('C1',1e-6)}
Rd0 c d1 {R('Rd0',22e3)}
Rd d1 kb {rd:.6g}
Rq3 q1 b3 220k
Q3 kb b3 0 BC547
* accent: 150 k in parallel makes the decay shorter
Ragd ac 0 100k
Rac1 ac x1 100k
Dx x1 q1 D4148
Rac2 x1 b4 100k
Rac3 b4 0 100k
Q4 ka b4 0 BC547
Rad c ka {R('Rad',150e3)}
* buffer, 0 to 8 V (10 V would be too close to what a TL074 can deliver)
XB c f1 env OPS
Rb1 env f1 {R('Rb1',2e3)}
Rb2 f1 0 {R('Rb2',20e3)}
* accent capacitor: charged by the envelope on accented notes, emptied on the others
Rn ac b5 47k
Q5 nac b5 0 BC547
Rnc r8 nac 47k
Q6 as nac 0 BC547
Ras env as {R('Ras',4.7e3)}
Rac as cx {R('Rac',43e3)}
C2 cx 0 {R('C2',1e-6)}
XA cx axb axb OPS
Rap1 axb aw {1e4*(1-a):.6g}
Rap2 aw 0 {1e4*a:.6g}
Rg1 aw gt {R('Rg1',470e3)}
Rgp1 gt gw {1e5*(1-al):.6g}
Rgp2 gw gb {1e5*al:.6g}
Rg2 gb 0 {R('Rg2',47e3)}
* shift by a quarter, envelope amount, sum
Rs1 env sn {R('Rs1',160e3)}
Rs2 sn s {R('Rs2',100e3)}
Ro1 r8 sp {R('Ro1',10e3)}
Ro2 sp 0 {R('Ro2',1.1e3)}
XS sp sn s OPS
Rep1 s ew {1e4*(1-e):.6g}
Rep2 ew 0 {1e4*e:.6g}
Rf1 ew fn {R('Rf1',100e3)}
Rf2 fn cvo {R('Rf2',105e3)}
XF gw fn cvo OPS
Ro cvo ecv 1k
Rload ecv 0 100k
"""
def pwl(steps, key, end, hi=10.):      # steps: (start, length, accent). A note that starts before the last one ends is tied
    pts = [(0, 0)]; lv = 0
    ev = sorted([(t, 1, acc) for t, l, acc in steps]+[(t+l, 0, 0) for t, l, acc in steps]); on = 0; tgt = 0
    for t, u, acc in ev:
        if u: on += 1; tgt = acc if key == "acc" else 1
        else: on -= 1; tgt = tgt if on else 0
        v = hi*tgt
        if v != lv: pts += [(t, lv), (t+2e-6, v)]; lv = v
    return "pwl("+" ".join(f"{t:.7g} {v}" for t, v in pts+[(end, lv)])+")"
def lib(p): return f""".include ../filter/parts.lib
.include parts_env.lib
* TL074 whose inner node stops at the output limits, so it also behaves as a switch: 13 V/us, 3 MHz, gain 1e5
.model DCL D(IS=1e-12 RS=1)
.subckt OPS P N O
B1 0 x I = '6.9m*tanh(V(P,N)/0.69)'
R1 x 0 10meg
C1 x 0 530p
Vh h 0 {p['swing']-.58}
Vl lo 0 {.58-p['swing']}
Dh x h DCL
Dl lo x DCL
E1 y 0 x 0 1
RO y O 50
.ends
"""
# Gear integration: the default method rings on the latch and stops some attacks at 9.6 V, an error of the simulation only
def sim(steps, end, tag="e", save=("v(env)", "v(ecv)", "v(cx)", "v(c)"), step=10e-6, extra="", **kw):
    p = {**P0, **kw}; f = f"_{tag}"
    open(f+".cir", "w").write("ENV\n"+lib(p)+f"VG g 0 {pwl(steps,'gate',end,p['gate'])}\nVA ac 0 {pwl(steps,'acc',end,p['gate'])}\n"+net(p)+extra+f".options temp={p['T']} reltol=1e-4 method=gear\n.control\nset wr_vecnames\ntran {step} {end} 0 {step}\nwrdata {f}.txt {' '.join(save)}\n.endc\n.end\n")
    r = subprocess.run([NG, "-b", f+".cir"], capture_output=True, text=True, errors="replace")
    if not os.path.exists(f+".txt"): raise SystemExit(r.stdout[-2500:]+r.stderr[-1500:])
    d = np.loadtxt(f+".txt", skiprows=1); os.remove(f+".txt"); os.remove(f+".cir")
    return d[:, 0], d[:, 1::2].T
def par(fn, args):
    with ThreadPoolExecutor(6) as ex: return list(ex.map(fn, args))
def rack(steps, end, new=False, sr=48000, **kw):   # new: with the circuit's accent decay and pot law
    p = {**P0, **kw}; n = int(end*sr); rc = lambda t: 1-np.exp(-1/(max(t, .0003)*sr)); kA, kX = rc(p["atk"]/2), rc(.045)
    fe = ax = 0.; rise = gate = isA = 0; q = sorted(steps); off = -1; F, O = np.zeros(n), np.zeros(n); r = p["res"]*(2-p["res"]) if new else p["res"]
    for i in range(n):
        t = i/sr
        while q and q[0][0] <= t:
            s = q.pop(0); rise = rise if gate else 1; isA = s[2]; off = s[0]+s[1]; gate = 1
        if gate and t >= off: gate = 0
        if rise:
            fe += (1.1-fe)*kA
            if fe >= 1: fe = 1; rise = 0
        else:
            d = (1/(1/p["dec"]+1/.345) if new else min(p["dec"], .2)) if isA else p["dec"]
            fe -= fe*(1-np.exp(-2.3/(d*sr)))
        ax += ((isA*gate*fe*1.6)-ax)*kX; F[i] = fe; O[i] = p["env"]*(fe-.25)+p["acc"]*ax*(.8+1.6*r)
    return np.arange(n)/sr, F, O
