/* Luma Shield: scores each page green / yellow / red.
 * Threat lists are downloaded to your computer (OpenPhish + URLhaus) and checked locally.
 * Your browsing history is never sent anywhere. */
const api = globalThis.browser || globalThis.chrome;
const FEEDS = {
  phish: "https://openphish.com/feed.txt",
  malware: "https://urlhaus.abuse.ch/downloads/hostfile/"
};
const RISKY_TLDS = new Set(["zip","mov","xyz","top","click","country","gq","tk","ml","cf","ga","work","rest","fit","loan","download","racing","win","bid","stream","cam","quest","sbs","cfd"]);
const BRANDS = ["paypal","apple","icloud","google","microsoft","office365","outlook","amazon","netflix","facebook","instagram","whatsapp","bankofamerica","chase","wellsfargo","coinbase","binance","metamask","steam","discord","roblox","dhl","fedex","usps"];
let bad = { phish: new Set(), malware: new Set(), updated: 0 };

async function loadLists() {
  const saved = await api.storage.local.get(["phish", "malware", "updated"]);
  if (saved.updated) bad = { phish: new Set(saved.phish), malware: new Set(saved.malware), updated: saved.updated };
  if (Date.now() - (bad.updated || 0) > 6 * 3600e3) await refresh();
}
async function refresh() {
  try {
    const [p, m] = await Promise.all(Object.values(FEEDS).map(u => fetch(u).then(r => r.ok ? r.text() : "")));
    const phish = new Set(p.split("\n").map(l => { try { return new URL(l.trim()).hostname } catch { return "" } }).filter(Boolean));
    const malware = new Set(m.split("\n").filter(l => /^127\.0\.0\.1\s/.test(l)).map(l => l.split(/\s+/)[1]).filter(Boolean));
    if (phish.size + malware.size > 100) {
      bad = { phish, malware, updated: Date.now() };
      await api.storage.local.set({ phish: [...phish], malware: [...malware], updated: bad.updated });
    }
  } catch (e) { /* offline: keep the old lists */ }
}

function registrable(host) {
  const parts = host.split(".");
  const two = ["co.uk","com.au","co.jp","com.br","co.in","co.nz","org.uk","ac.uk"];
  const last2 = parts.slice(-2).join(".");
  return two.includes(last2) ? parts.slice(-3).join(".") : last2;
}

function score(urlStr) {
  let url; try { url = new URL(urlStr) } catch { return null }
  if (!/^https?:$/.test(url.protocol)) return { level: "info", score: null, reasons: ["Browser or local page. Nothing to check."] };
  const host = url.hostname.toLowerCase(), reasons = [];
  let s = 100;
  const hit = h => { const ps = h.split("."); for (let i = 0; i < ps.length - 1; i++) { const c = ps.slice(i).join("."); if (bad.phish.has(c) || bad.malware.has(c)) return c } return null };
  const listed = hit(host);
  if (listed) return { level: "red", score: 0, reasons: [`${listed} is on a live phishing or malware list. Leave this site.`] };
  if (url.protocol === "http:") { s -= 30; reasons.push("Not encrypted (no HTTPS). Don’t type passwords or card numbers here.") }
  if (/^\d+\.\d+\.\d+\.\d+$/.test(host) || host.includes(":")) { s -= 30; reasons.push("The address is a raw IP number, not a name. Real sites rarely do this.") }
  if (host.split(".").some(p => p.startsWith("xn--"))) { s -= 30; reasons.push("The name uses look-alike characters (punycode). It may imitate another site.") }
  const tld = host.split(".").pop();
  if (RISKY_TLDS.has(tld)) { s -= 20; reasons.push(`.${tld} addresses are often used for scams.`) }
  const reg = registrable(host), label = reg.split(".")[0];
  for (const b of BRANDS) {
    if (host.includes(b) && label !== b && !reg.startsWith(b + ".")) { s -= 45; reasons.push(`Mentions “${b}” but isn’t ${b}’s real site. Classic phishing pattern.`); break }
  }
  if (host.split(".").length > 4) { s -= 10; reasons.push("Unusually deep subdomain chain.") }
  if ((host.match(/-/g) || []).length >= 3) { s -= 10; reasons.push("Lots of hyphens in the name, common in fake sites.") }
  if (/(login|signin|verify|account|secure|update|wallet|unlock)/.test(host)) { s -= 15; reasons.push("Name pushes urgency words like login, verify or secure.") }
  s = Math.max(0, Math.min(100, s));
  if (!reasons.length) reasons.push("Encrypted, not on any threat list, no warning signs.");
  return { level: s >= 75 ? "green" : s >= 45 ? "yellow" : "red", score: s, reasons, host, listsAge: bad.updated };
}

const COLORS = { green: "#2bd576", yellow: "#ffc531", red: "#ff4d5e", info: "#8a94a6" };
async function paint(tabId, url) {
  const r = score(url); if (!r) return;
  await api.action.setBadgeBackgroundColor({ tabId, color: COLORS[r.level] });
  await api.action.setBadgeText({ tabId, text: r.score === null ? "" : r.level === "green" ? "✓" : r.level === "yellow" ? "!" : "✕" });
  await api.action.setTitle({ tabId, title: `Luma Shield: ${r.level === "info" ? "nothing to check" : r.level + " (" + r.score + "/100)"}` });
}
api.tabs.onUpdated.addListener((id, info, tab) => { if (info.url || info.status === "loading") paint(id, tab.url || info.url) });
api.tabs.onActivated.addListener(({ tabId }) => api.tabs.get(tabId).then(t => paint(tabId, t.url)));
api.runtime.onMessage.addListener((msg, _s, reply) => { if (msg.type === "score") { loadLists().then(() => reply(score(msg.url))); return true } });
api.alarms.create("refresh", { periodInMinutes: 360 });
api.alarms.onAlarm.addListener(a => { if (a.name === "refresh") refresh() });
loadLists();
