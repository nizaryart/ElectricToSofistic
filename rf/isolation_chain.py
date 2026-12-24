"""The same question on the complete chain (oscillator + pad + amplifier): the leak enters backwards, through the output.
Run: uv run --no-project --with numpy rf/isolation_chain.py OFFSET_MHz LEAK_dBm [ns]"""
import sys, re; from isolation import *
def chain(tag, p, off, T, f0, Vt=1.48):
    amp = 2*(10**(p/10)*1e-3*100)**.5; o = f"_c{tag}"; keep = {}
    real = subprocess.run
    def grab(cmd, **k): keep["cir"] = open(cmd[-1]).read(); raise KeyError      # take the netlist from osc.py, change only its output load
    osc.subprocess.run = grab
    try: osc.sim(o, buf=1, Vt=Vt, tstop=T)
    except KeyError: pass
    osc.subprocess.run = real; os.path.exists(f"_{o}.cir") and os.remove(f"_{o}.cir")
    c = keep["cir"].replace("RL out 0 50", f"RL out inj 50\nVI inj 0 sin(0 {amp} {f0+off} 40n)"); c = re.sub(r"tran .*", f"tran 5p {T}n 0 5p", c); c = c.replace("linearize v(out) i(VS)", "linearize v(o1)"); c = re.sub(r"wrdata .*", f"wrdata {o}.txt v(o1)", c)
    open(o+".cir", "w").write(c); subprocess.run([NG, "-b", o+".cir"], capture_output=True); d = np.loadtxt(o+".txt"); os.remove(o+".cir"); os.remove(o+".txt"); return phase(d[:, 0], d[:, 1], f0+off)
if __name__ == "__main__":
    off, p = float(sys.argv[1])*1e6, float(sys.argv[2]); T = float(sys.argv[3]) if len(sys.argv) > 3 else 400
    tag = sys.argv[1]+sys.argv[2]
    f0 = 2.4e9+np.polyfit(*chain(tag+"f", -200, 0, 400, 2.4e9), 1)[0]/2/np.pi
    t, ph = chain(tag, p, off, T, f0); h = len(ph)//2; print(f"leak {p:.0f} dBm into the output, {off/1e6:.2f} MHz away (free {f0/1e9:.5f} GHz): average offset in the second half {np.polyfit(t[h:], ph[h:], 1)[0]/2/np.pi/1e6:+.3f} MHz, phase moved {(ph[-1]-ph[h])/2/np.pi:+.2f} turns")
