"""Amplifier matching at 2.4 GHz (simultaneous conjugate match), then full ngspice check.
Run: uv run --no-project --with numpy --with scikit-rf rf/match_amp.py"""
import os, subprocess, numpy as np, skrf as rf
os.chdir(os.path.dirname(os.path.abspath(__file__)))
NG = "/mnt/c/Program Files/Qucs-S/bin/ngspice_con.exe"
F0, RSTAB, W = 2.4e9, 10.0, 2*np.pi*2.4e9
n = rf.Network("bfp420_2V_20mA.s2p"); i = int(np.argmin(abs(n.f - F0)))
z = n.z[i].copy(); z[0, 0] += RSTAB; S = (z/50 - np.eye(2)) @ np.linalg.inv(z/50 + np.eye(2))
s11, s12, s21, s22 = S[0, 0], S[0, 1], S[1, 0], S[1, 1]; D = s11*s22 - s12*s21
def gm(a, b):
    B = 1 + abs(a)**2 - abs(b)**2 - abs(D)**2; C = a - D*np.conj(b)
    return (B - np.sqrt(B*B - 4*abs(C)**2)) / (2*C)
GS, GL = gm(s11, s22), gm(s22, s11)
Z = lambda g: 50*(1 + g)/(1 - g)
pol = lambda g: f"{abs(g):.3f} / {np.degrees(np.angle(g)):.1f} deg"
print(f"S with Rstab: S11 {pol(s11)}  S21 {pol(s21)}  S12 {pol(s12)}  S22 {pol(s22)}")
print(f"GammaS {pol(GS)}  ZS {Z(GS):.2f}\nGammaL {pol(GL)}  ZL {Z(GL):.2f}")
def part(x): return f"L {x/W*1e9:.3f} nH" if x > 0 else f"C {-1/(W*x)*1e12:.3f} pF"
def cells(Zt):
    """Reactances turning 50 ohm into Zt. (order, shunt X, series X)"""
    R, X = Zt.real, Zt.imag; Y = 1/Zt; out = []
    if R < 50:
        for s in (1, -1): b = s*np.sqrt((50/R - 1))/50; out.append(("shunt at 50 ohm side, series at transistor", -1/b, X - (1/(1/50 + 1j*b)).imag))
    if Y.real < 1/50:
        for s in (1, -1): x = s*np.sqrt(50/Y.real - 2500); out.append(("series at 50 ohm side, shunt at transistor", -1/(Y.imag - (1/(50 + 1j*x)).imag), x))
    return out
for t, g in (("INPUT", GS), ("OUTPUT", GL)):
    print(t); [print(f"  {o}: shunt {part(a)}, series {part(b)}") for o, a, b in cells(Z(g))]

def sim(tag, C6, L4, C7, L5, Rb, Q=None, Lc=47, Cb=100, vcc=3.0, Rc=47):
    r = lambda L: W*L*1e-9/Q if Q else 1e-6
    open("tb.cir", "w").write(f"""amp
.include bfp420.lib
V1 p1 0 dc 0 ac 1 portnum 1 z0 50
C5 p1 a {Cb}p
C6 a 0 {C6}p
L4 a x {L4}n
RL4 x y {r(L4)}
Rstab y b {RSTAB}
Rb2 vcc b {Rb}
X1 b c 0 BFP420
VCC vcc 0 {vcc}
VS vcc vk 0
Rc vk vm {Rc}
Lc2 vm c {Lc}n
C7 c 0 {C7}p
L5 c u {L5}n
RL5 u v {r(L5)}
C8 v p2 {Cb}p
V2 p2 0 dc 0 ac 0 portnum 2 z0 50
.control
op
print i(VS) v(b) v(c)
sp lin 119 0.1g 6g
wrdata s.txt S_1_1 S_2_1 S_1_2 S_2_2
.endc
.end
""")
    if os.path.exists("s.txt"): os.remove("s.txt")
    p = subprocess.run([NG, "-b", "tb.cir"], capture_output=True, text=True, errors="replace")
    if not os.path.exists("s.txt"): raise SystemExit(p.stdout + p.stderr)
    op = " ".join(l.strip() for l in p.stdout.splitlines() if l.startswith(("i(vs)", "v(b)", "v(c)")))
    d = np.loadtxt("s.txt"); f = d[:, 0]
    T = np.array([[d[:, 1]+1j*d[:, 2], d[:, 7]+1j*d[:, 8]], [d[:, 4]+1j*d[:, 5], d[:, 10]+1j*d[:, 11]]]).transpose(2, 0, 1)
    # wrdata writes "freq re im" per vector: columns 0-2, 3-5, 6-8, 9-11
    db = lambda x: 20*np.log10(abs(x)); j = int(np.argmin(abs(f - F0)))
    De = np.linalg.det(T); k = (1-abs(T[:,0,0])**2-abs(T[:,1,1])**2+abs(De)**2)/(2*abs(T[:,0,1]*T[:,1,0]))
    g = db(T[:, 1, 0]); ok = f[g > g[j]-1]
    print(f"\n{tag}\n  bias {op}\n  2.4 GHz: gain {g[j]:.2f} dB, S11 {db(T[j,0,0]):.1f} dB, S22 {db(T[j,1,1]):.1f} dB, K {k[j]:.2f}"
          f"\n  peak gain {g.max():.1f} dB at {f[g.argmax()]/1e9:.2f} GHz; max|S11| {abs(T[:,0,0]).max():.3f}, max|S22| {abs(T[:,1,1]).max():.3f}; K<1 at {np.round(f[k<1]/1e9,2)}")
    return f, T
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1: sim(sys.argv[1], **{k: float(v) for k, v in (a.split("=") for a in sys.argv[2:])})
