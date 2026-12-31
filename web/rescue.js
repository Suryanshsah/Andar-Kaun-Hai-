// Rescue screen. Everything a person typed is added as text, never as HTML.
const $ = (id) => document.getElementById(id);
let pin = sessionStorage.getItem("pin") || "", code = null;

function el(tag, props = {}, ...kids) { const n = Object.assign(document.createElement(tag), props); n.append(...kids.filter((k) => k != null)); return n; }
async function api(path, body) {
  const res = await fetch(path, { method: body ? "POST" : "GET", headers: { "X-Rescue-Pin": pin, "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  if (!res.ok) throw Object.assign(new Error("server"), { status: res.status });
  return res.json();
}

const floorName = (f) => (f === 0 ? "Ground floor" : `Floor ${f}`);
const place = (p) => (p.room ? `Room ${p.room}` : p.floor != null ? `${floorName(p.floor)}, room not known` : "Place not known");
const title = (p) => p.name || (p.count > 1 ? `${p.count} people, names not known` : p.relation ? `Unnamed (${p.relation})` : "Unnamed person");
const SEEN = { now: "seen within the last hour", today: "seen earlier today", old: "seen yesterday or before" };
const STATE = { in: "says inside", out: "says they left" };

function draw(m) {
  $("title").textContent = m.report.label;
  $("numbers").replaceChildren(...[["r", m.likely, "likely inside"], ["", m.up_to, "could be up to"], ["o", m.check, "answers clash"], ["g", m.found, "found"], ["", m.answers, "answers"]]
    .map(([c, n, text]) => el("div", { className: c }, el("b", {}, String(n)), text)));

  const at = new Map(m.places.map((p) => [`${p.floor}|${p.room || ""}`, p]));
  const shown = new Set(), rows = [];
  const cell = (spot, empty) => {
    if (!spot) return el("div", { className: "cell" }, empty);
    shown.add(spot);
    const cls = spot.check ? "check" : "in";
    return el("div", { className: `cell ${cls}` }, el("b", {}, spot.people ? String(spot.people) + (spot.check ? " + ?" : "") : "?"), spot.room || "");
  };
  for (let f = m.floors - 1; f >= 0; f--) {
    const tr = el("tr", {}, el("th", { scope: "row" }, floorName(f)));
    for (let r = 1; r <= m.rooms; r++) { const no = f ? String(f * 100 + r) : String(r); tr.append(el("td", {}, cell(at.get(`${f}|${no}`), f ? no : `G${r}`))); }
    tr.append(el("td", {}, cell(at.get(`${f}|`), "room not known")));
    rows.push(tr);
  }
  $("building").replaceChildren(el("tbody", {}, ...rows));

  const others = m.places.filter((p) => !shown.has(p));
  $("order").replaceChildren(...m.places.map((p) => el("li", {}, el("b", {}, place(p)), `: ${[p.people ? `${p.people} likely` : "", p.check ? `${p.check} to check` : ""].filter(Boolean).join(", ") || "possible"}`,
    others.includes(p) ? " (not on the map)" : "")));
  if (m.no_place) $("order").append(el("li", {}, `${m.no_place} with no floor or room yet. Ask again.`));
  if (!m.places.length && !m.no_place) $("order").replaceChildren(el("p", { className: "soft" }, "No answers yet."));

  const byId = new Map(m.people.map((p) => [p.id, p]));
  const rank = { inside: 1, check: 0, said_out: 2, found: 3 };
  $("people").replaceChildren(...[...m.people].sort((a, b) => rank[a.status] - rank[b.status] || b.chance - a.chance).map((p) => {
    const found = p.status === "found";
    const tag = { inside: ["in", `Likely inside, confidence ${p.level}`], check: ["check", "Answers clash"], said_out: ["out", "Said to have left, not confirmed"], found: ["found", "Found"] }[p.status];
    const twin = byId.get(p.maybe_same_as);
    return el("div", { className: "person" },
      el("div", { className: "head" }, el("div", {}, el("b", {}, title(p)), `, ${place(p)}`, el("div", { className: `tag ${tag[0]}` }, tag[1])),
        el("button", { onclick: async () => { await api("/api/rescue/found", { answer_ids: p.answers.map((a) => a.id), found: !found }); refresh(); } }, found ? "Undo" : "Mark found")),
      twin && !found ? el("div", { className: "soft" }, `Could be the same person as ${title(twin)}, ${place(twin)}`) : null,
      p.ask ? el("div", { className: "ask" }, el("b", {}, "Next question. "), p.ask) : null,
      el("details", {}, el("summary", {}, p.answers.length === 1 ? "1 answer" : `${p.answers.length} answers`),
        el("ul", {}, ...p.answers.map((a) => el("li", {}, el("b", {}, a.who || "Someone"), ": ",
          [STATE[a.state] || (a.lives ? "says they live here" : "not sure if inside"), SEEN[a.seen], a.first_hand === true ? "saw it" : a.first_hand === false ? "heard it" : ""].filter(Boolean).join(", "), a.said ? ` (“${a.said}”)` : "")))));
  }));

  $("qr").src = `/api/reports/${m.report.code}/qr.svg`;
  Object.assign($("link"), { href: `/r/${m.report.code}`, textContent: m.link, target: "_blank" });
  $("joined").replaceChildren(...m.joined.flatMap((c) => [`Joined report ${c}. `, el("button", { className: "link", onclick: async () => { await api(`/api/rescue/${c}/undo-join`, {}); refresh(); } }, "Undo")]));
}

let busy = false, again = false;
async function refresh() {
  if (busy) { again = true; return; }
  busy = true;
  try {
    const o = await api("/api/rescue/overview");
    if (!o.reports.some((r) => r.code === code)) code = o.reports[0]?.code || null;
    $("reports").replaceChildren(...o.reports.map((r) => el("option", { value: r.code }, `${r.label} (${r.code})`)));
    $("reports").value = code;
    $("reports").hidden = $("board").hidden = !code; $("empty").hidden = !!code;
    $("duplicates").replaceChildren(...o.duplicates.map((d) => el("div", { className: "notice" },
      el("div", {}, el("b", {}, "Same building? "), `“${d.from_label}” and “${d.into_label}” were reported ${d.metres} m apart.`),
      el("button", { className: "main", onclick: async () => { await api("/api/rescue/join", { source: d.from, target: d.into }); code = d.into; refresh(); } }, "Yes, join them"))));
    if (code) draw(await api(`/api/rescue/${code}/map`));
  } finally { busy = false; if (again) { again = false; refresh(); } }
}

function live() {
  const ws = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws`);
  ws.onopen = () => { ws.send(pin); refresh(); };
  ws.onmessage = refresh;
  ws.onclose = (e) => { if (e.code !== 4401) setTimeout(live, 2000); };
}
async function open() {
  try { await api("/api/rescue/overview"); } catch (e) { $("pinError").textContent = e.status === 401 ? "Wrong PIN. Try again." : "Cannot reach the server."; return; }
  sessionStorage.setItem("pin", pin); $("login").hidden = true; $("app").hidden = false; live();
}
$("login").onsubmit = (e) => { e.preventDefault(); pin = $("pin").value.trim(); open(); };
$("reports").onchange = (e) => { code = e.target.value; refresh(); };
$("sample").onclick = async () => { code = (await api("/api/rescue/sample", {})).code; refresh(); };
if (pin) open().then(() => { $("pinError").textContent = ""; });
