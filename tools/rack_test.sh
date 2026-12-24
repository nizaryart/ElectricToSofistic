# Opens rack.html in headless Chrome from its real file path and prints errors and results, two parts at a time:
# sound (every style and pad sound, levels) chords (chord buttons, notes, linked chords) lfo (tremolo speed and depth) rate (speed of the arpeggio) and ui (mouse, keyboard, graphs).
# One part only: PART=lfo PORT=8753 bash tools/rack_test.sh [shot]
# Another page: RACK=/path/page.html      Without the graphics card (slow computer): GPU=--disable-gpu
# Usage: bash tools/rack_test.sh [shot]   (shot: also saves /tmp/synth_tools/rack.png)
if [ -z "$PART" ]; then one(){ PART=$1 PORT=$2 bash "$0" $3; }; (one sound 8751; one lfo 8753) & (one chords 8752; one rate 8754) & wait; one ui 8755 "$1"; exit; fi   # never three at once: the laptop cannot follow (audio clock 82 %)
S=/tmp/synth_tools; TOOLS=/home/nizar/Desktop/synth/tools; mkdir -p $S/mix; T=/mnt/c/Users/pc/AppData/Local/Temp/synthtest$PART; mkdir -p $T
python3 - $S/rt$PART.html $PART $PORT <<'E'
import sys,os
h=open(os.environ.get('RACK','/home/nizar/Desktop/synth/rack.html')).read()
a='<script>window.zE=[];window.onerror=(m,s,l)=>{zE.push(m+" line "+l)};window.onunhandledrejection=e=>zE.push(String(e.reason));</script>'
t='''<script>(async()=>{let LK;const W=ms=>new Promise(r=>setTimeout(r,ms)),R={};
window.zS="starting";const PR=document.createElement("pre");PR.id="st";document.body.append(PR);setInterval(()=>PR.textContent=JSON.stringify([zS,zE,ctx&&ctx.state,Object.keys(voice)]),300);await start();zS="started";const mk=n=>{const a=ctx.createAnalyser();a.fftSize=32768;a.smoothingTimeConstant=0;n.connect(a);return a},A={lead:mk(bus.lead),bass:mk(bus.bass),drum:mk(bus.drum),pad:mk(bus.pad),mix:mk(bus.pk)};
const lev=a=>{const b=new Float32Array(32768);a.getFloatTimeDomainData(b);return Math.max(...b.map(Math.abs)).toFixed(2)+'/'+Math.sqrt(b.reduce((x,y)=>x+y*y,0)/32768).toFixed(3)};
const cen=a=>{const b=new Float32Array(a.frequencyBinCount);a.getFloatFrequencyData(b);let n=0,d=0;b.forEach((v,i)=>{const p=10**(v/10);n+=p*i;d+=p});return Math.round(n/d*ctx.sampleRate/32768)};
if('PART'==='sound'){
for(const s in STYLE){style(s);await W(1500);R[s]=Object.fromEntries(Object.entries(A).map(([k,a])=>[k,lev(a)]))}
style('acid');for(const c of[80,400,2500]){ui.bassCut(c);await W(900);R['bass centroid cut '+c]=cen(A.bass)}
ui.bassCut(260);$('pll').click();await W(700);R.off=$('rdBass').textContent;$('pll').click();stop();await W(200);await start();await W(1800);
const PT={};style('wave');for(const v of Object.keys(PADS)){ui.padSound(v);await W(1100);PT[v]=lev(A.pad)+' '+cen(A.pad)+' Hz'}
ui.padSound('strings');ui.padEnv(0);ui.padLCut(0);for(const c of[200,3000]){ui.padCut(c);await W(900);PT['cutoff '+c]=cen(A.pad)+' Hz'}
for(const v of['close','open','wide','smooth']){ui.padVoc(v);await W(500);PT[v]=$('rdPad').textContent.split('←')[0]}ui.chord('sus4');await W(500);PT.sus4=$('rdPad').textContent;
document.querySelector('[data-m=pad]').click();await W(1200);PT.muted=lev(A.pad);document.querySelector('[data-m=pad]').click();ui.padRel(.05);ui.padHall(0);cells.pad.forEach((b,i)=>{pat.pad[i]=0;b.draw()});await W(1800);PT['all steps empty']=lev(A.pad);R.pad=PT;

}else if('PART'==='rate'){
const rec={lead:[],bass:[]};for(const k in rec){const po=voice[k].node.port,f=po.postMessage.bind(po);po.postMessage=m=>{if(m.n)rec[k].push({...m.n,b:bar,s:step});f(m)}}
const RT={};style('acid');ui.bpm(180);ui.swing(.3);for(const k of['lead','bass'])pat[k]=pat[k].map(()=>1);pat.lead[0]=2;pat.leadSl.fill(0);
const bars=60/180*4;for(const v of[16,2,6,12,24,32]){stop();await W(150);rec.lead=[];rec.bass=[];ui.leadRate(v);await start();const ck=[performance.now(),ctx.currentTime];await W(2750);const cs=(ctx.currentTime-ck[1])/(performance.now()-ck[0])*1000;const B=rec.bass.map(e=>e.t),t0=B[0],L=rec.lead.map(e=>e.t-t0).filter(t=>t<2*bars-1e-4),off=v%3&&v>2?Math.max(...L.filter((t,i)=>v<=16||i%2===0).map(t=>Math.min(...B.map(b=>Math.abs(b-t0-t))))):Math.max(...L.map((t,i)=>Math.abs(t-i*bars/v)));
 RT[v+' per bar']=L.length+' notes in 2 bars, largest timing error '+(off*1000).toFixed(3)+' ms, shortest gap '+(Math.min(...L.slice(1).map((t,i)=>t-L[i]))*1000).toFixed(1)+' ms, audio clock '+(100*cs).toFixed(0)+' % of real time, bass '+B.filter(t=>t-t0<2*bars-1e-4).length+', accents at '+rec.lead.slice(0,L.length).map((e,i)=>e.acc?i:-1).filter(i=>i>=0).join(' ')+', lit '+cells.lead.filter(b=>b.classList.contains('now')).length+'+'+cells.bass.filter(b=>b.classList.contains('now')).length}
const spd=()=>{const t=rec.lead.slice(-9).map(e=>e.t);return((t.length-1)/(t.at(-1)-t[0])).toFixed(3)},kn=()=>$('k_leadRate').parentElement.querySelector('output').textContent+', '+$('lock_lead').textContent;
const kb=$('k_leadRate'),mv=v=>{kb.value=v;kb.oninput()};ui.leadRate(16);await W(300);const k0=kb.value;$('lock_lead').click();RT['lock off: knob does not move']=(k0===kb.value)+', '+kn();rec.lead=[];await W(1200);RT['  measured (12)']=spd();
mv(700);await W(1300);RT['between 1/8T and 1/16']=spd()+' | '+kn();ui.bpm(90);await W(1300);RT['tempo halved']=spd()+' | '+kn();const seen=[];for(let v=0;v<=1000;v+=20){mv(v);seen.push(P.leadRate)}RT['free: different values while sliding']=new Set(seen).size;
mv(700);$('lock_lead').click();RT['lock on: goes to the nearest mark']=kn();const s2=[];for(let v=0;v<=1000;v+=20){mv(v);s2.push(P.leadRate)}RT['locked: values while sliding']=[...new Set(s2)].join(' ');$('keys_lead');document.querySelectorAll('.marks button')[3].click();RT['click on the mark 1/8']=kn();$('lock_lead').click();mv(620);
RT.sound=lev(A.lead);R.rate=RT;
}else if('PART'==='ui'){
// the mouse and the keyboard on every kind of control
Element.prototype.setPointerCapture=()=>{};const U1={},ev=(el,t,x,y,o={})=>el.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,pointerId:1,button:0,buttons:1,clientX:x,clientY:y,...o})),
 drag=(el,fx,fy,dx,dy,o)=>{const b=el.getBoundingClientRect(),x=b.left+b.width*fx,y=b.top+b.height*fy;ev(el,'pointerdown',x,y,o);for(let i=1;i<=5;i++)ev(el,'pointermove',x+dx*i/5,y+dy*i/5,o);ev(el,'pointerup',x+dx,y+dy,o)},key=(c,k,t=document.body)=>t.dispatchEvent(new KeyboardEvent('keydown',{code:c,key:k||c,bubbles:true,cancelable:true})),q=(k,v)=>{U1[k]=v};
style('acid');show('lead');await W(300);const K=k=>$('k_'+k).parentElement,D=c=>shows.find(c).parentNode;let a=P.leadCut;drag(K('leadCut'),.5,.5,0,-85);q('knob up 85 px: cutoff',a.toFixed(0)+' to '+P.leadCut.toFixed(0)+' Hz');a=P.leadCut;drag(K('leadCut'),.5,.5,0,-85,{shiftKey:true});q('same with Shift',a.toFixed(0)+' to '+P.leadCut.toFixed(0)+' Hz');
K('leadCut').dispatchEvent(new MouseEvent('dblclick',{bubbles:true}));q('double-click: back to 1100',P.leadCut);K('leadRes').dispatchEvent(new WheelEvent('wheel',{deltaY:-100,cancelable:true}));q('wheel on resonance .35',P.leadRes.toFixed(3));$('k_leadRes').focus();key('ArrowLeft','ArrowLeft',$('k_leadRes'));q('left arrow',P.leadRes.toFixed(3));
const view=n=>[...$('v_'+n).querySelectorAll('.d.grab')];drag(view('lead')[0],.3,.8,view('lead')[0].clientWidth*.4,-40);q('filter curve dragged to 70 %: cutoff, resonance',P.leadCut.toFixed(0)+' Hz (2520 expected), '+P.leadRes.toFixed(2));drag(view('lead')[1],.27,.8,60,0);q('envelope point: decay .18 to',P.leadDec.toFixed(2)+', attack '+P.leadAtk);
key('KeyP');q('key P: view',cur+', hidden others '+[...document.querySelectorAll('.view')].filter(v=>v.hidden).length);await W(200);const g=view('pad');a=[P.padFd,P.padFs,P.padAtk,P.padRel].map(x=>x.toFixed(2)).join(' ');drag(g[1],adsr('F').D,.5,10,-10);drag(g[2],adsr('V').A,.1,-15,0);drag(g[2],adsr('V').R,.95,-20,0);q('pad: filter decay, sustain, attack, release',a+' to '+[P.padFd,P.padFs,P.padAtk,P.padRel].map(x=>x.toFixed(2)).join(' '));
key('KeyM');await W(200);const f=$('mx_pad').querySelector('.fd'),tr=f.querySelector('.tr').getBoundingClientRect();ev(f,'pointerdown',tr.left,tr.top+tr.height*.25);ev(f,'pointerup',0,0);q('mixer fader at 75 %: pad volume',P.padVol.toFixed(3)+', left slider '+(+document.querySelector('.rc.pad .bar input').value).toFixed(0)+'/1000, knob '+document.querySelector('#v_pad .r1 .mod:last-child output').textContent);
const c=cells.snare;ev(c[2],'pointerdown',0,0);for(const i of[3,4,5])ev(c[i],'pointerenter',0,0,{bubbles:false});ev(window,'pointerup',0,0);ev(c[6],'pointerenter',0,0,{bubbles:false});q('steps painted 3 to 6',pat.snare.join(''));c[3].dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true}));q('right-click clears step 4',pat.snare.join(''));c[0].click();q('keyboard on step 1',pat.snare.join(''));
mbtn.kick[0].click();q('mute kick: all its buttons',mbtn.kick.map(b=>b.getAttribute('aria-pressed')).join());mbtn.kick[1].click();mbtn.lead[1].click();await W(1500);q('lead muted in the mixer',lev(A.lead));mbtn.lead[0].click();
key('Digit4');await W(700);q('key 4: pad chord',$('rdPad').textContent.split('←')[0]);key('Digit0');key('Space',' ');q('space',$('play').textContent);key('Space',' ');await W(300);q('space again',$('play').textContent);$('help').click();key('Space',' ');q('help open, space does not stop',$('dlg').open+' '+$('play').textContent);$('dlg').close();
for(const v of['lead','bass','pad','drum','mix','rf']){show(v);await W(350)}q('graphs with an error',shows.filter(c=>c.bad).length+' of '+shows.length);q('drawing',drawMs.toFixed(1)+' ms per picture');q('live messages',JSON.stringify(Object.keys(live.pad)));R.ui=U1;
}else if('PART'==='lfo'){
style('wave');for(const k in cells)if(!/pad/.test(k)){pat[k]=pat[k].map(()=>0)}stop();await W(300);await start();ui.padEns(0);ui.padHall(0);ui.padRev(0);ui.padDuck(0);await W(2500);
await ctx.audioWorklet.addModule('data:text/javascript,'+encodeURIComponent(`registerProcessor('cap',class extends AudioWorkletProcessor{process(i){this.port.postMessage([currentTime,i[0].length?i[0][0].slice():new Float32Array(128)]);return true}})`));
const cn=new AudioWorkletNode(ctx,'cap',{numberOfOutputs:0});let cb=[];cn.port.onmessage=e=>cb.push(e.data);bus.pad.connect(cn);
const count=async ms=>{cb=[];await W(ms);const c=cb,v=c.map(([t,x])=>[t,Math.sqrt(x.reduce((a,b)=>a+b*b,0)/128)]),up=[];let on=true;for(const[t,x]of v){if(!on&&x>1e-3){on=true;up.push(t)}else if(on&&x<2e-5)on=false}
 return((up.length-1)/(up.at(-1)-up[0])).toFixed(2)+' per second ('+up.length+' starts), lowest '+Math.min(...v.map(x=>x[1])).toExponential(0)+', highest '+Math.max(...v.map(x=>x[1])).toFixed(2)+', blocks lost '+c.filter((x,i)=>i&&x[0]-c[i-1][0]>200/ctx.sampleRate).length};
const T={};ui.padLShape(3);ui.padLVol(1);ui.padRate(3);await W(300);T['free, 3 Hz']=await count(2600);ui.padRate(7);T['free, 7 Hz']=await count(2200);ui.bpm(150);T['7 Hz after changing the tempo to 150']=await count(2200);
ui.padLSync(8);ui.bpm(120);await W(300);T['1/8 at 120 BPM (4 expected)']=await count(3000);T['speed knob greyed']=$('k_padRate').disabled;const la=[];for(let i=0;i<20;i++){la.push(+$('lamp_pad').style.opacity);await W(40)}T.lamp=Math.min(...la).toFixed(2)+' to '+Math.max(...la).toFixed(2);
pat.lead=pat.lead.map(()=>1);ui.leadLVol(1);ui.leadLCut(3);ui.leadLPit(50);ui.bassLCut(4);await W(900);T['lead with all three']=lev(A.lead);R.lfo=T;

}else{
const PT={};style('wave');
ui.chord('auto');const PK2=()=>$('rdPad').textContent.split('←')[0].trim()+' | lit '+[...$('keys_pad').children[1].querySelectorAll('[aria-pressed=true]')].map(b=>b.textContent).join(' ')+' | chosen '+[...$('keys_pad').children[0].querySelectorAll('[aria-pressed=true]')].map(b=>b.textContent).join(' ');
const key=(c,n)=>$('keys_pad').children[c].querySelectorAll('button')[n].click(),KB=c=>dispatchEvent(new KeyboardEvent('keydown',{code:c}));ui.padExt('none');await W(400);PT['key A minor, chords']=[...$('keys_pad').children[0].querySelectorAll('button')].map(b=>b.textContent).join(' ');
key(0,3);await W(450);PT['click Dm']=PK2();key(1,4);await W(450);PT['add E']=PK2();key(1,5);await W(450);PT['remove F']=PK2();KB('Digit7');await W(450);PT['keyboard 7']=PK2();ui.root(2);await W(450);PT['key D']=PK2();ui.scale('maj');await W(450);PT['D major']=PK2();
for(const n of[...$('keys_pad').children[1].querySelectorAll('button')])n.click();await W(450);PT['all notes toggled']=PK2()+' '+lev(A.pad);KB('Digit0');await W(2400);PT.auto=PK2();
const pcs=()=>{const h=k=>[...new Set(hist[k].slice(-9).map(e=>NAMES[e.m%12]))].sort().join(' ');return 'lead '+h('lead')+' | bass '+h('bass')+' | pad '+$('rdPad').textContent.split('←')[0].trim()+' | '+$('chordNow').textContent};
ui.root(9);ui.scale('min');ui.prog('static');cells.lead.forEach((b,i)=>pat.lead[i]=1);LK={};LK.start=[link.lead,link.pad,$('keys_lead').hidden].join();key(0,3);await W(2600);LK['pad off, click Dm: only the pad']=pcs();$('link_pad').click();await W(2600);LK['pad on: joins the others']=pcs();
key(0,3);await W(2600);LK['pad on, click Dm: everybody']=pcs();$('link_lead').click();$('keys_lead').children[0].querySelectorAll('button')[4].click();await W(2600);LK['lead off, click Em: lead alone']=pcs()+' hidden '+$('keys_lead').hidden;
$('keys_lead').children[1].querySelectorAll('button')[0].click();await W(2600);LK['lead adds A']=pcs();$('link_pad').click();await W(2600);LK['pad off again: others back to the progression']=pcs();$('link_lead').click();await W(2600);LK['lead on again']=pcs();R.link=LK;KB('Digit0');ui.root(9);ui.scale('min');
R.pad=PT;
}
const p=document.createElement('pre');p.id='res';p.textContent=JSON.stringify({E:zE,url:location.href,R,bass:$('rdBass').textContent},null,1);document.body.append(p)})()</script><img src="http://localhost:8731/slow" width=1 height=1 alt="">'''
t=t.replace('PART',sys.argv[2]).replace('8731',sys.argv[3])
open(sys.argv[1],'w').write(h.replace('<script>',a+'<script>',1).replace('</body>',t+'</body>'))
E
H=32000; [ $PART = lfo ] && H=21000; [ $PART = rate ] && H=27000; [ $PART = ui ] && H=13000
sed "s/6000)/$H)/;s/8731/$PORT/" $TOOLS/hold_server.mjs > $S/srv$PART.mjs; node $S/srv$PART.mjs $S/rt$PART.html & PID=$!; sleep 1; cd $T
C="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"; W='C:\Users\pc\AppData\Local\Temp\synthtest'$PART; U="file://wsl.localhost/kali-linux$S/rt$PART.html"
F="--headless=new ${GPU:---enable-gpu} --mute-audio --disable-features=LocalNetworkAccessChecks,PrivateNetworkAccessChecks,BlockInsecurePrivateNetworkRequests --autoplay-policy=no-user-gesture-required"
timeout 50 "$C" $F --user-data-dir="$W\\p1" --dump-dom "$U" 2>/dev/null > $S/dom$PART.html &
[ -n "$1" ] && { timeout 50 "$C" $F --user-data-dir="$W\\p2" --window-size=1200,2900 --screenshot="$W\\s.png" "$U" >/dev/null 2>&1; cp s.png $S/rack.png; } &
wait %2 %3 2>/dev/null
kill $PID; cd /; rm -rf $T $S/rt$PART.html
grep -aoE '<pre id="st">[^/]*' $S/dom$PART.html; sed -n '/<pre id="res">/,/<\/pre>/p' $S/dom$PART.html
