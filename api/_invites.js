const crypto = require("crypto");
const { NS } = require("./_shared");

const BLOB_API = "https://blob.vercel-storage.com";
const ABACUS = "https://abacus.jasoncameron.dev";

// 서비스별로 받아 주는 공식 초대 링크 도메인. 비어 있으면 코드만 받는다.
const SERVICES = {
  muse:     { name: "뮤즈",      hosts: ["muse.ai", "www.muse.ai"] },
  pickle:   { name: "피클",      hosts: ["pickle.com", "www.pickle.com"] },
  keyring:  { name: "키링",      hosts: ["keyringapp.ai", "www.keyringapp.ai", "agentic.shopport.ai"] },
  cue:      { name: "Cue",      hosts: ["cue.im", "www.cue.im"] },
  bird:     { name: "네이버 버드", hosts: ["bird.naver.com"] },
  hark:     { name: "하크",      hosts: ["hark.com", "www.hark.com"] },
  galvis:   { name: "갈비스",    hosts: ["galvis.galla.im", "galla.im", "www.galla.im"] },
  manus:    { name: "Manus",    hosts: ["manus.im", "www.manus.im"] },
  genspark: { name: "Genspark", hosts: ["genspark.ai", "www.genspark.ai"] },
  other:    { name: "기타",      hosts: ["*"] }, // 신생 에이전트: 아무 https 주소나 받되 아래 검사를 통과해야 함
};

const DEAD_LIMIT = 3;

// '기타' 링크에서 막는 주소: 단축 URL(실제 목적지를 숨김), 메신저·파일 공유, 결제 링크.
const BLOCKED_HOSTS = ["bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "ow.ly", "buff.ly", "rebrand.ly", "cutt.ly", "shorturl.at", "me2.do", "han.gl", "vo.la", "url.kr",
  "open.kakao.com", "t.me", "telegram.me", "wa.me", "discord.gg", "drive.google.com", "docs.google.com", "forms.gle", "dropbox.com",
  "paypal.me", "toss.me", "qr.kakaopay.com", "linktr.ee"];

// 공식 도메인 목록이 없는 '기타' 링크가 안전한 모양인지 본다. 통과하면 null, 아니면 이유.
function checkOpenLink(u) {
  const host = u.hostname.toLowerCase();
  if (u.protocol !== "https:") return "https:// 로 시작하는 주소만 올릴 수 있어요";
  if (u.username || u.password || u.port) return "이 형식의 주소는 올릴 수 없어요";
  if (!host.includes(".") || /^[\d.]+$/.test(host) || host.includes(":") || host === "localhost") return "도메인 주소만 올릴 수 있어요";
  if (host.startsWith("xn--") || host.includes(".xn--")) return "이 형식의 주소는 올릴 수 없어요";
  if (BLOCKED_HOSTS.some(h => host === h || host.endsWith("." + h))) return "단축 주소·메신저·파일·결제 링크는 올릴 수 없어요. 서비스 공식 주소를 넣어 주세요";
  return null;
}

// 사이트를 열자마자 보이는 운영자 초대권. 다 쓰거나 신고가 쌓이면 다른 초대권처럼 내려간다.
const SEEDS = [
  { id: "iseedmuse0001", service: "muse", serviceName: "", code: "K3911W", link: "https://muse.ai/join", uses: 30,
    note: "가입 후 48시간 안에 설정에서 이 코드를 쓰면 우리 모두 Muse 토큰 10억 개!", sns: "threads", handle: "to.me.bang",
    expiresAt: null, createdAt: Date.UTC(2026, 11, 13, 0, 0) },
  { id: "iseedpickle01", service: "pickle", serviceName: "", code: "", link: "https://pickle.com/i/KNS2C2CXSS62", uses: 5,
    note: "나만의 AI 에이전트. 가입하면 서로의 피클끼리 이야기할 수 있어요", sns: "threads", handle: "to.me.bang",
    expiresAt: null, createdAt: Date.UTC(2026, 11, 13, 0, 0) },
  { id: "iseedkeyring1", service: "keyring", serviceName: "", code: "35Z8936T",
    link: "https://keyringapp.ai/invite?i=35Z8936T&share_id=915c50e6-3ecf-4300-b80f-b5926909ef68&share_channel=copy", uses: 10,
    note: "", sns: "threads", handle: "to.me.bang",
    expiresAt: null, createdAt: Date.UTC(2026, 11, 13, 0, 0) },
  { id: "iseedbird0001", service: "bird", serviceName: "", code: "BIRD-I2XTAAX5", link: "https://bird.naver.com/invite/BIRD-I2XTAAX5", uses: 10,
    note: "", sns: "threads", handle: "to.me.bang",
    expiresAt: null, createdAt: Date.UTC(2026, 11, 16, 2, 46) },
  { id: "iseedhark0001", service: "hark", serviceName: "", code: "", link: "https://hark.com/r/H46VWB", uses: 10,
    note: "", sns: "threads", handle: "to.me.bang",
    expiresAt: null, createdAt: Date.UTC(2026, 11, 14, 22, 27) },
  { id: "iseedgalvis01", service: "galvis", serviceName: "", code: "", link: "https://galvis.galla.im/i/me", uses: 20,
    note: "전화도 대신 걸어 주고 최저가도 찾아 주는 나만의 에이전트. 초대로 가입하면 둘 다 티켓 1장씩", sns: "threads", handle: "to.me.bang",
    expiresAt: null, createdAt: Date.UTC(2026, 11, 13, 6, 20) },
  { id: "iseedcue00001", service: "cue", serviceName: "", code: "GUUY2", link: "https://cue.im/", uses: 10,
    note: "전화로 식당 예약·환불 요청까지 하는 AI 에이전트. 이 코드로 가입하면 사용 한도 1회 무료 초기화", sns: "threads", handle: "to.me.bang",
    expiresAt: null, createdAt: Date.UTC(2026, 11, 13, 0, 0) },
];

function blobHeaders(extra) {
  return Object.assign({
    Authorization: `Bearer ${process.env.BLOB_READ_WRITE_TOKEN}`,
    "x-api-version": "7",
  }, extra || {});
}

async function listInvites() {
  // 개수 제한 없이 끝까지 읽고, 읽기 실패는 3번까지 다시 시도해 초대권이 빠지지 않게 한다.
  let blobs = [], cursor = "";
  do {
    const r = await fetch(`${BLOB_API}?prefix=invites/&limit=1000${cursor ? "&cursor=" + encodeURIComponent(cursor) : ""}`, { headers: blobHeaders() });
    if (!r.ok) throw new Error("blob list " + r.status);
    const j = await r.json();
    blobs = blobs.concat((j.blobs || []).filter(b => b.pathname.endsWith(".json")));
    cursor = j.hasMore ? j.cursor : "";
  } while (cursor);
  const items = await Promise.all(blobs.map(async b => {
    for (let i = 0; i < 3; i++) {
      try { const rr = await fetch(i ? `${b.url}?t=${Date.now()}` : b.url); if (rr.ok) return await rr.json(); } catch {}
    }
    return null;
  }));
  const stored = items.filter(i => i && i.id && i.service);
  return stored.concat(SEEDS.filter(s => !stored.some(i => i.id === s.id)));
}

async function putInvite(inv) {
  const r = await fetch(`${BLOB_API}/invites/${inv.id}.json`, {
    method: "PUT",
    headers: blobHeaders({
      "x-content-type": "application/json",
      "x-add-random-suffix": "0",
      "x-cache-control-max-age": "0",
      "x-vercel-blob-access": "public",
    }),
    body: JSON.stringify(inv),
  });
  if (!r.ok) throw new Error("blob put " + r.status);
}

async function deleteInvite(id) {
  const lr = await fetch(`${BLOB_API}?prefix=invites/${id}.json&limit=10`, { headers: blobHeaders() });
  if (!lr.ok) throw new Error("blob list " + lr.status);
  const target = ((await lr.json()).blobs || []).find(b => b.pathname === `invites/${id}.json`);
  if (!target) return false;
  const r = await fetch(BLOB_API + "/delete", {
    method: "POST",
    headers: blobHeaders({ "content-type": "application/json" }),
    body: JSON.stringify({ urls: [target.url] }),
  });
  if (!r.ok) throw new Error("blob delete " + r.status);
  return true;
}

async function counter(op, key) {
  try {
    const r = await fetch(`${ABACUS}/${op}/${NS}/${key}`);
    if (!r.ok) return op === "hit" ? null : 0;
    const j = await r.json();
    return typeof j.value === "number" ? j.value : (op === "hit" ? null : 0);
  } catch { return op === "hit" ? null : 0; }
}

async function rateLimited(req, prefix, max) {
  const ip = String(req.headers["x-forwarded-for"] || "unknown").split(",")[0].trim();
  const hour = Math.floor(Date.now() / 3600000);
  const key = prefix + crypto.createHash("sha256").update(NS + ip + hour).digest("hex").slice(0, 24);
  const v = await counter("hit", key);
  return typeof v === "number" && v > max;
}

function readBody(req) {
  let body = req.body;
  if (typeof body === "string") { try { body = JSON.parse(body); } catch { body = {}; } }
  return body || {};
}

const clean = (v, max) => typeof v === "string" ? v.trim().slice(0, max) : "";

module.exports = { SERVICES, DEAD_LIMIT, checkOpenLink, listInvites, putInvite, deleteInvite, counter, rateLimited, readBody, clean };
