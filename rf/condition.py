"""The oscillation condition worked out from the [Z] matrix and a circuit equation, against the transient simulation: frequency for each Vtune, and speed of the start.
Run: uv run --no-project --with numpy --with scikit-rf python rf/condition.py"""
import json, skrf as rf
from osc import *
n = rf.Network("bfp420_2V_20mA.s2p"); f = n.f; w = 2*np.pi*f; I = np.eye(2); Z = np.array([50*np.linalg.solve(I-s, I+s) for s in n.s]); i = int(np.argmin(abs(f-2.4e9)))
Lc = 1j*w*22e-9; ZL = 1/(1/(50+1/(1j*w*10e-12))+1/Lc)      # what the collector sees: 50 ohm through 10 pF, and the choke
def zin(Ze, Zb=0, ZL=ZL): return Z[:, 0, 0]+Zb+Ze-(Z[:, 0, 1]+Ze)*(Z[:, 1, 0]+Ze)/(Z[:, 1, 1]+Ze+ZL)
def var(V): C = 4.7625e-12*3.999/10.13/(1+V/10.13)**4.999+.44e-12; return 2.5+1j*w*.7e-9+1/(1j*w*C), C       # SMV1231: rs, Ls, C(V)
def res(V):  # L1 (Q 40), C1, varicap (2.2 k of Rt in parallel), and the base resistor 3.6 k across the transistor
    z, _ = var(V); z = 1/(1/z+1/2200); return z+1/(1j*w*5.6e-12)+1j*w*8.2e-9+2*np.pi*2.4e9*8.2e-9/40
Ze = 1/(1/47+1j*w*1e-12); zo = zin(Ze); zo50 = zin(Ze, ZL=50+0*w); zi = 1/(1/zo+1/3600)
a, b, c, d = Z[i].ravel(); z = Ze[i]; print(f"2.4 GHz, 50 ohm: Z11+Ze = {a+z:.1f}; reaction term = {(b+z)*(c+z)/(d+z+50):.1f}; Zin = {zo50[i]:.1f}"); print(f"   amplifier: Z11+10 = {a+10:.1f}; reaction {b*c/(d+50):.1f}; Zin = {zin(0*w, 10, 50+0*w)[i]:.1f}")
print(f"varicap at 1.48 V: {var(1.48)[1]*1e12:.2f} pF, impedance {var(1.48)[0][i]:.1f}; resonator {res(1.48)[i]:.1f}; transistor with its real collector load {zi[i]:.1f}")
def cross(V):
    t = zi+res(V); x = t.imag; k = [j for j in range(len(f)-1) if x[j] < 0 <= x[j+1] and t.real[j] < 0]; j = k[0]; q = -x[j]/(x[j+1]-x[j]); F = f[j]+q*(f[1]-f[0]); return F, t.real[j]+q*(t.real[j+1]-t.real[j]), (x[j+1]-x[j])/(w[1]-w[0])
v = json.load(open("vco_curve.json")); V, F = np.array(v["V"]), np.array(v["F"]); H = np.array([cross(x)[0] for x in V]); print("Vtune, by hand GHz, ngspice GHz, difference %"); [print(f"  {x:.2f}  {h/1e9:.3f}  {g/1e9:.3f}  {100*(h/g-1):+.1f}") for x, h, g in zip(V, H, F)]
F0, Rt, Lq = cross(1.48); tau = Lq/abs(Rt); print(f"at 1.48 V: {F0/1e9:.3f} GHz, resistance left {Rt:.1f} ohm, dX/dw {Lq*1e9:.1f} nH, growth time constant {tau*1e9:.2f} ns")
g1, gr = (zi[i]-50)/(zi[i]+50), (res(1.48)[i]-50)/(res(1.48)[i]+50); print(f"reflection: |G1| {abs(g1):.2f}, |Gr| {abs(gr):.3f}, product {abs(g1*gr):.2f} at {np.degrees(np.angle(g1*gr)):.0f} deg")
s = sim("start", Vt=1.48, tstop=12, step=2); t, y = s["t"]*1e9, s["v"]; pk = [j for j in range(1, len(y)-1) if y[j] > y[j-1] and y[j] >= y[j+1] and y[j] > 0]; P = np.array([(t[j], y[j]) for j in pk]); m = (P[:, 1] > .004) & (P[:, 1] < .12) & (P[:, 0] > .8) & (P[:, 0] < 8); q = np.polyfit(P[m, 0], np.log(P[m, 1]), 1); print("peaks used", m.sum(), np.round(P[m][:12], 4).tolist()); print(f"ngspice: growth time constant {1/q[0]:.2f} ns; amplitude settles at {P[-1,1]:.2f} V"); fs = 1/np.mean(np.diff(P[m, 0])); print(f"frequency while it grows {fs:.3f} GHz")
json.dump(dict(V=V.tolist(), hand=H.tolist(), sim=F.tolist(), f=f.tolist(), R=(zi+res(1.48)).real.tolist(), X=(zi+res(1.48)).imag.tolist(), tau=tau*1e9, tau_sim=1/q[0], F0=F0, Rt=Rt, f_start=fs*1e9, start=[t[::4].tolist(), y[::4].tolist()], fit=q.tolist()), open("condition.json", "w"))
