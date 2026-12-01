#pragma once
// The page: send text to the LED, see what you key on BOOT, practice, and a chart of the codes.

static const char MORSE_PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Morse</title>
<style>
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
[hidden]{display:none!important}
:root{--bg:#f5f6f8;--card:#fff;--line:#e2e5ea;--ink:#141821;--mute:#667085;--acc:#2563eb;--acc-ink:#fff;--soft:#eef3ff;
 --ok:#16a34a;--bad:#dc2626;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--card:#161b22;--line:#2a313c;--ink:#e8ecf2;--mute:#8b95a7;
 --acc:#3b82f6;--acc-ink:#fff;--soft:#1b2433;--ok:#22c55e;--bad:#f87171;color-scheme:dark}}
body{background:var(--bg);color:var(--ink);font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,system-ui,sans-serif;
 padding:max(16px,env(safe-area-inset-top)) 16px 28px;-webkit-font-smoothing:antialiased}
.wrap{max-width:560px;margin:0 auto}
header{display:flex;align-items:center;gap:12px;margin-bottom:16px}
.mark{width:36px;height:36px;border-radius:10px;background:var(--acc);display:grid;place-items:center;flex:none}
.mark svg{width:20px;height:20px;stroke:#fff;fill:#fff;stroke-width:0}
h1{font-size:19px;font-weight:650}.sub{color:var(--mute);font-size:13px}
.tabs{display:flex;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:4px;margin-bottom:14px}
.tabs button{flex:1;background:transparent;color:var(--mute);padding:9px}.tabs button.on{background:var(--soft);color:var(--acc)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin-bottom:14px}
h2{font-size:14px;font-weight:650;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center}
textarea,input[type=text]{width:100%;font:inherit;padding:11px 12px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--ink);resize:none}
button{font:inherit;font-weight:600;padding:10px 16px;border-radius:10px;border:0;background:var(--acc);color:var(--acc-ink);cursor:pointer}
button.ghost{background:transparent;color:var(--mute);border:1px solid var(--line);padding:6px 12px;font-size:13px}
.row{display:flex;gap:10px;align-items:center;margin-top:10px}.grow{flex:1}
.speed{display:flex;align-items:center;gap:10px;color:var(--mute);font-size:14px}.speed input{flex:1}
.letters{display:flex;flex-wrap:wrap;gap:6px 10px;margin-top:12px;min-height:24px}
.l{display:flex;flex-direction:column;align-items:center;font-weight:650;color:var(--mute)}
.l i{font-style:normal;font-family:ui-monospace,Menlo,monospace;font-size:12px;letter-spacing:.22em}
.l.now{color:var(--acc)}.l.sent{color:var(--ink)}
.keyed{font-family:ui-monospace,Menlo,monospace;font-size:26px;min-height:40px;word-break:break-all;letter-spacing:.06em}
.sym{font-family:ui-monospace,Menlo,monospace;font-size:22px;color:var(--acc);min-height:30px;letter-spacing:.2em}
.big{font-size:64px;font-weight:750;text-align:center;line-height:1.1;min-height:72px}
.score{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;text-align:center;margin-top:12px}
.score b{display:block;font-size:22px}.score span{color:var(--mute);font-size:12px}
.right{color:var(--ok)}.wrong{color:var(--bad)}
.chart{display:grid;grid-template-columns:repeat(auto-fill,minmax(84px,1fr));gap:6px}
.chart div{display:flex;justify-content:space-between;padding:6px 9px;border-radius:8px;background:var(--bg);font-size:14px}
.chart i{font-style:normal;font-family:ui-monospace,Menlo,monospace;color:var(--mute);letter-spacing:.22em}
.hint{color:var(--mute);font-size:13px;margin-top:8px}
</style></head><body><div class="wrap">
<header><div class="mark"><svg viewBox="0 0 24 24"><circle cx="5" cy="12" r="2.2"/><rect x="9" y="10" width="10" height="4" rx="2"/></svg></div>
<div><h1>Morse</h1><div class="sub">The blue LED talks, the BOOT button listens</div></div></header>

<div class="tabs"><button id="tFree" class="on">Send and key</button><button id="tPractice">Practice</button></div>

<div id="free">
 <div class="card"><h2>Send to the LED</h2>
  <textarea id="text" rows="2" maxlength="48" placeholder="Type a word or two"></textarea>
  <div class="row"><button id="send">Blink it</button><button class="ghost" id="stop">Stop</button></div>
  <div class="letters" id="letters"></div></div>
 <div class="card"><h2>What you keyed <button class="ghost" id="clear">Clear</button></h2>
  <div class="keyed" id="keyed"></div><div class="sym" id="sym"></div>
  <div class="hint">Press BOOT short for a dot, long for a dash. Pause to end a letter, pause longer for a space.</div></div>
</div>

<div id="practice" hidden>
 <div class="card"><h2>Key back the letter <button class="ghost" id="again">Blink again</button></h2>
  <div class="big" id="answer">&nbsp;</div><div class="sym" id="psym" style="text-align:center"></div>
  <div class="hint" style="text-align:center" id="pnote">Watch the LED, then key the letter on BOOT.</div>
  <div class="score"><div><b class="right" id="right">0</b><span>right</span></div><div><b class="wrong" id="wrong">0</b><span>wrong</span></div>
  <div><b id="streak">0</b><span>in a row</span></div><div><b id="best">0</b><span>best</span></div></div></div>
</div>

<div class="card"><div class="speed">Speed <input type="range" id="wpm" min="5" max="25"> <span id="wpmv"></span></div></div>
<div class="card"><h2>The codes</h2><div class="chart" id="chart"></div></div>
</div>
<script>
const $=id=>document.getElementById(id);
const CODE={A:'.-',B:'-...',C:'-.-.',D:'-..',E:'.',F:'..-.',G:'--.',H:'....',I:'..',J:'.---',K:'-.-',L:'.-..',M:'--',N:'-.',O:'---',P:'.--.',Q:'--.-',R:'.-.',S:'...',T:'-',U:'..-',V:'...-',W:'.--',X:'-..-',Y:'-.--',Z:'--..',
 0:'-----',1:'.----',2:'..---',3:'...--',4:'....-',5:'.....',6:'-....',7:'--...',8:'---..',9:'----.'};
const pretty=s=>s.replace(/\./g,'·').replace(/-/g,'–');
let v=0,S=null,timer=0,lastAnswerKey='';
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
async function call(path,data){const r=await fetch(path,data?{method:'POST',body:new URLSearchParams(data)}:{});return r.json();}
$('chart').innerHTML=[...'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'].map(k=>'<div><b>'+k+'</b><i>'+pretty(CODE[k])+'</i></div>').join('');
function render(){
 const pr=S.mode==='practice';
 $('free').hidden=pr;$('practice').hidden=!pr;$('tFree').className=pr?'':'on';$('tPractice').className=pr?'on':'';
 if(document.activeElement!==$('wpm'))$('wpm').value=S.wpm;$('wpmv').textContent=S.wpm+' wpm';
 // the text being sent, letter by letter, the current one lit
 let idx=0;$('letters').innerHTML=pr?'':[...S.text].map((c,i)=>c===' '?'<div class="l">&nbsp;</div>':
  '<div class="l '+(S.at<0?'sent':i<S.at?'sent':i===S.at?'now':'')+'">'+esc(c)+'<i>'+pretty(CODE[c]||'')+'</i></div>').join('');
 $('keyed').textContent=S.keyed||' ';$('sym').textContent=pretty(S.sym)||' ';$('psym').textContent=pretty(S.sym)||' ';
 $('right').textContent=S.right;$('wrong').textContent=S.wrong;$('streak').textContent=S.streak;$('best').textContent=S.best;
 const key=S.right+'/'+S.wrong;
 if(pr&&S.answer&&key!==lastAnswerKey){lastAnswerKey=key;
  const ok=S.streak>0;$('answer').innerHTML='<span class="'+(ok?'right':'wrong')+'">'+esc(S.answer)+'</span>';
  $('pnote').textContent=ok?'Right. Here comes the next one.':'Not quite. Watch the next one.';}
 if(pr&&!S.answer){$('answer').innerHTML='&nbsp;';$('pnote').textContent='Watch the LED, then key the letter on BOOT.';}
}
async function poll(){clearTimeout(timer);let again=1500;
 try{const j=await call('/state?v='+v);if(j.ok&&!j.same){S=j;v=j.v;render();}
  if(S&&(S.at>=0||S.sym||S.mode==='practice'))again=200;else again=500;}catch(e){again=3000;}
 timer=setTimeout(poll,again);}
async function act(path,data){const j=await call(path,data);if(j.ok){S=j;v=j.v;render();poll();}return j;}
$('send').onclick=()=>act('/send',{text:$('text').value});
$('stop').onclick=()=>act('/stop');
$('clear').onclick=()=>act('/clear');
$('again').onclick=()=>act('/again');
$('tFree').onclick=()=>act('/mode',{m:'free'});
$('tPractice').onclick=()=>{lastAnswerKey='0/0';act('/mode',{m:'practice'});};
$('wpm').oninput=()=>$('wpmv').textContent=$('wpm').value+' wpm';
$('wpm').onchange=()=>act('/speed',{wpm:$('wpm').value});
document.addEventListener('visibilitychange',()=>{if(!document.hidden)poll();});
poll();
</script></body></html>)HTML";
