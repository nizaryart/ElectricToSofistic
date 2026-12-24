import re,sys,base64,numpy as np
from scipy import signal
from scipy.io import wavfile
S="/tmp/synth_tools/mix/"; tag=sys.argv[1]
def kw(x,fs):   # ITU-R BS.1770 K-weighting (coefficients for 48 kHz)
    x=signal.lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0)
    return signal.lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],x,axis=0)
def lufs(x,fs):
    y=kw(x,fs); n=int(.4*fs); h=int(.1*fs); p=np.array([np.mean(y[i:i+n]**2,axis=0).sum() for i in range(0,len(y)-n,h)]); l=-.691+10*np.log10(p+1e-12)
    g=p[l>-70]; 
    if not len(g): return -99
    r=-.691+10*np.log10(g.mean())-10; return -.691+10*np.log10(p[(l>-70)&(l>r)].mean())
B=[31,63,125,250,500,1000,2000,4000,8000,16000]; out={}
for m in re.finditer(r'WAV (\w+) (\w+) (\d+) ([A-Za-z0-9+/=]+)',open(S+tag+".dom").read()):
    s,k,fs=m[1],m[2],int(m[3]); x=np.frombuffer(base64.b64decode(m[4]),dtype=np.int16).reshape(-1,2)/8192.; out.setdefault(s,{})[k]=x
    if k=="mix": wavfile.write(f"{S}{tag}_{s}.wav",fs,(np.clip(x,-1,1)*32767).astype(np.int16))
for s,d in out.items():
    print(f"\n{s}   (fs {fs})   band levels in dB, whole octaves around "+" ".join(f"{b:>5}" for b in B))
    for k,x in d.items():
        f,p=signal.welch(x.mean(1),fs,nperseg=16384); b=[10*np.log10(p[(f>=c/2**.5)&(f<c*2**.5)].sum()*(f[1])+1e-12) for c in B]
        pk=np.abs(signal.resample_poly(x,4,1,axis=0)).max(); m,sd=(x[:,0]+x[:,1])/2,(x[:,0]-x[:,1])/2
        print(f"{k:6} {lufs(x,fs):6.1f} LUFS  true peak {20*np.log10(pk+1e-9):5.1f} dB  crest {20*np.log10(pk/np.sqrt((x**2).mean()+1e-12)+1e-9):4.1f}  side/mid {10*np.log10((sd**2).mean()/((m**2).mean()+1e-12)+1e-9):5.0f}  | "+" ".join(f"{v:5.0f}" for v in b))
