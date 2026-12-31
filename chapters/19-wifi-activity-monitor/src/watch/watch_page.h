#pragma once
// The dashboard the board serves: an honest, metadata-only picture of what the WiFi sees. It polls
// /state for the devices, their top apps, the trackers they hit, and the wake-up burst, and lets
// you name a device or forget it. The one lesson, stated plainly at the top: the board sees WHERE
// each device connects (the names), never WHAT it says (encrypted).

static const char WATCH_PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>WiFi Activity Monitor</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
:root{
  --bg:#0a0e14;--card:#121823;--card2:#0e141d;--line:#1f2937;--ink:#e6edf6;--mute:#8b97a9;--faint:#5b6678;
  --accent:#4ea1ff;--track:#ff5a6a;--track2:#ff8a3d;--ok:#2ee6a6;--r:16px;
  color-scheme:dark;
}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);
  font:14.5px/1.55 ui-rounded,-apple-system,"Segoe UI",Inter,system-ui,sans-serif;
  background-image:radial-gradient(900px 500px at 90% -10%,rgba(78,161,255,.10),transparent 60%),radial-gradient(700px 500px at 0% 0%,rgba(255,90,106,.07),transparent 55%);
  padding:max(14px,env(safe-area-inset-top)) 14px calc(28px + env(safe-area-inset-bottom));}
.wrap{max-width:860px;margin:0 auto}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--r)}

header{display:flex;align-items:center;gap:11px;margin:4px 0 14px}
.rec{width:11px;height:11px;border-radius:50%;background:var(--track);box-shadow:0 0 0 0 rgba(255,90,106,.5);animation:p 2s infinite;flex:none}
@keyframes p{0%{box-shadow:0 0 0 0 rgba(255,90,106,.5)}70%{box-shadow:0 0 0 8px rgba(255,90,106,0)}100%{box-shadow:0 0 0 0 rgba(255,90,106,0)}}
h1{font-size:18px;font-weight:800;letter-spacing:-.02em;margin:0}
.sub{color:var(--faint);font-size:12px;margin:1px 0 0}

.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:12px}
.stat{padding:12px 14px}
.stat .n{font-size:22px;font-weight:800;font-variant-numeric:tabular-nums}
.stat .l{color:var(--mute);font-size:11.5px;text-transform:uppercase;letter-spacing:.04em}
.stat.tk .n{color:var(--track)}

.teach{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:14px}
.teach .box{padding:12px 14px}
.teach h3{margin:0 0 7px;font-size:12.5px;letter-spacing:.02em}
.teach .see h3{color:var(--accent)}
.teach .no h3{color:var(--ok)}
.teach .ex{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;color:var(--mute);word-break:break-all;line-height:1.7}
.teach .no .ex{color:var(--faint);letter-spacing:1px}
.teach .cap{color:var(--faint);font-size:11px;margin-top:7px}

.sect{display:flex;align-items:center;gap:8px;margin:16px 2px 9px}
.sect h2{font-size:13px;font-weight:700;color:var(--mute);text-transform:uppercase;letter-spacing:.06em;margin:0}
.sect .line{flex:1;height:1px;background:var(--line)}

#feed{padding:6px}
.fi{display:flex;align-items:center;gap:9px;padding:7px 9px;border-radius:10px}
.fi+.fi{border-top:1px solid var(--card2)}
.fi .ip{font-family:ui-monospace,monospace;font-size:11px;color:var(--faint);min-width:84px}
.fi .ap{font-weight:600}
.fi .ago{margin-left:auto;color:var(--faint);font-size:11.5px}
.badge{font-size:10.5px;font-weight:700;padding:2px 7px;border-radius:999px;background:rgba(255,90,106,.14);color:var(--track);border:1px solid rgba(255,90,106,.3)}

.devs{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}
.dev{padding:13px 14px}
.dev .top{display:flex;align-items:center;gap:8px;margin-bottom:3px}
.dev .nm{font-weight:800;font-size:15px;cursor:text;border-bottom:1px dashed transparent}
.dev .nm:hover{border-bottom-color:var(--faint)}
.dev .nm.unnamed{color:var(--faint);font-weight:600}
.dev .forget{margin-left:auto;background:none;border:0;color:var(--faint);cursor:pointer;font-size:16px;line-height:1;padding:2px 4px}
.dev .forget:hover{color:var(--track)}
.dev .meta{color:var(--faint);font-size:11.5px;font-family:ui-monospace,monospace;margin-bottom:9px}
.dev .pz{display:inline-block;margin-left:6px;font-family:inherit}
.pz.bad{color:var(--track)}.pz.okp{color:var(--ok)}
.app{display:flex;align-items:center;gap:8px;margin:5px 0}
.app .an{min-width:0;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.app.tk .an{color:var(--track)}
.app .bar{height:6px;border-radius:4px;background:var(--accent);min-width:3px;opacity:.85}
.app.tk .bar{background:var(--track)}
.app .ct{color:var(--faint);font-size:11.5px;font-variant-numeric:tabular-nums;min-width:26px;text-align:right}
.wake{margin-top:10px;padding-top:9px;border-top:1px solid var(--card2)}
.wake .wl{color:var(--faint);font-size:11px;text-transform:uppercase;letter-spacing:.04em;margin-bottom:5px}
.chip{display:inline-block;font-size:11.5px;padding:3px 8px;border-radius:999px;background:var(--card2);border:1px solid var(--line);margin:0 4px 4px 0}
.empty{color:var(--faint);text-align:center;padding:30px 10px;font-size:13.5px}
@media(max-width:520px){.stats{grid-template-columns:1fr 1fr}.teach{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <span class="rec"></span>
    <div><h1>WiFi Activity Monitor</h1>
    <p class="sub" id="sub">everything below is recorded by the board, for every device on this WiFi</p></div>
  </header>

  <div class="stats">
    <div class="stat card"><div class="n" id="s-look">0</div><div class="l">lookups seen</div></div>
    <div class="stat card tk"><div class="n" id="s-track">0</div><div class="l">tracker hits</div></div>
    <div class="stat card"><div class="n" id="s-dev">0</div><div class="l">devices</div></div>
  </div>

  <div class="teach">
    <div class="box card see"><h3>✓ I can see — WHERE you go</h3>
      <div class="ex" id="t-see">the names your phone looks up…</div>
      <div class="cap">the board is your DNS server, so every name is in the clear</div></div>
    <div class="box card no"><h3>✕ I can't see — WHAT you say</h3>
      <div class="ex">●●●●●●●● ●●●● ●●●●●●●●●● ●●●●●● ●●●●●●●● ●●●● ●●●●●●●●●●●●</div>
      <div class="cap">the contents are encrypted (https) — only the names leak</div></div>
  </div>

  <div class="sect"><h2>Live</h2><div class="line"></div></div>
  <div class="card" id="feed"><div class="empty">waiting for the first lookup… join this WiFi and open an app</div></div>

  <div class="sect"><h2>Devices</h2><div class="line"></div></div>
  <div class="devs" id="devs"></div>
</div>

<script>
const $=s=>document.querySelector(s), api=p=>fetch(p).then(r=>r.json());
let ver=-1, data=null;
const esc=s=>(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const ago=s=>s<60?s+'s':s<3600?Math.floor(s/60)+'m':Math.floor(s/3600)+'h';

async function poll(){
  try{
    const j=await api('/state?v='+(ver<0?0:ver));
    if(j.ok&&!j.same){ ver=j.v; data=j; render(); }
  }catch(e){}
}
setInterval(poll,1500); poll();

function render(){
  $('#s-look').textContent=data.total;
  $('#s-track').textContent=data.trackerHits;
  $('#s-dev').textContent=data.devices.length;

  // the "I can see" panel = the most recent distinct names
  const names=[]; for(const f of data.feed){ if(!names.includes(f.app)){names.push(f.app); if(names.length>=6)break;} }
  $('#t-see').innerHTML = names.length? names.map(n=>esc(n)).join(' · ') : 'the names your phone looks up…';

  // live feed
  const feed=$('#feed');
  if(!data.feed.length){ feed.innerHTML='<div class="empty">waiting for the first lookup… join this WiFi and open an app</div>'; }
  else feed.innerHTML=data.feed.slice(0,16).map(f=>
    '<div class="fi"><span class="ip">'+esc(f.ip)+'</span><span class="ap">'+esc(f.app)+'</span>'+
    (f.tracker?'<span class="badge">tracker</span>':'')+'<span class="ago">'+ago(f.ago)+' ago</span></div>').join('');

  // devices
  const box=$('#devs');
  if(!data.devices.length){ box.innerHTML='<div class="empty">no devices yet — connect a phone to this WiFi</div>'; return; }
  box.innerHTML='';
  for(const d of data.devices){
    const max=Math.max(1,...d.apps.map(a=>a.today||a.total||0));
    const el=document.createElement('div'); el.className='dev card';
    const pz = d.trackers===0 ? '<span class="pz okp">0 trackers</span>' : '<span class="pz bad">'+d.trackers+' tracker'+(d.trackers>1?'s':'')+'</span>';
    el.innerHTML=
      '<div class="top"><span class="nm'+(d.name?'':' unnamed')+'" data-ip="'+esc(d.ip)+'">'+esc(d.name||'Unnamed device')+'</span>'+
      '<button class="forget" data-ip="'+esc(d.ip)+'" title="forget this device">✕</button></div>'+
      '<div class="meta">'+esc(d.ip)+' · '+d.total+' lookups · seen '+ago(d.seen)+' ago'+pz+'</div>'+
      d.apps.map(a=>{const w=Math.round((a.today||a.total)/max*96)+4;
        return '<div class="app'+(a.tracker?' tk':'')+'"><span class="an">'+esc(a.app)+'</span>'+
        '<span class="bar" style="width:'+w+'px"></span><span class="ct">'+(a.today||a.total)+'</span></div>';}).join('')+
      (d.wake.length?'<div class="wake"><div class="wl">⚡ woke up and contacted</div>'+d.wake.map(w=>'<span class="chip">'+esc(w)+'</span>').join('')+'</div>':'');
    box.appendChild(el);
  }
  // wire up rename + forget
  box.querySelectorAll('.nm').forEach(n=>n.addEventListener('click',()=>rename(n.dataset.ip,n.textContent)));
  box.querySelectorAll('.forget').forEach(b=>b.addEventListener('click',()=>forget(b.dataset.ip)));
}

function rename(ip,cur){
  const name=prompt('Name this device',cur==='Unnamed device'?'':cur);
  if(name==null)return;
  fetch('/name?ip='+encodeURIComponent(ip)+'&name='+encodeURIComponent(name)).then(()=>{ver=-1;poll();});
}
function forget(ip){
  if(!confirm('Forget '+ip+'? It will reappear on its next lookup.'))return;
  fetch('/forget?ip='+encodeURIComponent(ip)).then(()=>{ver=-1;poll();});
}
window.__ws={get data(){return data}};
</script>
</body></html>)HTML";
