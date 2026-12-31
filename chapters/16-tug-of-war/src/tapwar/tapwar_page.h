#pragma once
// Tap War's page: lobby, countdown, the tap battle, the winner, and a big-screen view (#tv). The
// background is a living canvas — the screen is split by the rope and leans toward whoever leads,
// with spark bursts on every tap.

static const char TAPWAR_PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no">
<title>Tap War</title>
<style>
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none}
:root{--red:#ff4d6d;--blue:#4d8cff;--ink:#f3f6fc;--mute:#9aa6bd;--bg:#080b12}
html,body{height:100%;overflow:hidden;overscroll-behavior:none}
body{background:var(--bg);color:var(--ink);font:16px/1.4 ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,system-ui,sans-serif;
 -webkit-font-smoothing:antialiased;touch-action:none}
#bg{position:fixed;inset:0;width:100%;height:100%;z-index:0;display:block}
.app{position:fixed;inset:0;z-index:1;display:flex;flex-direction:column;padding:max(16px,env(safe-area-inset-top)) 18px calc(18px + env(safe-area-inset-bottom))}
.view{flex:1;display:none;flex-direction:column;min-height:0}.view.on{display:flex}
h1{font-size:30px;font-weight:900;letter-spacing:-.02em;text-shadow:0 2px 20px #000a}
.logo{display:flex;align-items:center;gap:10px;margin-bottom:4px}
.logo .m{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,var(--red),var(--blue));display:grid;place-items:center;font-weight:900;box-shadow:0 6px 20px #0007}
.sub{color:var(--mute);font-size:13px;margin-bottom:18px}
input{width:100%;font:inherit;font-weight:600;padding:14px 16px;border-radius:14px;border:1px solid #ffffff22;background:#ffffff12;color:var(--ink);backdrop-filter:blur(10px)}
.teams{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:14px 0}
.team{border-radius:18px;padding:16px;border:2px solid transparent;background:#ffffff0c;backdrop-filter:blur(12px);cursor:pointer;transition:transform .08s,border-color .12s,background .12s}
.team:active{transform:scale(.97)}
.team.red{box-shadow:inset 0 0 40px #ff4d6d22}.team.blue{box-shadow:inset 0 0 40px #4d8cff22}
.team.sel.red{border-color:var(--red);background:#ff4d6d26}.team.sel.blue{border-color:var(--blue);background:#4d8cff26}
.team h3{font-size:15px;font-weight:800;margin-bottom:8px}.team.red h3{color:var(--red)}.team.blue h3{color:var(--blue)}
.team .mem{font-size:13px;color:var(--mute);min-height:40px;line-height:1.6}
.team .mem b{color:var(--ink);font-weight:600}
.btn{width:100%;font:inherit;font-weight:800;font-size:17px;padding:16px;border-radius:16px;border:0;color:#081018;cursor:pointer;
 background:linear-gradient(135deg,#ffd35a,#ff9f45);box-shadow:0 8px 26px #ff9f4540;transition:transform .07s,filter .12s}
.btn:active{transform:scale(.97)}.btn:disabled{opacity:.45;filter:grayscale(.4)}
.btn.ghost{background:#ffffff12;color:var(--ink);border:1px solid #ffffff22;box-shadow:none}
.hint{color:var(--mute);font-size:12.5px;text-align:center;margin-top:12px}.hint a{color:var(--ink)}
/* countdown */
.count{flex:1;display:grid;place-items:center}.count .n{font-size:min(44vw,320px);font-weight:900;line-height:1;text-shadow:0 10px 60px #000}
/* play */
.hud{display:flex;align-items:center;justify-content:space-between;font-weight:800;z-index:2}
.hud .me{padding:6px 14px;border-radius:999px;font-size:14px}
.hud .me.red{background:#ff4d6d22;color:var(--red)}.hud .me.blue{background:#4d8cff22;color:var(--blue)}
.hud .tmr{font-size:22px;font-variant-numeric:tabular-nums}
.tapzone{flex:1;display:grid;place-items:center;text-align:center}
.tapbig{font-size:min(16vw,110px);font-weight:900;letter-spacing:-.03em;text-shadow:0 6px 40px #000;opacity:.92}
.tapsub{font-size:15px;color:#ffffffcc;font-weight:700;margin-top:4px}
.golden{position:fixed;top:0;left:0;right:0;text-align:center;padding:8px;font-weight:900;color:#2a1e00;background:linear-gradient(90deg,#ffd35a,#ffb13a);z-index:3;display:none;animation:gl .5s infinite}
@keyframes gl{50%{filter:brightness(1.25)}}
.golden.on{display:block}
/* over */
.over{flex:1;display:grid;place-items:center;text-align:center}
.over .w{font-size:min(14vw,90px);font-weight:900;text-shadow:0 8px 50px #000}
.over .sc{font-size:18px;color:var(--ink);margin:14px 0 22px;font-weight:700}
.rope{height:8px;border-radius:999px;background:#ffffff18;position:relative;margin:10px 0}
.rope .k{position:absolute;top:50%;width:22px;height:22px;border-radius:50%;background:#fff;transform:translate(-50%,-50%);box-shadow:0 0 18px #fff,0 4px 10px #0008;left:50%}
.tvwrap{position:fixed;inset:0;z-index:1;display:none;flex-direction:column;padding:4vh 5vw}
.tvwrap.on{display:flex}
.tvtop{display:flex;justify-content:space-between;align-items:flex-start}
.tvscore{font-size:min(16vw,120px);font-weight:900;line-height:.9}.tvscore.red{color:var(--red)}.tvscore.blue{color:var(--blue);text-align:right}
.tvmid{flex:1;display:grid;place-items:center}.tvstat{font-size:min(9vw,70px);font-weight:900;text-align:center;text-shadow:0 8px 40px #000}
</style></head><body>
<canvas id="bg"></canvas>
<div class="golden" id="golden">GOLDEN TAP &mdash; 3&times; PULL!</div>

<div class="app">
 <!-- lobby -->
 <div class="view on" id="vLobby">
  <div class="logo"><div class="m">VS</div><h1>Tap War</h1></div>
  <div class="sub">Pick a side. Mash to pull the rope. First team over the line wins.</div>
  <input id="name" maxlength="14" placeholder="Your name" autocomplete="off">
  <div class="teams">
   <div class="team red" data-team="0"><h3>&#128293; RED</h3><div class="mem" id="mRed"></div></div>
   <div class="team blue" data-team="1"><h3>&#10052;&#65039; BLUE</h3><div class="mem" id="mBlue"></div></div>
  </div>
  <button class="btn" id="start" disabled>Start the war</button>
  <div class="hint">Tip: open this page on a laptop or TV and add <b>#tv</b> to the address for the big screen.<br>
   <span id="lobMsg"></span></div>
 </div>

 <!-- countdown -->
 <div class="view" id="vCount"><div class="count"><div class="n" id="countN">3</div></div></div>

 <!-- playing -->
 <div class="view" id="vPlay">
  <div class="hud"><span class="me" id="meTag">You</span><span class="tmr" id="tmr">30</span></div>
  <div class="tapzone"><div><div class="tapbig" id="tapBig">TAP!</div><div class="tapsub" id="tapSub">0 taps</div></div></div>
 </div>

 <!-- over -->
 <div class="view" id="vOver"><div class="over"><div>
  <div class="w" id="wTxt">RED WINS</div>
  <div class="sc" id="scTxt"></div>
  <div class="rope"><div class="k" id="kOver"></div></div>
  <button class="btn" id="again" style="margin-top:24px">Play again</button>
 </div></div></div>
</div>

<!-- big screen -->
<div class="tvwrap" id="vTv">
 <div class="tvtop"><div class="tvscore red" id="tvRed">0</div><div style="align-self:center;font-weight:900;font-size:min(7vw,50px);color:var(--mute)">TAP&nbsp;WAR</div><div class="tvscore blue" id="tvBlue">0</div></div>
 <div class="tvmid"><div class="tvstat" id="tvStat">Join WiFi &ldquo;TapWar&rdquo;</div></div>
 <div class="rope" style="height:16px"><div class="k" id="kTv" style="width:34px;height:34px"></div></div>
</div>
<script>
const $=id=>document.getElementById(id);
const TV=location.hash.indexOf('tv')>=0;
const store={get(k,d){try{return localStorage.getItem('tw.'+k)||d}catch(e){return d}},set(k,v){try{localStorage.setItem('tw.'+k,v)}catch(e){}}};
let me={id:0,team:-1,name:store.get('name','')};
let S={phase:'lobby',rope:0,players:[],red:0,blue:0,redWins:0,blueWins:0,left:0,golden:false,win:-1},ver=0;
let localTaps=0,sentTaps=0,shownTaps=0;
async function call(path,data){try{const r=await fetch(path+(data?'?'+new URLSearchParams(data):''));return await r.json();}catch(e){return null;}}

// ── canvas: the living battlefield ──
const cv=$('bg'),cx=cv.getContext('2d');let W=0,H=0,dpr=1;
function size(){dpr=Math.min(2,window.devicePixelRatio||1);W=cv.clientWidth;H=cv.clientHeight;cv.width=W*dpr;cv.height=H*dpr;cx.setTransform(dpr,0,0,dpr,0,0);}
window.addEventListener('resize',size);
let drawnRope=0,flash=0,parts=[],tPhase='lobby';
function spark(x,y,team){const col=team===1?'#4d8cff':'#ff4d6d';for(let i=0;i<10;i++){const a=Math.random()*6.28,s=2+Math.random()*5;parts.push({x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s-2,life:1,col});}}
function loop(){
 const target=Math.max(-1,Math.min(1,(S.rope||0)/1000));drawnRope+=(target-drawnRope)*0.12;
 const mid=W*(0.5+drawnRope*0.5);
 cx.clearRect(0,0,W,H);
 // red field (left) and blue field (right), boundary at the rope
 let g=cx.createLinearGradient(0,0,W,0);
 g.addColorStop(0,'#2a0d16');g.addColorStop(Math.max(0,mid/W-0.08),'#5a1226');g.addColorStop(mid/W,'#1a1420');
 g.addColorStop(Math.min(1,mid/W+0.08),'#122a52');g.addColorStop(1,'#0b1830');
 cx.fillStyle=g;cx.fillRect(0,0,W,H);
 // glowing seam = the rope tension
 const t=Date.now()/400,pulse=tPhase==='playing'?(0.6+0.4*Math.sin(t*3)):0.5;
 const seam=cx.createLinearGradient(mid-40,0,mid+40,0);
 seam.addColorStop(0,'#ff4d6d00');seam.addColorStop(.5,'rgba(255,255,255,'+(0.35*pulse)+')');seam.addColorStop(1,'#4d8cff00');
 cx.fillStyle=seam;cx.fillRect(mid-60,0,120,H);
 // the knot
 cx.beginPath();cx.arc(mid,H*0.5,14+(tPhase==='playing'?4*Math.sin(t*4):0),0,6.28);
 cx.fillStyle='#fff';cx.shadowColor='#fff';cx.shadowBlur=24;cx.fill();cx.shadowBlur=0;
 // particles
 for(const p of parts){p.x+=p.vx;p.y+=p.vy;p.vy+=0.25;p.life-=0.03;cx.globalAlpha=Math.max(0,p.life);cx.fillStyle=p.col;cx.beginPath();cx.arc(p.x,p.y,3,0,6.28);cx.fill();}
 cx.globalAlpha=1;parts=parts.filter(p=>p.life>0);
 if(flash>0){cx.fillStyle='rgba(255,255,255,'+flash+')';cx.fillRect(0,0,W,H);flash-=0.04;}
 requestAnimationFrame(loop);
}

// ── views ──
function view(v){for(const x of ['Lobby','Count','Play','Over'])$('v'+x).classList.toggle('on',v===x);}
function renderLobby(){
 const red=S.players.filter(p=>p.team===0),blue=S.players.filter(p=>p.team===1);
 $('mRed').innerHTML=red.map(p=>'<b>'+esc(p.name)+'</b>').join(' &middot; ')||'<i>empty</i>';
 $('mBlue').innerHTML=blue.map(p=>'<b>'+esc(p.name)+'</b>').join(' &middot; ')||'<i>empty</i>';
 document.querySelectorAll('.team').forEach(t=>t.classList.toggle('sel',+t.dataset.team===me.team));
 $('start').disabled=!(red.length&&blue.length);
 $('lobMsg').textContent=red.length&&blue.length?'':'Need at least one player on each side.';
}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function renderPlay(){$('tmr').textContent=Math.ceil((S.left||0)/1000);$('meTag').textContent=me.name||'You';
 $('meTag').className='me '+(me.team===1?'blue':'red');$('golden').classList.toggle('on',!!S.golden);}
function renderOver(){const w=S.win;$('wTxt').textContent=w===1?'BLUE WINS!':w===0?'RED WINS!':'DRAW';
 $('wTxt').style.color=w===1?'var(--blue)':w===0?'var(--red)':'#fff';
 $('scTxt').textContent='Match  '+S.redWins+' – '+S.blueWins;
 $('kOver').style.left=(50+Math.max(-1,Math.min(1,S.rope/1000))*48)+'%';}
function renderTv(){$('vTv').classList.add('on');$('tvRed').textContent=S.redWins;$('tvBlue').textContent=S.blueWins;
 $('kTv').style.left=(50+Math.max(-1,Math.min(1,S.rope/1000))*48)+'%';
 $('tvStat').textContent=S.phase==='countdown'?'GET READY':S.phase==='playing'?'PULL!':S.phase==='over'?(S.win===1?'BLUE WINS!':S.win===0?'RED WINS!':'DRAW'):(S.red+S.blue)+' players — pick teams';}

// The board's reply only changes when the game does, so during the countdown (and a round with
// no taps) it keeps answering "same". The page runs the clock itself from the last `left`.
let endAt=0;
setInterval(()=>{if(!endAt||TV)return;const ms=Math.max(0,endAt-Date.now());
 if(tPhase==='countdown')$('countN').textContent=Math.max(1,Math.ceil(ms/1000));
 else if(tPhase==='playing')$('tmr').textContent=Math.ceil(ms/1000);},100);
function apply(j){S=j;tPhase=j.phase;
 endAt=(j.phase==='countdown'||j.phase==='playing')?Date.now()+(j.left||0):0;
 if(TV){renderTv();return;}
 if(j.phase==='lobby'){view('Lobby');renderLobby();}
 else if(j.phase==='countdown'){view('Count');$('countN').textContent=Math.max(1,Math.ceil((j.left||0)/1000));}
 else if(j.phase==='playing'){if(!$('vPlay').classList.contains('on')){localTaps=sentTaps=shownTaps=0;}view('Play');renderPlay();}
 else if(j.phase==='over'){view('Over');renderOver();if(!window._flashed){flash=0.8;window._flashed=1;setTimeout(()=>window._flashed=0,1500);}}
}

// ── taps ──
function onTap(e){if(S.phase!=='playing'||me.team<0)return;e.preventDefault();
 localTaps++;shownTaps++;$('tapSub').textContent=shownTaps+' taps';
 const t=(e.touches&&e.touches[0])||e;spark(t.clientX||W/2,t.clientY||H/2,me.team);
 if(navigator.vibrate)navigator.vibrate(6);
 const big=$('tapBig');big.style.transform='scale(1.12)';setTimeout(()=>big.style.transform='scale(1)',60);}
$('vPlay').addEventListener('touchstart',onTap,{passive:false});
$('vPlay').addEventListener('mousedown',onTap);

async function flush(){if(me.id&&localTaps>sentTaps){const n=localTaps-sentTaps;sentTaps=localTaps;await call('/tap',{id:me.id,n});}}
async function poll(){const j=await call('/state',{v:ver,id:me.id});if(j&&j.ok&&!j.same){ver=j.v;apply(j);}setTimeout(poll,TV?250:120);}
setInterval(flush,120);

// ── lobby actions ──
$('name').value=me.name;
$('name').oninput=()=>{me.name=$('name').value;store.set('name',me.name);};
document.querySelectorAll('.team').forEach(t=>t.onclick=async()=>{
 const team=+t.dataset.team;
 if(!me.id){const nm=$('name').value.trim()||'Player';const j=await call('/join',{name:nm});if(!j||!j.ok)return;me.id=j.id;}
 me.team=team;await call('/team',{id:me.id,t:team});ver=0;});
$('start').onclick=async()=>{await call('/start',{});ver=0;};
$('again').onclick=async()=>{await call('/again',{});ver=0;};
window.addEventListener('pagehide',()=>{if(me.id&&navigator.sendBeacon)navigator.sendBeacon('/leave?id='+me.id);});

size();loop();poll();
if(TV){$('vTv').classList.add('on');document.querySelector('.app').style.display='none';}
</script></body></html>)HTML";
