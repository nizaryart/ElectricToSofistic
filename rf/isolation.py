"""How much 2.4 GHz leakage can the bass or lead oscillator stand? A second 2.4 GHz signal is injected into the VCO's output and the
beat is measured (Adler: a strong enough signal captures the oscillator). Run: uv run --no-project --with numpy rf/isolation.py"""
import os, subprocess, json, numpy as np
from concurrent.futures import ThreadPoolExecutor
import osc; from osc import BASE, NG, D
def cir(tag, amp, fi, T, Vt):                     # the source behind 50 ohm sends amp/2 volts peak towards the oscillator
    p = {**BASE, "Vt": Vt}; rl = 2*np.pi*2.4e9*p["L1"]*1e-9/p["QL"]; o = f"_i{tag}"
    open(o+".cir", "w").write(f"""INJ
.include bfp420.lib
.include smv1231.lib
Vt vt 0 {Vt}
Rt vt k 2200
XD 0 k SMV1231
C1 k a 5.6p
L1 a a1 8.2n
RL1 a1 b {rl}
Rb vcc b 3600
XQ b c e BFP420
C2 e 0 1p
Re e 0 47
VCC vcc 0 3
Lc vcc c 22n
C4 c out 10p
RL out inj 50
VI inj 0 sin(0 {amp} {fi} 40n)
Ik 0 b pulse(0 0.1m 0.2n 0.1n 0.1n 0.1n)
.options reltol=1e-4
.control
tran 5p {T}n 0 5p
linearize v(out) v(b)
wrdata {o}.txt v(b)
.endc
.end
"""); subprocess.run([NG, "-b", o+".cir"], capture_output=True); d = np.loadtxt(o+".txt"); os.remove(o+".cir"); os.remove(o+".txt"); return d[:, 0], d[:, 1]
def phase(t, v, f0):                              # phase of the oscillation against f0, one value per ns
    dt = t[1]-t[0]; k = int(round(4/f0/dt)); z = (v-v.mean())*np.exp(-2j*np.pi*f0*t); w = np.hanning(2*k+1); z = np.convolve(z, w/w.sum(), "same"); m = (t > 100e-9) & (t < t[-1]-5e-9); return t[m][::200], np.unwrap(np.angle(z[m]))[::200]
def one(a):
    tag, amp, fi, T, Vt = a; t, v = cir(*a); tt, ph = phase(t, v, fi); return tt, ph
if __name__ == "__main__":
    V0 = 1.48; tt, ph = one(("0", 1e-9, 2.4e9, 300, V0)); s = np.polyfit(tt, ph, 1)[0]/2/np.pi; f0 = 2.4e9+s; print(f"free oscillator {f0/1e9:.5f} GHz")
    DB = [-36, -42, -46, -50, -54, -60]; A = [2*(10**(p/10)*1e-3*100)**.5 for p in DB]   # available power of the leak, dBm
    jobs = [(f"{i}", a, f0+4e6, 640, V0) for i, a in enumerate(A)]
    with ThreadPoolExecutor(6) as ex: r = list(ex.map(one, jobs))
    Pinj = [10*np.log10((a/2)**2/2/50*1e3) for a in A]; out = []
    for a, p, (tt, ph) in zip(A, Pinj, r):
        sl = np.gradient(ph, tt)/2/np.pi; lk = abs(ph[-1]-ph[len(ph)//2]) < .5; m = tt > tt[-1]-500e-9; sl = sl[m]; T = 251
        # Adler: dphi/dt = -dw + wL sin(phi+..): the swing of the beat frequency is twice the lock range
        L = (sl.max()-sl.min())/2 if not lk else np.nan; out.append([p, L/1e6, bool(lk)]); print(f"injected {p:6.1f} dBm: {'LOCKED' if lk else 'beating'}, mean offset {np.polyfit(tt, ph, 1)[0]/2/np.pi/1e6:+.2f} MHz, lock range about +/-{L/1e6:.2f} MHz")
    json.dump(dict(f0=f0, r=out), open("isolation.json", "w"))
