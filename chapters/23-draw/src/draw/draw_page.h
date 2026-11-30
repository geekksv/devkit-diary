#pragma once
// The Draw & Guess page: one self-contained file the board serves to every phone.
//
// It is the same page for everyone; what it shows depends on the round. The drawer gets a canvas,
// a colour palette and brush sizes, and their pen is turned into tiny ink ops posted to the board.
// Everyone else gets the same canvas playing those ops back, a row of blanks for the word, and a
// box to type guesses into. Add #tv to the address on a laptop or TV for the big shared screen.
//
// Talking to the board: GET /state?v=&id= for the whole round (and the ink count), GET
// /ink?since=N to catch the canvas up, POST /draw /guess /pick /start /again /join /leave.

static const char DRAW_PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,maximum-scale=1,user-scalable=no">
<title>Draw & Guess</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none}
:root{
  --bg:#f5f3fb;--panel:rgba(255,255,255,.72);--line:rgba(20,20,50,.09);
  --ink:#1b1930;--mute:#6a6782;--faint:#9b98ad;
  --violet:#7c5cff;--pink:#ff5d8f;--mint:#17c3a2;--amber:#ffb020;--sky:#2ea7ff;
  --ok:#17b978;--shadow:0 12px 40px rgba(60,40,120,.14);--r:22px;
  color-scheme:light;
}
html,body{margin:0;height:100%}
body{
  font:15px/1.5 ui-rounded,-apple-system,"Segoe UI",Inter,system-ui,sans-serif;color:var(--ink);
  background:var(--bg);
  background-image:
    radial-gradient(1100px 600px at 8% -10%,rgba(124,92,255,.16),transparent 60%),
    radial-gradient(900px 600px at 100% 0%,rgba(255,93,143,.14),transparent 55%),
    radial-gradient(900px 700px at 50% 120%,rgba(23,195,162,.12),transparent 60%);
  overflow:hidden;
  padding:max(10px,env(safe-area-inset-top)) max(10px,env(safe-area-inset-right)) max(10px,env(safe-area-inset-bottom)) max(10px,env(safe-area-inset-left));
}
.wrap{max-width:560px;margin:0 auto;height:calc(100dvh - 20px);display:flex;flex-direction:column;gap:10px}
.glass{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--shadow);
  backdrop-filter:blur(18px) saturate(1.3);-webkit-backdrop-filter:blur(18px) saturate(1.3)}
.hide{display:none!important}

/* top bar */
#bar{display:flex;align-items:center;gap:10px;padding:10px 14px}
#bar .brand{font-weight:800;letter-spacing:-.02em;font-size:15px;display:flex;align-items:center;gap:8px}
#bar .brand b{background:linear-gradient(120deg,var(--violet),var(--pink));-webkit-background-clip:text;background-clip:text;color:transparent}
.sdot{width:10px;height:10px;border-radius:50%;background:linear-gradient(135deg,var(--violet),var(--pink));box-shadow:0 0 0 4px rgba(124,92,255,.14)}
#round{margin-left:auto;color:var(--mute);font-size:12.5px;font-weight:600}
#timer{font-weight:800;font-variant-numeric:tabular-nums;font-size:15px;min-width:34px;text-align:right}
#timer.low{color:var(--pink)}

/* word */
#word{display:flex;justify-content:center;gap:7px;flex-wrap:wrap;padding:10px;min-height:44px;align-items:center}
#word .ch{font-weight:800;font-size:19px;letter-spacing:.02em;min-width:15px;text-align:center;border-bottom:3px solid rgba(20,20,50,.18);padding:0 2px}
#word .ch.sp{border:0;min-width:10px}
#word .hint{color:var(--mute);font-size:13.5px;font-weight:600}
#word.secret .ch{color:var(--violet);border-color:var(--violet)}

/* stage */
#stage{position:relative;flex:1;min-height:0;border-radius:var(--r);overflow:hidden;background:#fff;border:1px solid var(--line);box-shadow:var(--shadow)}
#board{position:absolute;inset:0;width:100%;height:100%;touch-action:none;display:block}
.overlay{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;
  text-align:center;padding:24px;background:rgba(245,243,251,.82);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}
.overlay h2{margin:0;font-size:23px;letter-spacing:-.02em}
.overlay p{margin:0;color:var(--mute);max-width:320px}

/* tools */
#tools{display:flex;align-items:center;gap:8px;padding:9px 11px;overflow-x:auto;flex-wrap:nowrap}
.sw{width:28px;height:28px;border-radius:50%;border:2px solid rgba(255,255,255,.9);box-shadow:0 2px 6px rgba(0,0,0,.18);flex:none;cursor:pointer;transition:transform .08s}
.sw.on{transform:scale(1.22);box-shadow:0 0 0 3px var(--ink)}
.sz{width:30px;height:30px;border-radius:12px;border:1px solid var(--line);background:#fff;display:grid;place-items:center;flex:none;cursor:pointer}
.sz.on{background:var(--ink);border-color:var(--ink)}
.sz .d{background:var(--ink);border-radius:50%}
.sz.on .d{background:#fff}
.tbtn{margin-left:auto;border:1px solid var(--line);background:#fff;color:var(--mute);border-radius:12px;padding:7px 12px;font-weight:700;font-size:13px;cursor:pointer;flex:none}
.tbtn.erase.on{background:var(--amber);border-color:var(--amber);color:#fff}

/* feed + guess */
#side{display:flex;flex-direction:column;gap:8px;min-height:0}
#feed{flex:1;min-height:52px;max-height:150px;overflow-y:auto;display:flex;flex-direction:column;gap:5px;padding:10px 12px}
#feed .f{font-size:13.5px;line-height:1.35}
#feed .f b{font-weight:700}
#feed .f.correct{color:var(--ok);font-weight:700}
#feed .f.sys{color:var(--faint);font-style:italic}
#guessRow{display:flex;gap:8px;padding:8px}
#guess{flex:1;border:1px solid var(--line);border-radius:14px;padding:12px 14px;font:inherit;background:#fff;color:var(--ink);-webkit-user-select:text;user-select:text}
#guess:focus{outline:none;border-color:var(--violet);box-shadow:0 0 0 3px rgba(124,92,255,.18)}

/* players */
#players{display:flex;gap:7px;overflow-x:auto;padding:8px 10px}
.pl{display:flex;align-items:center;gap:6px;background:#fff;border:1px solid var(--line);border-radius:999px;padding:5px 11px 5px 7px;flex:none;font-size:13px;font-weight:600}
.pl .av{width:22px;height:22px;border-radius:50%;display:grid;place-items:center;color:#fff;font-size:11px;font-weight:800}
.pl .sc{color:var(--mute);font-variant-numeric:tabular-nums}
.pl.me{border-color:var(--violet);box-shadow:0 0 0 2px rgba(124,92,255,.16)}
.pl.draw{background:linear-gradient(120deg,rgba(124,92,255,.16),rgba(255,93,143,.16));border-color:transparent}
.pl.got{color:var(--ok)}
.pen{font-size:12px}

/* buttons / inputs */
.btn{border:0;border-radius:16px;padding:14px 20px;font:inherit;font-weight:800;cursor:pointer;color:#fff;
  background:linear-gradient(120deg,var(--violet),var(--pink));box-shadow:0 10px 24px rgba(124,92,255,.32);font-size:16px}
.btn.lg{width:100%;max-width:300px}
.btn.alt{background:#fff;color:var(--ink);border:1px solid var(--line);box-shadow:none}
.btn:active{transform:translateY(1px)}
.tin{border:1px solid var(--line);border-radius:16px;padding:14px 16px;font:inherit;width:100%;max-width:300px;text-align:center;background:#fff;color:var(--ink);-webkit-user-select:text;user-select:text}
.tin:focus{outline:none;border-color:var(--violet);box-shadow:0 0 0 3px rgba(124,92,255,.18)}
.choice{display:flex;flex-direction:column;gap:10px;width:100%;max-width:300px}
.choice .btn{width:100%}
.scores{display:flex;flex-direction:column;gap:6px;width:100%;max-width:320px;margin-top:4px}
.row{display:flex;align-items:center;gap:8px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:9px 13px}
.row .nm{font-weight:700}.row .pts{margin-left:auto;font-weight:800;font-variant-numeric:tabular-nums}
.row.win{background:linear-gradient(120deg,rgba(255,176,32,.2),rgba(255,93,143,.16));border-color:transparent}
.crown{font-size:17px}
.big{font-size:30px}

/* tv */
body.tv .wrap{max-width:1100px;height:calc(100dvh - 20px)}
body.tv #guessRow,body.tv #tools{display:none}
body.tv #word .ch{font-size:30px}
body.tv #feed{max-height:220px;font-size:17px}
</style>
</head>
<body>
<div class="wrap">
  <div class="glass" id="bar">
    <span class="brand"><span class="sdot"></span>Draw<b>&amp;</b>Guess</span>
    <span id="round"></span>
    <span id="timer"></span>
  </div>

  <div class="glass hide" id="wordCard"><div id="word"></div></div>

  <div id="stage">
    <canvas id="board"></canvas>
    <div class="overlay glass hide" id="ov"></div>
  </div>

  <div class="glass hide" id="tools"></div>
  <div class="glass hide" id="players"></div>

  <div id="side" class="hide">
    <div class="glass" id="feed"></div>
    <div class="glass" id="guessRow"><input id="guess" placeholder="type your guess…" autocomplete="off" enterkeyhint="send"><button class="btn" id="sendG" style="padding:12px 16px;font-size:14px">Send</button></div>
  </div>
</div>

<script>
const $=s=>document.querySelector(s), api=(p)=>fetch(p).then(r=>r.json());
const TV=location.hash.includes('tv');
if(TV)document.body.classList.add('tv');
const PAL=['#1b1930','#ff5d8f','#7c5cff','#2ea7ff','#17c3a2','#ffb020','#ff7a3d','#9b5de5','#00b894','#b5651d'];
const ERASE='#ffffff';
const SIZES=[4,9,18];
let me={id:0,name:''}, ver=-1, data=null, lastRound=-1, lastDrawer=-1;
let ink=0, cur={color:PAL[0],w:SIZES[1],erase:false};

/* ---- canvas ---- */
const cv=$('#board'), ctx=cv.getContext('2d');
let CW=0,CH=0,DPR=1;
function fit(){
  const r=cv.getBoundingClientRect(); DPR=Math.min(devicePixelRatio||1,2);
  CW=r.width; CH=r.height; cv.width=CW*DPR; cv.height=CH*DPR;
  ctx.setTransform(DPR,0,0,DPR,0,0); ctx.lineCap='round'; ctx.lineJoin='round';
  redrawAll();
}
addEventListener('resize',()=>{clearTimeout(fit._t);fit._t=setTimeout(fit,120)});
// ops we've applied, kept so a resize can replay them crisply
let applied=[]; // each: [t,a,b]
function wipe(){ctx.clearRect(0,0,CW,CH);applied=[];pen=null;}
function redrawAll(){ctx.clearRect(0,0,CW,CH);pen=null;const keep=applied;applied=[];for(const o of keep)play(o,false);}
let pen=null, drawCol='#1b1930', drawW=4;
function play(o,track){
  const[t,a,b]=o;
  if(track)applied.push(o);
  if(t===2){ drawCol=unpack(a); drawW=b/1000*Math.max(CW,CH); return; }
  const x=a/1000*CW, y=b/1000*CH;
  if(t===0){ pen={x,y}; return; }
  if(t===1){ if(!pen){pen={x,y};return;} ctx.strokeStyle=drawCol; ctx.lineWidth=Math.max(1,drawW);
    ctx.beginPath();ctx.moveTo(pen.x,pen.y);ctx.lineTo(x,y);ctx.stroke(); pen={x,y}; return; }
  if(t===3){ pen=null; }
}
// colour <-> rgb565-ish packing so the board stays tiny
function pack(hex){const n=parseInt(hex.slice(1),16);const r=(n>>16)&255,g=(n>>8)&255,bl=n&255;return((r>>3)<<11)|((g>>2)<<5)|(bl>>3);}
function unpack(v){const r=((v>>11)&31)<<3,g=((v>>5)&63)<<2,bl=(v&31)<<3;return'#'+[r,g,bl].map(x=>(x|(x>>5)).toString(16).padStart(2,'0')).join('');}

/* ---- drawer pen ---- */
let outbox=[], lastSent={color:null,w:null}, drawing=false;
function qx(e){const r=cv.getBoundingClientRect();return[Math.round((e.clientX-r.left)/r.width*1000),Math.round((e.clientY-r.top)/r.height*1000)];}
function emit(o){outbox.push(o);play(o,true);}  // draw locally at once, queue for the board
function penDown(e){
  if(!amDrawer()||data.phase!=='draw')return; e.preventDefault(); drawing=true; cv.setPointerCapture?.(e.pointerId);
  const col=cur.erase?ERASE:cur.color, w=Math.round(cur.w/Math.max(CW,CH)*1000);
  if(lastSent.color!==col||lastSent.w!==w){emit([2,pack(col),w]);lastSent={color:col,w};}
  const[x,y]=qx(e); emit([0,x,y]); emit([1,x,y]);
}
function penMove(e){ if(!drawing)return; e.preventDefault(); const[x,y]=qx(e); emit([1,x,y]); }
function penUp(e){ if(!drawing)return; drawing=false; emit([3,0,0]); }
cv.addEventListener('pointerdown',penDown); cv.addEventListener('pointermove',penMove);
addEventListener('pointerup',penUp); cv.addEventListener('pointercancel',penUp);
function flush(){
  if(!outbox.length)return; const batch=outbox.splice(0,220);
  const d=batch.map(o=>o.join(',')).join(';');
  fetch('/draw?id='+me.id+'&d='+encodeURIComponent(d)).then(r=>r.json()).then(j=>{if(j&&j.ink!=null)ink=j.ink;}).catch(()=>{});
}
setInterval(flush,95);

/* ---- helpers ---- */
const amDrawer=()=>data&&data.drawer===me.id;
const col=id=>PAL[id%PAL.length];
function initials(n){return (n||'?').trim().slice(0,2).toUpperCase();}

/* ---- the one poll loop ---- */
async function poll(){
  try{
    const j=await api('/state?id='+me.id+'&v='+(ver<0?0:ver));
    if(j.ok&&!j.same){ ver=j.v; data=j; render(); }
    if(data){ await syncInk(data.ink); }
  }catch(e){}
}
async function syncInk(total){
  if(amDrawer())return;                 // the drawer paints locally, never replays
  if(total<ink){ wipe(); ink=0; }       // a clear dropped the count
  while(ink<total){
    const j=await api('/ink?since='+ink);
    if(!j.ok||!j.ops.length)break;
    for(const o of j.ops)play(o,true);
    ink=j.from+j.ops.length;
    if(j.ops.length<1)break;
  }
}
setInterval(poll,130); poll(); fit();

/* ---- rendering ---- */
function render(){
  $('#round').textContent=data.phase==='lobby'?'':'Round '+data.round+' / '+data.rounds;
  // new round / drawer -> fresh canvas
  if(data.round!==lastRound||data.drawer!==lastDrawer){ wipe(); ink=0; outbox=[]; lastSent={color:null,w:null}; lastRound=data.round; lastDrawer=data.drawer; }
  renderWord(); renderPlayers(); renderFeed(); renderTools(); renderOverlay(); renderTimer();
  const playing=(data.phase==='draw'||data.phase==='reveal');
  $('#wordCard').classList.toggle('hide',data.phase==='lobby'||data.phase==='over');
  $('#side').classList.toggle('hide',!(data.phase==='draw'&&!amDrawer()&&!TV));
  $('#players').classList.toggle('hide',data.phase==='lobby'||TV&&false);
  if(TV){$('#side').classList.remove('hide');$('#guessRow').classList.add('hide');}
}
function renderTimer(){
  const t=$('#timer'); if(!data.left){t.textContent='';return;}
  const s=Math.ceil(data.left/1000); t.textContent=s+'s'; t.classList.toggle('low',s<=10&&data.phase==='draw');
}
function renderWord(){
  const w=$('#word'); w.innerHTML=''; const secret=(amDrawer()||data.phase==='reveal'||data.phase==='over');
  w.classList.toggle('secret',amDrawer()&&data.phase==='draw');
  if(data.phase==='pick'){ w.innerHTML='<span class="hint">'+(amDrawer()?'pick a word to draw':drawerName()+' is choosing a word…')+'</span>'; return; }
  const word=data.word||'';
  for(const c of word){ const e=document.createElement('span'); if(c===' '){e.className='ch sp';}else{e.className='ch';e.textContent=(secret?c:'_');} w.appendChild(e); }
  if(!amDrawer()&&data.phase==='draw'){ const h=document.createElement('span'); h.className='hint'; h.style.marginLeft='8px'; h.textContent=word.replace(/ /g,'').length+' letters'; w.appendChild(h); }
}
function drawerName(){const p=(data.players||[]).find(p=>p.id===data.drawer);return p?p.name:'Someone';}
function renderPlayers(){
  const box=$('#players'); box.innerHTML='';
  for(const p of (data.players||[])){
    const d=document.createElement('div'); d.className='pl'+(p.id===me.id?' me':'')+(p.id===data.drawer?' draw':'')+(p.guessed?' got':'');
    d.innerHTML='<span class="av" style="background:'+col(p.id)+'">'+initials(p.name)+'</span>'+
      (p.id===data.drawer&&data.phase!=='lobby'?'<span class="pen">✏️</span>':'')+
      '<span>'+esc(p.name)+'</span><span class="sc">'+p.score+'</span>'+(p.guessed?' ✓':'');
    box.appendChild(d);
  }
}
function renderFeed(){
  const box=$('#feed'); box.innerHTML='';
  for(const f of (data.feed||[])){
    const d=document.createElement('div');
    d.className='f'+(f.k===1?' correct':f.k===2?' sys':'');
    if(f.k===2) d.innerHTML='<b>'+esc(f.n)+'</b> '+esc(f.t);
    else if(f.k===1) d.innerHTML='<b>'+esc(f.n)+'</b> '+esc(f.t);
    else d.innerHTML='<b>'+esc(f.n)+':</b> '+esc(f.t);
    box.appendChild(d);
  }
  box.scrollTop=box.scrollHeight;
}
function renderTools(){
  const show=amDrawer()&&data.phase==='draw'&&!TV;
  const box=$('#tools'); box.classList.toggle('hide',!show); if(!show){box.innerHTML='';box._built=false;return;}
  if(box._built)return; box.innerHTML=''; box._built=true;
  PAL.forEach(c=>{const s=document.createElement('div');s.className='sw'+(c===cur.color&&!cur.erase?' on':'');s.style.background=c;
    s.onclick=()=>{cur.color=c;cur.erase=false;paintTools();};box.appendChild(s);});
  SIZES.forEach((z,i)=>{const b=document.createElement('div');b.className='sz'+(z===cur.w?' on':'');b.dataset.sz=z;
    const dd=document.createElement('div');dd.className='d';const px=4+i*5;dd.style.width=px+'px';dd.style.height=px+'px';b.appendChild(dd);
    b.onclick=()=>{cur.w=z;paintTools();};box.appendChild(b);});
  const er=document.createElement('button');er.className='tbtn erase'+(cur.erase?' on':'');er.textContent='Eraser';er.dataset.er=1;
  er.onclick=()=>{cur.erase=!cur.erase;paintTools();};box.appendChild(er);
  const cl=document.createElement('button');cl.className='tbtn';cl.textContent='Clear';
  cl.onclick=()=>{emit([4,0,0]);wipe();};box.appendChild(cl);
}
function paintTools(){
  const box=$('#tools');
  [...box.querySelectorAll('.sw')].forEach(s=>s.classList.toggle('on',s.style.background&&rgbeq(s.style.background,cur.color)&&!cur.erase));
  [...box.querySelectorAll('.sz')].forEach(s=>s.classList.toggle('on',+s.dataset.sz===cur.w));
  const er=box.querySelector('[data-er]'); if(er)er.classList.toggle('on',cur.erase);
}
function rgbeq(a,b){const n=document.createElement('canvas').getContext('2d');n.fillStyle=a;const x=n.fillStyle;n.fillStyle=b;return x===n.fillStyle;}

/* ---- overlays: lobby / pick / reveal / over ---- */
function renderOverlay(){
  const ov=$('#ov'); const ph=data.phase;
  if(ph==='draw'){ov.classList.add('hide');return;} ov.classList.remove('hide'); ov.innerHTML='';
  if(ph==='lobby'){
    const n=(data.players||[]).length;
    ov.innerHTML='<h2>Draw & Guess</h2><p>'+(n<2?'Waiting for players — share the WiFi <b>DrawGuess</b>. Need 2 to start.':n+' players ready.')+'</p>';
    const list=document.createElement('div');list.className='scores';
    (data.players||[]).forEach(p=>{const r=document.createElement('div');r.className='row';r.innerHTML='<span class="av" style="width:24px;height:24px;border-radius:50%;display:grid;place-items:center;color:#fff;font-weight:800;background:'+col(p.id)+'">'+initials(p.name)+'</span><span class="nm">'+esc(p.name)+(p.id===me.id?' (you)':'')+'</span>';list.appendChild(r);});
    ov.appendChild(list);
    if(!TV&&n>=2){const b=mk('button','btn lg','Start the game');b.onclick=()=>fetch('/start?id='+me.id);ov.appendChild(b);}
    return;
  }
  if(ph==='pick'){
    if(amDrawer()&&data.choices){
      ov.innerHTML='<h2>Your turn to draw</h2><p>Pick a word — don’t say it out loud!</p>';
      const c=document.createElement('div');c.className='choice';
      data.choices.forEach((w,i)=>{const b=mk('button','btn',w);b.onclick=()=>fetch('/pick?id='+me.id+'&i='+i);c.appendChild(b);});
      ov.appendChild(c);
    } else { ov.innerHTML='<h2>✏️ '+esc(drawerName())+' is choosing</h2><p>Get ready to guess…</p>'; }
    return;
  }
  if(ph==='reveal'){
    ov.innerHTML='<p>the word was</p><h2 class="big">'+esc(data.word)+'</h2>';
    ov.appendChild(scoreList(false));
    const nx=mk('p','','next round starting…');nx.style.color='var(--faint)';ov.appendChild(nx);
    return;
  }
  if(ph==='over'){
    const ps=[...(data.players||[])].sort((a,b)=>b.score-a.score);
    const top=ps[0];
    ov.innerHTML='<p>winner</p><h2 class="big">👑 '+(top?esc(top.name):'—')+'</h2>';
    ov.appendChild(scoreList(true));
    if(!TV){const b=mk('button','btn lg','Play again');b.onclick=()=>fetch('/again?id='+me.id);ov.appendChild(b);}
    return;
  }
}
function scoreList(final){
  const ps=[...(data.players||[])].sort((a,b)=>b.score-a.score);
  const box=document.createElement('div');box.className='scores';
  ps.forEach((p,i)=>{const r=document.createElement('div');r.className='row'+(final&&i===0?' win':'');
    r.innerHTML=(final&&i===0?'<span class="crown">👑</span>':'<span class="sc" style="color:var(--faint);width:18px">'+(i+1)+'</span>')+
      '<span class="nm">'+esc(p.name)+(p.id===me.id?' (you)':'')+'</span>'+
      (p.round?'<span class="sc" style="color:var(--ok)">+'+p.round+'</span>':'')+
      '<span class="pts">'+p.score+'</span>';
    box.appendChild(r);});
  return box;
}
function mk(tag,cls,txt){const e=document.createElement(tag);e.className=cls;if(txt!=null)e.textContent=txt;return e;}
function esc(s){return(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}

/* ---- guessing ---- */
function sendGuess(){const g=$('#guess');const t=g.value.trim();if(!t)return;g.value='';
  fetch('/guess?id='+me.id+'&t='+encodeURIComponent(t)).then(r=>r.json()).catch(()=>{});poll();}
$('#sendG').onclick=sendGuess;
$('#guess').addEventListener('keydown',e=>{if(e.key==='Enter')sendGuess();});

/* ---- join / name gate ---- */
function nameGate(){
  const ov=$('#ov'); ov.classList.remove('hide'); $('#stage').style.display='block';
  ov.innerHTML='<h2>Draw & Guess</h2><p>What should everyone call you?</p>';
  const inp=mk('input','tin');inp.placeholder='your name';inp.maxLength=14;inp.autocomplete='off';
  inp.style.webkitUserSelect='text';inp.style.userSelect='text';
  const b=mk('button','btn lg','Join the game');
  const go=()=>{const n=inp.value.trim()||'Player';fetch('/join?name='+encodeURIComponent(n)).then(r=>r.json()).then(j=>{me.id=j.id;me.name=n;ver=-1;poll();});};
  b.onclick=go; inp.addEventListener('keydown',e=>{if(e.key==='Enter')go();});
  ov.appendChild(inp);ov.appendChild(b);
  setTimeout(()=>inp.focus(),80);
}
if(!TV) nameGate(); else { $('#round').textContent='Big screen'; }

/* leave cleanly */
addEventListener('pagehide',()=>{if(me.id)navigator.sendBeacon?.('/leave?id='+me.id);});

/* test hook */
window.__dg={get me(){return me},get data(){return data},get ink(){return ink}};
</script>
</body></html>)HTML";
