"""PLL of the synthesizer: ADF4153 (datasheet Rev. G) + our 2.4 GHz VCO. Loop filter design and a pulse-by-pulse simulation.
CP -> C1 to ground, R2 + C2 to ground, R3 -> C3 to ground -> Vtune. Import it, or run check_pll.py."""
import json, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__))
FPFD, MOD, DIV = 4e6, 4000, 4096                     # 20 MHz reference / 5
VC = json.load(open(D+"/../rf/chain_curve.json")); VV, FV = np.array(VC["V"]), np.array(VC["F"])
vt = lambda f: float(np.interp(f, FV, VV))
def kvco(f): v = vt(f); return float(np.interp(v+.12, VV, FV)-np.interp(v-.12, VV, FV))/.24
KV, F0 = kvco(2.4e9), 2.4e9; N0 = F0/FPFD
ICP = [.3125e-3*k for k in range(1, 17)]             # RSET = 5.1 k
P = dict(Icp=.625e-3, C1=1.5e-9, R2=1200., C2=22e-9, R3=1200., C3=470e-12, Kv=KV)   # chosen: small capacitors, good margin, fast
def Z(s, p):                                         # Vtune / charge pump current
    a = 1/(p["R2"]+1/(s*p["C2"])); b = 1/(p["R3"]+1/(s*p["C3"])); return 1/(s*p["C1"]+a+b)/(1+s*p["R3"]*p["C3"])
G = lambda f, p: (lambda s: p["Icp"]*Z(s, p)*p["Kv"]/(s*N0))(2j*np.pi*np.asarray(f, float))
FR = np.logspace(1, 7, 6001)
def margins(p):
    g = G(FR, p); m = np.abs(g); ph = np.unwrap(np.angle(g)); ph -= 2*np.pi*round((ph[0]+np.pi)/2/np.pi)
    i = np.flatnonzero(m < 1)[0]; w = np.log(m[i-1])/np.log(m[i-1]/m[i]); fc = FR[i-1]*(FR[i]/FR[i-1])**w
    k = next(j for j in range(i, len(ph)) if ph[j] < -np.pi)
    h = np.abs(g/(1+g)); bw = FR[np.flatnonzero(h > 2**-.5)[-1]]
    return dict(fc=float(fc), pm=np.degrees(np.interp(fc, FR, ph))+180, gm=-20*np.log10(m[k]), bw=bw, peak=20*np.log10(h.max()), att=20*np.log10(h[np.argmin(abs(FR-FPFD))]))
E12 = [1, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]
def design(fc=20e3):                                 # standard values nearest to: crossover fc, phase margin at least 50 degrees, best filtering at 4 MHz
    best = []
    for I in (.625e-3, 1.25e-3, 2.5e-3):
        for c2 in [x*1e-9 for x in (10, 15, 22, 33, 47, 68)]:
            for r2 in [x*k for x in E12 for k in (100, 1000)]:
                if not .6 < I*r2*KV/N0/(2*np.pi*fc) < 1.6: continue
                for c1 in [x*1e-9 for x in (.47, 1, 1.5, 2.2, 3.3, 4.7)]:
                    for r3 in (r2, 2*r2):
                        r3 = min((x*k for x in E12 for k in (100, 1000)), key=lambda v: abs(v-r3))
                        for c3 in (470e-12, 1e-9, 1.5e-9): best.append(dict(Icp=I, C1=c1, R2=r2, C2=c2, R3=r3, C3=c3, Kv=KV))
    r = [(p, margins(p)) for p in best]; r = [x for x in r if abs(x[1]["fc"]/fc-1) < .06 and x[1]["pm"] > 50]
    return sorted(r, key=lambda x: x[1]["att"])
class Loop:
    """Event simulation. State: 3 capacitor voltages, moved exactly between pulses, plus the VCO phase in cycles."""
    def __init__(s, p, leak=1e-9, mis=.02, trst=3e-9):
        s.p, s.leak, s.mis, s.trst = p, leak, mis, trst; c1, c2, c3, r2, r3 = (p[k] for k in ("C1", "C2", "C3", "R2", "R3"))
        A = np.array([[-(1/r2+1/r3)/c1, 1/r2/c1, 1/r3/c1], [1/r2/c2, -1/r2/c2, 0], [1/r3/c3, 0, -1/r3/c3]])
        l, V = np.linalg.eig(A); l, V = l.real, V.real; o = np.argsort(abs(l)); s.l, s.V = l[o], V[:, o]; s.l[0] = 0.
        s.b = (np.linalg.solve(s.V, [1/c1, 0, 0])).tolist(); s.c = (s.V[2]*p["Kv"]).tolist(); s.la = s.l.tolist()
    def run(s, f_from, f_to, T, n_ref=None, seed=1, plan=None):
        """Starts locked on f_from, programmed to f_to at t = 0. plan: list of (time, f) for a glide. Returns times and VCO frequency at each reference edge, phase error"""
        from math import exp
        f0 = f_from; x = [0., 0., 0.]; th = 0.; t = 0.       # voltages counted from the start value
        l1, l2 = s.la[1], s.la[2]; b, c = s.b, s.c; I = s.p["Icp"]; T0 = 1/FPFD; n = int(T*FPFD)
        a = [seed*7 % MOD, 0, 0]; d1 = d2 = d2o = d3 = d3o = 0; tgt = 0.; k_f = round(f_to/(FPFD/MOD)); plan = list(plan or [])
        F, PE = np.empty(n), np.empty(n); TH = np.empty(n); pump = 0.
        def adv(tau, cur):
            nonlocal th, t
            e1, e2 = exp(l1*tau), exp(l2*tau); g0, g1, g2 = b[0]*cur, b[1]*cur, b[2]*cur
            th += f0*tau+c[0]*(x[0]*tau+g0*tau*tau/2)+c[1]*(x[1]*(e1-1)/l1+g1*((e1-1)/l1-tau)/l1)+c[2]*(x[2]*(e2-1)/l2+g2*((e2-1)/l2-tau)/l2)
            x[0] += g0*tau; x[1] = x[1]*e1+g1*(e1-1)/l1; x[2] = x[2]*e2+g2*(e2-1)/l2; t += tau
        fr = lambda: f0+c[0]*x[0]+c[1]*x[1]+c[2]*x[2]
        for i in range(n):
            while plan and plan[0][0] <= t: k_f = round(plan.pop(0)[1]/(FPFD/MOD))
            q, fra = divmod(k_f, MOD)
            a[0] += fra; o1 = a[0] >= MOD; a[0] -= MOD*o1; a[1] += a[0]; o2 = a[1] >= MOD; a[1] -= MOD*o2; a[2] += a[1]; o3 = a[2] >= MOD; a[2] -= MOD*o3
            y = o1+(o2-d2)+(o3-2*d3+d3o); d2, d3o, d3 = o2, d3, o3           # third-order sigma-delta (MASH 1-1-1)
            tgt += q+int(y); tr = (i+1)*T0; lk = -s.leak
            # nothing but leakage until the first of the two edges
            td = t+(tgt-th)/fr()
            if td < tr:
                adv(td-t, lk); adv((tgt-th)/fr(), lk); PE[i] = t-tr; adv(max(tr-t, 0), lk-I*(1+s.mis/2)); adv(s.trst, lk-I*s.mis)
            else:
                adv(max(tr-t, 0), lk); w = (tgt-th)/fr(); adv(w, lk+I*(1-s.mis/2)); adv((tgt-th)/fr(), lk+I*(1-s.mis/2)); PE[i] = t-tr; adv(s.trst, lk-I*s.mis)
            F[i] = fr(); TH[i] = th-F[i]*(t-tr)                                                   # phase brought back to the reference edge
        assert abs(PE).max() < T0/2, "cycle slip"
        s.th = TH; return (np.arange(n)+1)*T0, F, PE
note = lambda m: 440*2**((m-69)/12)
rf = lambda hz, ref=F0: ref+hz*DIV
def settle(t, F, ref, target, cents=1.):             # last time the audio pitch is more than `cents` away (0.02 ms average, as the divider does)
    k = 80; a = np.convolve(F, np.ones(k)/k, "same"); bad = np.flatnonzero(abs(1200*np.log2(np.maximum(a[:-k]-ref, 1)/(target-ref))) > cents); return t[bad[-1]] if len(bad) else 0.
