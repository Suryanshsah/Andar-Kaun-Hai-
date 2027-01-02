// Page for people outside the building. One small screen at a time.
const TEXT = {
  en: {
    demo: "Demo only. In a real emergency call 112.", other: "हिन्दी", safeTitle: "First, stay safe", call: "Call 112", next: "I am safe, continue",
    which: "Which building?", useLoc: "Use my location", list: "Choose from recent reports", locFail: "Location did not work here. Choose from the list instead.",
    isIt: "Is it one of these?", noneNear: "No report near you yet.", none: "No reports yet.", newOne: "No, it is a different building", make: "Start a new report",
    label: "Building name or landmark", floors: "How many floors? (your best guess)", start: "Start", ago: (m) => m < 1 ? "just now" : m < 60 ? `${m} min ago` : `${Math.floor(m / 60)} h ago`, away: (m) => `${m} m from you`,
    about: "Is this about", yes: "Yes", no: "No, another building", you: "Who are you?", whos: ["Neighbour", "Roommate", "Family", "Shopkeeper", "Friend", "Survivor", "Someone nearby"],
    speak: "Tap and speak", listening: "Listening… tap to stop", noMic: "Voice does not work in this browser. Please type, or use the mic on your keyboard.", micFail: "I could not hear that. Try again or type.",
    type: "Or type your answer", send: "Send", skip: "I don't know", check: "Is this right?", checkHelp: "Please correct anything that is wrong.",
    name: "Name", floor: "Floor (0 = ground)", room: "Room", count: "How many people", state: "Were they inside?", seen: "Last seen", hand: "How do you know?",
    states: { "": "Not sure", in: "Yes, inside", out: "No, they had left" }, seens: { "": "Not sure", now: "Within the last hour", today: "Earlier today", old: "Yesterday or before" }, hands: { "": "Not sure", yes: "I saw it myself", no: "Someone told me" },
    save: "Yes, send it", again: "Start this person again", need: "Add a name, floor or room first.", thanks: "Thank you. The rescue team can see this now.", saved: "Saved on this phone. It will be sent when the network is back.",
    more: "Tell about another person", nextPerson: "Let another person answer on this phone", waiting: (n) => `${n} answer(s) waiting for network`, bad: "This link does not work. Choose the building.",
  },
  hi: {
    demo: "यह केवल डेमो है। असली आपातकाल में 112 पर कॉल करें।", other: "English", safeTitle: "पहले सुरक्षित रहें", call: "112 पर कॉल करें", next: "मैं सुरक्षित हूँ, आगे बढ़ें",
    which: "कौन सी इमारत?", useLoc: "मेरी लोकेशन इस्तेमाल करें", list: "हाल की रिपोर्ट में से चुनें", locFail: "यहाँ लोकेशन नहीं चली। सूची में से चुनें।",
    isIt: "क्या इनमें से कोई है?", noneNear: "आपके पास अभी कोई रिपोर्ट नहीं है।", none: "अभी कोई रिपोर्ट नहीं है।", newOne: "नहीं, यह दूसरी इमारत है", make: "नई रिपोर्ट शुरू करें",
    label: "इमारत का नाम या पहचान", floors: "कितनी मंज़िलें? (अंदाज़ा)", start: "शुरू करें", ago: (m) => m < 1 ? "अभी" : m < 60 ? `${m} मिनट पहले` : `${Math.floor(m / 60)} घंटे पहले`, away: (m) => `आपसे ${m} मीटर`,
    about: "क्या यह इसके बारे में है", yes: "हाँ", no: "नहीं, दूसरी इमारत", you: "आप कौन हैं?", whos: ["पड़ोसी", "रूममेट", "परिवार", "दुकानदार", "दोस्त", "अंदर से बचकर आए", "पास में मौजूद"],
    speak: "दबाकर बोलें", listening: "सुन रहे हैं… रोकने के लिए दबाएँ", noMic: "इस ब्राउज़र में आवाज़ नहीं चलती। टाइप करें या कीबोर्ड का माइक दबाएँ।", micFail: "सुनाई नहीं दिया। फिर से बोलें या टाइप करें।",
    type: "या जवाब टाइप करें", send: "भेजें", skip: "मुझे नहीं पता", check: "क्या यह सही है?", checkHelp: "कुछ गलत हो तो ठीक कर दें।",
    name: "नाम", floor: "मंज़िल (0 = ग्राउंड)", room: "कमरा", count: "कितने लोग", state: "क्या वे अंदर थे?", seen: "आख़िरी बार कब देखा", hand: "आपको कैसे पता?",
    states: { "": "पक्का नहीं", in: "हाँ, अंदर", out: "नहीं, जा चुके थे" }, seens: { "": "पक्का नहीं", now: "पिछले एक घंटे में", today: "आज पहले", old: "कल या उससे पहले" }, hands: { "": "पक्का नहीं", yes: "मैंने खुद देखा", no: "किसी ने बताया" },
    save: "हाँ, भेजें", again: "इस व्यक्ति को फिर से बताएँ", need: "पहले नाम, मंज़िल या कमरा भरें।", thanks: "धन्यवाद। बचाव दल इसे अब देख सकता है।", saved: "फ़ोन में सेव है। नेटवर्क आने पर भेज दिया जाएगा।",
    more: "एक और व्यक्ति के बारे में बताएँ", nextPerson: "इसी फ़ोन पर किसी और को जवाब देने दें", waiting: (n) => `${n} जवाब नेटवर्क का इंतज़ार कर रहे हैं`, bad: "यह लिंक काम नहीं करता। इमारत चुनें।",
  },
};
const WHO = TEXT.en.whos; // always saved in English for the rescue team

const view = document.getElementById("view");
const store = { get: (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } }, set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} } };
const newId = () => Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 12);

let lang = store.get("lang", "en"), report = null, spot = null, who = null, reporter = newId(), current = showSafety;
let draft = {}, expecting = "name", question = null;
const t = () => TEXT[lang];

// ---------- small helpers ----------
function el(tag, props = {}, ...kids) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) k.startsWith("on") ? node.addEventListener(k.slice(2), v) : k in node ? (node[k] = v) : node.setAttribute(k, v);
  node.append(...kids.filter((x) => x !== null && x !== undefined));
  return node;
}
const btn = (text, onclick, cls = "") => el("button", { type: "button", className: cls, onclick }, text);
async function api(path, body) {
  const res = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
  if (!res.ok) throw Object.assign(new Error("server"), { status: res.status });
  return res.json();
}
function show(screen, ...nodes) { current = screen; stopMic(); view.replaceChildren(...nodes.filter(Boolean)); window.scrollTo(0, 0); }

// ---------- 1. safety ----------
async function showSafety() {
  const steps = await api("/api/safety");
  show(showSafety, el("h1", {}, t().safeTitle), el("ol", { className: "steps" }, ...steps[lang].map((s) => el("li", {}, s))),
    el("a", { className: "call", href: "tel:112" }, t().call), btn(t().next, () => (report ? showConfirm() : showWhere()), "main"));
}

// ---------- 2. right building ----------
function showConfirm() {
  show(showConfirm, el("div", { className: "bubble" }, `${t().about}: ${report.label}?`), el("p", { className: "soft" }, t().ago(report.minutes)),
    btn(t().yes, showWho, "main"), btn(t().no, () => { report = null; showWhere(); }));
}
function showWhere(message) {
  const note = el("p", { className: "soft", role: "status" }, typeof message === "string" ? message : "");
  show(showWhere, el("h1", {}, t().which), note,
    btn(t().useLoc, () => {
      if (!navigator.geolocation || !window.isSecureContext) { note.textContent = t().locFail; return; }
      navigator.geolocation.getCurrentPosition(async (p) => {
        spot = { lat: p.coords.latitude, lng: p.coords.longitude };
        showList(await api(`/api/reports/near?lat=${spot.lat}&lng=${spot.lng}`), true);
      }, () => { note.textContent = t().locFail; }, { enableHighAccuracy: true, timeout: 10000 });
    }, "main"),
    btn(t().list, async () => showList(await api("/api/reports"), false)));
}
function showList(items, nearby) {
  show(() => showList(items, nearby), el("h1", {}, items.length ? t().isIt : nearby ? t().noneNear : t().none),
    ...items.map((r) => el("button", { type: "button", className: "choice", onclick: () => { report = r; showWho(); } }, el("b", {}, r.label), [r.metres != null ? t().away(r.metres) : "", t().ago(r.minutes)].filter(Boolean).join(", "))),
    btn(items.length ? t().newOne : t().make, showNew, items.length ? "" : "main"));
}
function showNew() {
  const label = el("input", { maxLength: 80, required: true }), floors = el("input", { type: "number", min: 1, max: 60, value: 4 });
  show(showNew, el("h1", {}, t().make), el("form", {
    className: "stack", onsubmit: async (e) => { e.preventDefault(); report = await api("/api/reports", { label: label.value, floors: Number(floors.value) || 4, ...(spot || {}) }); showWho(); },
  }, el("label", {}, t().label, label), el("label", {}, t().floors, floors), btn(t().start, null, "main")));
  view.querySelector("form button").type = "submit";
}

// ---------- 3. interview ----------
function showWho() {
  show(showWho, el("h1", {}, t().you), ...t().whos.map((w, i) => btn(w, () => { who = WHO[i]; startPerson(); }, "choice")));
}
async function startPerson() {
  draft = {};
  try { take(await api("/api/interview", { draft: {} })); showQuestion(); say(); } catch { showForm(); }
}
function take(r) { draft = r.draft; expecting = r.expecting; question = r.question; }
async function reply(text, skip = false) {
  try { take(await api("/api/interview", { draft, expecting, text, skip })); } catch { draft.said = [draft.said, text].filter(Boolean).join(" / "); showForm(); return; }
  if (expecting) { showQuestion(); say(); } else showForm();
}
function showQuestion() {
  const note = el("p", { className: "soft", role: "status" }), input = el("input", { maxLength: 400, "aria-label": t().type, placeholder: t().type });
  const mic = btn(t().speak, () => listen(mic, note), "mic");
  if (!Speech) { mic.hidden = true; note.textContent = t().noMic; }
  const send = btn(t().send, null, "main"); send.type = "submit";
  show(showQuestion, draft.said ? el("div", { className: "said" }, draft.said.split(" / ").pop()) : null, el("div", { className: "bubble" }, question[lang]), mic, note,
    el("form", { className: "row type", onsubmit: (e) => { e.preventDefault(); if (input.value.trim()) reply(input.value); } }, input, send), btn(t().skip, () => reply("", true)));
  if (!Speech) input.focus();
}

// Voice uses the browser's own speech tools. Chrome sends the audio to Google for this.
const Speech = window.isSecureContext ? window.SpeechRecognition || window.webkitSpeechRecognition : null;
let mic = null;
function stopMic() { if (mic) { mic.onend = null; mic.abort(); mic = null; } if (window.speechSynthesis) speechSynthesis.cancel(); }
function listen(button, note) {
  if (mic) { mic.stop(); return; }
  if (window.speechSynthesis) speechSynthesis.cancel();
  let heard = "";
  mic = new Speech(); mic.lang = lang === "hi" ? "hi-IN" : "en-IN";
  mic.onresult = (e) => { heard = e.results[0][0].transcript; };
  mic.onend = () => { mic = null; button.textContent = t().speak; button.classList.remove("on"); heard ? reply(heard) : (note.textContent = t().micFail); };
  mic.start(); button.textContent = t().listening; button.classList.add("on"); note.textContent = "";
}
function say() {
  if (!window.speechSynthesis || !question) return;
  const u = new SpeechSynthesisUtterance(question[lang]); u.lang = lang === "hi" ? "hi-IN" : "en-IN"; speechSynthesis.cancel(); speechSynthesis.speak(u);
}

// ---------- 4. check and send ----------
function showForm() {
  const pick = (options, value) => { const s = el("select", {}, ...Object.entries(options).map(([v, text]) => el("option", { value: v }, text))); s.value = value ?? ""; return s; };
  const f = {
    name: el("input", { maxLength: 60, value: draft.name || "" }), count: el("input", { type: "number", min: 1, max: 50, value: draft.count || 1 }),
    floor: el("input", { type: "number", min: 0, max: 60, value: draft.floor ?? "" }), room: el("input", { maxLength: 6, value: draft.room || "" }),
    state: pick(t().states, draft.state), seen: pick(t().seens, draft.seen), hand: pick(t().hands, draft.first_hand == null ? "" : draft.first_hand ? "yes" : "no"),
  };
  const error = el("p", { className: "error", role: "alert" });
  const read = () => ({
    ...draft, skipped: [], name: f.name.value.trim() || null, room: f.room.value.trim() || null, floor: f.floor.value === "" ? null : Number(f.floor.value),
    count: Number(f.count.value) > 1 ? Number(f.count.value) : null, state: f.state.value || null, seen: f.seen.value || null, first_hand: f.hand.value ? f.hand.value === "yes" : null,
  });
  show(() => { draft = read(); showForm(); }, el("h1", {}, t().check), el("p", { className: "soft" }, t().checkHelp), draft.said ? el("div", { className: "said" }, draft.said) : null,
    el("label", {}, t().name, f.name), el("div", { className: "row" }, el("label", {}, t().floor, f.floor), el("label", {}, t().room, f.room)),
    el("label", {}, t().state, f.state), el("label", {}, t().seen, f.seen), el("label", {}, t().hand, f.hand), f.name.value ? null : el("label", {}, t().count, f.count), error,
    btn(t().save, () => {
      const facts = read();
      if (!facts.name && !facts.room && facts.floor == null) { error.textContent = t().need; return; }
      sendAnswer({ code: report.code, body: { facts, reporter, who, local_id: newId() } });
    }, "main"), btn(t().again, startPerson));
}
async function sendAnswer(item) {
  store.set("waiting", [...store.get("waiting", []), item]);
  await sendWaiting();
  const sent = !store.get("waiting", []).some((w) => w.body.local_id === item.body.local_id);
  show(showDone(sent), ...doneNodes(sent));
}
const showDone = (sent) => () => show(showDone(sent), ...doneNodes(sent));
const doneNodes = (sent) => [el("div", { className: "bubble", role: "status" }, sent ? t().thanks : t().saved), btn(t().more, startPerson, "main"), btn(t().nextPerson, () => { reporter = newId(); showWho(); })];

// Answers wait on the phone when there is no network, then go out later.
let sending = false;
async function sendWaiting() {
  if (sending) return;
  sending = true;
  for (const item of store.get("waiting", [])) {
    try { await api(`/api/reports/${item.code}/answers`, item.body); } catch (e) { if (!e.status || e.status >= 500) break; }
    store.set("waiting", store.get("waiting", []).filter((w) => w.body.local_id !== item.body.local_id));
  }
  sending = false; showWaiting();
}
function showWaiting() { const n = store.get("waiting", []).length; document.getElementById("queue").textContent = n ? t().waiting(n) : ""; }
window.addEventListener("online", sendWaiting);
setInterval(sendWaiting, 15000);

// ---------- start ----------
function paint() { document.documentElement.lang = lang; document.getElementById("demo").textContent = t().demo; document.getElementById("lang").textContent = t().other; showWaiting(); }
document.getElementById("lang").onclick = () => { lang = lang === "en" ? "hi" : "en"; store.set("lang", lang); paint(); current(); };
(async () => {
  paint(); sendWaiting();
  const code = location.pathname.match(/^\/r\/(\w+)/)?.[1];
  if (code) { try { report = await api(`/api/reports/${code}`); } catch { showWhere(t().bad); return; } }
  showSafety();
})();
