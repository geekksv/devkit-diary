#pragma once
// One page, two roles. On your phone you tap "Set up this phone", grant camera + sound once, and
// leave it in front; it then does what the dashboard asks and streams its camera when asked. On a
// laptop you pick "Control", see your phones, and flip the switches. The board passes small
// messages; the camera goes phone-to-dashboard directly and never touches the board.

static const char REMOTE_PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Phone Remote</title>
<style>
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
[hidden]{display:none!important}
:root{--bg:#0b0e14;--card:#141925;--card2:#1b2130;--line:#283040;--ink:#eef1f7;--mute:#8a93a6;--faint:#5b6477;
 --acc:#6366f1;--acc2:#818cf8;--acc-ink:#fff;--ok:#22c55e;--bad:#f87171;--warn:#f59e0b;color-scheme:dark}
body{background:radial-gradient(1200px 600px at 50% -10%,#161c2b,var(--bg));color:var(--ink);min-height:100vh;
 font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Inter,system-ui,sans-serif;
 padding:max(16px,env(safe-area-inset-top)) 16px 40px;-webkit-font-smoothing:antialiased}
.wrap{max-width:720px;margin:0 auto}
header{display:flex;align-items:center;gap:13px;margin:4px 0 20px}
.mark{width:42px;height:42px;border-radius:13px;background:linear-gradient(135deg,var(--acc),var(--acc2));display:grid;place-items:center;flex:none;box-shadow:0 6px 18px rgba(99,102,241,.35)}
svg.i{width:22px;height:22px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.mark svg{stroke:#fff}
h1{font-size:21px;font-weight:700;letter-spacing:-.01em}.sub{color:var(--mute);font-size:13px}
.grow{flex:1;min-width:0}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;margin-bottom:14px}
h2{font-size:12px;font-weight:700;margin-bottom:13px;color:var(--mute);text-transform:uppercase;letter-spacing:.09em}
button{font:inherit;font-weight:600;padding:12px 18px;border-radius:12px;border:0;background:var(--acc);color:var(--acc-ink);cursor:pointer;transition:filter .12s,transform .05s}
button:active{transform:scale(.98)}button:disabled{opacity:.45;cursor:default}
button.big{width:100%;padding:17px;font-size:16px;margin-bottom:10px}
button.ghost{background:var(--card2);color:var(--ink);border:1px solid var(--line)}
button.bad{background:transparent;color:var(--bad);border:1px solid var(--line);padding:6px 12px;font-size:12px}
input{width:100%;font:inherit;padding:12px 14px;border-radius:12px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
.row{display:flex;gap:10px;align-items:center}.row>*{min-width:0}
.steps{list-style:none;font-size:14px;margin-top:4px}.steps li{display:flex;gap:11px;align-items:center;padding:8px 0}
.steps .b{width:22px;height:22px;border-radius:50%;background:var(--card2);display:grid;place-items:center;font-size:13px;flex:none;color:var(--mute)}
.steps .b.ok{background:rgba(34,197,94,.18);color:var(--ok)}.steps .b.no{background:rgba(248,113,113,.14);color:var(--bad)}
.note{color:var(--mute);font-size:13px;margin-top:10px}.note b{color:var(--ink)}
.pill{display:inline-flex;align-items:center;gap:7px;padding:6px 12px;border-radius:999px;font-size:12.5px;font-weight:600}
.pill.ok{background:rgba(34,197,94,.14);color:var(--ok)}.pill.warn{background:rgba(245,158,11,.14);color:var(--warn)}
.pill .d{width:7px;height:7px;border-radius:50%;background:currentColor}
.banner{display:flex;align-items:center;gap:9px;background:linear-gradient(90deg,rgba(245,158,11,.16),rgba(245,158,11,.06));border:1px solid rgba(245,158,11,.3);color:var(--warn);padding:11px 15px;border-radius:14px;font-size:13px;font-weight:600;margin-bottom:14px}
.phone{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px;margin-bottom:14px}
.phone .top{display:flex;align-items:center;gap:11px;margin-bottom:14px}
.ava{width:38px;height:38px;border-radius:11px;background:var(--card2);display:grid;place-items:center;flex:none;color:var(--acc2)}
.pn{font-weight:700;font-size:16px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pm{color:var(--mute);font-size:12px;display:flex;align-items:center;gap:6px}
.dot{width:8px;height:8px;border-radius:50%;background:var(--faint);flex:none}.dot.on{background:var(--ok);box-shadow:0 0 0 3px rgba(34,197,94,.18)}
.ctrls{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:9px}
.ctrl{display:flex;align-items:center;gap:11px;padding:12px 14px;border-radius:13px;background:var(--card2);border:1px solid var(--line)}
.ctrl svg{width:19px;height:19px;color:var(--mute);flex:none}.ctrl.on svg{color:var(--acc2)}
.ctrl .lbl{flex:1;font-weight:600;font-size:14px}.ctrl.off-cap{opacity:.45}
.sw{width:42px;height:24px;border-radius:999px;background:var(--line);position:relative;flex:none;transition:background .15s;cursor:pointer;border:0;padding:0}
.sw::after{content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#fff;transition:left .15s}
.sw.on{background:var(--acc)}.sw.on::after{left:21px}
.vid{margin-top:13px;border-radius:14px;overflow:hidden;background:#000;position:relative;aspect-ratio:3/4}
.vid video{width:100%;height:100%;object-fit:cover;display:block}
.vid .tag{position:absolute;top:10px;left:10px;background:rgba(0,0,0,.55);color:#fff;font-size:11px;font-weight:700;padding:4px 9px;border-radius:999px;display:flex;align-items:center;gap:6px}
.vid .tag .d{width:7px;height:7px;border-radius:50%;background:var(--bad);animation:blink 1s infinite}
@keyframes blink{50%{opacity:.3}}
.vid .wait{position:absolute;inset:0;display:grid;place-items:center;color:var(--mute);font-size:13px}
.empty{color:var(--mute);text-align:center;padding:26px 10px}
.flash{position:fixed;inset:0;background:#fff;z-index:99}
.popup{position:fixed;inset:0;background:rgba(0,0,0,.65);display:grid;place-items:center;z-index:50;padding:24px}
.popup .box{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:26px;max-width:360px;text-align:center}
.popup p{font-size:18px;margin-bottom:20px;line-height:1.4}
.toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:var(--ink);color:var(--bg);padding:11px 18px;border-radius:12px;font-size:14px;font-weight:600;z-index:60}
a{color:var(--acc2)}
.selfcam{position:fixed;bottom:16px;right:16px;width:96px;border-radius:12px;overflow:hidden;border:2px solid var(--acc);z-index:40;background:#000}
.selfcam video{width:100%;display:block}
</style></head><body><div class="wrap">
<svg width="0" height="0" style="position:absolute">
<symbol id="i-phone" viewBox="0 0 24 24"><rect x="6" y="2" width="12" height="20" rx="3"/><path d="M11 18h2"/></symbol>
<symbol id="i-torch" viewBox="0 0 24 24"><path d="M9 2h6l-1 4H10zM10 6h4v3l-1 13h-2l-1-13z"/></symbol>
<symbol id="i-cam" viewBox="0 0 24 24"><path d="M15 10l5-3v10l-5-3zM3 7h12v10H3z"/></symbol>
<symbol id="i-mic" viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></symbol>
<symbol id="i-bell" viewBox="0 0 24 24"><path d="M6 9a6 6 0 0 1 12 0c0 5 2 6 2 6H4s2-1 2-6M10 20a2 2 0 0 0 4 0"/></symbol>
<symbol id="i-chat" viewBox="0 0 24 24"><path d="M4 5h16v11H9l-5 4z"/></symbol>
<symbol id="i-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.3 1.3M17.7 17.7L19 19M19 5l-1.3 1.3M6.3 17.7L5 19"/></symbol>
<symbol id="i-wifi" viewBox="0 0 24 24"><path d="M2 8a15 15 0 0 1 20 0M5 11.5a10 10 0 0 1 14 0M8.5 15a5 5 0 0 1 7 0"/><circle cx="12" cy="18.5" r=".6" fill="currentColor"/></symbol></svg>

<header><div class="mark"><svg class="i"><use href="#i-phone"/></svg></div>
 <div class="grow"><h1>Phone Remote</h1><div class="sub" id="sub">Control your own phone from here</div></div></header>

<div id="pick">
 <div class="card"><h2>What is this device?</h2>
  <button class="big" id="beTarget"><svg class="i" style="vertical-align:-5px"><use href="#i-phone"/></svg>&nbsp; This is my phone &mdash; set it up</button>
  <button class="big ghost" id="beControl">Control a phone from here</button>
  <p class="note">Set up the phone you want to control, then open this same page on a laptop or
  another phone and flip the switches.</p></div>
</div>

<div id="target" hidden>
 <div class="banner"><svg class="i" style="width:16px;height:16px"><use href="#i-phone"/></svg>
  <span>This phone can be controlled while this page is open.</span></div>
 <div class="card" id="setupCard"><h2>Set up this phone</h2>
  <div class="row" style="margin-bottom:14px"><input id="myName" maxlength="24" placeholder="Name this phone"><button id="grant">Grant &amp; start</button></div>
  <ol class="steps">
   <li><span class="b" id="s-cam">1</span> <span>Camera &mdash; for the torch and live view</span></li>
   <li><span class="b" id="s-audio">2</span> <span>Sound &mdash; for ringing</span></li>
  </ol>
  <p class="note">Each is a separate prompt &mdash; tap <b>Allow</b> on each. Keep this tab <b>in
  front</b>: the camera and torch stop the moment the phone leaves this page (your phone blocks
  background recording). Ringing and messages still work minimized.</p>
 </div>
 <div class="card" id="liveCard" hidden><h2>This phone is ready</h2>
  <div class="row" style="flex-wrap:wrap;gap:8px"><span class="pill ok"><span class="d"></span>Connected as <b id="liveName">&nbsp;</b></span>
   <span class="pill warn" id="caps"></span></div>
  <p class="note">Leave this open. When the dashboard turns on the camera, a small preview floats in
  the corner so your phone keeps sending even if you switch tabs.</p></div>
</div>

<div id="control" hidden>
 <div class="card" id="netCard" hidden><h2>Connect a phone</h2>
  <div class="row" style="flex-wrap:wrap;gap:8px;margin-bottom:6px">
   <span class="pill ok"><svg class="i" style="width:14px;height:14px"><use href="#i-wifi"/></svg> <b id="apName"></b></span>
   <span class="pill ok">Password <b id="apPass"></b></span></div>
  <p class="note">Join that WiFi on the phone, open <b>https://192.168.4.1</b>, accept the one-time
  warning, and tap "This is my phone". <span id="routeNote"></span></p>
  <p class="note">To watch a phone's camera, this device should be on that same WiFi too.</p></div>
 <div id="phones"><div class="empty">Looking for phones&hellip;</div></div>
</div>

<div class="flash" id="flashEl" hidden></div>
<div class="selfcam" id="selfcam" hidden><video id="selfvid" autoplay playsinline muted></video></div>
<div class="popup" id="popupEl" hidden><div class="box"><p id="popupText"></p><button onclick="document.getElementById('popupEl').hidden=true">OK</button></div></div>
<div class="toast" id="toast" hidden></div>
<script>
const $=id=>document.getElementById(id);
const store={get(k,d){try{const v=localStorage.getItem('rm.'+k);return v==null?d:v}catch(e){return d}},set(k,v){try{localStorage.setItem('rm.'+k,v)}catch(e){}}};
let toastT;function toast(t){$('toast').textContent=t;$('toast').hidden=false;clearTimeout(toastT);toastT=setTimeout(()=>$('toast').hidden=true,2400);}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
async function call(path,data){const r=await fetch(path,data?{method:'POST',body:new URLSearchParams(data)}:{});return r.json();}
const ICE={iceServers:[]};  // same WiFi: no STUN/TURN needed, candidates are local

function show(role){for(const r of ['pick','target','control'])$(r).hidden=r!==role;
 $('sub').textContent=role==='target'?'This phone is being set up':role==='control'?'Flip a switch, the phone does it':'Control your own phone from here';}
$('beTarget').onclick=()=>{show('target');$('myName').value=store.get('name',/iPhone/.test(navigator.userAgent)?'iPhone':'My phone');
 if(!window.isSecureContext){const u='https://'+(location.hostname||'192.168.4.1')+'/';
  $('target').innerHTML='<div class="card"><h2>Open the secure page first</h2>'+
   '<p>Your phone only gives out the camera on a <b>secure</b> page. Open <a href="'+u+'">'+u+'</a> and tap '+
   '<b>Advanced &rarr; Proceed</b> (Android) or <b>Show details &rarr; visit this website</b> (iPhone).</p>'+
   '<a href="'+u+'" style="display:block;text-align:center;margin-top:14px;padding:16px;border-radius:12px;background:var(--acc);color:#fff;font-weight:600;text-decoration:none">Open the secure page</a></div>';}};
$('beControl').onclick=()=>{show('control');store.set('role','control');loadNet();startDashboard();};
if(store.get('role')==='control')$('beControl').onclick();

// ── this phone (target) ──
let myId=0,myName='',caps=[],lastAck=0,audioCtx=null,ringing=null,torchTrack=null,pollTimer=0;
let camStream=null,camPC=null,sigTimer=0;
const mark=(id,ok)=>{$(id).className='b '+(ok?'ok':'no');$(id).textContent=ok?'✓':'✕';};

async function grant(){
 myName=$('myName').value.trim()||'My phone';store.set('name',myName);caps=[];
 try{const s=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}});
  const t=s.getVideoTracks()[0],c=t.getCapabilities?t.getCapabilities():{};
  caps.push('camera');if(c.torch)caps.push('torch');mark('s-cam',true);t.stop();}catch(e){mark('s-cam',false);}
 try{audioCtx=new (window.AudioContext||window.webkitAudioContext)();await audioCtx.resume();caps.push('sound');mark('s-audio',true);}catch(e){mark('s-audio',false);}
 if(navigator.vibrate)caps.push('vibrate');
 const j=await call('/join',{name:myName,caps:caps.join(',')});
 if(j.ok){myId=j.id;$('setupCard').hidden=true;$('liveCard').hidden=false;$('liveName').textContent=myName;
  $('caps').textContent=caps.join(' · ')||'nothing granted';store.set('role','target');loopPoll();}
 else toast('Could not reach the board');
}
$('grant').onclick=grant;

async function torch(on){try{if(on){const s=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}});
   torchTrack=s.getVideoTracks()[0];await torchTrack.applyConstraints({advanced:[{torch:true}]});return'torch on';}
  else{if(torchTrack){torchTrack.stop();torchTrack=null;}return'torch off';}}catch(e){return'torch failed';}}
function startRing(){if(!audioCtx)return'no sound';stopRing();
 const g=audioCtx.createGain();g.gain.value=0.001;g.connect(audioCtx.destination);
 const beat=()=>{const o=audioCtx.createOscillator();o.type='sine';o.frequency.value=880;o.connect(g);
  const t=audioCtx.currentTime;g.gain.setValueAtTime(0.5,t);g.gain.exponentialRampToValueAtTime(0.001,t+0.4);o.start(t);o.stop(t+0.45);
  navigator.vibrate&&navigator.vibrate(300);};beat();ringing=setInterval(beat,650);return'ringing';}
function stopRing(){if(ringing){clearInterval(ringing);ringing=null;}navigator.vibrate&&navigator.vibrate(0);return'stopped';}
function showPopup(t){$('popupText').textContent=t||'(no message)';$('popupEl').hidden=false;navigator.vibrate&&navigator.vibrate(200);return'shown';}
function flash(times){let n=(parseInt(times)||6)*2;const el=$('flashEl');const step=()=>{el.hidden=!el.hidden;if(n--<=0){el.hidden=true;return;}setTimeout(step,250);};
 el.hidden=false;setTimeout(step,250);navigator.vibrate&&navigator.vibrate([100,100,100]);return'flashed';}

async function startCam(withMic){
 try{if(camPC)stopCam();
  camStream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'},audio:!!withMic});
  $('selfvid').srcObject=camStream;$('selfcam').hidden=false;
  try{await $('selfvid').play();if($('selfvid').requestPictureInPicture)await $('selfvid').requestPictureInPicture();}catch(e){}
  camPC=new RTCPeerConnection(ICE);
  camStream.getTracks().forEach(t=>camPC.addTrack(t,camStream));
  camPC.onicecandidate=e=>{if(e.candidate)sigSend('phone',{t:'ice',c:e.candidate});};
  sigLoopPhone();return'camera on';}catch(e){return'camera failed: '+e.name;}
}
function stopCam(){try{if(document.pictureInPictureElement)document.exitPictureInPicture();}catch(e){}
 if(camPC){camPC.close();camPC=null;}if(camStream){camStream.getTracks().forEach(t=>t.stop());camStream=null;}
 $('selfcam').hidden=true;$('selfvid').srcObject=null;clearTimeout(sigTimer);return'camera off';}
async function sigLoopPhone(){clearTimeout(sigTimer);
 try{const ms=await sigDrain('phone');
  for(const m of ms){const o=JSON.parse(atob(m));
   if(o.t==='offer'&&camPC){await camPC.setRemoteDescription(o.sdp);const a=await camPC.createAnswer();await camPC.setLocalDescription(a);sigSend('phone',{t:'answer',sdp:a});}
   else if(o.t==='ice'&&camPC){try{await camPC.addIceCandidate(o.c);}catch(e){}}}
 }catch(e){}
 if(camPC)sigTimer=setTimeout(sigLoopPhone,700);}
function sigSend(from,obj){return call('/signal',{id:myId,from,msg:btoa(JSON.stringify(obj))});}
async function sigDrain(from){const j=await call('/signal?'+new URLSearchParams({id:myId,from}));return j.msgs||[];}

async function doCommand(c){switch(c.action){
  case'torch':return await torch(c.arg!=='off');
  case'ring':return startRing();case'stop':return stopRing();
  case'flash':return flash(c.arg);case'popup':return showPopup(c.arg);
  case'camera':return await startCam(c.arg==='mic');
  case'stopcam':return stopCam();
  default:return'ok';}}
async function loopPoll(){clearTimeout(pollTimer);
 try{const j=await call('/poll?'+new URLSearchParams({id:myId,ack:lastAck}));
  if(!j.ok){const r=await call('/join',{name:myName,caps:caps.join(',')});if(r.ok)myId=r.id;}
  else for(const c of j.cmds){const result=await doCommand(c);lastAck=Math.max(lastAck,c.id);await call('/poll?'+new URLSearchParams({id:myId,ack:c.id,result}));}
 }catch(e){}
 pollTimer=setTimeout(loopPoll,document.hidden?3000:1200);}
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&myId)loopPoll();});

// ── the dashboard (controller) ──
let dv=0,dTimer=0;
const live={};  // phoneId -> {camera, mic, ring, pc, drainTimer, stream}
async function loadNet(){try{const n=await call('/net');if(n.ok){$('netCard').hidden=false;$('apName').textContent=n.ap;$('apPass').textContent=n.pass;
  $('routeNote').textContent=n.routing?'Internet passes through the board, so the phone keeps internet.':'The board has no internet yet.';}}catch(e){}}
function ctrl(id,act,icon,label,on,disabled){
 return '<div class="ctrl'+(on?' on':'')+(disabled?' off-cap':'')+'"><svg class="i"><use href="#'+icon+'"/></svg><span class="lbl">'+label+'</span>'+
  (disabled?'<span class="pm">n/a</span>':'<button class="sw'+(on?' on':'')+'" data-id="'+id+'" data-sw="'+act+'" aria-label="'+label+'"></button>')+'</div>';}
function phoneCard(p){
 const has=c=>(p.caps||'').split(',').includes(c),L=live[p.id]||{};
 const torchOn=p.result==='torch on';
 let vid='';if(L.camera)vid='<div class="vid"><video id="rv-'+p.id+'" autoplay playsinline '+(L.mic?'':'muted')+'></video>'+
   '<div class="tag"><span class="d"></span>LIVE</div><div class="wait" id="rw-'+p.id+'">Connecting to the phone…</div></div>';
 return '<div class="phone"><div class="top"><div class="ava"><svg class="i"><use href="#i-phone"/></svg></div>'+
  '<div class="grow"><div class="pn">'+esc(p.name)+'</div><div class="pm"><span class="dot'+(p.online?' on':'')+'"></span>'+
  (p.online?'online':p.seen+'s ago')+'</div></div><button class="bad" data-forget="'+p.id+'">Forget</button></div>'+
  '<div class="ctrls">'+
   ctrl(p.id,'torch','i-torch','Torch',torchOn,!has('torch'))+
   ctrl(p.id,'camera','i-cam','Camera',!!L.camera,!has('camera'))+
   ctrl(p.id,'mic','i-mic','Camera mic',!!L.mic,!has('camera'))+
   ctrl(p.id,'ring','i-bell','Ring',!!L.ring,false)+
   '<div class="ctrl"><svg class="i"><use href="#i-sun"/></svg><span class="lbl">Flash</span><button class="sw" data-id="'+p.id+'" data-tap="flash"></button></div>'+
   '<div class="ctrl"><svg class="i"><use href="#i-chat"/></svg><span class="lbl">Popup</span><button class="sw" data-id="'+p.id+'" data-tap="popup"></button></div>'+
  '</div>'+vid+
  (p.result&&!/torch/.test(p.result)?'<p class="note">'+esc(p.result)+'</p>':'')+'</div>';}
function renderDash(phones){$('phones').innerHTML=phones.length?phones.map(phoneCard).join(''):'<div class="empty">No phones yet. Set one up and leave its page open.</div>';
 for(const p of phones){const L=live[p.id];if(L&&L.stream&&$('rv-'+p.id)&&!$('rv-'+p.id).srcObject){$('rv-'+p.id).srcObject=L.stream;const w=$('rw-'+p.id);if(w)w.hidden=true;}}}
async function startDashboard(){clearTimeout(dTimer);
 try{const j=await call('/state?v='+dv);if(j.ok&&!j.same){dv=j.v;renderDash(j.phones);}}catch(e){}
 dTimer=setTimeout(startDashboard,2000);}

async function startWatch(id,mic){
 const L=live[id]=live[id]||{};L.camera=true;L.mic=!!mic;dv=0;await startDashboard();
 await call('/cmd',{id,action:'camera',arg:mic?'mic':''});
 const pc=L.pc=new RTCPeerConnection(ICE);
 pc.ontrack=e=>{L.stream=e.streams[0];const v=$('rv-'+id);if(v){v.srcObject=L.stream;}const w=$('rw-'+id);if(w)w.hidden=true;};
 pc.onicecandidate=e=>{if(e.candidate)call('/signal',{id,from:'viewer',msg:btoa(JSON.stringify({t:'ice',c:e.candidate}))});};
 const offer=await pc.createOffer({offerToReceiveVideo:true,offerToReceiveAudio:!!mic});
 await pc.setLocalDescription(offer);
 await call('/signal',{id,from:'viewer',msg:btoa(JSON.stringify({t:'offer',sdp:offer}))});
 L.drainTimer=setInterval(async()=>{try{const j=await call('/signal?'+new URLSearchParams({id,from:'viewer'}));
  for(const m of (j.msgs||[])){const o=JSON.parse(atob(m));
   if(o.t==='answer')await pc.setRemoteDescription(o.sdp);else if(o.t==='ice')try{await pc.addIceCandidate(o.c);}catch(e){}}}catch(e){}},700);}
function stopWatch(id){const L=live[id];if(!L)return;L.camera=false;L.mic=false;
 if(L.pc){L.pc.close();L.pc=null;}if(L.drainTimer)clearInterval(L.drainTimer);L.stream=null;
 call('/cmd',{id,action:'stopcam'});dv=0;startDashboard();}

$('phones').onclick=async e=>{
 const sw=e.target.closest('[data-sw]'),tap=e.target.closest('[data-tap]'),f=e.target.closest('[data-forget]');
 if(f){if(confirm('Forget this phone?')){stopWatch(f.dataset.forget);await call('/forget',{id:f.dataset.forget});dv=0;startDashboard();}return;}
 if(tap){const id=tap.dataset.id;let arg='';if(tap.dataset.tap==='popup'){arg=prompt('Message to show on the phone:','Hello!');if(arg==null)return;}
  await call('/cmd',{id,action:tap.dataset.tap,arg});toast('Sent');return;}
 if(!sw)return;const id=sw.dataset.id,act=sw.dataset.sw,on=!sw.classList.contains('on');
 if(act==='camera'){on?startWatch(id,(live[id]||{}).mic):stopWatch(id);return;}
 if(act==='mic'){const L=live[id]=live[id]||{};if(L.camera){const m=on;stopWatch(id);setTimeout(()=>startWatch(id,m),500);}else{L.mic=on;dv=0;startDashboard();toast(on?'Mic will be on when the camera starts':'Mic off');}return;}
 if(act==='ring'){const L=live[id]=live[id]||{};L.ring=on;await call('/cmd',{id,action:on?'ring':'stop'});dv=0;startDashboard();return;}
 if(act==='torch'){await call('/cmd',{id,action:'torch',arg:on?'on':'off'});toast(on?'Torch on':'Torch off');return;}
};
</script></body></html>)HTML";
