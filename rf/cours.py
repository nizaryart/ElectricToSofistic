"""The amplifier and the chain worked out with the methods of the course: unilateral gain, stability circles, reduced x and b,
cascade with [T], noise, compression. Writes cours.json. Run: uv run --no-project --with numpy --with scikit-rf rf/cours.py"""
import json, os, subprocess, numpy as np
from match_amp import S as S4, GS, GL, W, NG, n, i
R = {}; pol = lambda z: f"{abs(z):.3f} / {np.degrees(np.angle(z)):.1f}"; dB = lambda x: 10*np.log10(x)
S0 = n.s[i]
for name, S in (("transistor", S0), ("with Rstab", S4)):
    s11, s12, s21, s22 = S.ravel(); D = np.linalg.det(S); K = (1-abs(s11)**2-abs(s22)**2+abs(D)**2)/2/abs(s12*s21); G1, G0, G2 = 1/(1-abs(s11)**2), abs(s21)**2, 1/(1-abs(s22)**2)
    print(f"{name}: S12/S21 {abs(s12/s21)*100:.2f} %, G1 {dB(G1):.2f} G0 {dB(G0):.2f} G2 {dB(G2):.2f} GTUmax {dB(G1*G0*G2):.2f} dB; Delta {pol(D)} K {K:.3f}", f"GTmax {dB(abs(s21/s12)*(K-np.sqrt(K*K-1))):.2f} dB")
    U = abs(s12*s21*s11*s22)*G1*G2; print(f"   unilateral error {dB(1/(1+U)**2):+.2f} to {dB(1/(1-U)**2):+.2f} dB")
    if name == "with Rstab": R["gain"] = [dB(G1), dB(G0), dB(G2), dB(G1*G0*G2)]
def circles(S):
    s11, s12, s21, s22 = S.ravel(); D = np.linalg.det(S); f = lambda a, b: (np.conj(a-D*np.conj(b))/(abs(a)**2-abs(D)**2), abs(s12*s21)/abs(abs(a)**2-abs(D)**2)); return f(s22, s11), f(s11, s22)     # load plane, source plane
def Zadd(S, z): Z = 50*np.linalg.solve(np.eye(2)-S, np.eye(2)+S)+z; return (Z/50-np.eye(2))@np.linalg.inv(Z/50+np.eye(2))
zc = 1/(1j*W*1e-12)
for name, S in (("transistor", S0), ("with Rstab", S4), ("oscillator C2", Zadd(S0, zc)), ("oscillator C2//47", Zadd(S0, zc*47/(zc+47)))):
    (cL, rL), (cS, rS) = circles(S); g = lambda G: abs(S[0, 0]+S[0, 1]*S[1, 0]*G/(1-S[1, 1]*G)); D = np.linalg.det(S); K = (1-abs(S[0,0])**2-abs(S[1,1])**2+abs(D)**2)/2/abs(S[0,1]*S[1,0])
    print(f"{name}: K {K:.2f} |D| {abs(D):.2f} |S11| {abs(S[0,0]):.3f} load circle centre {pol(cL)} radius {rL:.3f}; distance from the chart's centre to the circle: nearest {abs(abs(cL)-rL):.3f}; 50 ohm stable: {g(0) < 1}")
print("reduced values, course method (R0 = 50):")
z = lambda G: (1+G)/(1-G); zs, zl = z(GS), z(GL); ys, yl = 1/zs, 1/zl
b = np.sqrt(1/zs.real-1); z1 = 1/(1+1j*b); print(f" input: target z {zs:.3f}; from y = 1 add b = {b:.3f} -> z {z1:.3f}; add x = {zs.imag-z1.imag:.3f}; C = b/(R0 w) = {b/50/W*1e12:.2f} pF, L = R0 x/w = {(zs.imag-z1.imag)*50/W*1e9:.2f} nH")
x = np.sqrt(1/yl.real-1); y1 = 1/(1+1j*x); print(f" output: target y {yl:.3f}; from z = 1 add x = {x:.3f} -> y {y1:.3f}; add b = {yl.imag-y1.imag:.3f}; L = {x*50/W*1e9:.2f} nH, C = {(yl.imag-y1.imag)/50/W*1e12:.2f} pF")
R["reduced"] = dict(zs=[zs.real, zs.imag], b1=b, x1=zs.imag-z1.imag, yl=[yl.real, yl.imag], x2=x, b2=yl.imag-y1.imag)
# cascade pad + amplifier with the course's [T]
def toT(S): a, b_, c, d = S.ravel(); return np.array([[-(a*d-b_*c)/c, a/c], [-d/c, 1/c]])
def toS(T): return np.array([[T[0, 1]/T[1, 1], np.linalg.det(T)/T[1, 1]], [1/T[1, 1], -T[1, 0]/T[1, 1]]])
def run(body): open("_c.cir", "w").write("x\n.include bfp420.lib\n"+body); r = subprocess.run([NG, "-b", "_c.cir"], capture_output=True, text=True, errors="replace").stdout; os.remove("_c.cir"); return r
AMP = "C5 p1 a 10p\nC6 a 0 1.3p\nL4 a x 1.2n\nRL4 x y 0.45\nRstab y b 10\nRb2 vcc b 6800\nX1 b c 0 BFP420\nVCC vcc 0 3\nRc vcc vm 47\nLc2 vm c 22n\nC7 c 0 0.2p\nL5 c u 1.8n\nRL5 u v 0.68\nC8 v p2 10p\n"
run("V1 p1 0 dc 0 ac 1 portnum 1 z0 50\nV2 p2 0 dc 0 ac 0 portnum 2 z0 50\n"+AMP+".control\nsp lin 3 2.3g 2.5g\nwrdata _c.txt S_1_1 S_1_2 S_2_1 S_2_2\n.endc\n.end\n"); d = np.loadtxt("_c.txt")[1]; os.remove("_c.txt")
A = np.array([[d[1]+1j*d[2], d[4]+1j*d[5]], [d[7]+1j*d[8], d[10]+1j*d[11]]])
Y = np.array([[1/75+1/130, -1/130], [-1/130, 1/75+1/130]])*50; Pd = np.linalg.inv(np.eye(2)+Y)@(np.eye(2)-Y); C = toS(toT(Pd)@toT(A))
for l, S in (("pad", Pd), ("amplifier", A), ("pad + amplifier by [T]", C)): print(f" {l}: S11 {pol(S[0,0])}  S21 {dB(abs(S[1,0])**2):.2f} dB  S12 {dB(abs(S[0,1])**2):.2f} dB  S22 {pol(S[1,1])}")
for RL in (25, 200): G = (RL-50)/(RL+50); G1 = C[0, 0]+C[0, 1]*C[1, 0]*G/(1-C[1, 1]*G); print(f" load {RL}: direct Gamma {G:+.3f}, seen by the oscillator through the chain {pol(G1)}")
g = lambda RL: (lambda G: C[0, 0]+C[0, 1]*C[1, 0]*G/(1-C[1, 1]*G))((RL-50)/(RL+50)); print(f" change of Gamma, 25 to 200 ohm: direct {abs(.6+1/3):.3f}, through the chain {abs(g(200)-g(25)):.4f}, ratio {(.6+1/3)/abs(g(200)-g(25)):.0f}"); R["cascade"] = [abs(C[0, 0]), dB(abs(C[1, 0])**2), dB(abs(C[0, 1])**2), abs(g(200)-g(25))]
# noise figure (RL made noiseless), referred to 290 K
o = run("V1 s 0 dc 0 ac 1\nRs s p1 50\nRL p2 0 50 noisy=0\n"+AMP+".control\nnoise v(p2) V1 lin 1 2.4g 2.4g\nsetplot noise1\nprint onoise_spectrum\nac lin 1 2.4g 2.4g\nprint mag(v(p2))\n.endc\n.end\n"); on = float(o.split("onoise_spectrum =")[1].split()[0]); av = float(o.split("mag(v(p2)) =")[1].split()[0])
F3 = on**2/(4*1.380649e-23*300*50*av**2); F = 1+(F3-1)*300/290; Ft = 10**1.5*F if False else (1/abs(Pd[1, 0])**2)*F; print(f"noise figure of the amplifier {dB(F):.2f} dB (gain check {20*np.log10(2*av):.2f} dB); pad + amplifier {dB(Ft):.1f} dB; signal/noise at the output in 1 MHz: {10.4-(-174+60+dB(Ft)):.0f} dB")
R["NF"] = [dB(F), dB(Ft)]; json.dump(R, open("cours.json", "w"))
