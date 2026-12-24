"""Cascade of [T] matrices: one or two pad + amplifier cells between each oscillator and the mixer, and the pull that is left.
Run: uv run --no-project --with numpy rf/isolation_fix.py"""
import json, os, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); src = open("cours.py").read()
dB = lambda x: 10*np.log10(x); pol = lambda z: f"{abs(z):.3f} / {np.degrees(np.angle(z)):.0f}"; NG = "/mnt/c/Program Files/Qucs-S/bin/ngspice_con.exe"
exec("def toT"+src.split("def toT")[1].split("def run")[0]); exec("def run"+src.split("def run")[1].split("for l, S in")[0].replace("_c.", "_x."))
def info(n, S): s11, s12, s21, s22 = S.ravel(); K = (1-abs(s11)**2-abs(s22)**2+abs(np.linalg.det(S))**2)/2/abs(s12*s21); print(f"{n}: S11 {pol(s11)} S21 {dB(abs(s21)**2):.2f} dB S12 {dB(abs(s12)**2):.1f} dB S22 {pol(s22)} K {K:.0f}")
C2 = toS(toT(C)@toT(C)); info("one cell", C); info("two cells", C2)
OUT, MIX = 9.2, 25.                              # power at the mixer (dBm); isolation between the two inputs of the mixer, ASSUMED
pull = lambda p: 2.0e6*10**((p+42)/20)           # lock range measured in ngspice, isolation.py
R = []
for n, S in (("one cell", C), ("two cells", C2)):
    p = OUT-MIX+dB(abs(S[0, 1])**2); R.append([n, float(p), float(pull(p)), float(dB(abs(S[0, 1])**2))]); print(f"{n}: leak at the oscillator {p:.0f} dBm, lock range +/-{pull(p)/1e3:.0f} kHz; lowest bass note (E1) is {41.2*4096/1e3:.0f} kHz from its reference, A1 {55*4096/1e3:.0f}, A3 on the lead {220*4096/1e3:.0f}")
json.dump(R, open("isolation_fix.json", "w"))
