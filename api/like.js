const { NS, IDS } = require("./_shared");

module.exports = async (req, res) => {
  if (req.method !== "POST") {
    res.status(405).json({ error: "POST only" });
    return;
  }
  let body = req.body;
  if (typeof body === "string") {
    try { body = JSON.parse(body); } catch { body = {}; }
  }
  const raw = body && body.id;
  const id = typeof raw === "string" && /^u[a-z0-9]{8,30}$/.test(raw) ? raw : Number(raw);
  if (!(typeof id === "string" || IDS.includes(id))) {
    res.status(400).json({ error: "unknown id" });
    return;
  }
  try {
    const r = await fetch(`https://abacus.jasoncameron.dev/hit/${NS}/app-${id}`);
    const j = await r.json();
    if (!r.ok || typeof j.value !== "number") throw new Error("counter error");
    res.setHeader("Cache-Control", "no-store");
    res.status(200).json({ id, value: j.value });
  } catch {
    res.status(502).json({ error: "counter unavailable" });
  }
};
