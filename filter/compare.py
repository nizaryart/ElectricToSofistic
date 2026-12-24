"""Report figure: the circuit against the rack's filter. Run after check.py:
uv run --no-project --with numpy --with matplotlib filter/compare.py"""
import json, subprocess, tempfile, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vcf import *
f0 = 110; T = 1/f0; db = lambda x: 20*np.log10(x+1e-9)
js = """import fs from 'node:fs';const src=fs.readFileSync('../sound/voice.js','utf8');let K;const G={t:0};
new Function('AudioWorkletProcessor','registerProcessor','G',src.replaceAll('currentTime','G.t').replaceAll('sampleRate','48000'))(class{constructor(){this.port={postMessage(){}}}},(n,k)=>K=k,G);
const v=new K();Object.assign(v.p,{ana:0,env:0,acc:0,dec:99,cut:770,res:+process.argv[2]});for(const k in v.s)v.s[k]=k==='cut'?Math.log2(770):v.p[k];v.q.push({t:0,f:110,len:99,acc:false});
const o=new Float32Array(48000);for(let i=0;i<48000;i+=128){v.process(0,[[o.subarray(i,i+128)]]);G.t+=128/48000}console.log(JSON.stringify([...o.slice(24000)]))"""
open("_v.mjs", "w").write(js)
def har(t, v): g = np.arange(t[-1]-10*T, t[-1], T/1000)[:10000]; w = np.interp(g, t, v); return np.array([2*abs(np.mean(w*np.exp(-2j*np.pi*k*f0*g))) for k in range(1, 25)])
R = json.load(open("results.json"))
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c3c2b7", "font.size": 11, "axes.titleweight": "bold", "axes.titlelocation": "left"})
fig, ax = plt.subplots(1, 3, figsize=(17, 5), layout="constrained")
for (r, (f, h)), c in zip(R["ac"].items(), ("#b7d3f6", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b")): ax[0].semilogx(f, h, color=c, lw=2, label=f"{float(r)*100:.0f} %")
ax[0].set(title="Circuit: response at 0 V cutoff", xlabel="Frequency (Hz)", ylabel="Gain (dB)", ylim=(-60, 20), xlim=(20, 20000)); ax[0].legend(title="Resonance pot", frameon=False)
k = np.arange(1, 25); res = .6; x = np.array(json.loads(subprocess.run(["node", "_v.mjs", str(res)], capture_output=True, text=True).stdout)); os.remove("_v.mjs")
a = har(np.arange(len(x))/48000, x); d, _ = run("tran 5u 0.7 0.6 5u", "c", ("v(out)",), res=res*(2-res), vin=f"pulse(-5 5 0 {T*.995} {T*.004} {T*.001} {T})"); b = har(d[:, 0], d[:, 1])
for y, c, m, l in ((b, "#2a78d6", "o", "circuit (ngspice)"), (a, "#eb6834", "s", "rack filter")): ax[1].plot(k*f0, db(y/y[0]), color=c, marker=m, ms=6, lw=1.5, label=l)
ax[1].set(title="Same 110 Hz saw, rack resonance 60 %", xlabel="Frequency of each harmonic (Hz)", ylabel="Level relative to the first (dB)"); ax[1].legend(frameon=False)
print("difference rack - circuit, harmonics 1-24 (dB):", np.round(db(a/a[0])-db(b/b[0]), 0).astype(int))
cv, F, e = R["track"]; ax[2].bar(cv, e, width=.55, color="#2a78d6"); ax[2].axhline(0, color="#52514e", lw=1)
for q, w, z in zip(cv, F, e): ax[2].annotate(f"{w:.0f} Hz", (q, z), (0, 5 if z >= 0 else -15), textcoords="offset points", ha="center", fontsize=9)
ax[2].set(title="Circuit: 1 V per octave accuracy", xlabel="Cutoff control (V)", ylabel="Error (cents)", ylim=(-190, 60))
for q in ax: q.grid(color="#e1e0d9"); q.set_axisbelow(True)
fig.savefig("../figures/11_filter_check.png", dpi=120)
