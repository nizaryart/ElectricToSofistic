# Opens rack.html in headless Chrome from its real file path, plays every style, prints levels and errors.
# Usage: bash tools/rack_test.sh [shot]   (shot: also saves /tmp/synth_tools/rack.png)
S=/tmp/synth_tools; TOOLS=/home/nizar/Desktop/synth/tools; mkdir -p $S/mix; T=/mnt/c/Users/pc/AppData/Local/Temp/synthtest; mkdir -p $T
python3 - $S/rt.html <<'E'
import sys
h=open('/home/nizar/Desktop/synth/rack.html').read()
a='<script>window.zE=[];window.onerror=(m,s,l)=>{zE.push(m+" line "+l)};window.onunhandledrejection=e=>zE.push(String(e.reason));</script>'
t='''<script>(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),R={};
window.zS="starting";const PR=document.createElement("pre");PR.id="st";document.body.append(PR);setInterval(()=>PR.textContent=JSON.stringify([zS,zE,ctx&&ctx.state,Object.keys(voice)]),300);await start();zS="started";const mk=n=>{const a=ctx.createAnalyser();a.fftSize=32768;a.smoothingTimeConstant=0;n.connect(a);return a},A={lead:mk(bus.lead),bass:mk(bus.bass),drum:mk(bus.drum),mix:mk(bus.pk)};
const lev=a=>{const b=new Float32Array(32768);a.getFloatTimeDomainData(b);return Math.max(...b.map(Math.abs)).toFixed(2)+'/'+Math.sqrt(b.reduce((x,y)=>x+y*y,0)/32768).toFixed(3)};
const cen=a=>{const b=new Float32Array(a.frequencyBinCount);a.getFloatFrequencyData(b);let n=0,d=0;b.forEach((v,i)=>{const p=10**(v/10);n+=p*i;d+=p});return Math.round(n/d*ctx.sampleRate/32768)};
for(const s in STYLE){style(s);await W(1500);R[s]=Object.fromEntries(Object.entries(A).map(([k,a])=>[k,lev(a)]))}
style('acid');for(const c of[80,400,2500]){ui.bassCut(c);await W(900);R['bass centroid cut '+c]=cen(A.bass)}
ui.bassCut(260);$('pll').click();await W(700);R.off=$('rdBass').textContent;$('pll').click();stop();await W(200);await start();await W(1800);
const p=document.createElement('pre');p.id='res';p.textContent=JSON.stringify({E:zE,url:location.href,R,bass:$('rdBass').textContent},null,1);document.body.append(p)})()</script><img src="http://localhost:8731/slow" width=1 height=1 alt="">'''
open(sys.argv[1],'w').write(h.replace('<script>',a+'<script>',1).replace('</body>',t+'</body>'))
E
sed 's/6000)/17000)/' $TOOLS/hold_server.mjs > $S/srv2.mjs; node $S/srv2.mjs $S/rt.html & PID=$!; sleep 1; cd $T
C="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"; W='C:\Users\pc\AppData\Local\Temp\synthtest'; U="file://wsl.localhost/kali-linux$S/rt.html"
F="--headless=new --disable-gpu --mute-audio --disable-features=LocalNetworkAccessChecks,PrivateNetworkAccessChecks,BlockInsecurePrivateNetworkRequests --autoplay-policy=no-user-gesture-required"
timeout 80 "$C" $F --user-data-dir="$W\\p1" --dump-dom "$U" 2>/dev/null > /tmp/synth_tools/dom.html
[ -n "$1" ] && { timeout 80 "$C" $F --user-data-dir="$W\\p2" --window-size=1200,1700 --screenshot="$W\\s.png" "$U" >/dev/null 2>&1; cp s.png $S/rack.png; }
kill $PID; cd /; rm -rf $T $S/rt.html
grep -aoE '<pre id="st">[^/]*' $S/dom.html; sed -n '/<pre id="res">/,/<\/pre>/p' $S/dom.html
