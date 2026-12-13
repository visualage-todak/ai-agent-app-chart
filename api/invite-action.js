const { counter, rateLimited, readBody } = require("./_invites");

// action: "used" = 이 코드로 가입했어요(남은 횟수 -1), "dead" = 안 되는 코드 신고, "take" = 코드 복사·링크 열기(가져간 사람 수)
module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") return res.status(405).json({ error: "POST only" });
  const b = readBody(req);
  const id = typeof b.id === "string" && /^i[a-z0-9]{8,30}$/.test(b.id) ? b.id : "";
  const action = ["used", "dead", "take"].includes(b.action) ? b.action : "";
  if (!id || !action) return res.status(400).json({ error: "bad request" });
  if (await rateLimited(req, "inva-", 30)) return res.status(429).json({ error: "너무 자주 눌렀어요. 잠시 뒤 다시 해 주세요" });
  const value = await counter("hit", `inv-${action}-${id}`);
  if (typeof value !== "number") return res.status(502).json({ error: "카운터에 연결하지 못했어요" });
  return res.status(200).json({ id, action, value });
};
