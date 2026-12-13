const crypto = require("crypto");
const { SERVICES, DEAD_LIMIT, checkOpenLink, listInvites, putInvite, deleteInvite, counter, rateLimited, readBody, clean } = require("./_invites");

// 판매·거래로 보이는 글은 받지 않는다.
const SELL = /(판매|팝니다|삽니다|구매|입금|계좌|가격|₩|\d+\s*원|\$\s*\d|\bsell\b|\bbuy\b|\bprice\b|paypal|venmo)/i;

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");

  if (req.method === "GET") {
    try {
      const all = await listInvites();
      const now = Date.now();
      const live = [];
      let closed = 0;
      await Promise.all(all.map(async inv => {
        const [used, dead] = await Promise.all([counter("get", `inv-used-${inv.id}`), counter("get", `inv-dead-${inv.id}`)]);
        const left = Math.max(0, inv.uses - used);
        const expired = inv.expiresAt && inv.expiresAt < now;
        if (left === 0 || expired || dead >= DEAD_LIMIT) { closed++; return; }
        live.push(Object.assign({}, inv, { used, dead, left }));
      }));
      live.sort((a, b) => a.createdAt - b.createdAt); // 먼저 올린 초대권부터 쓰이도록 오래된 순
      res.setHeader("Cache-Control", "public, s-maxage=20, stale-while-revalidate=20");
      return res.status(200).json({ invites: live, closed, services: Object.fromEntries(Object.entries(SERVICES).map(([k, v]) => [k, { name: v.name, link: v.hosts.length > 0, open: v.hosts[0] === "*" }])) });
    } catch (e) {
      return res.status(502).json({ error: "목록을 불러오지 못했어요" });
    }
  }

  if (req.method === "DELETE") {
    if (!process.env.ADMIN_KEY || req.headers["x-admin-key"] !== process.env.ADMIN_KEY) return res.status(403).json({ error: "forbidden" });
    const id = clean((req.query && req.query.id) || "", 40);
    if (!/^i[a-z0-9]{8,30}$/.test(id)) return res.status(400).json({ error: "bad id" });
    try { return res.status(200).json({ deleted: await deleteInvite(id) }); }
    catch { return res.status(502).json({ error: "delete failed" }); }
  }

  if (req.method !== "POST") return res.status(405).json({ error: "GET/POST only" });

  const b = readBody(req);
  const service = Object.prototype.hasOwnProperty.call(SERVICES, b.service) ? b.service : "";
  const serviceName = service === "other" ? clean(b.serviceName, 24) : "";
  const code = clean(b.code, 40);
  const link = clean(b.link, 300);
  const uses = Math.floor(Number(b.uses));
  const note = clean(b.note, 80);
  const sns = b.sns === "x" ? "x" : b.sns === "threads" ? "threads" : "";
  const handle = clean(b.handle, 30).replace(/^@/, "");
  let expiresAt = null;

  if (!service) return res.status(400).json({ error: "서비스를 골라 주세요" });
  if (service === "other" && !serviceName) return res.status(400).json({ error: "서비스 이름을 적어 주세요" });
  if (!code && !link) return res.status(400).json({ error: "초대코드나 초대 링크 중 하나는 있어야 해요" });
  if (code && !/^[A-Za-z0-9_-]{3,40}$/.test(code)) return res.status(400).json({ error: "초대코드는 영문·숫자만 넣어 주세요" });
  if (link) {
    const hosts = SERVICES[service].hosts;
    let u;
    try { u = new URL(link); } catch { return res.status(400).json({ error: "초대 링크 형식이 이상해요" }); }
    if (!hosts.length) return res.status(400).json({ error: `${SERVICES[service].name}은(는) 코드로만 올릴 수 있어요` });
    if (hosts[0] === "*") {
      const why = checkOpenLink(u);
      if (why) return res.status(400).json({ error: why });
    } else if (u.protocol !== "https:" || !hosts.includes(u.hostname)) {
      return res.status(400).json({ error: `${hosts[0]} 공식 초대 링크만 올릴 수 있어요` });
    }
  }
  if (!(uses >= 1 && uses <= 500)) return res.status(400).json({ error: "남은 횟수는 1~500 사이로 적어 주세요" });
  if (b.expires) {
    const d = new Date(String(b.expires) + "T23:59:59+09:00");
    if (isNaN(d)) return res.status(400).json({ error: "만료일 형식이 이상해요" });
    if (d.getTime() < Date.now()) return res.status(400).json({ error: "이미 지난 만료일이에요" });
    expiresAt = d.getTime();
  }
  if (handle && !/^[A-Za-z0-9._]{1,30}$/.test(handle)) return res.status(400).json({ error: "아이디 형식이 이상해요" });
  if (SELL.test(note) || SELL.test(serviceName)) return res.status(400).json({ error: "판매·거래 글은 올릴 수 없어요. 무료 나눔만 받아요" });

  if (await rateLimited(req, "inv-", 5)) return res.status(429).json({ error: "한 시간에 5개까지만 올릴 수 있어요" });

  try {
    const existing = await listInvites();
    const dup = existing.some(i => i.service === service && ((code && i.code === code) || (link && i.link === link)));
    if (dup) return res.status(409).json({ error: "이미 올라와 있는 초대권이에요" });
    const inv = {
      id: "i" + Date.now().toString(36) + crypto.randomBytes(4).toString("hex"),
      service, serviceName, code, link, uses, note, sns, handle: handle || "", expiresAt,
      createdAt: Date.now(),
    };
    await putInvite(inv);
    return res.status(201).json({ invite: Object.assign({}, inv, { used: 0, dead: 0, left: uses }) });
  } catch {
    return res.status(502).json({ error: "저장에 실패했어요. 잠시 뒤 다시 해 주세요" });
  }
};
