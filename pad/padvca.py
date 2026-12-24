"""Pad, step 1: the volume of the notes. The microcontroller (RP2040) computes the envelopes and the LFO, sends each one as a 12-bit PWM (30.5 kHz),
two RC cells smooth it, an op-amp + BC557 turn it into the current of half an LM13700. The 6 output currents add up in one op-amp.
Run the checks with: uv run --no-project --with numpy pad/check_padvca.py"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../vca"); from vca import *; os.chdir(HERE)
FPWM = 125e6/4096; UPD = 8                        # one new envelope value every 8 PWM periods (262 us)
CASES = {"strings": dict(a=.6, d=1.5, s=.85, r=1.8), "dark": dict(a=1.4, d=2., s=.9, r=3.), "glass": dict(a=.03, d=1.8, s=.45, r=2.6), "stab": dict(a=.005, d=.35, s=.35, r=.25)}
def engine(p, on, end):                          # the volume the rack's pad gives to one note, read inside sound/pad.js: one value per sample
    f = f"_e{abs(hash(str(p)+str(on)))%10**8}.mjs"; open(f, "w").write("""import fs from 'node:fs';const src=fs.readFileSync('../sound/voice.js','utf8')+fs.readFileSync('../sound/pad.js','utf8');const K={},G={t:0},[P,on,n]=JSON.parse(process.argv[2]);
new Function('AudioWorkletProcessor','registerProcessor','G',src.replaceAll('currentTime','G.t').replaceAll('sampleRate','48000'))(class{constructor(){this.port={postMessage(){}}}},(n,k)=>K[n]=k,G);
const v=new K['pad-synth']();Object.assign(v.p,P);for(const k in v.s)v.s[k]=k==='cut'?Math.log2(v.p.cut):v.p[k];v.q.push({t:0,f:[220],trig:1},{t:on,f:[]});v.port.onmessage({data:{lfo:0}});const o=[],b=[new Float32Array(1),new Float32Array(1)];
for(let i=0;i<n;i++){v.process(0,[b]);const x=v.v.find(x=>x.ft===220);o.push(+(x.e*(1-v.s.lvol*(1-v.lfo.v)/2)).toFixed(7));G.t+=1/48000}console.log(JSON.stringify(o))""")
    r = np.array(json.loads(subprocess.run(["node", f, json.dumps([p, on, int(end*48000)])], capture_output=True, text=True).stdout)); os.remove(f); return r
def pwm(e, shaped=True, bits=12):                 # what the microcontroller sends: one duty value per PWM period, the rounding error carried over to the next one
    n = int(len(e)/48000*FPWM); x = e[np.minimum((np.arange(n)//UPD*UPD/FPWM*48000).astype(int), len(e)-1)]; q = 2**bits-1
    if not shaped: return np.round(x*q)/q
    o = np.empty(n); r = 0.
    for i, v in enumerate((x*q).tolist()): k = round(v+r); k = min(max(k, 0), q); r += v-k; o[i] = k
    return o/q
RC = dict(R1=4.7e3, C1=100e-9, R2=4.7e3, C2=47e-9, R6=10e3)
def smooth(d, fs=FPWM):                           # the two RC cells, loaded by R6 (exact step from one PWM period to the next); output 0 to 1
    r1, c1, r2, c2, r6 = RC.values(); A = np.array([[-(1/r1+1/r2)/c1, 1/r2/c1], [1/r2/c2, -(1/r2+1/r6)/c2]]); B = np.array([1/r1/c1, 0]); l, V = np.linalg.eig(A); l, V = l.real, V.real; E = (V*np.exp(l/fs))@np.linalg.inv(V); F = np.linalg.solve(A, (E-np.eye(2))@B); g = (r1+r2+r6)/r6
    a, b, c, e = E.ravel().tolist(); f0, f1 = F.tolist(); x = y = 0.; o = np.empty(len(d))
    for i, u in enumerate(d.tolist()): x, y = a*x+b*y+f0*u, c*x+e*y+f1*u; o[i] = y*g
    return o
def voice(i, tol=None, vos=0., src="in", ctl=None):   # one note: smoothing, voltage to current, amplifier
    t = tol or {}; R = lambda n, v: f"{v*t.get(n, 1):.6g}"
    return f"""R1{i} {ctl or 'pw'} q{i} {R('R1',4.7e3)}
C1{i} q{i} 0 {R('C1',100e-9)}
R2{i} q{i} c{i} {R('R2',4.7e3)}
C2{i} c{i} 0 {R('C2',47e-9)}
R6{i} c{i} e{i} {R('R6',10e3)}
XB{i} 0 e{i} b{i} OPS
Rb{i} b{i} bb{i} 1k
Q1{i} abc{i} bb{i} e{i} BC557
Cb{i} bb{i} e{i} 1n
Cin{i} {src} i1{i} {R('Cin',1e-6)}
Rin{i} i1{i} im{i} {R('Rin',10e3)}
Ra1{i} im{i} 0 {R('Ra1',1e3)}
Ra2{i} ip0{i} 0 {R('Ra2',1e3)}
Vos{i} ip{i} ip0{i} {vos}
Rd{i} vp db{i} {R('Rd',22e3)}
XO{i} ip{i} im{i} o abc{i} db{i} vp vn OTA
"""
SUM = "XC 0 o out OPS\nRf o out 39k\nCf o out 100p\n"
