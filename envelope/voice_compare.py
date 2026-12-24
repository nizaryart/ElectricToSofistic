"""Plays an acid bass line through the real envelope + filter circuits and through the rack's engine.
Writes ../out/acid_rack_then_circuit.wav and voice.json. The VCA is not designed yet: both use the rack's volume curve.
Run: uv run --no-project --with numpy envelope/voice_compare.py"""
import sys, json, wave
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import env as E; from env import *
sys.path.insert(0, D+"/../filter"); import vcf; os.chdir(D)
STEP = 60/128/4; F0 = 55; H = {"1": 0, "3": 7, "4": 10, "5": 12}
no, ac, sl = "1151011410513011", "1001000100100010", "0010000100100001"     # the Acid style's bass line
K = dict(cut=330, res=.86, env=2.9, dec=.42, atk=.003, acc=.8); st, js = [], []
for i, c in enumerate(no):
    if c == "0": continue
    t = .02+i*STEP; tie = i < 15 and sl[i+1] == "1" and no[i+1] != "0"; prev = i > 0 and sl[i] == "1" and no[i-1] != "0"; L = STEP+.02 if tie else STEP*.55
    st.append((t, L, int(ac[i]))); js.append(dict(t=t, f=F0*2**(H[c]/12), len=L, acc=ac[i] == "1", sl=prev))
end = .02+16*STEP
open("_v.mjs", "w").write("""import fs from 'node:fs';const src=fs.readFileSync('../sound/voice.js','utf8');let K;const G={t:0},[N,P,end]=JSON.parse(process.argv[2]);
new Function('AudioWorkletProcessor','registerProcessor','G',src.replaceAll('currentTime','G.t').replaceAll('sampleRate','48000'))(class{constructor(){this.port={postMessage(){}}}},(n,k)=>K=k,G);
const v=new K();Object.assign(v.p,{ana:0,...P});for(const k in v.s)v.s[k]=k==='cut'?Math.log2(P.cut):v.p[k];v.a=.5;v.q.push(...N);const n=Math.ceil(end*48000),o=[],f=[],g=[],b=new Float32Array(1);
for(let i=0;i<n;i++){v.process(0,[[b]]);o.push(b[0]);f.push(v.f);g.push(v.ae);G.t+=1/48000}console.log(JSON.stringify({o,f,g}))""")
r = json.loads(subprocess.run(["node", "_v.mjs", json.dumps([js, K, end])], capture_output=True, text=True).stdout); os.remove("_v.mjs"); y, f, g = (np.array(r[k]) for k in "ofg")
ph = .5+np.cumsum(f)/48000; ts = np.arange(len(f))/48000; w = np.interp(np.arange(1, int(ph[-1])+1), ph, ts)     # the saw, with the same slides
saw = "pwl(0 0 "+" ".join(f"{a:.8g} 5 {a+5e-6:.8g} -5" for a in w)+f" {end+.01:.8g} 0)"
al = K["res"]*(2-K["res"]); lib = E.lib({**P0}).replace(".include ../filter/parts.lib\n", "")
mod = ".subckt ENVMOD g ac env ecv\n"+E.net({**P0, **{k: K[k] for k in ("res", "env", "dec", "atk", "acc")}}).replace("Rload ecv 0 100k\n", "")+".ends\n"
cir = "VOICE\n.include ../filter/parts.lib\n"+lib+mod+f"VG g 0 {pwl(st,'gate',end)}\nVA acc 0 {pwl(st,'acc',end)}\nXENV g acc envo ecv ENVMOD\nRcv2 ecv n1 100k\n"
cir += vcf.net({**vcf.P0, "cv": np.log2(K["cut"]/762), "res": al, "vin": saw})+f".options reltol=1e-3 method=gear\n.control\nset wr_vecnames\ntran 10u {end} 0 10u\nwrdata _v.txt v(out) v(envo) v(ecv)\n.endc\n.end\n"
open("_v.cir", "w").write(cir); q = subprocess.run([NG, "-b", "_v.cir"], capture_output=True, text=True, errors="replace")
if not os.path.exists("_v.txt"): raise SystemExit(q.stdout[-2500:]+q.stderr[-1500:])
d = np.loadtxt("_v.txt", skiprows=1); os.remove("_v.txt"); os.remove("_v.cir"); T = d[:, 0]; out, en, cv = (np.interp(ts, T, d[:, i]) for i in (1, 3, 5))
k = 1-np.exp(-2*np.pi*25/48000); hp = np.zeros_like(out); s = out[0]
for i, v in enumerate(out): s += (v-s)*k; hp[i] = v-s
c = hp*g; c *= np.sqrt(np.mean(y**2)/np.mean(c**2)); peak = max(abs(y).max(), abs(c).max())
fft = lambda x: abs(np.fft.rfft(x)); ff = np.fft.rfftfreq(len(y), 1/48000); band = {}
for b in (63, 125, 250, 500, 1000, 2000, 4000, 8000): m = (ff > b/2**.5) & (ff < b*2**.5); band[b] = 10*np.log10(np.sum(fft(c)[m]**2)/np.sum(fft(y)[m]**2))
print("filter output, circuit: %.2f V rms, %.2f V peak"%(np.sqrt(np.mean(hp**2)), abs(hp).max())); print("circuit minus rack, dB per octave band:", {b: round(float(v), 1) for b, v in band.items()})
tr, _, O = rack(st, end, True, **{k: K[k] for k in ("res", "env", "dec", "atk", "acc")}); O = O[:len(ts)]; print("cutoff control, rms difference %.3f octaves; top of the sweep: circuit %.2f, rack %.2f V"%(np.sqrt(np.mean((cv[:len(O)]-O)[960:]**2)), cv.max(), O.max()))
x = np.concatenate([np.tile(y, 2), np.zeros(24000), np.tile(c, 2)])/peak*.8; W = wave.open("../out/acid_rack_then_circuit.wav", "wb"); W.setnchannels(1); W.setsampwidth(2); W.setframerate(48000); W.writeframes((x*32767).astype("<i2").tobytes()); W.close()
np.savez_compressed("voice.npz", y=y/peak, c=c/peak, cv=cv, O=O, en=en, ts=ts); json.dump(dict(t=ts[::48].tolist(), circuit=cv[::48].tolist(), rack=O[::48].tolist(), env=en[::48].tolist(), steps=st, band=band), open("voice.json", "w"))
