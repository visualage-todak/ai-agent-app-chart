import json

data = json.load(open("data.json"))
covers_ok = set(json.load(open("covers_ok.json")))
# 기준값 자체가 축약 수치(8.6K 등)인 항목. 재수집값이 오면 postApprox가 덮는다.
APPROX_BASE = {95}
apps = []
for id_, name, handle, sns, agent, base, prev, url in data:
    apps.append({
        "id": id_, "name": name, "handle": handle, "sns": sns,
        "agent": agent, "base": base, "prev": prev, "url": url,
        "cover": f"covers/{id_}.jpg" if str(id_) in covers_ok else None,
        "approx": id_ in APPROX_BASE,
    })

html = r"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI AGENT APP CHART — Claude·Codex·Cursor가 만든 앱, 누가 1위?</title>
<meta name="description" content="Threads와 X에서 자랑하던 AI 에이전트 앱 119개가 한 차트에서 겨룹니다. 하트 하나로 순위가 뒤집히고, 60초마다 전원이 같은 순위를 봅니다. 내 앱도 NEW로 바로 올릴 수 있어요.">
<meta property="og:type" content="website">
<meta property="og:title" content="AI AGENT APP CHART — AI가 만든 앱, 누가 1위?">
<meta property="og:description" content="Claude·Codex·Cursor가 만든 앱 119개 순위전. 하트 하나로 순위가 뒤집힌다. 내 앱도 등록 즉시 NEW로 데뷔!">
<meta property="og:url" content="https://ai-agent-app-chart.vercel.app">
<meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0a0a0a;color:#f5f5f5;font-family:-apple-system,'Apple SD Gothic Neo','Malgun Gothic',sans-serif}
.wrap{max-width:760px;margin:0 auto;padding:0 16px 60px}
header{padding:34px 0 20px;border-bottom:4px solid #fff;position:relative;overflow:hidden}
.kicker{color:#ff3b57;font-family:Oswald,sans-serif;letter-spacing:.35em;font-size:13px;font-weight:700}
h1{font-family:Oswald,sans-serif;font-size:clamp(52px,13vw,96px);line-height:.95;font-weight:700;text-transform:uppercase;margin:10px 0;text-shadow:4px 4px 0 #ff3b57}
h1 .dot{color:#ff3b57}
.sub{color:#bbb;font-size:15px;line-height:1.55}
.hot{position:absolute;top:26px;right:0;background:#ff3b57;color:#fff;font-family:Oswald,sans-serif;font-weight:700;padding:6px 12px;transform:rotate(6deg);font-size:15px}
.mascots{display:flex;flex-wrap:wrap;gap:10px 14px;margin:22px 0 4px}
.mascot{text-align:center;width:56px}
.mascot .face{width:44px;height:44px;margin:0 auto;border-radius:46% 54% 52% 48%/52% 46% 54% 48%;position:relative;animation:bob 2.2s ease-in-out infinite}
.mascot .face::before,.mascot .face::after{content:"";position:absolute;top:16px;width:6px;height:8px;border-radius:50%;background:#111}
.mascot .face::before{left:12px}.mascot .face::after{right:12px}
.mascot .mouth{position:absolute;left:50%;top:27px;width:14px;height:7px;border:2px solid #111;border-top:0;border-radius:0 0 12px 12px;transform:translateX(-50%)}
.mascot span{display:inline-block;margin-top:5px;background:#fff;color:#111;font-size:10px;font-weight:700;padding:2px 6px;border-radius:3px}
@keyframes bob{0%,100%{transform:translateY(0) rotate(-2deg)}50%{transform:translateY(-5px) rotate(2deg)}}
.live{display:flex;align-items:center;gap:10px;padding:14px 0;font-size:13px;color:#bbb;flex-wrap:wrap}
.live .dotlive{width:9px;height:9px;border-radius:50%;background:#ff3b57;animation:pulse 1.2s infinite}
@keyframes pulse{50%{opacity:.25}}
.live b{color:#fff}
.live button{margin-left:auto;background:#fff;color:#111;border:0;font-weight:700;padding:7px 14px;border-radius:20px;cursor:pointer;font-size:13px}
.row{display:flex;align-items:center;gap:14px;padding:12px 4px;border-bottom:1px solid #262626}
.rank{font-family:Oswald,sans-serif;font-size:34px;font-weight:700;width:52px;text-align:center;flex:none}
.move{width:34px;text-align:center;font-size:12px;font-weight:700;flex:none}
.up{color:#2ee06f}.down{color:#ff3b57}.same{color:#666}
.cover{width:64px;height:64px;flex:none;border-radius:6px;object-fit:cover;background:#222}
.cover-init{display:flex;align-items:center;justify-content:center;font-family:Oswald,sans-serif;font-size:26px;font-weight:700;color:#fff}
.info{flex:1;min-width:0;display:block;color:inherit;text-decoration:none;padding:6px 0;cursor:pointer;-webkit-tap-highlight-color:transparent}
.info:active .name{color:#7ab8ff}
.name{font-weight:700;font-size:16px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.meta{color:#999;font-size:12.5px;margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.meta .orig{color:#7ab8ff;font-weight:700}
.badge{display:inline-block;font-size:10px;font-weight:800;padding:1px 6px;border-radius:3px;vertical-align:1px}
.b-threads{background:#fff;color:#111}.b-x{background:#333;color:#fff;border:1px solid #555}
.like{flex:none;text-align:center;background:none;border:0;cursor:pointer;color:#fff}
.like .heart{font-size:24px;line-height:1;color:#555;transition:transform .15s}
.like.liked .heart{color:#ff3b57}
.like:active .heart{transform:scale(1.35)}
.like .cnt{font-family:Oswald,sans-serif;font-size:15px;font-weight:700;margin-top:2px}
footer{color:#777;font-size:12px;line-height:1.7;padding-top:22px}
.flash{animation:flash 1.2s}
.new{color:#ffd23e}
.regbtn{display:block;width:100%;background:#ff3b57;color:#fff;border:0;font-weight:800;font-size:16px;padding:14px;border-radius:10px;cursor:pointer;margin:6px 0 14px}
.regform{display:none;background:#161616;border:1px solid #333;border-radius:12px;padding:16px;margin-bottom:16px}
.regform.open{display:block}
.regform h2{font-size:17px;margin-bottom:12px}
.regform label{display:block;font-size:12.5px;color:#bbb;margin:10px 0 4px}
.regform input,.regform select{width:100%;background:#0a0a0a;border:1px solid #444;color:#fff;border-radius:8px;padding:11px;font-size:15px}
.regform .submit{width:100%;background:#fff;color:#111;border:0;font-weight:800;font-size:15px;padding:13px;border-radius:10px;cursor:pointer;margin-top:16px}
.regform .submit:disabled{opacity:.5}
.regmsg{font-size:13px;margin-top:10px;min-height:18px}
.regmsg.err{color:#ff7a90}.regmsg.ok{color:#2ee06f}
.sub b{color:#fff}
.sub .hook{color:#ffd23e;font-weight:800}
.regbtn small{display:block;font-size:12.5px;font-weight:600;opacity:.92;margin-top:3px}
.regintro{font-size:13.5px;color:#bbb;line-height:1.6;margin-bottom:6px}
.regintro b{color:#ffd23e}
.sharebar{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 14px}
.sharebar button{flex:1;min-width:100px;background:#161616;color:#fff;border:1px solid #444;font-weight:700;font-size:13.5px;padding:11px 8px;border-radius:10px;cursor:pointer}
.sharebar button:active{background:#262626}
.gap{color:#ffd23e;font-size:12px;font-weight:700;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rowshare{flex:none;background:none;border:1px solid #444;color:#ccc;font-size:11.5px;font-weight:700;padding:7px 9px;border-radius:16px;cursor:pointer}
.rowshare:active{background:#262626;color:#fff}
.toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(20px);background:#fff;color:#111;font-weight:800;font-size:14px;padding:12px 20px;border-radius:24px;opacity:0;pointer-events:none;transition:.25s;z-index:50;max-width:90vw;text-align:center}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
.tabs{display:flex;gap:6px;margin:4px 0 10px;background:#161616;border:1px solid #333;border-radius:12px;padding:4px}
.tabs button{flex:1;background:none;border:0;color:#bbb;font-weight:800;font-size:14px;padding:10px 6px;border-radius:9px;cursor:pointer}
.tabs button.on{background:#fff;color:#111}
.tabnote{color:#999;font-size:12.5px;line-height:1.5;margin:0 2px 10px}
.tabnote b{color:#ffd23e}
.mascot{cursor:pointer;background:none;border:0;color:inherit;font:inherit;padding:0;border-radius:10px}
.mascot.on span{background:#ffd23e}
.mascot.off{opacity:.35}
.mascot em{display:block;font-style:normal;font-size:10px;color:#999;margin-top:2px}
.filterbar{display:none;align-items:center;gap:8px;font-size:13px;color:#bbb;margin:0 2px 10px}
.filterbar.show{display:flex}
.filterbar button{background:none;border:1px solid #444;color:#fff;border-radius:14px;padding:4px 10px;font-size:12px;font-weight:700;cursor:pointer}
.orig-likes{color:#888;font-size:11.5px;margin-top:2px}
.like .unit{font-size:10px;color:#888;font-weight:700}
@media (max-width:600px){
 header{padding:22px 0 14px}
 h1{font-size:clamp(40px,12vw,64px);margin:8px 0 6px}
 .kicker{font-size:11px;letter-spacing:.2em}
 .hot{top:18px;font-size:13px}
 .sub{font-size:13.5px}
 .mascots{flex-wrap:nowrap;overflow-x:auto;gap:8px;margin:14px -16px 0;padding:0 16px 4px;scrollbar-width:none}
 .mascots::-webkit-scrollbar{display:none}
 .mascot{width:52px;flex:none}
 .mascot .face{width:34px;height:34px}
 .mascot .face::before,.mascot .face::after{top:12px;width:5px;height:6px}
 .mascot .face::before{left:9px}.mascot .face::after{right:9px}
 .mascot .mouth{top:20px;width:11px;height:6px}
 .live{padding:10px 0;font-size:12px}
 .regbtn{padding:11px;font-size:15px;margin:2px 0 10px}
 .regbtn small{display:none}
 .row{gap:9px;padding:10px 2px}
 .rank{font-size:26px;width:34px}
 .move{width:28px;font-size:11px}
 .cover{width:48px;height:48px}
 .cover-init{font-size:20px}
 .rowshare{padding:6px 7px}
}
.name{white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;line-height:1.3}
.gap{white-space:normal}
.regdivider{margin:18px 0 4px;padding:12px 14px;border-radius:12px;background:#1a1408;border:1px dashed #ffd23e;color:#ffd23e;font-weight:800;font-size:14px}
.regdivider small{display:block;color:#bba;font-weight:600;font-size:12px;margin-top:3px}
.invlink{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;background:#f5efe3;color:#111;text-decoration:none;font-weight:900;font-size:15px;border-radius:12px;padding:12px 14px;margin:4px 0 10px;border:2px dashed #c9bfae}
.invlink span{font-weight:600;font-size:12.5px;color:#555}
@keyframes flash{0%{background:#3a0d16}100%{background:transparent}}
</style>
</head>
<body>
<div class="wrap">
<header>
<div class="hot">LIVE 순위전</div>
<div class="kicker">THREADS × X · 바이브코딩 앱 순위전</div>
<h1>AI Agent<br>App Chart<span class="dot">.</span></h1>
<p class="sub"><span class="hook">Claude·Codex·Cursor가 만든 앱, 누가 1위?</span><br>Threads와 X에서 자랑하던 앱 <b id="count-sub">__COUNT__개</b>가 한 차트에서 겨룬다.<br><b>원글 인기 순위와, 차트 하트만 세는 하트 순위.</b> 하트 순위는 하트 하나면 바로 역전. 위 캐릭터를 누르면 그 도구로 만든 앱만 보여요.</p>
<div class="mascots" id="mascots"></div>
</header>
<div class="live">
<span class="dotlive"></span><b>LIVE</b>
<span id="status">불러오는 중…</span>
<span>겨루는 앱 <b id="count">__COUNT__개</b></span>
<button id="refresh">지금 갱신</button>
</div>
<a class="invlink" href="invites.html">🎟 AI 초대권 나눔 · AI Agent Invites <span>뮤즈·피클·키링·Cue 코드 무료로 주고받기 · Free invite codes →</span></a>
<button class="regbtn" id="regtoggle">🚀 내 앱도 차트에 올리기<small>등록 즉시 NEW로 등장 · 100위 밖이어도 OK, 하트 받으면 위로!</small></button>
<section class="regform" id="regform">
<h2>내 앱, 차트에 데뷔시키기</h2>
<p class="regintro">Threads/X에 올린 앱 게시물 링크만 있으면 끝. 등록 즉시 <b>NEW 배지</b> 달고 차트에 뜨고, 하트를 받을수록 순위가 오른다. 자랑은 했으니, 이제 겨뤄보자.</p>
<label>앱 이름 *</label><input id="f-name" maxlength="60" placeholder="예: 나의 할 일 앱">
<label>SNS *</label><select id="f-sns"><option value="threads">Threads</option><option value="x">X</option></select>
<label>게시자 아이디 *</label><input id="f-handle" maxlength="30" placeholder="@ 없이 입력">
<label>에이전트명 (선택)</label><input id="f-agent" maxlength="40" placeholder="예: Claude Code, 비우면 미확인">
<label>원문 URL *</label><input id="f-url" maxlength="500" placeholder="https://www.threads.com/@.../post/...">
<label>스크린샷 이미지 URL (선택)</label><input id="f-cover" maxlength="500" placeholder="비우면 이니셜 커버">
<button class="submit" id="regsubmit">NEW로 차트에 올리기</button>
<div class="regmsg" id="regmsg"></div>
</section>
<div class="tabs" role="tablist">
<button id="tab-orig" class="on" role="tab">🔥 원글 인기</button>
<button id="tab-heart" role="tab">❤️ 하트 순위</button>
</div>
<p class="tabnote" id="tabnote"></p>
<div class="filterbar" id="filterbar"><span id="filtertext"></span><button id="filterclear">전체 보기</button></div>
<main id="chart"></main>
<div class="sharebar" style="margin-top:18px">
<button id="share-copy">🔗 링크 복사</button>
<button id="share-threads">Threads에 공유</button>
<button id="share-x">X에 공유</button>
</div>
<footer>
'하트 순위'는 이 차트에서 받은 하트만 셉니다(동점이면 원글 좋아요가 많은 순). '원글 인기'는 Threads/X 원문 좋아요(최대 1시간 캐시 재수집, 수집값보다 낮아져도 재수집값 사용·축약 수치는 ~ 근사값·재수집 실패 시 수집값 유지)에 차트 하트를 더한 순위입니다. 하트는 방문자 전원이 공유하고, 기기당 앱별 1회만 눌립니다.<br>
친구 앱이 보이면 하트 눌러주고, 내 앱이 없으면 지금 등록해서 NEW로 데뷔시켜보세요. 앱 이름 영역을 누르면 Threads/X 원문으로 이동합니다.
</footer>
</div>
<div class="toast" id="toast"></div>
<script>
let APPS = __APPS__;
const MASCOTS = [["Claude","#e8916d"],["Codex","#7ab8ff"],["Gemini","#8f7bff"],["Lovable","#ff7ab8"],["Cursor","#e8e8e8"],["Manus","#2ee0c8"],["Dots","#ffd23e"],["Duet","#b8e62e"],["Mini","#ff9f43"],["Genspark","#4dd2ff"]];
let mode = "orig";
let filter = null;
function agentMatch(a, n){ return String(a.agent||"").toLowerCase().includes(n.toLowerCase()); }
function renderMascots(){
  document.getElementById("mascots").innerHTML = MASCOTS.map(([n,c],i)=>{
    const k = APPS.filter(a=>agentMatch(a,n)).length;
    const cls = filter===n ? "on" : (filter && filter!==n) || !k ? "off" : "";
    return `<button class="mascot ${cls}" data-agent="${n}" aria-pressed="${filter===n}"><div class="face" style="background:${c};animation-delay:${i*0.18}s"><div class="mouth"></div></div><span>${n}</span><em>${k}개</em></button>`;
  }).join("");
  document.querySelectorAll(".mascot").forEach(b=>b.onclick=()=>{
    const n = b.dataset.agent;
    filter = filter===n ? null : n;
    render(null);
  });
}

let counts = {};
let postLikes = {};
let postApprox = {};
let liked = new Set(JSON.parse(localStorage.getItem("liked")||"[]"));
let prevOrder = null;
let countdown = 60;

const CHART_LIMIT = 100;
function hearts(a){ return counts[a.id]||0; }
// 재수집한 원문 좋아요가 기준값보다 낮아도 그 값을 쓴다. 재수집 실패 시에만 기준값 유지.
function origLikes(a){ return Object.prototype.hasOwnProperty.call(postLikes, a.id) ? postLikes[a.id] : (a.base||0); }
function origApprox(a){ return Object.prototype.hasOwnProperty.call(postLikes, a.id) ? !!postApprox[a.id] : !!a.approx; }
function total(a){ return origLikes(a) + hearts(a); }
function score(a){ return mode==="heart" ? hearts(a) : total(a); }
function fmt(n){ return n>=10000 ? (n/10000).toFixed(n>=100000?0:1).replace(/\.0$/,"")+"만" : n>=1000 ? (n/1000).toFixed(1).replace(/\.0$/,"")+"천" : String(n); }
const firstRank = {heart:{}, orig:{}};
let ready = false, likesLoaded = false, postLoaded = false;
function markReady(){ if(!ready && likesLoaded && postLoaded){ ready = true; render(null); } }
function esc(s){ return s.replace(/[&<>"]/g, c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])); }

const SITE = "https://ai-agent-app-chart.vercel.app";
let lastSorted = [];
function toast(msg){
  const el = document.getElementById("toast");
  el.textContent = msg; el.classList.add("show");
  clearTimeout(toast._t); toast._t = setTimeout(()=>el.classList.remove("show"), 2400);
}
async function copyText(text, doneMsg){
  try{ await navigator.clipboard.writeText(text); toast(doneMsg); }
  catch(e){
    const ta = document.createElement("textarea");
    ta.value = text; document.body.appendChild(ta); ta.select();
    try{ document.execCommand("copy"); toast(doneMsg); }catch(_){ toast("복사가 막혔어. 주소창 링크를 직접 복사해줘"); }
    ta.remove();
  }
}
function chartShareText(){
  const top = lastSorted[0];
  const crown = top ? ` 지금 1위는 「${top.name}」!` : "";
  return `AI 에이전트가 만든 앱 ${APPS.length}개 순위전 🔥 Claude·Codex·Cursor 앱 중 누가 1위?${crown} 하트 하나로 순위가 뒤집힌다 👉 ${SITE}`;
}
function entryShareText(a){
  const idx = lastSorted.findIndex(x=>String(x.id)===String(a.id));
  const rank = idx >= 0 ? idx + 1 : null;
  return rank
    ? `AI 에이전트 앱 차트에서 「${a.name}」 현재 ${rank}위! 하트 눌러서 순위 올려줘 👉 ${SITE}`
    : `AI 에이전트 앱 차트에 「${a.name}」이(가) NEW로 떴다! 하트 눌러줘 👉 ${SITE}`;
}

function render(flashIds){
  document.getElementById("count").textContent = APPS.length + "개";
  document.getElementById("count-sub").textContent = APPS.length + "개";
  renderMascots();
  document.getElementById("tab-heart").classList.toggle("on", mode==="heart");
  document.getElementById("tab-orig").classList.toggle("on", mode==="orig");
  document.getElementById("tabnote").innerHTML = mode==="heart"
    ? "이 차트에서 받은 <b>하트만</b> 셉니다. 하트 하나로 순위가 바로 바뀌어요."
    : "Threads/X 원문 좋아요 + 차트 하트. 이미 유명한 글이 위에 있어요.";
  const sorted = [...APPS].sort((x,y)=> score(y)-score(x) || origLikes(y)-origLikes(x) || x.prev-y.prev || (x.createdAt||0)-(y.createdAt||0));
  lastSorted = sorted;
  const fr = firstRank[mode];
  if(ready) sorted.forEach((a,i)=>{ if(!(a.id in fr)) fr[a.id] = i+1; });
  const fb = document.getElementById("filterbar");
  fb.classList.toggle("show", !!filter);
  if(filter) document.getElementById("filtertext").textContent = `${filter}로 만든 앱만 보는 중`;
  const topScore = score(sorted[0]);
  // 차트는 100위까지, 직접 등록한 앱은 순위와 상관없이 전부 보여 준다.
  const shown = sorted.map((a,i)=>[a,i+1]).filter(([a,rank])=>(rank<=CHART_LIMIT || a.isNew) && (!filter || agentMatch(a,filter)));
  let dividerDone = false;
  document.getElementById("chart").innerHTML = shown.length ? shown.map(([a,rank])=>{
    const divider = rank > CHART_LIMIT && !dividerDone ? (dividerDone = true, `<div class="regdivider">✨ 100위 밖이어도 계속 보여요 · 직접 등록한 앱<small>하트를 받으면 위로 올라가요</small></div>`) : "";
    const diff = ready && (a.id in fr) ? fr[a.id] - rank : 0;
    const move = a.isNew ? `<div class="move new">NEW</div>` : diff>0 ? `<div class="move up">▲${diff}</div>` : diff<0 ? `<div class="move down">▼${-diff}</div>` : `<div class="move same">—</div>`;
    const cover = a.cover
      ? `<img class="cover" src="${esc(a.cover)}" alt="" loading="lazy" onerror="this.outerHTML='<div class=\\'cover cover-init\\' style=\\'background:${a.sns==="x"?"#333":"#444"}\\'>${esc(a.name[0]||"?")}</div>'">`
      : `<div class="cover cover-init" style="background:${a.sns==="x"?"#333":"#444"}">${esc(a.name[0]||"?")}</div>`;
    const need = topScore - score(a) + 1;
    const gap = rank === 1
      ? `<div class="gap">👑 현재 1위 · 뒤집히기 전에 하트 지켜줘</div>`
      : score(a) >= topScore
        ? `<div class="gap">1위와 동점! 하트 하나로 역전 가능</div>`
        : `<div class="gap">하트 ${need}개면 1위</div>`;
    const sub = mode==="heart" && origLikes(a) ? `<div class="orig-likes">원글 좋아요 ${origApprox(a)?"~":""}${fmt(origLikes(a))}</div>` : "";
    return `${divider}<div class="row ${flashIds&&flashIds.has(a.id)?"flash":""}">
      <div class="rank">${rank}</div>${move}${cover}
      <a class="info" href="${esc(a.url)}"><div class="name">${esc(a.name)}</div>
      <div class="meta"><span class="badge b-${a.sns}">${a.sns==="x"?"X":"Threads"}</span> @${esc(a.handle)} · ${esc(a.agent||"미확인")} · <span class="orig">원문 ↗</span></div>${gap}${sub}</a>
      <button class="rowshare" data-id="${a.id}" aria-label="이 앱 공유">↗</button>
      <button class="like ${liked.has(a.id)?"liked":""}" data-id="${a.id}" aria-label="하트">
        <div class="heart">♥</div><div class="cnt">${mode==="orig"&&origApprox(a)?"~":""}${fmt(score(a))}</div>
      </button></div>`;
  }).join("") : `<p class="tabnote" style="padding:20px 2px">${esc(filter)}로 만든 앱이 아직 없어요. 첫 번째로 등록해 보세요!</p>`;
  document.querySelectorAll(".like").forEach(b=>b.onclick=()=>like(/^\d+$/.test(b.dataset.id)?Number(b.dataset.id):b.dataset.id));
  document.querySelectorAll(".rowshare").forEach(b=>b.onclick=async ()=>{
    const a = APPS.find(x=>String(x.id)===b.dataset.id);
    if(!a) return;
    const text = entryShareText(a);
    if(navigator.share){ try{ await navigator.share({title:"AI AGENT APP CHART", text, url:SITE}); return; }catch(e){ if(e.name==="AbortError") return; } }
    copyText(text, "공유 문구 복사 완료! 붙여넣어 자랑해줘");
  });
}

document.getElementById("tab-heart").onclick = ()=>{ mode="heart"; render(null); };
document.getElementById("tab-orig").onclick = ()=>{ mode="orig"; render(null); };
document.getElementById("filterclear").onclick = ()=>{ filter=null; render(null); };

function savedRegistered(){
  try { const v = JSON.parse(localStorage.getItem("registered") || "[]"); return Array.isArray(v) ? v.filter(a => a && a.id && a.name && a.url && a.isNew) : []; }
  catch(e) { return []; }
}

async function load(){
  try{
    const r = await fetch("/api/likes");
    const j = await r.json();
    counts = j.counts || {};
    if (Array.isArray(j.registered)) {
      const base = APPS.filter(a => !a.isNew);
      let reg = j.registered;
      // 서버가 등록 목록을 다 못 읽은 경우엔 이미 보이던 등록 앱을 지우지 않는다.
      if (j.registeredComplete === false) {
        const prev = APPS.filter(a => a.isNew).concat(savedRegistered());
        prev.forEach(a => { if (!reg.some(r => r.id === a.id)) reg = reg.concat([a]); });
      } else {
        try { localStorage.setItem("registered", JSON.stringify(reg)); } catch(e) {}
      }
      APPS = base.concat(reg);
    }
    render(null);
    likesLoaded = true; markReady();
    const t = new Date(j.updatedAt);
    document.getElementById("status").textContent =
      `마지막 갱신 ${t.toLocaleTimeString("ko-KR")} · 다음 갱신까지 ${countdown}초`;
  }catch(e){
    document.getElementById("status").textContent = "갱신 실패, 다시 시도 중…";
  }
}

async function like(id){
  if(liked.has(id)) return;
  liked.add(id);
  localStorage.setItem("liked", JSON.stringify([...liked]));
  counts[id] = (counts[id]||0) + 1;
  render(new Set([id]));
  try{
    const r = await fetch("/api/like",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id})});
    const j = await r.json();
    if(typeof j.value === "number"){ counts[id] = j.value; render(new Set([id])); }
  }catch(e){}
}

document.getElementById("regtoggle").onclick = ()=>{
  document.getElementById("regform").classList.toggle("open");
};
document.getElementById("regsubmit").onclick = async ()=>{
  const btn = document.getElementById("regsubmit");
  const msg = document.getElementById("regmsg");
  const payload = {
    name: document.getElementById("f-name").value.trim(),
    sns: document.getElementById("f-sns").value,
    handle: document.getElementById("f-handle").value.trim(),
    agent: document.getElementById("f-agent").value.trim(),
    url: document.getElementById("f-url").value.trim(),
    cover: document.getElementById("f-cover").value.trim(),
  };
  btn.disabled = true; msg.className = "regmsg"; msg.textContent = "등록 중…";
  try{
    const r = await fetch("/api/register",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    const j = await r.json();
    if(!r.ok) throw new Error(j.error || "등록 실패");
    APPS = APPS.concat([j.entry]);
    counts[j.entry.id] = 0;
    render(new Set([j.entry.id]));
    msg.className = "regmsg ok";
    msg.textContent = "🎉 데뷔 완료! NEW로 차트에 떴어. 다른 사람 화면에도 1분 안에 보여. 이제 공유 버튼으로 하트를 모아봐!";
    ["f-name","f-handle","f-agent","f-url","f-cover"].forEach(id=>document.getElementById(id).value="");
  }catch(e){
    msg.className = "regmsg err"; msg.textContent = e.message;
  }
  btn.disabled = false;
};
document.getElementById("share-copy").onclick = ()=>copyText(chartShareText(), "공유 문구 복사 완료! 붙여넣어 퍼뜨려줘");
document.getElementById("share-threads").onclick = ()=>{
  location.href = "https://www.threads.net/intent/post?text=" + encodeURIComponent(chartShareText());
};
document.getElementById("share-x").onclick = ()=>{
  location.href = "https://x.com/intent/post?text=" + encodeURIComponent(chartShareText());
};
document.getElementById("refresh").onclick = ()=>{ countdown = 60; load(); };
async function loadPostLikes(){
  try{
    let batch = 0, totalBatches = 1;
    while(batch < totalBatches){
      const r = await fetch("/api/postlikes?batch=" + batch);
      const j = await r.json();
      Object.assign(postLikes, j.likes || {});
      Object.assign(postApprox, j.approx || {});
      totalBatches = j.totalBatches || 1;
      batch++;
      render(null);
    }
  }catch(e){}
  postLoaded = true; markReady();
}
render(null);
load();
loadPostLikes();
setInterval(()=>{
  countdown--;
  if(countdown<=0){ countdown = 60; load(); }
  else {
    const el = document.getElementById("status");
    el.textContent = el.textContent.replace(/다음 갱신까지 \d+초/, `다음 갱신까지 ${countdown}초`);
  }
},1000);
</script>
</body>
</html>
"""

html = html.replace("__APPS__", json.dumps(apps, ensure_ascii=False)).replace("__COUNT__", str(len(apps)))
open("index.html", "w").write(html)
print("index.html", len(html), "bytes,", len(apps), "apps, covers", sum(1 for a in apps if a["cover"]))
