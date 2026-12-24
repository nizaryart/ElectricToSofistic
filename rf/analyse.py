"""BFP420 at VCE = 2 V: S-parameters from ngspice, then K, stability circles, Rstab and C2.
Run: uv run --no-project --with numpy --with matplotlib --with scikit-rf rf/analyse.py"""
import os, subprocess
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
NG = "/mnt/c/Program Files/Qucs-S/bin/ngspice_con.exe"
VCE, IC, F0 = 2.0, 20e-3, 2.4e9

def run(ib, sp):
    ana = ("sp lin 100 0.1g 10g\nwrdata s.txt S_1_1 S_2_1 S_1_2 S_2_2" if sp else "op\nprint i(VC)")
    open("tb.cir", "w").write(f"""BFP420 test bench
.include bfp420.lib
X1 b c 0 BFP420
IB 0 b dc {ib}
VC vc 0 dc {VCE}
LC vc c 1
C1 p1 b 1
C2 c p2 1
V1 p1 0 dc 0 ac 1 portnum 1 z0 50
V2 p2 0 dc 0 ac 0 portnum 2 z0 50
.control
{ana}
.endc
.end
""")
    r = subprocess.run([NG, "-b", "tb.cir"], capture_output=True, text=True, errors="replace")
    return r.stdout + r.stderr

def ic(ib):
    out = run(ib, False)
    try: return -float([l for l in out.splitlines() if l.startswith("i(vc)")][0].split("=")[1])
    except IndexError: raise SystemExit(out)

lo, hi = 1e-5, 2e-3
for _ in range(22):
    mid = (lo * hi) ** .5
    lo, hi = (mid, hi) if ic(mid) < IC else (lo, mid)
ib = (lo * hi) ** .5
log = run(ib, True)
if not os.path.exists("s.txt"): raise SystemExit(log)
d = np.loadtxt("s.txt"); f = d[:, 0]
S = np.empty((len(f), 2, 2), complex)
for n, (i, j) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]): S[:, i, j] = d[:, 3*n+1] + 1j*d[:, 3*n+2]

I2 = np.eye(2)
s2z = lambda S: 50 * np.linalg.solve(I2 - S, I2 + S)
z2s = lambda Z: np.linalg.solve((Z/50 + I2).transpose(0, 2, 1), (Z/50 - I2).transpose(0, 2, 1)).transpose(0, 2, 1)
def kd(S):
    D = S[:, 0, 0]*S[:, 1, 1] - S[:, 0, 1]*S[:, 1, 0]
    return (1 - abs(S[:, 0, 0])**2 - abs(S[:, 1, 1])**2 + abs(D)**2) / (2*abs(S[:, 0, 1]*S[:, 1, 0])), D
def circle(S, side):     # 'L': |Gamma1| = 1 in the load plane, 'S': |Gamma2| = 1 in the source plane
    a, b = (S[1, 1], S[0, 0]) if side == "L" else (S[0, 0], S[1, 1])
    D = S[0, 0]*S[1, 1] - S[0, 1]*S[1, 0]; q = abs(a)**2 - abs(D)**2
    return np.conj(a - D*np.conj(b)) / q, abs(S[0, 1]*S[1, 0] / q)
def rstab(S, R): Z = s2z(S); Z[:, 0, 0] += R; return z2s(Z)
def emitter(S, C): return z2s(s2z(S) + (1/(2j*np.pi*f*C))[:, None, None])
at = lambda x: int(np.argmin(abs(f - x)))
pol = lambda z: f"{abs(z):.3f} / {np.degrees(np.angle(z)):7.1f} deg"
db = lambda x: 10*np.log10(x)

if __name__ == "__main__":
    print(f"bias: VCE {VCE} V, IC {ic(ib)*1e3:.2f} mA, IB {ib*1e6:.0f} uA")
    k, D = kd(S); i = at(1.8e9)
    print(f"check 1.8 GHz: |S21|2 {2*db(abs(S[i,1,0])):.1f} dB (datasheet typ 17), Gms {db(abs(S[i,1,0]/S[i,0,1])):.1f} dB (typ 21)")
    i = at(F0)
    for n, (a, b) in {"S11": (0, 0), "S21": (1, 0), "S12": (0, 1), "S22": (1, 1)}.items(): print(n, pol(S[i, a, b]))
    print(f"K {k[i]:.3f}  |D| {abs(D[i]):.3f}  MSG {db(abs(S[i,1,0]/S[i,0,1])):.1f} dB")
    for s in "SL": c, r = circle(S[i], s); print(f"circle {s}: centre {pol(c)}, radius {r:.3f}, centre of chart stable: {abs(S[i,0,0] if s=='L' else S[i,1,1])<1}")
    print("K>1 from", f[np.flatnonzero(k <= 1)[-1] + 1]/1e9 if k[-1] > 1 else None, "GHz")
    print("\nRstab  K(2.4)  |D|   MAG/MSG   min K 0.1-6 GHz")
    for R in (0, 2, 5, 8, 10, 12, 15, 20, 30):
        T = rstab(S, R); kk, DD = kd(T); m = abs(T[i, 1, 0]/T[i, 0, 1])
        g = m*(kk[i]-np.sqrt(kk[i]**2-1)) if kk[i] > 1 else m
        print(f"{R:5} {kk[i]:7.3f} {abs(DD[i]):6.3f} {db(g):7.2f}   {kk[f<=6e9].min():.3f} at {f[kk[f<=6e9].argmin()]/1e9:.1f} GHz")
    print("\nC2 pF   K     |S11|  |S22|  max|Gamma1| over |GammaL|<=0.8,  at GammaL")
    g = (np.linspace(0, .8, 81)[:, None] * np.exp(1j*np.radians(np.arange(0, 360, 2)))).ravel()
    for C in (.3, .5, .8, 1, 1.5, 2, 3, 5, 10):
        T = emitter(S, C*1e-12)[i]; kk = kd(T[None])[0][0]
        G1 = T[0, 0] + T[0, 1]*T[1, 0]*g/(1 - T[1, 1]*g); n = abs(G1).argmax()
        print(f"{C:5} {kk:7.3f} {abs(T[0,0]):6.3f} {abs(T[1,1]):6.3f}  {abs(G1[n]):8.2f}   {pol(g[n])}")
    import skrf as rf
    rf.Network(f=f, s=S, z0=50, f_unit="hz").write_touchstone("bfp420_2V_20mA")
