"""Checks of the PLL: stability, tolerances, hops, purity, pitch, slide. Writes results.json.
Run: uv run --no-project --with numpy pll/check_pll.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pll import *; from concurrent.futures import ProcessPoolExecutor
cents = lambda x, r: 1200*np.log2(x/r)
def hop(a):
    m1, m2, ref = a; f1, f2 = rf(note(m1), ref), rf(note(m2), ref); t, F, pe = Loop(P).run(f1, f2, 1.5e-3); g = round(f2/1e3)*1e3
    return dict(m1=m1, m2=m2, df=f2-f1, us1=settle(t, F, ref, g)*1e6, us5=settle(t, F, ref, g, 5)*1e6, pe=abs(pe).max()*1e9, over=float((max((F-f2)*np.sign(f2-f1))/abs(f2-f1))*100), t=t[:800].tolist(), F=F[:800].tolist())
def steady(a):
    m, ref, mis, leak = a; f = round(rf(note(m), ref)/1e3)*1e3; L = Loop(P, leak=leak, mis=mis); n = 1 << 17; t, F, pe = L.run(f, f, n/FPFD+3e-3); th = L.th[-n:]; tt = t[-n:]
    ph = 2*np.pi*(th-f*tt); ph -= np.polyval(np.polyfit(tt-tt[0], ph, 1), tt-tt[0]); w = np.hanning(n); X = np.abs(np.fft.rfft(ph*w))/(w.sum()/2); fr = np.fft.rfftfreq(n, 1/FPFD)
    lv = lambda a, b: float(20*np.log10(X[(fr >= a) & (fr < b)].max()/2))      # single sideband of a small phase modulation, dBc
    aud = f-ref; return dict(m=m, rms_deg=float(np.degrees(ph.std())), sp=[lv(300, 20e3), lv(20e3, 200e3), lv(200e3, 2e6)], audio_cents=float(cents(1+np.std(np.diff(ph[::200]))/(2*np.pi*200/FPFD)/aud, 1)), fr=fr[1:4000:4].tolist(), X=(20*np.log10(X[1:4000:4]/2+1e-12)).tolist())
def glide(a):                                                  # the microcontroller rewrites the divider every 50 us along the rack's slide curve
    m1, m2, ref, ts, dt = a; f1, f2 = rf(note(m1), ref), rf(note(m2), ref); d, w = np.sqrt(35.), .25/ts
    cv = lambda t: 1-((np.exp((d-6)*w*t)+np.exp((-d-6)*w*t))-6/d*(np.exp((d-6)*w*t)-np.exp((-d-6)*w*t)))/2
    T = ts*2; plan = [(k*dt, f1+(f2-f1)*cv(k*dt+dt/2)) for k in range(int(T/dt))]; t, F, pe = Loop(P).run(f1, f1, T, plan=plan); k = 80
    s = np.convolve(F, np.ones(k)/k, "same")[k:-k:k]-ref; want = f1+(f2-f1)*cv(t[k:-k:k])-ref; e = cents(s, want); return dict(rms=float(e.std()), max=float(abs(e).max()), t=t[k:-k:k][::4].tolist(), f=(s/DIV)[::4].tolist(), want=(want/DIV)[::4].tolist())
if __name__ == "__main__":
    R = dict(P=P, kvco=KV, nominal=margins(P)); print("Kvco %.1f MHz/V; nominal"%(KV/1e6), {k: round(v, 1) for k, v in R["nominal"].items()})
    rng = np.random.default_rng(1); u = lambda a: 1+rng.uniform(-a, a); M = []
    for _ in range(300): M.append(margins(dict(Icp=P["Icp"]*u(.05), Kv=KV*u(.15), **{k: P[k]*u(.05) for k in ("C1", "C2", "C3")}, **{k: P[k]*u(.01) for k in ("R2", "R3")})))
    R["mc"] = {k: [min(x[k] for x in M), max(x[k] for x in M)] for k in M[0]}; print("300 builds (C 5 %, R 1 %, pump 5 %, Kvco 15 %):", {k: [round(a, 1) for a in v] for k, v in R["mc"].items()})
    B = 2.398e9
    with ProcessPoolExecutor(6) as ex:
        h = ex.map(hop, [(57, 60, F0), (60, 72, F0), (57, 95, F0), (95, 57, F0), (33, 45, B), (45, 28, B)]); s = ex.map(steady, [(57, F0, .02, 1e-9), (69, F0, .02, 1e-9), (76, F0, .02, 1e-9), (33, B, .02, 1e-9), (69, F0, .05, 5e-9)]); g = ex.map(glide, [(33, 45, B, .06, 50e-6), (33, 45, B, .06, 250e-6), (57, 69, F0, .06, 50e-6)])
        R["hops"], R["steady"], R["glide"] = list(h), list(s), list(g)
    for x in R["hops"]: print(f"hop {x['m1']}->{x['m2']} ({x['df']/1e6:+.2f} MHz): 5 cents in {x['us5']:.0f} us, 1 cent in {x['us1']:.0f} us, overshoot {x['over']:.0f} %, phase error up to {x['pe']:.0f} ns of 250")
    for x in R["steady"]: print(f"steady note {x['m']}: phase jitter {x['rms_deg']:.2f} deg rms at 2.4 GHz; strongest line {x['sp'][0]:.0f} dBc below 20 kHz, {x['sp'][1]:.0f} (20-200 kHz), {x['sp'][2]:.0f} (0.2-2 MHz); after /4096: {x['sp'][0]-72.2:.0f} dBc")
    for x, n in zip(R["glide"], ("bass, 50 us", "bass, 250 us", "lead, 50 us")): print(f"slide 60 ms ({n}): {x['rms']:.2f} cents rms, {x['max']:.1f} max from the rack's curve")
    e = {n: [float(cents((round(rf(note(m), r)/1e3)*1e3-r)/DIV, note(m))) for m in rg] for n, r, rg in (("lead", F0, range(48, 96)), ("bass", B, range(24, 61)))}
    R["tuning"] = e; print("pitch error of the 1 kHz step, worst note:", {k: round(max(map(abs, v)), 1) for k, v in e.items()}, "cents")
    # noise, referred to 2.4 GHz (datasheet Rev. G) and after the divider
    f = np.logspace(1, 7, 600); H = lambda f: (lambda g: np.abs(g/(1+g)))(G(f, P)); E = lambda f: 1/np.abs(1+G(f, P))
    synth = 10**((-220+10*np.log10(FPFD)+20*np.log10(N0))/10); fl = 10**((-114+10*np.log10(1e4/f)+20*np.log10(2.4))/10); vco = 10**(-110/10)*(1e6/f)**2*1.
    L = (synth+fl)*H(f)**2+vco*E(f)**2; jit = np.sqrt(2*np.trapezoid(L, f)); R["noise"] = dict(f=f.tolist(), L=(10*np.log10(L)).tolist(), inband=float(10*np.log10(np.interp(1e3, f, L))), deg=float(np.degrees(jit)), ps=float(jit/2/np.pi/2.4e9*1e12))
    print(f"noise: {R['noise']['inband']:.0f} dBc/Hz at 1 kHz, {R['noise']['deg']:.2f} deg rms; after /4096 {R['noise']['inband']-72.2:.0f} dBc/Hz (VCO -110 dBc/Hz at 1 MHz is an assumption)")
    # the old idea: a slow loop filter for slides
    wn = .25/.06; print(f"slow-loop slide: crossover {12*wn/2/np.pi:.0f} Hz; an octave from A2 on the lead would build a phase error of about {rf(110)-F0:.3g} / {N0:.0f} x 20 ms = {(rf(220)-rf(110))/N0*.02:.0f} cycles at the phase detector (limit: 1)")
    print(f"tap: 180 ohm + 50 ohm input takes {20*np.log10(50/230):.1f} dB: {9.2-.9+20*np.log10(50/230):.1f} dBm at the chip (allowed -8 to 0)")
    print(f"tuning voltage: {vt(2.398e9+note(24)*DIV):.3f} to {vt(rf(note(95))):.3f} V; charge pump works from 0.5 to 4.5 V with VP = 5 V")
    json.dump(R, open(D+"/results.json", "w"))
