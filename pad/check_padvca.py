from padvca import *
R = {}; dB = lambda x: 20*np.log10(max(abs(x), 1e-12)); ON = dict(strings=2.5, dark=3., glass=2., stab=.4); END = dict(strings=7., dark=10., glass=9., stab=1.2)
def j_env(n):                                     # rack -> microcontroller -> PWM -> RC, against the rack; error in the volume and rough noise of the steps
    e = engine({**CASES[n]}, ON[n], END[n]); t = np.arange(int(END[n]*FPWM))/FPWM; w = np.interp(t, np.arange(len(e))/48000, e); s, p = smooth(pwm(e)), smooth(pwm(e, False)); hp = lambda x: x-np.convolve(x, np.ones(601)/601, "same"); k = slice(2000, -2000)
    tail = lambda x: float(np.sqrt(np.mean(hp(x)[(w < .02) & (w > .002) & (t > ON[n])][300:-300]**2)))
    return dict(n=n, rms=float(np.sqrt(np.mean((s-w)**2))), max=float(abs(s-w).max()), shaped=dB(tail(s)), plain=dB(tail(p)), t=t[::150].tolist(), rack=w[::150].tolist(), circuit=s[::150].tolist())
def j_trem(hz):
    e = engine(dict(a=.005, d=.05, s=1., r=.1, lvol=1., lshape=3, rate=hz), 2., 2.); s = smooth(pwm(e)); t = np.arange(len(s))/FPWM; m = (t > .5) & (t < 1.9); w = np.interp(t, np.arange(len(e))/48000, e); x = s[m]; return dict(hz=hz, low=dB(np.percentile(x, 2)/x.max()), rms=float(np.sqrt(np.mean((s-w)[m]**2))), t=(t[m][::20]-.5).tolist(), y=x[::20].tolist())
H = head(P0).replace(".include ota.lib", ".include ../vca/ota.lib")
def j_law(d):                                     # gain of the real circuit for a duty of d
    _, o = run(H+f"VC pw 0 {3.3*d}\nVI in 0 dc 0 ac 1\n"+voice("a")+SUM, "ac lin 1 1000 1000\nprint vm(out)", (), f"w{d}"); return float(o.split("vm(out) =")[1].split()[0])
def j_thd(a): x, _ = run(H+f"VC pw 0 3.3\nVI in 0 sin(0 {a} 500)\n"+voice("a")+SUM, "tran 5u 0.1 0.05 5u", ("v(out)",), f"d{a}"); t = np.arange(.052, .092, 5e-6); y = np.interp(t, x[:, 0], x[:, 1]); h = [abs(np.mean(y*np.exp(-2j*np.pi*500*k*t)))*2 for k in range(1, 8)]; return a, h[0], 100*np.sqrt(sum(v*v for v in h[1:]))/h[0]
def j_ripple(_):                                  # the real PWM pulses, half duty
    x, _ = run(H+f"VC pw 0 pulse(0 3.3 0 20n 20n {.5/FPWM} {1/FPWM})\nVI in 0 dc 1\n"+voice("a")+SUM, "tran 0.5u 12m 10m 0.5u", ("v(ca)",), "rp"); y = x[:, 1]; return float((y.max()-y.min())/2/y.mean())
def j_click(vos):                                 # silent input, on/off at full depth: what the switching alone lets through
    x, _ = run(H+"VC pw 0 pulse(0 3.3 20m 1u 1u 62m 125m)\nVI in 0 0\n"+voice("a", vos=vos)+SUM, "tran 20u 0.27 0 20u", ("v(out)",), f"k{vos}"); y = x[x[:, 0] > .015, 1]; return float(y.max()-y.min())*1e3
def j_five(tol):                                  # 6 notes, each with its own part errors: gains (one note at a time by superposition)
    b = H+"VC pw 0 3.3\n"+"".join(f"VI{i} in{i} 0 dc 0 ac {int(i == tol[1])}\n"+voice("abcdef"[i], tol[0][i], tol[2][i], f"in{i}") for i in range(6))+SUM; _, o = run(b, "op\nprint v(out)\nac lin 1 1000 1000\nprint vm(out)", (), f"f{tol[1]}"); return float(o.split("vm(out) =")[1].split()[0]), float(o.split("\nv(out) =")[1].split()[0])
def j_noise(_): _, o = run(H+"VC pw 0 3.3\nVI in 0 dc 0 ac 1\n"+"".join(voice(c) for c in "abcdef")+SUM, "noise v(out) VI dec 20 20 20k\nsetplot noise2\nprint onoise_total", (), "n"); return float(o.split("onoise_total =")[1].split()[0])
if __name__ == "__main__":
    rng = np.random.default_rng(4); nm = dict(R1=.01, R2=.01, R6=.01, Rin=.01, Ra1=.01, Ra2=.01, Rd=.01, C1=.05, C2=.05, Cin=.1); T = [{k: 1+rng.uniform(-v, v) for k, v in nm.items()} for _ in range(6)]; V = rng.normal(0, 1e-3, 6).tolist()
    J = [("env", j_env, list(CASES)), ("trem", j_trem, [3, 8, 16]), ("law", j_law, [1., .5, .1, .01, .001]), ("thd", j_thd, [.4, .8, 1.6]), ("ripple", j_ripple, [0]), ("click", j_click, [0., 2e-3]), ("five", j_five, [(T, i, V) for i in range(6)]), ("noise", j_noise, [0])]
    flat = par(lambda x: x[0](x[1]), [(f, a) for _, f, l in J for a in l]); i = 0
    for n, f, l in J: R[n] = flat[i:i+len(l)]; i += len(l)
    for x in R["env"]: print(f"{x['n']:8} volume against the rack: {x['rms']*100:.2f} % rms, {x['max']*100:.1f} % at most; steps in the quiet tail {x['shaped']:.0f} dB (without error carry-over {x['plain']:.0f} dB)")
    for x in R["trem"]: print(f"tremolo on/off at {x['hz']} Hz: off level {x['low']:.0f} dB, {x['rms']*100:.1f} % rms from the rack")
    g = R["law"]; print("gain at full volume %.3f; relative gain at 50, 10, 1, 0.1 %% duty:"%g[0], [f"{x/g[0]*100:.3g} %" for x in g[1:]])
    print("note in (V), out (V), THD (%):", [(a, round(float(b), 3), round(float(c), 2)) for a, b, c in R["thd"]]); print(f"30.5 kHz ripple left on the control: {dB(R['ripple'][0]):.0f} dB")
    print("on/off click with a silent note, perfect and 2 mV offset (mV):", [round(x, 1) for x in R["click"]]); f = [x[0] for x in R["five"]]; print(f"6 notes with real part errors: gains {min(f):.3f} to {max(f):.3f}, {20*np.log10(max(f)/min(f)):.2f} dB apart; output offset {R['five'][0][1]*1e3:.0f} mV")
    print(f"noise of the 6 notes together: {R['noise'][0]*1e6:.0f} uV, {20*np.log10(1/R['noise'][0]):.0f} dB below 1 V rms (op-amp noise not included)"); json.dump(R, open("results.json", "w"), default=float)
