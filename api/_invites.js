const crypto = require("crypto");
const { NS } = require("./_shared");

const BLOB_API = "https://blob.vercel-storage.com";
const ABACUS = "https://abacus.jasoncameron.dev";

// 서비스별로 받아 주는 공식 초대 링크 도메인. 비어 있으면 코드만 받는다.
const SERVICES = {
  muse:     { name: "뮤즈",      hosts: [] },
  pickle:   { name: "피클",      hosts: ["pickle.com", "www.pickle.com"] },
  keyring:  { name: "키링",      hosts: ["agentic.shopport.ai"] },
  manus:    { name: "Manus",    hosts: ["manus.im", "www.manus.im"] },
  genspark: { name: "Genspark", hosts: ["genspark.ai", "www.genspark.ai"] },
  other:    { name: "기타",      hosts: [] },
};

const DEAD_LIMIT = 3;

function blobHeaders(extra) {
  return Object.assign({
    Authorization: `Bearer ${process.env.BLOB_READ_WRITE_TOKEN}`,
    "x-api-version": "7",
  }, extra || {});
}

async function listInvites() {
  const r = await fetch(`${BLOB_API}?prefix=invites/&limit=1000`, { headers: blobHeaders() });
  if (!r.ok) throw new Error("blob list " + r.status);
  const j = await r.json();
  const blobs = (j.blobs || []).filter(b => b.pathname.endsWith(".json")).slice(0, 500);
  const items = await Promise.all(blobs.map(async b => {
    try { const rr = await fetch(b.url); return rr.ok ? await rr.json() : null; } catch { return null; }
  }));
  return items.filter(i => i && i.id && i.service);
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

module.exports = { SERVICES, DEAD_LIMIT, listInvites, putInvite, deleteInvite, counter, rateLimited, readBody, clean };
