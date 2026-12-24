# Pictures of rack.html while it plays, in headless Chrome, all at the same time (at most 4 per call, to leave the computer some air).
# Usage: bash tools/rack_shot.sh acid:lead:1536x730 wave:pad:1536x730 ...   (style:view:size, size = inside of the browser window)
# Extra page code before the picture: JS='ui.padVoc("wide")' bash tools/rack_shot.sh ...     Pictures: /tmp/synth_tools/shot_STYLE_VIEW_SIZE.png     GPU=--enable-gpu: draws with the graphics card
S=/tmp/synth_tools; mkdir -p $S; PORT=${PORT:-8761}; T=/mnt/c/Users/pc/AppData/Local/Temp/synthshot$PORT; mkdir -p $T
cat > $S/shot$PORT.mjs <<'N'
import http from 'node:http';http.createServer((q,r)=>{if(q.url==='/slow')setTimeout(()=>{r.writeHead(204);r.end()},7500);else{console.log(decodeURIComponent(q.url.slice(5)));r.writeHead(204);r.end()}}).listen(+process.argv[2],'127.0.0.1');
N
node $S/shot$PORT.mjs $PORT & PID=$!; sleep .5; W="C:\\Users\\pc\\AppData\\Local\\Temp\\synthshot$PORT"; J=
for a in "$@"; do IFS=: read -r st vw sz <<< "$a"; n=shot_${st}_${vw}_$sz
JS="$JS" python3 - "$S/$n.html" $st $vw $PORT <<'P'
import sys,os
o,st,vw,port=sys.argv[1:];h=open('/home/nizar/Desktop/synth/rack.html').read()
a='''<script>window.zE=[];window.onerror=(m,s,l)=>{zE.push(m+" line "+l);if(zE.length<4)new Image().src="http://localhost:'''+port+'''/log/"+encodeURIComponent("ERROR "+m+" line "+l)};window.onunhandledrejection=e=>zE.push(String(e.reason));</script>'''
t='''<script>(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));let gap=0,lt=performance.now(),st=[];const mc=new MessageChannel();mc.port1.onmessage=()=>{const n=performance.now();if(window.zM){gap=Math.max(gap,n-lt);st.push(n-lt)}lt=n;setTimeout(()=>mc.port2.postMessage(0),4)};mc.port2.postMessage(0);if("%s"!=="idle"){await start();style("%s")}show("%s");%s;await W(1200);window.zM=1;await W(4000);window.zM=0;let n=0;const t0=performance.now();await new Promise(r=>{const f=()=>performance.now()-t0<1000?(n++,requestAnimationFrame(f)):r();f()});
const D=document.documentElement,o=[...document.querySelectorAll('.view:not([hidden]) *,#top *,#rail *,#seq *,#live *')].filter(e=>e.children.length===0&&e.scrollWidth>e.clientWidth+1&&e.clientWidth>0&&getComputedStyle(e).display!=='inline'&&!/OPTION|CANVAS|INPUT/.test(e.tagName)).map(e=>(e.id||e.className||e.tagName)+':'+e.textContent.slice(0,18));
new Image().src='http://localhost:%s/log/'+encodeURIComponent('%s %s inside '+innerWidth+'x'+innerHeight+', page '+D.scrollWidth+'x'+D.scrollHeight+', '+n+' pictures per second, '+drawMs.toFixed(1)+' ms of drawing each, longest time the page was busy '+gap.toFixed(0)+' ms, errors '+JSON.stringify(zE)+(o.length?', text too long: '+JSON.stringify(o):''))})()</script><img src="http://localhost:%s/slow" style="position:fixed" width=1 height=1 alt="">'''%(st,st,vw,os.environ.get('JS',''),port,st,vw,port)
open(o,'w').write(h.replace('<script type="text/plain"',a+'<script type="text/plain"',1).replace('</body>',t+'</body>'))
P
( cd $T; timeout 40 "/mnt/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new ${GPU:---disable-gpu} --mute-audio --hide-scrollbars --disable-features=LocalNetworkAccessChecks,PrivateNetworkAccessChecks,BlockInsecurePrivateNetworkRequests --autoplay-policy=no-user-gesture-required --force-device-scale-factor=${SCALE:-1.25} --user-data-dir="$W\\$n" --window-size=${sz/x/,} --screenshot="$W\\$n.png" "file://wsl.localhost/kali-linux$S/$n.html" >/dev/null 2>&1; cp $n.png $S/ ) & J="$J $!"; done
wait $J; kill $PID; cd /; rm -rf $T $S/shot_*.html
