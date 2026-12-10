const api = globalThis.browser || globalThis.chrome;
const C = { green: "#2bd576", yellow: "#ffc531", red: "#ff4d5e", info: "#8a94a6" };
const T = { green: "Looks safe", yellow: "Be careful", red: "Dangerous", info: "Nothing to check" };
api.tabs.query({ active: true, currentWindow: true }).then(([tab]) =>
  api.runtime.sendMessage({ type: "score", url: tab.url }).then(r => {
    const d = document.getElementById("dial");
    d.style.background = C[r.level]; d.textContent = r.score === null ? "–" : r.score;
    document.getElementById("t").textContent = T[r.level];
    document.getElementById("h").textContent = r.host || "";
    const ul = document.getElementById("r");
    for (const x of r.reasons) { const li = document.createElement("li"); li.textContent = x; ul.appendChild(li) }
    if (r.listsAge) document.getElementById("f").textContent += " Threat lists updated " + new Date(r.listsAge).toLocaleString() + ".";
  }));
