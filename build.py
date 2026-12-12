import json

data = json.load(open("data.json"))
covers_ok = set(json.load(open("covers_ok.json")))
apps = []
for id_, name, handle, sns, agent, base, prev, url in data:
    apps.append({
        "id": id_, "name": name, "handle": handle, "sns": sns,
        "agent": agent, "base": base, "prev": prev, "url": url,
        "cover": f"covers/{id_}.jpg" if str(id_) in covers_ok else None,
    })

html = r"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI AGENT APP CHART — Claude·Codex·Cursor가 만든 앱, 누가 1위?</title>
<meta name="description" content="Threads와 X에서 자랑하던 AI 에이전트 앱 110개가 한 차트에서 겨룹니다. 하트 하나로 순위가 뒤집히고, 60초마다 전원이 같은 순위를 봅니다. 내 앱도 NEW로 바로 올릴 수 있어요.">
<meta property="og:type" content="website">
<meta property="og:title" content="AI AGENT APP CHART — AI가 만든 앱, 누가 1위?">
<meta property="og:description" content="Claude·Codex·Cursor가 만든 앱 110개 순위전. 하트 하나로 순위가 뒤집힌다. 내 앱도 등록 즉시 NEW로 데뷔!">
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
@keyframes flash{0%{background:#3a0d16}100%{background:transparent}}
</style>
</head>
<body>
<div class="wrap">
<header>
<div class="hot">LIVE 순위전</div>
<div class="kicker">THREADS × X · 바이브코딩 앱 순위전</div>
<h1>AI Agent<br>App Chart<span class="dot">.</span></h1>
<p class="sub"><span class="hook">Claude·Codex·Cursor가 만든 앱, 누가 1위?</span><br>Threads와 X에서 자랑하던 앱 <b id="count-sub">__COUNT__개</b>가 한 차트에서 겨룬다.<br><b>하트 하나로 순위가 뒤집힌다.</b> 60초마다 전원이 같은 순위를 본다.</p>
<div class="mascots" id="mascots"></div>
</header>
<div class="live">
<span class="dotlive"></span><b>LIVE</b>
<span id="status">불러오는 중…</span>
<span>겨루는 앱 <b id="count">__COUNT__개</b></span>
<button id="refresh">지금 갱신</button>
</div>
<button class="regbtn" id="regtoggle">🚀 내 앱도 차트에 올리기<small>등록 즉시 NEW로 등장 · 100위 밖이어도 OK, 하트 받으면 위로!</small></button>
<div class="sharebar">
<button id="share-copy">🔗 링크 복사</button>
<button id="share-threads">Threads에 공유</button>
<button id="share-x">X에 공유</button>
</div>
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
<main id="chart"></main>
<footer>
게시물 좋아요는 원문에서 주기적으로 다시 가져와 반영합니다(최대 1시간 캐시). 하트 수는 방문자 전원이 공유하고, 좋아요는 기기당 앱별 1회만 눌립니다.<br>
친구 앱이 보이면 하트 눌러주고, 내 앱이 없으면 지금 등록해서 NEW로 데뷔시켜보세요. 앱 이름 영역을 누르면 Threads/X 원문으로 이동합니다.
</footer>
</div>
<div class="toast" id="toast"></div>
<script>
let APPS = __APPS__;
const MASCOTS = [["Claude","#e8916d"],["Codex","#7ab8ff"],["Gemini","#8f7bff"],["Lovable","#ff7ab8"],["Cursor","#e8e8e8"],["Manus","#2ee0c8"],["Dots","#ffd23e"],["Duet","#b8e62e"],["Mini","#ff9f43"],["Genspark","#4dd2ff"]];
document.getElementById("mascots").innerHTML = MASCOTS.map(([n,c],i)=>
 `<div class="mascot"><div class="face" style="background:${c};animation-delay:${i*0.18}s"><div class="mouth"></div></div><span>${n}</span></div>`).join("");

let counts = {};
let postLikes = {};
let liked = new Set(JSON.parse(localStorage.getItem("liked")||"[]"));
let prevOrder = null;
let countdown = 60;

function total(a){ return Math.max(a.base, postLikes[a.id]||0) + (counts[a.id]||0); }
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
  const sorted = [...APPS].sort((x,y)=> total(y)-total(x) || x.prev-y.prev || (x.createdAt||0)-(y.createdAt||0));
  lastSorted = sorted;
  const order = sorted.map(a=>a.id).join(",");
  document.getElementById("chart").innerHTML = sorted.map((a,i)=>{
    const rank = i+1, diff = a.prev - rank;
    const move = a.isNew ? `<div class="move new">NEW</div>` : diff>0 ? `<div class="move up">▲${diff}</div>` : diff<0 ? `<div class="move down">▼${-diff}</div>` : `<div class="move same">—</div>`;
    const cover = a.cover
      ? `<img class="cover" src="${esc(a.cover)}" alt="" loading="lazy" onerror="this.outerHTML='<div class=\\'cover cover-init\\' style=\\'background:${a.sns==="x"?"#333":"#444"}\\'>${esc(a.name[0]||"?")}</div>'">`
      : `<div class="cover cover-init" style="background:${a.sns==="x"?"#333":"#444"}">${esc(a.name[0]||"?")}</div>`;
    const topTotal = total(sorted[0]);
    const gap = rank === 1
      ? `<div class="gap">👑 현재 1위 · 뒤집히기 전에 하트 지켜줘</div>`
      : total(a) >= topTotal
        ? `<div class="gap">1위와 동점! 하트 하나로 역전 가능</div>`
        : `<div class="gap">1위까지 하트 ${topTotal - total(a)}개</div>`;
    return `<div class="row ${flashIds&&flashIds.has(a.id)?"flash":""}">
      <div class="rank">${rank}</div>${move}${cover}
      <a class="info" href="${esc(a.url)}"><div class="name">${esc(a.name)}</div>
      <div class="meta"><span class="badge b-${a.sns}">${a.sns==="x"?"X":"Threads"}</span> @${esc(a.handle)} · ${esc(a.agent)} · <span class="orig">원문 ↗</span></div>${gap}</a>
      <button class="rowshare" data-id="${a.id}" aria-label="이 앱 공유">공유</button>
      <button class="like ${liked.has(a.id)?"liked":""}" data-id="${a.id}" aria-label="좋아요">
        <div class="heart">♥</div><div class="cnt">${total(a)}</div>
      </button></div>`;
  }).join("");
  document.querySelectorAll(".like").forEach(b=>b.onclick=()=>like(/^\d+$/.test(b.dataset.id)?Number(b.dataset.id):b.dataset.id));
  document.querySelectorAll(".rowshare").forEach(b=>b.onclick=async ()=>{
    const a = APPS.find(x=>String(x.id)===b.dataset.id);
    if(!a) return;
    const text = entryShareText(a);
    if(navigator.share){ try{ await navigator.share({title:"AI AGENT APP CHART", text, url:SITE}); return; }catch(e){ if(e.name==="AbortError") return; } }
    copyText(text, "공유 문구 복사 완료! 붙여넣어 자랑해줘");
  });
  prevOrder = order;
}

async function load(){
  try{
    const r = await fetch("/api/likes");
    const j = await r.json();
    counts = j.counts || {};
    if (Array.isArray(j.registered)) {
      const base = APPS.filter(a => !a.isNew);
      APPS = base.concat(j.registered);
    }
    render(null);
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
      totalBatches = j.totalBatches || 1;
      batch++;
      render(null);
    }
  }catch(e){}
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
