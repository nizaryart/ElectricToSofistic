"""The whole acid voice as circuits (envelope + filter + VCA + distortion) against the rack's engine, on the Acid bass line.
Writes voice_full.npz and ../out/acid_voice_rack_then_circuit.wav. Run: uv run --no-project --with numpy vca/voice_full.py"""
import wave; from vca import *; sys.path.insert(0, D+"/../filter"); import vcf; os.chdir(D)
STEP = 60/128/4; F0 = 55; H = {"1": 0, "3": 7, "4": 10, "5": 12}; no, ac, sl = "1151011410513011", "1001000100100010", "0010000100100001"
K = dict(cut=330, res=.86, env=2.9, dec=.42, atk=.002, acc=.8); st, js = [], []
for i, c in enumerate(no):
    if c == "0": continue
    t = .02+i*STEP; tie = i < 15 and sl[i+1] == "1" and no[i+1] != "0"; prev = i > 0 and sl[i] == "1" and no[i-1] != "0"; L = STEP+.02 if tie else STEP*.55
    st.append((t, L, int(ac[i]))); js.append(dict(t=t, f=F0*2**(H[c]/12), len=L, acc=ac[i] == "1", sl=prev))
end = .02+16*STEP; N = int(end*48000); ts = np.arange(N)/48000
def rack(dist, tone=.7):
    f = f"_r{dist}.mjs"; open(f, "w").write("""import fs from 'node:fs';const src=fs.readFileSync('../sound/voice.js','utf8');let K;const G={t:0},[N,P,n]=JSON.parse(process.argv[2]);
new Function('AudioWorkletProcessor','registerProcessor','G',src.replaceAll('currentTime','G.t').replaceAll('sampleRate','48000'))(class{constructor(){this.port={postMessage(){}}}},(n,k)=>K=k,G);
const v=new K();Object.assign(v.p,{ana:0,...P});for(const k in v.s)v.s[k]=k==='cut'?Math.log2(P.cut):v.p[k];v.a=.5;v.q.push(...N);const o=[],f=[],b=new Float32Array(1);
for(let i=0;i<n;i++){v.process(0,[[b]]);o.push(b[0]);f.push(v.f);G.t+=1/48000}console.log(JSON.stringify([o,f]))""")
    r = json.loads(subprocess.run(["node", f, json.dumps([js, {**K, "dist": dist, "tone": tone}, N])], capture_output=True, text=True).stdout); os.remove(f); return np.array(r[0]), np.array(r[1])
def circuit(a):
    dist_, t0, t1, w = a; al = K["res"]*(2-K["res"]); p = {**P0, "acc": K["acc"], "dist": dist_, "tone": .7}
    saw = "pwl(0 0 "+" ".join(f"{x:.8g} 5 {x+5e-6:.8g} -5" for x in w if x < t1)+f" {t1+.01:.8g} 0)"
    mod = ".subckt ENVMOD g ac env ecv\n"+E.net({**E.P0, **{k: K[k] for k in ("res", "env", "dec", "atk", "acc")}}).replace("Rload ecv 0 100k\n", "")+".ends\n"
    body = head(p).replace("VP vp 0 12\nVN vn 0 -12\n", "")+mod+f"VG g 0 {pwl(st,'gate',end)}\nVA ac 0 {pwl(st,'acc',end)}\nXENV g ac envo ecv ENVMOD\nRcv2 ecv n1 100k\n"
    body += vcf.net({**vcf.P0, "cv": np.log2(K["cut"]/762), "res": al, "vin": saw})
    body += ".subckt VCAMOD g ac i vca dis vp vn\n"+vca(p).replace("Cin in ", "Cin i ")+dist(p)+".ends\nXV g ac out vca dis vp vn VCAMOD\n"
    d, _ = run(body, f"tran 10u {t1} 0 10u", ("v(out)", "v(vca)", "v(dis)"), f"v{dist_}", opt="reltol=1e-3 method=gear"); return [np.interp(ts, d[:, 0], d[:, k]) for k in (1, 3, 5)]
def bands(a, b):
    f = np.fft.rfftfreq(len(a), 1/48000); A, B = abs(np.fft.rfft(a))**2, abs(np.fft.rfft(b))**2; return {c: float(10*np.log10(A[(f > c/2**.5) & (f < c*2**.5)].sum()/B[(f > c/2**.5) & (f < c*2**.5)].sum())) for c in (63, 125, 250, 500, 1000, 2000, 4000, 8000)}
if __name__ == "__main__":
    import time; T0 = time.time(); y0, f = rack(0.); y1, _ = rack(.34); ph = .5+np.cumsum(f)/48000; w = np.interp(np.arange(1, int(ph[-1])+1), ph, ts)
    o, v, d1 = circuit((.34, 0, end, w));   # one run gives both: the bypass switch only chooses the output
    rms = lambda x: np.sqrt(np.mean(x**2)); U = rms(v-v.mean())/rms(y0); print(f"1 unit of the rack = {U:.2f} V at the VCA output; rack peak {abs(y0).max():.2f}; VCA {rms(v):.2f} V rms, {abs(v).max():.2f} V peak; time {time.time()-T0:.0f} s")
    b0, b1 = bands(v/U, y0), bands(d1/U, y1); r = lambda b: {k: round(x, 1) for k, x in b.items()}
    print("clean: circuit minus rack per octave band", r(b0)); print(f"distortion 34 %: level {20*np.log10(rms(d1-d1.mean())/U/rms(y1)):+.1f} dB; bands", r(b1)); print(f"distorted output {rms(d1):.2f} V rms, {abs(d1).max():.2f} V peak")
    g1 = rms(y1)/rms(d1-d1.mean()); pk = max(abs(x).max() for x in (y0, v/U, y1, d1*g1)); sil = np.zeros(12000); x = np.concatenate([y0, v/U, sil, y1, d1*g1])/pk*.85
    W = wave.open("../out/acid_voice_rack_then_circuit.wav", "wb"); W.setnchannels(1); W.setsampwidth(2); W.setframerate(48000); W.writeframes((x*32767).astype("<i2").tobytes()); W.close()
    np.savez_compressed("voice_full.npz", y0=y0, y1=y1, v=v, d1=d1, o=o, U=U); json.dump(dict(U=U, clean=b0, dist=b1), open("voice_full.json", "w"))
