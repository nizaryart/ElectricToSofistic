"""The path of the report, worked out with the course's methods: wavelength, [Z] [Y] [h] of the BFP420, Rstab and the emitter circuit added in [Z],
unilateral against simultaneous matching, matching with a line section, cascade exercise, noise. Writes parcours.json.
Run: uv run --no-project --with numpy --with scikit-rf python rf/parcours.py"""
import json, os, numpy as np, skrf as rf
os.chdir(os.path.dirname(os.path.abspath(__file__)))
n = rf.Network("bfp420_2V_20mA.s2p"); f = n.f; F0 = 2.4e9; i = int(np.argmin(abs(f-F0))); W = 2*np.pi*F0; I = np.eye(2); R = {}
pol = lambda z: f"{abs(z):.3f} / {np.degrees(np.angle(z)):.1f}"; dB = lambda x: 10*np.log10(x); cx = lambda z: [float(z.real), float(z.imag)]
s2z = lambda S: 50*np.linalg.solve(I-S, I+S); z2s = lambda Z: (Z/50-I)@np.linalg.inv(Z/50+I)
def toT(S): a, b, c, d = S.ravel(); return np.array([[-(a*d-b*c)/c, a/c], [-d/c, 1/c]])
def toS(T): return np.array([[T[0, 1]/T[1, 1], np.linalg.det(T)/T[1, 1]], [1/T[1, 1], -T[1, 0]/T[1, 1]]])
def KD(S): D = np.linalg.det(S); return (1-abs(S[0, 0])**2-abs(S[1, 1])**2+abs(D)**2)/2/abs(S[0, 1]*S[1, 0]), abs(D)
ser = lambda z: np.array([[z, 2], [2, z]])/(z+2); par = lambda y: np.array([[-y, 2], [2, -y]])/(y+2); lig = lambda p: np.array([[0, np.exp(-1j*p)], [np.exp(-1j*p), 0]])
S0 = n.s[i]
print("--- wavelength"); lam = 299792458/F0; er, wh = 4.3, 1.95; ee = (er+1)/2+(er-1)/2/np.sqrt(1+12/wh); Z = 120*np.pi/np.sqrt(ee)/(wh+1.393+.667*np.log(wh+1.444)); lg = lam/np.sqrt(ee)
print(f"air {lam*1e3:.1f} mm; FR4 er {er}, w/h {wh}: Z0 {Z:.1f} ohm, eeff {ee:.2f}, guided {lg*1e3:.1f} mm; 10 mm of track = {360*10e-3/lg:.0f} deg"); R["lam"] = [lam*1e3, lg*1e3, ee]
print("--- matrices of the BFP420 at 2.4 GHz"); Zm = s2z(S0); Ym = np.linalg.inv(Zm); hm = np.array([[np.linalg.det(Zm)/Zm[1, 1], Zm[0, 1]/Zm[1, 1]], [-Zm[1, 0]/Zm[1, 1], 1/Zm[1, 1]]])
print("S", [pol(x) for x in S0.ravel()]); print("Z ohm", np.round(Zm, 2).tolist()); print("Y mS", np.round(Ym*1e3, 2).tolist()); print("h", np.round(hm, 3).tolist(), pol(hm[1, 0])); R["Z"], R["Y"], R["h"] = [[cx(x) for x in M.ravel()] for M in (Zm, Ym, hm)]
print("   freq   |h21| -> fT        -Im(Y12)/w = C feedback   Z12 = r + jwL        1/Re..")
for F in (.5e9, 1e9, 1.8e9, 2.4e9, 3e9, 4e9, 5e9):
    j = int(np.argmin(abs(f-F))); z = s2z(n.s[j]); y = np.linalg.inv(z); w = 2*np.pi*f[j]; h21 = -z[1, 0]/z[1, 1]
    print(f"  {f[j]/1e9:.1f} GHz  {abs(h21):6.2f} -> {abs(h21)*f[j]/1e9:5.1f} GHz ({np.degrees(np.angle(h21)):.0f} deg)   Y12 {y[0,1]*1e3:.2f} mS -> {-y[0,1].imag/w*1e12:.3f} pF    Z12 {z[0,1]:.2f} -> {z[0,1].imag/w*1e9:.3f} nH   h11 {np.linalg.det(z)/z[1,1]:.1f}")
print("--- [Z] adds in series: Rstab in the base, Ze in the emitter (the T two-port of the course)")
z1 = Zm.copy(); z1[0, 0] += 10; SA = z2s(z1); SB = toS(toT(ser(10/50))@toT(S0)); print("Rstab by [Z]", [pol(x) for x in SA.ravel()], "K |D|", np.round(KD(SA), 3), "| same by [T] of a series element, difference", f"{abs(SA-SB).max():.1e}")
ze = 1/(1/47+1j*W*1e-12); SO = z2s(Zm+ze); print(f"Ze = 47 // 1 pF = {ze:.1f} ohm; oscillator", [pol(x) for x in SO.ravel()], "K |D|", np.round(KD(SO), 3)); g1 = SO[0, 0]; zin = 50*(1+g1)/(1-g1); print(f"base impedance with 50 ohm on the collector {zin:.1f} ohm")
z47 = Zm+47; print("   Re alone (no C2): S11", pol(z2s(z47)[0, 0]), " C2 alone: S11", pol(z2s(Zm+1/(1j*W*1e-12))[0, 0])); R["ze"], R["zin"], R["SO"] = cx(ze), cx(zin), [cx(x) for x in SO.ravel()]
print("--- steps of the amplifier"); s = SA; D = np.linalg.det(s)
def gm(a, b): B = 1+abs(a)**2-abs(b)**2-abs(D)**2; C = a-D*np.conj(b); return (B-np.sqrt(B*B-4*abs(C)**2))/(2*C)
def GT(s, gs, gl): a, b, c, d = s.ravel(); g = a+b*c*gl/(1-d*gl); return dB((1-abs(gs)**2)/abs(1-g*gs)**2*abs(c)**2*(1-abs(gl)**2)/abs(1-d*gl)**2)
def refl(s, gs, gl):  # power reflected at the input and at the output, matched source/load planes
    a, b, c, d = s.ravel(); g, h = a+b*c*gl/(1-d*gl), d+b*c*gs/(1-a*gs); r = lambda x, y: 20*np.log10(abs((x-np.conj(y))/(1-x*y))); return r(g, gs), r(h, gl)
GS, GL = gm(s[0, 0], s[1, 1]), gm(s[1, 1], s[0, 0]); st = []
for t, a, b in (("50 ohm both sides", 0, 0), ("unilateral: S11*, S22*", np.conj(s[0, 0]), np.conj(s[1, 1])), ("simultaneous", GS, GL)): st.append([GT(s, a, b), *refl(s, a, b)]); print(f"  {t}: GammaS {pol(a)} GammaL {pol(b)} gain {st[-1][0]:.2f} dB, reflections in {st[-1][1]:.1f} dB out {st[-1][2]:.1f} dB")
R["steps"] = st; print("  transistor alone on 50 ohm: gain", f"{dB(abs(S0[1,0])**2):.2f} dB, S11 {20*np.log10(abs(S0[0,0])):.1f} dB"); K, _ = KD(s); print(f"  GTmax {dB(abs(s[1,0]/s[0,1])*(K-np.sqrt(K*K-1))):.2f} dB")
print("--- matching with a line section: parallel element on the 50 ohm side, then a 50 ohm line"); R["line"] = {}
for t, G in (("input", GS), ("output", GL)):
    m = abs(G); b = 2*m/np.sqrt(1-m*m)
    for q in (1, -1): a = -q*(np.pi/2+np.arctan(b/2)); th = ((a-np.angle(G))/2) % np.pi; e = (-1j*q*b/(2+1j*q*b))*np.exp(-2j*th); el = f"C {b/50/W*1e12:.2f} pF" if q > 0 else f"L {50/b/W*1e9:.2f} nH"; stub = np.arctan(b) if q > 0 else np.pi/2-np.arctan(b)+0; R["line"][t+("C" if q > 0 else "L")] = [float(b), float(np.degrees(th)), th/2/np.pi*lg*1e3]; print(f"  {t}: |G| {m:.3f}, b = {q*b:+.3f} ({el}, or {'open' if q>0 else 'shorted'} stub {np.degrees(stub):.1f} deg) then line {np.degrees(th):.1f} deg = {th/2/np.pi:.3f} lambda = {th/2/np.pi*lg*1e3:.1f} mm on FR4; check {pol(e)} target {pol(G)}")
print("--- course exercise: two matched two-ports in cascade, S21 = g1 g2, S12 = r1 r2")
C = json.load(open("cours.json")); print("  pad -14.5, amplifier 13.9 / -22.8: sums", -14.5+13.9, -14.5-22.8, "; full [T]:", np.round(C["cascade"][1:3], 2), " noise, Friis with the attenuator first: 14.5 + %.2f = %.2f, computed %.2f" % (C["NF"][0], 14.49+C["NF"][0], C["NF"][1]))
Pd = z2s(np.linalg.inv(np.array([[1/75+1/130, -1/130], [-1/130, 1/75+1/130]]))); print("  pad", [pol(x) for x in Pd.ravel()], f"{dB(abs(Pd[1,0])**2):.2f} dB")
Rin = lambda r: 1/(1/75+1/(130+1/(1/75+1/r))); print("  resistance seen through the pad alone, 25 and 200 ohm:", round(Rin(25), 2), round(Rin(200), 2)); R["Rin"] = [Rin(25), Rin(200)]
json.dump(R, open("parcours.json", "w"))
