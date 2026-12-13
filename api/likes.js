const { NS, IDS, listEntries } = require("./_shared");

async function getCount(id) {
  try {
    const r = await fetch(`https://abacus.jasoncameron.dev/get/${NS}/app-${id}`);
    if (!r.ok) return 0;
    const j = await r.json();
    return typeof j.value === "number" ? j.value : 0;
  } catch {
    return 0;
  }
}

module.exports = async (req, res) => {
  let registered = [];
  let registeredComplete = true;
  try {
    registered = await listEntries();
    registeredComplete = registered.complete !== false;
  } catch {
    registered = [];
    registeredComplete = false;
  }
  const allIds = IDS.concat(registered.map(e => e.id));
  const values = await Promise.all(allIds.map(getCount));
  const counts = {};
  allIds.forEach((id, i) => { counts[id] = values[i]; });
  // 등록 목록을 다 못 읽었으면 짧게만 캐시해서 곧바로 다시 읽게 한다.
  res.setHeader("Cache-Control", registeredComplete ? "public, s-maxage=30, stale-while-revalidate=30" : "public, s-maxage=5");
  res.setHeader("Content-Type", "application/json");
  res.status(200).json({ counts, registered: registered.slice(), registeredComplete, updatedAt: new Date().toISOString() });
};
