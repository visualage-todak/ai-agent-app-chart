const { POSTS, listEntries } = require("./_shared");

const BATCH = 40;
const CONCURRENCY = 8;

function parseCount(text) {
  if (!text) return null;
  const t = String(text).trim().replace(/,/g, "");
  const m = t.match(/^([0-9]*\.?[0-9]+)\s*([KMB]|만|천)?$/i);
  if (!m) return null;
  let v = parseFloat(m[1]);
  const suffix = (m[2] || "").toUpperCase();
  if (suffix === "K" || suffix === "천") v *= suffix === "K" ? 1000 : 1000;
  else if (suffix === "M") v *= 1000000;
  else if (suffix === "B") v *= 1000000000;
  else if (suffix === "만") v *= 10000;
  return Math.round(v);
}

async function fetchText(url, headers) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 8000);
  try {
    const r = await fetch(url, { headers, signal: ctrl.signal });
    if (!r.ok) return null;
    return await r.text();
  } catch {
    return null;
  } finally {
    clearTimeout(timer);
  }
}

async function threadsLikes(url) {
  const clean = url.replace(/\/+$/, "");
  const html = await fetchText(clean + "/embed", { "User-Agent": "Mozilla/5.0" });
  if (!html) return null;
  const m = html.match(/ActionBarCount">([^<]+)</);
  return m ? parseCount(m[1]) : null;
}

async function xLikes(url) {
  const m = url.match(/status\/(\d+)/);
  if (!m) return null;
  const id = m[1];
  const token = ((Number(id) / 1e15) * Math.PI).toString(36).replace(/(0+|\.)/g, "");
  const text = await fetchText(
    `https://cdn.syndication.twimg.com/tweet-result?id=${id}&lang=en&token=${token}`,
    { "User-Agent": "Mozilla/5.0" }
  );
  if (!text) return null;
  try {
    const j = JSON.parse(text);
    return typeof j.favorite_count === "number" ? j.favorite_count : null;
  } catch {
    return null;
  }
}

module.exports = async (req, res) => {
  let registered = [];
  try {
    registered = await listEntries();
  } catch {
    registered = [];
  }
  const all = POSTS.concat(registered.map(e => ({ id: e.id, sns: e.sns, url: e.url })));
  const totalBatches = Math.max(1, Math.ceil(all.length / BATCH));
  const batch = Math.min(Math.max(0, Number((req.query && req.query.batch) || 0) || 0), totalBatches - 1);
  const slice = all.slice(batch * BATCH, (batch + 1) * BATCH);

  const likes = {};
  let i = 0;
  async function worker() {
    while (i < slice.length) {
      const item = slice[i++];
      const value = item.sns === "x" ? await xLikes(item.url) : await threadsLikes(item.url);
      if (typeof value === "number") likes[item.id] = value;
    }
  }
  await Promise.all(Array.from({ length: CONCURRENCY }, worker));

  res.setHeader("Cache-Control", "public, s-maxage=3600, stale-while-revalidate=86400");
  res.setHeader("Content-Type", "application/json");
  res.status(200).json({ likes, batch, totalBatches, total: all.length, updatedAt: new Date().toISOString() });
};
