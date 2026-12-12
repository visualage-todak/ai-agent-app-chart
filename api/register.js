const crypto = require("crypto");
const { NS, BASE_URLS, listEntries, putEntry, deleteEntry, normUrl } = require("./_shared");

const HOSTS = {
  threads: ["threads.com", "www.threads.com", "threads.net", "www.threads.net"],
  x: ["x.com", "www.x.com", "twitter.com", "www.twitter.com"],
};

function clean(v, max) {
  return typeof v === "string" ? v.trim().slice(0, max) : "";
}

async function rateLimited(req) {
  const ip = String(req.headers["x-forwarded-for"] || "unknown").split(",")[0].trim();
  const hour = Math.floor(Date.now() / 3600000);
  const key = "reg-" + crypto.createHash("sha256").update(NS + ip + hour).digest("hex").slice(0, 24);
  try {
    const r = await fetch(`https://abacus.jasoncameron.dev/hit/${NS}/${key}`);
    const j = await r.json();
    return typeof j.value === "number" && j.value > 5;
  } catch {
    return false;
  }
}

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");

  if (req.method === "DELETE") {
    const key = req.headers["x-admin-key"] || "";
    if (!process.env.ADMIN_KEY || key !== process.env.ADMIN_KEY) {
      res.status(403).json({ error: "forbidden" });
      return;
    }
    const id = clean((req.query && req.query.id) || "", 40);
    if (!/^u[a-z0-9]{8,30}$/.test(id)) {
      res.status(400).json({ error: "bad id" });
      return;
    }
    try {
      const deleted = await deleteEntry(id);
      res.status(200).json({ deleted });
    } catch (e) {
      res.status(502).json({ error: "delete failed", detail: String(e.message || e).slice(0, 200) });
    }
    return;
  }

  if (req.method !== "POST") {
    res.status(405).json({ error: "POST only" });
    return;
  }

  let body = req.body;
  if (typeof body === "string") {
    try { body = JSON.parse(body); } catch { body = {}; }
  }
  body = body || {};

  const name = clean(body.name, 60);
  const sns = body.sns === "x" ? "x" : body.sns === "threads" ? "threads" : "";
  const handle = clean(body.handle, 30).replace(/^@/, "");
  const agent = clean(body.agent, 40) || "미확인";
  const url = clean(body.url, 500);
  const cover = clean(body.cover, 500);

  if (!name) return res.status(400).json({ error: "앱 이름을 입력해줘" });
  if (!sns) return res.status(400).json({ error: "SNS를 골라줘" });
  if (!/^[A-Za-z0-9._]{1,30}$/.test(handle)) return res.status(400).json({ error: "게시자 아이디 형식이 이상해" });

  let parsed;
  try { parsed = new URL(url); } catch { return res.status(400).json({ error: "원문 URL 형식이 이상해" }); }
  if (parsed.protocol !== "https:" || !HOSTS[sns].includes(parsed.hostname)) {
    return res.status(400).json({ error: sns === "x" ? "x.com 원문 URL만 등록할 수 있어" : "threads.com 원문 URL만 등록할 수 있어" });
  }
  if (cover) {
    let c;
    try { c = new URL(cover); } catch { return res.status(400).json({ error: "스크린샷 URL 형식이 이상해" }); }
    if (c.protocol !== "https:") return res.status(400).json({ error: "스크린샷 URL은 https만 가능해" });
  }

  if (await rateLimited(req)) {
    return res.status(429).json({ error: "등록이 너무 잦아. 한 시간에 5개까지만 가능해" });
  }

  try {
    const existing = await listEntries();
    const target = normUrl(url);
    if (BASE_URLS.some(u => normUrl(u) === target) || existing.some(e => normUrl(e.url) === target)) {
      return res.status(409).json({ error: "이미 등록된 원문이야" });
    }
    const id = "u" + Date.now().toString(36) + crypto.randomBytes(4).toString("hex");
    const entry = {
      id, name, handle, sns, agent,
      base: 0, prev: 9999, isNew: true,
      url, cover: cover || null,
      createdAt: Date.now(),
    };
    await putEntry(entry);
    res.status(201).json({ entry });
  } catch (e) {
    res.status(502).json({ error: "등록 저장에 실패했어", detail: String(e.message || e).slice(0, 200) });
  }
};
