const crypto = require("crypto");
const { SERVICES, DEAD_LIMIT, checkOpenLink, listInvites, putInvite, deleteInvite, counter, rateLimited, readBody, clean } = require("./_invites");

// 판매·거래로 보이는 글은 받지 않는다.
// "1000원 상당 크레딧" 같은 혜택 안내는 통과시키고, 돈을 받고 파는 표현만 막는다.
const SELL = /(판매|팝니다|삽니다|입금|계좌|송금|[\d,]+\s*원(에|씩)|₩\s*\d|\$\s*\d+\s*(each|per)|\bfor sale\b|\bselling\b|paypal|venmo)/i;

// 거절 이유를 Vercel 로그에 남겨, "올렸는데 안 보여요"의 원인을 확인할 수 있게 한다.
function reject(res, code, msg, why) {
  console.log("invite rejected:", code, why || msg);
  return res.status(code).json({ error: msg });
}

// 수정 비밀번호는 원문을 저장하지 않고 초대권 id를 섞은 해시로만 둔다.
function pinHash(id, pin) { return crypto.createHash("sha256").update(`${id}:${pin}:${process.env.ABACUS_NAMESPACE || ""}`).digest("hex"); }
// 운영자 기본 초대권(iseed…)은 환경변수 SEED_PIN으로 고친다.
const isSeed = id => /^iseed/.test(id);
// SEED_PIN은 운영자 비밀번호: 기본 초대권은 물론 모든 초대권을 고칠 수 있다.
const ownerPinOk = pin => !!process.env.SEED_PIN && pin === process.env.SEED_PIN;
function publicInvite(inv) {
  const o = Object.assign({}, inv);
  const editable = !!o.pinHash || (isSeed(o.id) && !!process.env.SEED_PIN);
  delete o.pinHash; delete o.ownerHash; o.editable = editable; return o;
}

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");

  if (req.method === "GET") {
    try {
      const all = await listInvites();
      const now = Date.now();
      const live = [];
      let closed = 0;
      await Promise.all(all.map(async inv => {
        const [used, dead, taken] = await Promise.all([counter("get", `inv-used-${inv.id}`), counter("get", `inv-dead-${inv.id}`), counter("get", `inv-take-${inv.id}`)]);
        const left = Math.max(0, inv.uses - used);
        const expired = inv.expiresAt && inv.expiresAt < now;
        // 남은 횟수를 다 쓸 때까지 내리지 않는다. '안 돼요' 신고는 숨기지 않고 경고로만 보여 준다.
        if (left === 0 || expired) { closed++; return; }
        live.push(Object.assign(publicInvite(inv), { used, dead, taken, left }));
      }));
      live.sort((a, b) => a.createdAt - b.createdAt); // 먼저 올린 초대권부터 쓰이도록 오래된 순
      // 올리자마자 모두에게 보이도록 CDN에 캐시하지 않는다.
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

  // 남은 횟수 고치기: 올릴 때 정한 수정 비밀번호(또는 관리자 키)가 맞으면 남은 횟수를 새로 정한다.
  if (req.method === "PATCH") {
    const b = readBody(req);
    const id = typeof b.id === "string" && /^i[a-z0-9]{8,30}$/.test(b.id) ? b.id : "";
    const left = Math.floor(Number(b.left));
    if (!id) return reject(res, 400, "bad id");
    if (!(left >= 0 && left <= 500)) return reject(res, 400, "남은 횟수는 0~500 사이로 적어 주세요");
    if (await rateLimited(req, "invp-", 10)) return reject(res, 429, "너무 자주 시도했어요. 한 시간 뒤 다시 해 주세요", "patch rate limit");
    try {
      const inv = (await listInvites()).find(i => i.id === id);
      if (!inv) return reject(res, 404, "초대권을 찾지 못했어요");
      const admin = process.env.ADMIN_KEY && req.headers["x-admin-key"] === process.env.ADMIN_KEY;
      const pinIn = String(b.pin || "");
      const tokenIn = String(b.token || "");
      // 올린 기기에 저장된 수정 열쇠, 올릴 때 정한 비밀번호, 운영자 비밀번호 중 하나면 된다.
      const pinOk = (inv.ownerHash && tokenIn && inv.ownerHash === pinHash(id, "t:" + tokenIn))
        || (inv.pinHash && pinIn && inv.pinHash === pinHash(id, pinIn))
        || ownerPinOk(pinIn);
      if (!admin && !pinOk) {
        return reject(res, 403, tokenIn ? "이 기기에서 올린 초대권이 아니에요" : "비밀번호가 맞지 않아요", `bad pin ${id}`);
      }
      const used = await counter("get", `inv-used-${id}`);
      const updated = Object.assign({}, inv, { uses: used + left, editedAt: Date.now() });
      await putInvite(updated);
      return res.status(200).json({ invite: Object.assign(publicInvite(updated), { used, left }) });
    } catch {
      return res.status(502).json({ error: "저장에 실패했어요. 잠시 뒤 다시 해 주세요" });
    }
  }

  if (req.method !== "POST") return res.status(405).json({ error: "GET/POST/PATCH only" });

  const b = readBody(req);
  const service = Object.prototype.hasOwnProperty.call(SERVICES, b.service) ? b.service : "";
  const serviceName = service === "other" ? clean(b.serviceName, 24) : "";
  // "코드: KBT140", "KBT 140"처럼 붙여 넣어도 코드만 남긴다.
  const code = clean(String(b.code || "").replace(/^\s*(초대\s*)?(코드\s*[:：]?|code\s*[:：])\s*/i, "").replace(/\s+/g, ""), 40);
  const link = clean(b.link, 300);
  const uses = Math.floor(Number(b.uses));
  const note = clean(b.note, 80);
  const sns = b.sns === "x" ? "x" : b.sns === "threads" ? "threads" : "";
  const handle = clean(b.handle, 30).replace(/^@/, "");
  const pin = clean(b.pin, 8);
  if (pin && !/^\d{4,8}$/.test(pin)) return reject(res, 400, "수정 비밀번호는 숫자 4~8자리로 정해 주세요");
  let expiresAt = null;

  if (!service) return reject(res, 400, "서비스를 골라 주세요");
  if (service === "other" && !serviceName) return reject(res, 400, "서비스 이름을 적어 주세요");
  if (!code && !link) return reject(res, 400, "초대코드나 초대 링크 중 하나는 있어야 해요");
  if (code && !/^[A-Za-z0-9_-]{3,40}$/.test(code)) return reject(res, 400, "초대코드는 영문·숫자만 넣어 주세요");
  if (link) {
    const hosts = SERVICES[service].hosts;
    let u;
    try { u = new URL(link); } catch { return reject(res, 400, "초대 링크 형식이 이상해요"); }
    if (!hosts.length) return reject(res, 400, `${SERVICES[service].name}은(는) 코드로만 올릴 수 있어요`);
    if (hosts[0] === "*") {
      const why = checkOpenLink(u);
      if (why) return reject(res, 400, why);
    } else if (u.protocol !== "https:" || !hosts.includes(u.hostname)) {
      return reject(res, 400, `${hosts[0]} 공식 초대 링크만 올릴 수 있어요`);
    }
  }
  if (!(uses >= 1 && uses <= 500)) return reject(res, 400, "남은 횟수는 1~500 사이로 적어 주세요");
  if (b.expires) {
    const d = new Date(String(b.expires) + "T23:59:59+09:00");
    if (isNaN(d)) return reject(res, 400, "만료일 형식이 이상해요");
    if (d.getTime() < Date.now()) return reject(res, 400, "이미 지난 만료일이에요");
    expiresAt = d.getTime();
  }
  if (handle && !/^[A-Za-z0-9._]{1,30}$/.test(handle)) return reject(res, 400, "아이디 형식이 이상해요");
  if (SELL.test(note) || SELL.test(serviceName)) return reject(res, 400, "판매·거래 글은 올릴 수 없어요. 무료 나눔만 받아요");

  if (await rateLimited(req, "inv-", 20)) return reject(res, 429, "한 시간에 20개까지만 올릴 수 있어요", "rate limit");

  try {
    const existing = await listInvites();
    const dup = existing.some(i => i.service === service && ((code && i.code === code) || (link && i.link === link)));
    if (dup) return reject(res, 409, "이미 같은 코드가 올라와 있어요. 목록에서 찾아보세요", `dup ${service} ${code || link}`);
    const inv = {
      id: "i" + Date.now().toString(36) + crypto.randomBytes(4).toString("hex"),
      service, serviceName, code, link, uses, note, sns, handle: handle || "", expiresAt,
      createdAt: Date.now(),
    };
    if (pin) inv.pinHash = pinHash(inv.id, pin);
    // 올린 사람 기기에만 주는 수정 열쇠. 서버에는 해시만 남긴다.
    const ownerToken = crypto.randomBytes(16).toString("hex");
    inv.ownerHash = pinHash(inv.id, "t:" + ownerToken);
    await putInvite(inv);
    return res.status(201).json({ invite: Object.assign(publicInvite(inv), { used: 0, dead: 0, taken: 0, left: uses }), ownerToken });
  } catch {
    return res.status(502).json({ error: "저장에 실패했어요. 잠시 뒤 다시 해 주세요" });
  }
};
