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
  try {
    registered = await listEntries();
  } catch {
    registered = [];
  }
  const allIds = IDS.concat(registered.map(e => e.id));
  const values = await Promise.all(allIds.map(getCount));
  const counts = {};
  allIds.forEach((id, i) => { counts[id] = values[i]; });
  res.setHeader("Cache-Control", "public, s-maxage=30, stale-while-revalidate=30");
  res.setHeader("Content-Type", "application/json");
  res.status(200).json({ counts, registered, updatedAt: new Date().toISOString() });
};
