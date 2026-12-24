# Another page: RACK=/path/to/page.html
# Usage: bash tools/rack_record.sh TAG  -> records 8 s per style from the real rack, stems + output, two styles at a time
if [ -z "$2" ]; then bash "$0" "$1" acid,wave 8741 & bash "$0" "$1" house,techno 8742 & wait; exit; fi
S=/tmp/synth_tools; TOOLS=/home/nizar/Desktop/synth/tools; mkdir -p $S/mix; T=/mnt/c/Users/pc/AppData/Local/Temp/synthtest$3; mkdir -p $T
python3 - $S/rt$3.html $2 $3 <<'E'
import sys
import os;h=open(os.environ.get('RACK','/home/nizar/Desktop/synth/rack.html')).read()
a='''<script>window.zE=[];window.onerror=(m,s,l)=>{zE.push(m+" line "+l)};window.onunhandledrejection=e=>zE.push(String(e.reason));
const zC=AudioNode.prototype.connect;AudioNode.prototype.connect=function(d,...r){if(d instanceof AudioDestinationNode)window.zOut=this;return zC.call(this,d,...r)};</script>'''
t='''<script>(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));
const PR=document.createElement("pre");PR.id="st";document.body.append(PR);let zS="starting";setInterval(()=>PR.textContent=JSON.stringify([zS,zE]),300);
await start();stop();await W(300);
await ctx.audioWorklet.addModule('data:text/javascript,'+encodeURIComponent(`registerProcessor('cap',class extends AudioWorkletProcessor{process(i){const x=i[0];if(x.length){this.port.postMessage([x[0].slice(),(x[1]||x[0]).slice()])}else this.port.postMessage([new Float32Array(128),new Float32Array(128)]);return true}})`));
const taps={kick:strip.kick.out,snare:strip.snare.out,clap:strip.clap.out,hat:strip.hat.out,drum:bus.drum,bass:bus.bass,lead:bus.lead,pad:bus.pad,rev:bus.rev};taps.mix=zOut;
const cap={},on={};for(const k in taps){const n=new AudioWorkletNode(ctx,'cap',{numberOfOutputs:0,channelCount:2,channelCountMode:'explicit'});cap[k]=[];n.port.onmessage=e=>{if(on.v)cap[k].push(e.data)};zC.call(taps[k],n)}
for(const s of'STYLES'.split(',')){zS=s;style(s);for(const k in cap)cap[k]=[];await start();on.v=1;await W(8300);on.v=0;stop();await W(900);
 for(const k in cap){const N=cap[k].length*128,b=new Int16Array(2*N);cap[k].forEach((c,i)=>{for(let j=0;j<128;j++){b[2*(i*128+j)]=Math.max(-32768,Math.min(32767,c[0][j]*8192));b[2*(i*128+j)+1]=Math.max(-32768,Math.min(32767,c[1][j]*8192))}});
  const u=new Uint8Array(b.buffer);let z='';for(let i=0;i<u.length;i+=32768)z+=String.fromCharCode(...u.subarray(i,i+32768));const p=document.createElement('pre');p.className='wav';p.textContent='WAV '+s+' '+k+' '+ctx.sampleRate+' '+btoa(z);document.body.append(p)}}
zS="done"})()</script><img src="http://localhost:8731/slow" width=1 height=1 alt="">'''
t=t.replace('STYLES',sys.argv[2]).replace('8731',sys.argv[3])
open(sys.argv[1],'w').write(h.replace('<script type="text/plain"',a+'<script type="text/plain"',1).replace('</body>',t+'</body>'))
E
sed "s/6000)/27000)/;s/8731/$3/" $TOOLS/hold_server.mjs > $S/srv$3.mjs; node $S/srv$3.mjs $S/rt$3.html & PID=$!; sleep 1; cd $T
timeout 100 "/mnt/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --mute-audio --disable-features=LocalNetworkAccessChecks,PrivateNetworkAccessChecks,BlockInsecurePrivateNetworkRequests --autoplay-policy=no-user-gesture-required --user-data-dir='C:\Users\pc\AppData\Local\Temp\synthtest'$3'\p1' --dump-dom "file://wsl.localhost/kali-linux$S/rt$3.html" 2>/dev/null > $S/mix/$1$3.dom
kill $PID; cd /; rm -rf $T $S/rt$3.html; grep -aoE '<pre id="st">[^/]*' $S/mix/$1$3.dom
cd $S/mix && uv run --no-project --with numpy --with scipy python $TOOLS/mix_measure.py $1$3
