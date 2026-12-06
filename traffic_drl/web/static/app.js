"use strict";
/* Signal Studio front end: plain JavaScript, no build step. Talks only to /api/* (see traffic_drl/web/server.py). */

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const APPROACHES = ["north", "east", "south", "west"];
const TYPES = [
  { key: "motorcycle", label: "Motorcycles", color: "#e8891d", len: 13, wid: 6 },
  { key: "car", label: "Cars", color: "#2a78d6", len: 22, wid: 11 },
  { key: "bus", label: "Buses", color: "#7a4fd1", len: 38, wid: 14 },
  { key: "goods", label: "Light goods", color: "#2f9e9e", len: 27, wid: 12 },
];
const CONTROLLERS = [
  { key: "fixed", name: "Fixed Timer Traffic Signal Control", color: "#8a8985", sub: "Same greens all day." },
  { key: "rule", name: "Density Based Traffic Signal Control", color: "#eb6834", sub: "Gives green to the road with more vehicles waiting." },
  { key: "dqn", name: "Deep Q-Learning Agent Traffic Signal Control", color: "#2a78d6", sub: "Learned its timing by practising." },
];
const CTRL_NAME = { fixed: "Fixed Timer Traffic Signal Control", rule: "Density Based Traffic Signal Control", dqn: "Deep Q-Learning Agent Traffic Signal Control" };
const CTRL_SHORT = { fixed: "Fixed Timer", rule: "Density Based", dqn: "Deep Q-Learning Agent" };
const PRESETS = [
  { name: "Balanced", blurb: "Equal on every road.", rates: { north: 500, east: 500, south: 500, west: 500 }, swap: false },
  { name: "Morning rush", blurb: "North and south are busy.", rates: { north: 800, east: 350, south: 800, west: 350 }, swap: false },
  { name: "Tidal swing", blurb: "The busy roads swap halfway.", rates: { north: 900, east: 300, south: 900, west: 300 }, swap: true },
  { name: "Near capacity", blurb: "Every road almost full.", rates: { north: 850, east: 850, south: 850, west: 850 }, swap: false },
  { name: "Quiet period", blurb: "Few vehicles.", rates: { north: 120, east: 120, south: 120, west: 120 }, swap: false },
];
const ORDER = ["east", "north", "west", "south"], YELLOW = 3;
const cap = (s) => s[0].toUpperCase() + s.slice(1);
/* the shapes of junction and the signal layouts for each (the same names the server uses) */
const JUNCTIONS = {
  four_way: { label: "Four-way junction", roads: ["east", "north", "west", "south"],
    layouts: [["one_road_at_a_time", "One road at a time"], ["pairs", "Opposite roads together"]] },
  three_way: { label: "Three-way (T) junction", roads: ["east", "west", "south"],
    layouts: [["t_one_road_at_a_time", "One road at a time"], ["t_major_together", "Main road together, side road alone"]] },
};
const LAYOUT_INFO = {
  pairs: { junction: "four_way", phases: [["north", "south"], ["east", "west"]] },
  one_road_at_a_time: { junction: "four_way", phases: [["east"], ["north"], ["west"], ["south"]] },
  t_major_together: { junction: "three_way", phases: [["east", "west"], ["south"]] },
  t_one_road_at_a_time: { junction: "three_way", phases: [["east"], ["west"], ["south"]] },
};
const roadsOf = (layout) => JUNCTIONS[(LAYOUT_INFO[layout] || LAYOUT_INFO.pairs).junction].roads;
const junctionOf = (layout) => (LAYOUT_INFO[layout] || LAYOUT_INFO.pairs).junction;
const DEFAULTS = {
  phases: "pairs", green: { east: 40, north: 40, west: 40, south: 40 },
  rates: { north: 300, east: 200, south: 300, west: 200 },
  mix: { motorcycle: 62, car: 22, bus: 8, goods: 8 },
  turns: { left: 10, right: 10 }, minutes: 30, swap: false,
};
const TRAIN_SECONDS_PER_EPISODE = 2.5, TRAIN_SECONDS_PER_SEED = 65;

const state = {
  t: structuredClone(DEFAULTS), valid: true, dirty: true, scenarioId: null,
  agents: [], agentId: "generalist", speed: "normal", seedCounter: 0,
  compare: null, evalRuns: 30, evalId: null, trainId: null, unlocked: 1, preset: null,
};

/* ───────────── helpers ───────────── */
function toast(msg, ms = 4200) {
  const el = $("#toast"); el.textContent = msg; el.hidden = false;
  clearTimeout(toast.t); toast.t = setTimeout(() => (el.hidden = true), ms);
}
async function api(path, opts = {}) {
  const init = { method: opts.method || (opts.body ? "POST" : "GET"), headers: { "X-Requested-With": "signal-studio" } };
  if (opts.raw !== undefined) { init.method = "POST"; init.headers = { "X-Requested-With": "signal-studio", "Content-Type": "application/octet-stream", ...(opts.headers || {}) }; init.body = opts.raw; }
  else if (opts.body) { init.headers["Content-Type"] = "application/json"; init.body = JSON.stringify(opts.body); }
  const res = await fetch(path, init);
  let data = null; try { data = await res.json(); } catch (_) { /* not JSON */ }
  if (!res.ok && data && data.signin && !path.startsWith("/api/auth/")) showGate("login");
  if (!res.ok && data && data.must_change && !path.startsWith("/api/auth/")) showGate("password");
  if (!res.ok) { const e = new Error((data && (data.error || data.detail)) || res.statusText); e.status = res.status; throw e; }
  return data;
}
/* "Import from a spreadsheet": a file (.xlsx, .csv) or cells pasted from Excel are sent to the server, which reads them
   strictly and answers with the rows or a message naming the line to fix. `onData(answer)` puts the rows into the page. */
function importPanel({ id, endpoint, template, what, onData, layout }) {
  const box = el("details", { className: "import", id }, `<summary>Import ${what} from a spreadsheet</summary>
    <div class="import-body">
      <p class="hint">Use an Excel (.xlsx) or CSV file, or paste the cells you copied from Excel. <a href="${template}" download>Download a template</a> (it holds example numbers: replace them with your own).</p>
      <div class="import-grid"><label>File<input type="file" accept=".xlsx,.csv,.tsv,text/csv"></label>
      <label>Or paste the cells<textarea rows="4" spellcheck="false" placeholder="Copy the cells in Excel, then paste here"></textarea></label></div>
      <div class="actions-row"><button class="ghost" data-go>Fill in from the spreadsheet</button><span class="field-error" role="alert" hidden></span><span class="import-ok" role="status"></span></div>
    </div>`);
  const err = $(".field-error", box), ok = $(".import-ok", box), file = $("input[type=file]", box), area = $("textarea", box);
  const fail = (m) => { err.hidden = !m; err.textContent = m ? "⚠ " + m : ""; ok.textContent = ""; };
  $("[data-go]", box).addEventListener("click", async () => {
    fail("");
    const f = file.files[0];
    if (!f && !area.value.trim()) { fail("Choose a file, or paste the cells first."); return; }
    try {
      const extra = layout ? { "X-Layout": layout() } : {};
      const answer = await api(endpoint, f ? { raw: await f.arrayBuffer(), headers: { "X-Filename": f.name, ...extra } } : { raw: area.value, headers: extra });
      ok.textContent = onData(answer); file.value = ""; area.value = "";
    } catch (e) { fail(e.message); }
  });
  return box;
}
const debounce = (fn, ms) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };
const store = {
  get() { try { return JSON.parse(localStorage.getItem("signal-studio") || "null"); } catch (_) { return null; } },
  set(v) { try { localStorage.setItem("signal-studio", JSON.stringify(v)); } catch (_) { /* private mode */ } },
};
const el = (tag, attrs = {}, html = "") => { const e = document.createElement(tag); Object.assign(e, attrs); e.innerHTML = html; return e; };
const num = (v, d = 1) => Number(v).toFixed(d);

/* ───────────── navigation ───────────── */
/* landing-page junction: vehicles queue at red and move on green; the lamps follow a fixed cycle (illustration only) */
const HERO = { raf: 0, last: 0, cars: [], clock: 0, spawn: { north: 0, south: 0, east: 0, west: 0 } };
function heroPhase(clock) {
  const cycle = 16, x = clock % cycle;
  if (x < 6) return { ns: "green", ew: "red" };
  if (x < 7) return { ns: "amber", ew: "red" };
  if (x < 8) return { ns: "red", ew: "red" };
  if (x < 14) return { ns: "red", ew: "green" };
  if (x < 15) return { ns: "red", ew: "amber" };
  return { ns: "red", ew: "red" };
}
function startHero() {
  const cv = $("#heroJ"); if (!cv || HERO.raf) return;
  const g = cv.getContext("2d"), S = 560, cx = S / 2, cy = S / 2, rw = 56, lane = 14, stop = rw + 16, SPEED = 70;
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const color = { green: "#22c55e", amber: "#f59e0b", red: "#ef4444" };
  const unit = (a) => DIRS[a], perp = (u) => [u[1], -u[0]];
  /* a turning vehicle follows a curve from its stop-line lane to the matching lane of the road it turns into */
  const curve = (v) => {
    const u = unit(v.a), p = perp(u), hx = -u[0], hy = -u[1], u2 = v.route === "left" ? [hy, -hx] : [-hy, hx], p2 = perp(u2);
    const E = [cx + u[0] * rw + p[0] * lane, cy + u[1] * rw + p[1] * lane], X = [cx + u2[0] * rw - p2[0] * lane, cy + u2[1] * rw - p2[1] * lane];
    const tt = -(p2[0] * u[0] + p2[1] * u[1]) * lane, C = [cx + p[0] * lane + u[0] * tt, cy + p[1] * lane + u[1] * tt];
    return { E, C, X, u2, p2, len: Math.hypot(C[0] - E[0], C[1] - E[1]) + Math.hypot(X[0] - C[0], X[1] - C[1]) };
  };
  const place = (v) => {
    if (v.phase === "in") { const u = unit(v.a), p = perp(u); return [cx + u[0] * v.d + p[0] * lane, cy + u[1] * v.d + p[1] * lane, Math.atan2(-u[1], -u[0])]; }
    const k = v.k || (v.k = curve(v));
    if (v.phase === "arc") {
      const s = v.s, m = 1 - s, x = m * m * k.E[0] + 2 * m * s * k.C[0] + s * s * k.X[0], y = m * m * k.E[1] + 2 * m * s * k.C[1] + s * s * k.X[1];
      const dx = 2 * m * (k.C[0] - k.E[0]) + 2 * s * (k.X[0] - k.C[0]), dy = 2 * m * (k.C[1] - k.E[1]) + 2 * s * (k.X[1] - k.C[1]);
      return [x, y, Math.atan2(dy, dx)];
    }
    return [cx + k.u2[0] * (rw + v.e) - k.p2[0] * lane, cy + k.u2[1] * (rw + v.e) - k.p2[1] * lane, Math.atan2(k.u2[1], k.u2[0])];
  };
  const draw = () => {
    const ph = heroPhase(HERO.clock);
    g.clearRect(0, 0, S, S); g.fillStyle = "#0f1a2a"; g.beginPath(); g.roundRect(0, 0, S, S, 24); g.fill();
    g.fillStyle = "#26364b"; g.fillRect(0, cy - rw, S, rw * 2); g.fillRect(cx - rw, 0, rw * 2, S);
    g.strokeStyle = "#64748b"; g.lineWidth = 2; g.setLineDash([12, 10]);
    [[0, cy, cx - rw, cy], [cx + rw, cy, S, cy], [cx, 0, cx, cy - rw], [cx, cy + rw, cx, S]].forEach(([a, b, c2, d]) => { g.beginPath(); g.moveTo(a, b); g.lineTo(c2, d); g.stroke(); });
    g.setLineDash([]); g.strokeStyle = "#cbd5e1"; g.lineWidth = 3;
    [[cx - rw, cy - rw, cx, cy - rw], [cx, cy + rw, cx + rw, cy + rw], [cx - rw, cy, cx - rw, cy + rw], [cx + rw, cy - rw, cx + rw, cy]].forEach(([a, b, c2, d]) => { g.beginPath(); g.moveTo(a, b); g.lineTo(c2, d); g.stroke(); });
    HERO.cars.forEach((v) => {
      const [x, y, ang] = place(v);
      g.save(); g.translate(x, y); g.rotate(ang); g.fillStyle = v.t.color;
      g.beginPath(); g.roundRect(-v.t.len / 2 * 1.3, -v.t.wid / 2 * 1.3, v.t.len * 1.3, v.t.wid * 1.3, 3); g.fill(); g.restore();
    });
    ["north", "south", "east", "west"].forEach((a) => {
      const [ux, uy] = DIRS[a], px = uy, py = -ux, st = (a === "north" || a === "south") ? ph.ns : ph.ew, d = rw + 10;
      const x = cx + ux * d + px * (rw - 8), y = cy + uy * d + py * (rw - 8);
      g.fillStyle = "#0b1220"; g.beginPath(); g.roundRect(x - 9, y - 9, 18, 18, 5); g.fill();
      g.fillStyle = color[st]; g.shadowColor = color[st]; g.shadowBlur = 14; g.beginPath(); g.arc(x, y, 5.5, 0, 6.3); g.fill(); g.shadowBlur = 0;
    });
  };
  const step = (dt) => {
    HERO.clock += dt; const ph = heroPhase(HERO.clock);
    ["north", "south", "east", "west"].forEach((a) => {
      HERO.spawn[a] -= dt;
      if (HERO.spawn[a] <= 0) {
        const last = HERO.cars.filter((v) => v.a === a && v.phase === "in").reduce((m, v) => Math.max(m, v.d), -1e9);
        if (last < S / 2 - 40) {
          const r = Math.random(), route = r < 0.8 ? "straight" : r < 0.9 ? "left" : "right";
          HERO.cars.push({ a, d: S / 2 + 20, phase: "in", route, t: TYPES[Math.random() < 0.62 ? 0 : Math.random() < 0.6 ? 1 : Math.random() < 0.5 ? 2 : 3] });
          HERO.spawn[a] = 0.9 + Math.random() * 1.8;
        } else HERO.spawn[a] = 0.4;
      }
    });
    HERO.cars.forEach((v) => {
      if (v.phase === "arc") { v.k = v.k || curve(v); v.s += SPEED * dt / v.k.len; if (v.s >= 1) { v.phase = "out"; v.e = 0; } return; }
      if (v.phase === "out") { v.e += SPEED * dt; return; }
      const green = (v.a === "north" || v.a === "south" ? ph.ns : ph.ew) === "green";
      const ahead = HERO.cars.filter((w) => w.a === v.a && w.phase === "in" && w.d < v.d).reduce((m, w) => Math.max(m, w.d), -1e9), gap = 34;
      let sp = SPEED;
      if (ahead > -1e8 && v.d - SPEED * dt < ahead + gap) sp = 0;
      if (!green && v.d > stop && v.d - SPEED * dt <= stop) sp = 0;
      v.d -= sp * dt;
      if (v.route !== "straight" && v.d <= rw) { v.phase = "arc"; v.s = 0; v.k = curve(v); }
    });
    HERO.cars = HERO.cars.filter((v) => (v.phase === "in" ? v.d > -S / 2 - 40 : v.phase === "out" ? v.e < S / 2 - rw + 40 : true));
  };
  for (let i = 0; i < 400; i++) step(0.05);
  draw();
  if (still) return;
  HERO.last = performance.now();
  const loop = (now) => { HERO.raf = requestAnimationFrame(loop); const dt = Math.min(0.05, (now - HERO.last) / 1000); HERO.last = now; step(dt); draw(); };
  HERO.raf = requestAnimationFrame(loop);
}
function stopHero() { cancelAnimationFrame(HERO.raf); HERO.raf = 0; }
/* day / night: a data-theme attribute on <html>, remembered in this browser */
function applyTheme(day) {
  document.documentElement.dataset.theme = day ? "day" : "";
  try { localStorage.setItem("ss-theme", day ? "day" : "night"); } catch (_) {}
  $$(".theme-toggle").forEach((b) => { b.setAttribute("aria-label", day ? "Switch to night mode" : "Switch to day mode"); $(".tt-label", b).textContent = day ? "Night mode" : "Day mode"; });
}
$$(".theme-toggle").forEach((b) => b.addEventListener("click", () => applyTheme(document.documentElement.dataset.theme !== "day")));
applyTheme(document.documentElement.dataset.theme === "day");
function scenarioLine() {
  const r = state.t.rates, p = state.preset === null ? null : PRESETS[state.preset];
  const rates = ["north", "east", "south", "west"].map((k) => `${cap(k)} ${r[k]}`).join(" · ");
  return { name: p ? p.name : "Custom traffic", detail: `${rates} vehicles/hour${state.t.swap ? " · busy roads swap halfway" : ""}` };
}
function goStep(n) {
  $$(".step").forEach((s) => s.classList.toggle("show", s.id === "step" + n));
  const demo = n >= 1 && n <= 4;
  $$(".sidebar .nav-item").forEach((b) => {
    const k = +b.dataset.nav, on = (k === 0 && n === 0) || (k === 7 && n === 7) || (k === 1 && demo);
    if (on) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
  });
  $("#substeps").hidden = !demo;
  const chip = $("#scnchip"); chip.hidden = !(n >= 2 && n <= 4);
  if (!chip.hidden) { const s = scenarioLine(); chip.innerHTML = `<span>Scenario</span><b></b><em></em>`; $("b", chip).textContent = s.name; $("em", chip).textContent = s.detail; }
  $$("#substeps button").forEach((b) => {
    const k = +b.dataset.step;
    b.classList.toggle("on", k === n); b.disabled = k > state.unlocked;
    b.classList.toggle("done", k < n && k <= state.unlocked);
    if (k === n) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current");
  });
  window.scrollTo({ top: 0 });
  if (n === 4) syncTrainUI();
  if (n === 1 && state.t.phases !== "pairs") { state.t.phases = "pairs"; renderLayout(); }   // the demo is a four-way junction, opposite roads together
  if (n === 1) startJunction(); else stopJunction();
  if (n === 0) startHero(); else stopHero();
  if (n === 5) initDay();
  if (n === 7) loadAdmin().catch((x) => toast(x.message));
}
function unlock(n) { state.unlocked = Math.max(state.unlocked, n); $$("#substeps button").forEach((b) => { b.disabled = +b.dataset.step > state.unlocked; }); }
$$(".sidebar .nav").forEach((n) => n.addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) goStep(+b.dataset.nav); }));
document.addEventListener("click", (e) => { const g = e.target.closest("[data-goto]"); if (g) { e.preventDefault(); goStep(+g.dataset.goto); } });
$("#substeps").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b && !b.disabled) goStep(+b.dataset.step); });

/* ───────────── step 1: traffic ───────────── */
function payload() {
  return { rates: state.t.rates, minutes: state.t.minutes, swap: state.t.swap, mix_pct: state.t.mix, turns_pct: state.t.turns,
           phases: state.t.phases, current_green: state.t.green };
}
const isPairs = () => state.t.phases === "pairs";
const activeControllers = () => (isPairs() ? CONTROLLERS : CONTROLLERS.filter((c) => c.key !== "dqn"));
function phaseList(layout) {
  return LAYOUT_INFO[layout || state.t.phases].phases.map((g) => ({ key: g[0], label: g.map(cap).join(" + ") }));
}
function planText() {
  const g = phaseList().map((p) => state.t.green[p.key]), cycle = g.reduce((a, b) => a + b, 0) + YELLOW * g.length;
  const reds = g.map((v) => cycle - v - YELLOW), lo = Math.min(...reds), hi = Math.max(...reds);
  return { cycle, reds: lo === hi ? `${lo} s` : `${lo} to ${hi} s`, greens: g.join(" / ") };
}
function renderCycle() {
  const p = planText();
  $("#cycle").textContent = `Cycle ${p.cycle} s · each road waits ${p.reds} on red`;
}
function renderLayout() {
  $("#greens").innerHTML = phaseList().map((p) => `<label>${p.label}<input type="number" min="5" max="180" step="1" data-k="${p.key}" value="${state.t.green[p.key]}"></label>`).join("");
  $$("#greens input").forEach((i) => i.addEventListener("input", () => {
    state.t.green[i.dataset.k] = Math.max(5, Math.min(180, +i.value || 5)); renderCycle(); changed();
  }));
  renderCycle();
}
function renderMix() {
  const total = Object.values(state.t.mix).reduce((a, b) => a + b, 0) || 1;
  $("#mixbar").innerHTML = TYPES.map((t) => `<i style="width:${(100 * state.t.mix[t.key] / total).toFixed(1)}%;background:${t.color}"></i>`).join("");
  const root = $("#mixes");
  if (!root.children.length) {
    root.innerHTML = TYPES.map((t) => `<div class="row mix"><label for="m-${t.key}"><span class="sw" style="background:${t.color}"></span>${t.label}</label><input id="m-${t.key}" type="range" min="0" max="100"><output id="o-m-${t.key}"></output></div>`).join("");
    TYPES.forEach((t) => $("#m-" + t.key).addEventListener("input", (e) => { state.t.mix[t.key] = +e.target.value; changed(); }));
  }
  TYPES.forEach((t) => {
    $("#m-" + t.key).value = state.t.mix[t.key];
    $("#o-m-" + t.key).textContent = Math.round(100 * state.t.mix[t.key] / total) + "%";
  });
}
function syncInputs() {
  APPROACHES.forEach((a) => { $("#r-" + a).value = state.t.rates[a]; });
  renderLayout();
  $("#t-left").value = state.t.turns.left; $("#t-right").value = state.t.turns.right;
  $("#o-t-left").textContent = state.t.turns.left + "%"; $("#o-t-right").textContent = state.t.turns.right + "%";
  $("#minutes").value = state.t.minutes; $("#o-minutes").textContent = state.t.minutes + " min";
  $("#swap").checked = state.t.swap;
  renderMix();
}
const preview = debounce(async () => {
  try {
    const r = await api("/api/preview", { body: payload() });
    state.valid = true; $("#traffic-error").hidden = true;
    const load = r.summary.peak_load;
    $("#loadv").textContent = load.toFixed(2);
    $("#loadw").textContent = load < 0.15 ? "very light" : load <= 0.9 ? "comfortable" : load <= 1 ? "close to capacity" : "over capacity";
    $("#marker").style.left = Math.min(load / 1.2, 1) * 100 + "%";
    $("#advisories").innerHTML = ""; r.advisories.forEach((t) => { const d = el("div", { className: "adv" }); d.textContent = t; $("#advisories").append(d); });
  } catch (e) {
    state.valid = false; $("#traffic-error").hidden = false; $("#traffic-error").textContent = e.message;
  }
  $("#goCompare").disabled = !state.valid;
}, 180);
/* each scenario is shown with its agent; changing the numbers keeps the all-round agent */
/* tested on these five scenarios (10 runs each): the all-round agent beat every scenario-specific agent, so it is the pairing for all of them */
const PRESET_AGENT = { 0: "generalist", 1: "generalist", 2: "generalist", 3: "generalist", 4: "generalist" };
function pickAgent() {
  const want = state.preset === null ? "generalist" : PRESET_AGENT[state.preset];
  if (state.agents.length && state.agents.some((a) => a.id === want)) state.agentId = want;
  else if (state.agents.length) state.agentId = "generalist"; else state.agentId = want || "generalist";
  const a = state.agents.find((x) => x.id === state.agentId), chip = $("#agentchip");
  if (chip) chip.innerHTML = a ? `Agent: <b></b> <span>(trained on 30 traffic patterns, including rush hour, tidal and near-capacity)</span>` : "";
  if (chip && a) $("b", chip).textContent = agentLabel(a);
  const sel = $("#agent"); if (sel && a) sel.value = state.agentId;
}
function changed() {
  state.dirty = true; state.preset = null; pickAgent(); $$("#presets button").forEach((b) => b.classList.remove("on"));
  renderMix(); preview(); store.set({ t: state.t });
}
function bindTraffic() {
  $("#chooseLive").addEventListener("click", () => goStep(1));
  const saved = store.get(); if (saved && saved.t) state.t = { ...structuredClone(DEFAULTS), ...saved.t };
  $("#presets").innerHTML = PRESETS.map((p, i) => `<button data-i="${i}">${p.name}</button>`).join("");
  state.t.phases = "pairs";
  const apply = (i) => {
    const p = PRESETS[i];
    Object.assign(state.t, { phases: "pairs", rates: { ...p.rates }, swap: p.swap, mix: { ...DEFAULTS.mix }, turns: { ...DEFAULTS.turns }, minutes: 30 });
    renderLayout(); syncInputs(); state.dirty = true; preview(); store.set({ t: state.t });
    $$("#presets button").forEach((x) => x.classList.toggle("on", +x.dataset.i === i)); state.preset = i; pickAgent();
  };
  $("#presets").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) apply(+b.dataset.i); });
  apply(state.preset === null ? 0 : state.preset);
  APPROACHES.forEach((a) => {
    const input = $("#r-" + a);
    input.addEventListener("input", () => { state.t.rates[a] = Math.max(0, Math.min(1500, +input.value || 0)); changed(); });
    $$(".arm." + a + " .num button").forEach((b) => b.addEventListener("click", () => {
      state.t.rates[a] = Math.max(0, Math.min(1500, state.t.rates[a] + +b.dataset.d)); input.value = state.t.rates[a]; changed();
    }));
  });
  ["left", "right"].forEach((k) => $("#t-" + k).addEventListener("input", (e) => { state.t.turns[k] = +e.target.value; $("#o-t-" + k).textContent = e.target.value + "%"; changed(); }));
  $("#minutes").addEventListener("input", (e) => { state.t.minutes = +e.target.value; $("#o-minutes").textContent = e.target.value + " min"; changed(); });
  $("#swap").addEventListener("change", (e) => { state.t.swap = e.target.checked; changed(); });
  syncInputs(); preview();
  $("#goCompare").addEventListener("click", () => { goStep(2); startCompare(); });
}

/* the illustration: vehicles drift toward the junction at a rate that follows the volume and in the chosen mix */
const J = { raf: 0, last: 0, cars: [], ctx: null };
const DIRS = { north: [0, -1], south: [0, 1], east: [1, 0], west: [-1, 0] };
function startJunction() {
  const c = $("#jc"); if (!c || J.raf) return;
  J.ctx = c.getContext("2d"); J.last = performance.now();
  const loop = (now) => { J.raf = requestAnimationFrame(loop); drawJunction(Math.min(0.05, (now - J.last) / 1000)); J.last = now; };
  J.raf = requestAnimationFrame(loop);
}
function stopJunction() { cancelAnimationFrame(J.raf); J.raf = 0; }
function pickType() {
  const mix = state.t.mix, total = Object.values(mix).reduce((a, b) => a + b, 0) || 1; let r = Math.random() * total;
  for (const t of TYPES) { r -= mix[t.key]; if (r <= 0) return t; } return TYPES[1];
}
function drawJunction(dt) {
  const c = $("#jc"), dpr = window.devicePixelRatio || 1, w = c.clientWidth, h = c.clientHeight; if (!w) return;
  if (c.width !== Math.round(w * dpr)) { c.width = Math.round(w * dpr); c.height = Math.round(h * dpr); }
  const g = J.ctx; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h);
  const cx = w / 2, cy = h / 2, rw = Math.min(w, h) * 0.17, lane = rw * 0.26;
  g.fillStyle = "#26364b"; g.fillRect(0, cy - rw, w, rw * 2); g.fillRect(cx - rw, 0, rw * 2, h);
  g.strokeStyle = "rgba(255,255,255,.85)"; g.lineWidth = 2; g.setLineDash([10, 9]);
  [[0, cy, cx - rw, cy], [cx + rw, cy, w, cy], [cx, 0, cx, cy - rw], [cx, cy + rw, cx, h]].forEach(([a, b, x, y]) => { g.beginPath(); g.moveTo(a, b); g.lineTo(x, y); g.stroke(); });
  g.setLineDash([]);
  const speed = Math.min(w, h) * 0.34;
  APPROACHES.forEach((a) => {
    const [ux, uy] = DIRS[a], armLen = (a === "north" || a === "south" ? h : w) / 2;
    const rate = state.t.rates[a] / 3600 * 7;                       // 7x faster than real time, so the illustration is lively
    const farthest = Math.max(-1e9, ...J.cars.filter((v) => v.a === a).map((v) => v.d));   // nearest the road's far end
    if (Math.random() < rate * dt && farthest < armLen - 52) {      // keep a gap behind the previous vehicle
      J.cars.push({ a, d: armLen + 20, t: pickType(), s: speed * 0.9 });
    }
  });
  const next = [];
  J.cars.forEach((v) => {
    const [ux, uy] = DIRS[v.a], armLen = (v.a === "north" || v.a === "south" ? h : w) / 2;
    v.d -= v.s * dt; if (v.d < -armLen - 30) return; next.push(v);
    const px = uy, py = -ux, x = cx + ux * v.d + px * lane, y = cy + uy * v.d + py * lane;
    g.save(); g.translate(x, y); g.rotate(Math.atan2(-uy, -ux)); g.fillStyle = v.t.color;
    g.beginPath(); g.roundRect(-v.t.len / 2, -v.t.wid / 2, v.t.len, v.t.wid, 2); g.fill(); g.restore();
  });
  J.cars = next;
}

/* ───────────── step 2: live comparison ───────────── */
function buildTrio() {
  $("#trio").innerHTML = activeControllers().map((c) => `
    <div class="ctl${c.key === "dqn" ? " star" : ""}" id="ctl-${c.key}" style="--accent:${c.color}">
      <div class="ctl-tag"><span class="own ${c.key}">${{ fixed: "Reference", rule: "Rule", dqn: "Our agent" }[c.key]}</span><span class="badge" hidden>Fewest waiting</span></div><div class="ctl-top"><h2><i></i>${c.name}</h2></div>
      <p class="sub">${c.key === "fixed" ? `Green ${planText().greens} s, always.` : c.sub}</p>
      <div class="hero"><b data-m="delta" class="${c.key === "fixed" ? "base" : ""}">${c.key === "fixed" ? "Baseline" : "–"}</b><span>${c.key === "fixed" ? "the one to beat" : "vs Fixed Timer"}</span></div>
      <div class="lamps"><div class="lamp">Waiting to start</div></div>
      <div class="jsvg"></div>
      <div class="metrics"><div><b data-m="waiting">–</b><span>waiting</span></div><div><b data-m="arrived">–</b><span>served</span></div><div><b data-m="switches">–</b><span>switches</span></div></div>
    </div>`).join("");
  $("#legend").innerHTML = activeControllers().map((c) => `<span><i class="sw" style="background:${c.color}"></i>${CTRL_SHORT[c.key]}</span>`).join("");
}
/* running average of vehicles waiting so far, per timing: the hero number and the "fewest waiting" badge follow it */
function updateHeroes(series) {
  const mean = (k) => { const p = series[k]; return p.length ? p.reduce((s, x) => s + x.w, 0) / p.length : null; };
  const f = mean("fixed"), means = Object.fromEntries(activeControllers().map((c) => [c.key, mean(c.key)]));
  let best = null; const enough = Math.min(...activeControllers().map((c) => series[c.key].length)) > 24;
  activeControllers().forEach((c) => { if (means[c.key] !== null && (best === null || means[c.key] < means[best])) best = c.key; });
  activeControllers().forEach((c) => {
    const card = $("#ctl-" + c.key); if (!card) return;
    const d = $('[data-m="delta"]', card);
    if (c.key !== "fixed" && f && means[c.key] !== null && f > 0.5) { const pct = Math.round((means[c.key] - f) / f * 100); d.textContent = (pct > 0 ? "+" : pct < 0 ? "−" : "") + Math.abs(pct) + "%"; d.className = pct < -4 ? "good" : pct > 4 ? "bad" : ""; }
    const clear = enough && best === c.key && Object.keys(means).every((k) => k === c.key || means[k] === null || means[k] > means[c.key] * 1.05);
    card.classList.toggle("lead", clear); $(".badge", card).hidden = !clear;
  });
}
function junctionSVG(names, queues, green, color, cap = 12, greenNames = null) {
  const size = 300, mid = 150, half = 22, car = 8, step = 10, lane = 11;
  const away = { east: [[1, 0], 1], north: [[0, -1], 0], west: [[-1, 0], 1], south: [[0, 1], 0] };
  const labelAt = { east: [size - 6, mid + 44, "end"], north: [mid + 30, 14, "start"], west: [6, mid - 34, "start"], south: [mid - 30, size - 8, "end"] };
  let o = `<svg viewBox="0 0 ${size} ${size}" role="img" aria-label="Queues at the junction"><rect width="${size}" height="${size}" rx="8" fill="#0f1a2a"/>`;
  o += `<rect x="0" y="${mid - half}" width="${size}" height="${2 * half}" fill="#26364b"/><rect x="${mid - half}" y="0" width="${2 * half}" height="${size}" fill="#26364b"/>`;
  [[0, mid, mid - half, mid], [mid + half, mid, size, mid], [mid, 0, mid, mid - half], [mid, mid + half, mid, size]]
    .forEach(([a, b, c, d]) => { o += `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="#64748b" stroke-dasharray="6 5"/>`; });
  names.forEach((n, i) => {
    if (!away[n]) return; const [[ux, uy], grp] = away[n], px = uy, py = -ux, q = queues[i] || 0;
    for (let k = 0; k < Math.min(q, cap); k++) { const d = half + 6 + k * step; o += `<rect x="${(mid + ux * d + px * lane - car / 2).toFixed(0)}" y="${(mid + uy * d + py * lane - car / 2).toFixed(0)}" width="${car}" height="${car}" rx="2" fill="${color}" stroke="#0f1a2a" stroke-width="1"/>`; }
    o += `<circle cx="${mid + ux * (half + 1) + px * lane}" cy="${mid + uy * (half + 1) + py * lane}" r="5" fill="${(greenNames ? greenNames.includes(n) : green === grp) ? "#1e9e5a" : "#c0392b"}" stroke="#0f1a2a" stroke-width="1.5"/>`;
    const [tx, ty, an] = labelAt[n]; o += `<text x="${tx}" y="${ty}" font-size="11" fill="#cbd5e1" text-anchor="${an}">${n[0].toUpperCase() + n.slice(1)}: ${q}</text>`;
  });
  return o + "</svg>";
}
function drawLamps(card, green, greenNames) {
  const names = greenNames || (green === 0 ? ["north", "south"] : ["east", "west"]);
  $$(".lamp", card).forEach((l) => { l.style.background = "#1e9e5a"; l.textContent = "GREEN: " + names.map(cap).join(" + "); });
}
function drawWaitChart(series, total) {
  const W = 900, H = 262, L = 46, R = 14, T = 12, B = 46;
  const maxY = Math.max(10, ...activeControllers().flatMap((c) => series[c.key].map((p) => p.w))) * 1.1, maxX = (total || 1800) / 60;
  const x = (m) => L + (W - L - R) * m / maxX, y = (v) => H - B - (H - T - B) * v / maxY;
  let o = "";
  for (let i = 0; i <= 4; i++) { const v = maxY * i / 4; o += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="currentColor" stroke-opacity=".14"/><text x="${L - 8}" y="${y(v) + 4}" font-size="12" text-anchor="end" fill="currentColor" fill-opacity=".62">${Math.round(v)}</text>`; }
  for (let m = 0; m <= maxX; m += maxX > 20 ? 5 : 2.5) o += `<text x="${x(m)}" y="${H - 28}" font-size="12" text-anchor="middle" fill="currentColor" fill-opacity=".62">${m}</text>`;
  o += `<text x="${(L + W - R) / 2}" y="${H - 6}" font-size="12" text-anchor="middle" fill="currentColor" fill-opacity=".62">simulated minutes</text>`;
  activeControllers().forEach((c) => { const pts = series[c.key]; if (pts.length) o += `<polyline fill="none" stroke="${c.color}" stroke-width="${c.key === "dqn" ? 3.6 : 2}" stroke-linejoin="round" points="${pts.map((p) => x(p.t / 60).toFixed(1) + "," + y(p.w).toFixed(1)).join(" ")}"/>`; });
  $("#wait").innerHTML = o;
}
function verdictText(fin) {
  const f = fin.fixed.mean_total_waiting, r = fin.rule.mean_total_waiting, d = fin.dqn ? fin.dqn.mean_total_waiting : null, pct = (a, b) => Math.round(Math.abs(a - b) / Math.max(b, 1e-9) * 100);
  if (f < 0.5 && r < 0.5) return "<p><b>Light traffic:</b> every timing kept vehicles moving.</p>";
  const say = (name, x) => `<b>${name}</b> ${x < f * 0.95 ? `${pct(x, f)}% fewer waiting` : x > f * 1.05 ? `${pct(x, f)}% more waiting` : "level"}`;
  const agentFirst = d !== null ? `${say(CTRL_SHORT.dqn, d)}, ${say(CTRL_SHORT.rule, r).replace(/^<b>/, "<b>")}` : say(CTRL_SHORT.rule, r);
  let s = `Against ${CTRL_SHORT.fixed}: ${agentFirst}.`;
  if (d !== null) s += Math.abs(d - r) < Math.max(0.05 * r, 2) ? ` The agent and Density Based are level.` : d < r ? ` The agent beat Density Based by ${pct(d, r)}%.` : ` Density Based beat the agent by ${pct(d, r)}%.`;
  return `<p>${s}</p><small>One run can be lucky. Next: test it 30 times.</small>`;
}
async function ensureScenario() {
  if (state.scenarioId && !state.dirty) return state.scenarioId;
  const s = await api("/api/scenario", { body: payload() }); state.scenarioId = s.id; state.dirty = false; return s.id;
}
async function startCompare() {
  clearInterval(state.poll); $("#goEval").disabled = true; $("#verdict").hidden = true; $("#runstatus").textContent = "Starting the simulator…";
  const series = { fixed: [], rule: [], dqn: [] }, last = {}, counts = { fixed: 0, rule: 0, dqn: 0 }; let names = ["east", "north", "west", "south"], total = 1800;
  buildTrio(); drawWaitChart(series, total); syncAgentUI();
  let run;
  try { await ensureScenario(); run = await api("/api/compare", { body: { scenario_id: state.scenarioId, agent_id: state.agentId, seed: 40000 + state.seedCounter++ * 7, speed: state.speed } }); }
  catch (e) { $("#runstatus").textContent = ""; toast("Could not start the comparison: " + e.message); return; }
  unlock(4); unlock(2); unlock(state.unlocked);
  const tick = async () => {
    let r; try { r = await api(`/api/compare/${run.id}?fixed=${counts.fixed}&rule=${counts.rule}&dqn=${counts.dqn}`); } catch (e) { clearInterval(state.poll); toast(e.message); return; }
    activeControllers().forEach((c) => {
      counts[c.key] = r.counts[c.key];
      r.events[c.key].forEach((ev) => {
        if (ev.event === "start") { names = ev.approaches; total = ev.episode_length; return; }
        series[c.key].push({ t: ev.t, w: ev.waiting }); last[c.key] = ev;
      });
      const ev = last[c.key], card = $("#ctl-" + c.key);
      if (ev) {
        $(".jsvg", card).innerHTML = junctionSVG(names, ev.queues, ev.green, c.color, 12, ev.green_approaches); drawLamps(card, ev.green, ev.green_approaches);
        $('[data-m="waiting"]', card).textContent = ev.waiting; $('[data-m="arrived"]', card).textContent = ev.arrived; $('[data-m="switches"]', card).textContent = ev.switches;
      }
    });
    drawWaitChart(series, total); updateHeroes(series);
    const t = Math.max(0, ...Object.values(last).map((e) => e.t || 0));
    $("#runstatus").textContent = r.done ? "Finished" : `Simulated time ${Math.round(t / 60)} of ${Math.round(total / 60)} min`;
    if (r.failed) { clearInterval(state.poll); $("#runstatus").textContent = ""; toast("The simulation could not run: " + r.failed.split("\n").pop(), 9000); }
    if (r.done) {
      clearInterval(state.poll); $("#verdict").innerHTML = verdictText(last); $("#verdict").hidden = false;
      $("#goEval").disabled = false; unlock(3); unlock(state.unlocked);
    }
  };
  state.poll = setInterval(tick, 220); tick();
}
function syncAgentUI() {
  const pairs = isPairs(), sel = $("#agent").closest("label");
  if (sel) sel.style.display = pairs ? "" : "none";
  $("#comparetitle").textContent = pairs ? "Three timings, the same traffic" : "Fixed timer against density based, on the same traffic";
  if (!pairs) $("#agentnote").textContent = "There is no trained agent for this layout yet, so the fixed timer is compared with the density based control.";
  else { const a = state.agents.find((x) => x.id === state.agentId); $("#agentnote").textContent = a ? a.note : ""; }
}
function syncTrainUI() {
  const pairs = isPairs();
  $("#startTrain").disabled = !pairs;
  if (!pairs) $("#tr-est").textContent = "Training your own agent is only available for the 'opposite roads together' layout so far. For one road at a time, the density rule is the recommendation.";
  else trainEstimate();
}
/* the server names each agent plainly (see AGENT_NAMES in web/server.py); a training job gets its start time */
function agentLabel(a) {
  if (a.id.startsWith("job:")) { const m = a.id.match(/_(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})/); return "Trained here" + (m ? ` (${m[3]}/${m[2]}/${m[1]} ${m[4]}:${m[5]})` : ""); }
  return a.label;
}
async function loadAgents(selectId) {
  const r = await api("/api/agents"); state.agents = r.agents;
  if (selectId) state.agentId = selectId;
  if (!state.agents.some((a) => a.id === state.agentId)) state.agentId = state.agents.length ? state.agents[0].id : "generalist";
  setTimeout(() => { if (typeof pickAgent === "function") pickAgent(); }, 0);
  const sel = $("#agent"); sel.innerHTML = state.agents.map((a) => `<option value="${a.id}">${agentLabel(a)}</option>`).join(""); sel.value = state.agentId;
  const a = state.agents.find((x) => x.id === state.agentId); $("#agentnote").textContent = a ? a.note : "";
}
function bindCompare() {
  $("#agent").addEventListener("change", (e) => { state.agentId = e.target.value; const a = state.agents.find((x) => x.id === state.agentId); $("#agentnote").textContent = a ? a.note : ""; });
  $("#rerun").addEventListener("click", startCompare);
  $("#goEval").addEventListener("click", () => goStep(3));
}

/* ───────────── step 3: evaluation ───────────── */
function barChart(evidence, recommended) {
  const label = (c) => CTRL_SHORT[c];
  const color = (c) => (c === "fixed" ? "#8a8985" : c === "rule" ? "#eb6834" : "#2a78d6");
  const top = Math.max(...evidence.map((e) => e.mean_waiting + (e.ci95 || 0))) * 1.1 || 1, left = 220, width = 480, row = 40, H = evidence.length * row + 30;
  const x = (v) => left + width * v / top;
  let o = `<svg viewBox="0 0 ${left + width + 60} ${H}" width="100%" role="img" aria-label="Mean vehicles waiting with 95% confidence interval">`;
  evidence.forEach((e, i) => {
    const y = 6 + i * row, ci = e.ci95 || 0, bold = e.controller === recommended ? ' font-weight="700"' : "";
    o += `<text x="${left - 10}" y="${y + 18}" text-anchor="end" font-size="14"${bold} fill="currentColor">${label(e.controller)}</text>`;
    o += `<rect x="${left}" y="${y}" width="${x(e.mean_waiting) - left}" height="26" rx="4" fill="${color(e.controller)}"/>`;
    o += `<line x1="${x(Math.max(e.mean_waiting - ci, 0))}" x2="${x(e.mean_waiting + ci)}" y1="${y + 13}" y2="${y + 13}" stroke="currentColor" stroke-width="2"/>`;
    o += `<text x="${x(e.mean_waiting + ci) + 8}" y="${y + 18}" font-size="14" fill="currentColor">${num(e.mean_waiting)}</text>`;
  });
  return o + `<text x="${left}" y="${H - 6}" font-size="12" fill="currentColor" fill-opacity=".62">average vehicles waiting (lower is better; the line shows the likely range)</text></svg>`;
}
function pTxt(p) { return p === null || p === "" || p === undefined ? "—" : p < 0.001 ? "<0.001" : p.toFixed(3); }
function baselineLine(b, evidence) {
  if (!b) return "";
  const who = b.given_by_client ? "the fixed plan set on the traffic page" : "a standard 40 s timer (you did not enter a plan, so this is an assumption)";
  const lo = Math.min(...b.red_seconds), hi = Math.max(...b.red_seconds), wait = (c) => { const e = (evidence || []).find((x) => x.controller === c); return e ? `${num(e.wait_per_vehicle_s)} s` : "—"; };
  const rows = [["fixed", `green ${b.green_seconds.join(" / ")} s, cycle ${b.cycle_seconds} s . Each road waits <b>${lo === hi ? lo : lo + " to " + hi} s</b> on red.`],
    ["rule", "red wait varies with the traffic."],
    ...((evidence || []).some((e) => e.controller === "dqn") ? [["dqn", "red wait varies with the traffic."]] : [])];
  return `<ul class="compared">${rows.map(([c, text]) => `<li><span class="swatch" style="background:${CONTROLLERS.find((x) => x.key === c).color}"></span><span><b>${CTRL_NAME[c]}:</b> ${text} Average wait <b>${wait(c)}</b>.</span></li>`).join("")}</ul>`;
}
function renderResult(r) {
  const a = r.advice, ctrl = (c) => CTRL_NAME[c];
  const rows = a.evidence.map((e) => `<tr><td>${ctrl(e.controller)}</td><td class="n">${num(e.mean_waiting)} ± ${num(e.ci95)}</td><td class="n">${e.controller === "fixed" ? "—" : (e.change_vs_fixed_pct > 0 ? "+" : "") + num(e.change_vs_fixed_pct) + "%"}</td><td class="n">${e.controller === "fixed" ? "—" : pTxt(e.p_welch)}</td><td class="n">${num(e.wait_per_vehicle_s)}</td><td class="n">${Math.round(e.vehicles_per_hour)}</td><td>${e.controller === "fixed" ? "your baseline" : ({ better: "Better", worse: "Worse", tie: "No clear difference", small: "Too small to matter" }[e.verdict] || e.verdict)}</td></tr>`).join("");
  const settings = Object.entries(a.settings).filter(([k]) => k !== "controller").map(([k, v]) => `<tr><td>${k.replace(/_/g, " ").replace(/^./, (s) => s.toUpperCase())}</td><td>${v}</td></tr>`).join("");
  const root = $("#evalresult");
  root.innerHTML = `<div class="result">
    <div class="card headline"><div class="big"></div><span class="tag"></span><details class="fold"><summary>Why</summary><ul></ul></details></div>
    <div class="card"><h3>What happened</h3>${baselineLine(a.baseline, a.evidence)}${barChart(a.evidence, a.recommended)}
      <div style="overflow-x:auto"><table><tr><th>Timing</th><th class="n">Vehicles waiting</th><th class="n">Change vs fixed</th><th class="n">Chance it is luck</th><th class="n">Wait per vehicle (s)</th><th class="n">Vehicles per hour</th><th>Result</th></tr>${rows}</table></div>
      <p class="hint" style="margin-top:8px">Better = unlikely to be luck (below 0.05) and at least 5%.</p></div>
    <details class="card fold"><summary>Limits of this result</summary><ul class="list" id="caveats"></ul></details>
    <div class="linkrow"><a class="cta" href="${r.report_url}" target="_blank" rel="noopener">Open the full report</a>${isPairs() ? '<button class="ghost" id="toTrain">Optional: train your own agent →</button>' : ""}</div></div>`;
  $(".headline .big", root).textContent = a.headline; $(".headline .tag", root).textContent = "How sure: " + a.confidence;
  a.reasons.forEach((t) => { const li = el("li"); li.textContent = t; $(".headline ul", root).append(li); });
  a.caveats.forEach((t) => { const li = el("li"); li.textContent = t; $("#caveats", root).append(li); });
  if ($("#toTrain", root)) $("#toTrain", root).addEventListener("click", () => goStep(4));
  root.hidden = false;
}
async function startEval() {
  $("#evalcfg").hidden = true; $("#evalresult").hidden = true; $("#evalprogress").hidden = false;
  $("#chips").innerHTML = activeControllers().map((c) => `<span class="chip" data-k="${c.key}">${c.name}</span>`).join("");
  $("#evalbar").style.width = "0"; $("#evaltext").textContent = "Starting…";
  let run;
  try { await ensureScenario(); run = await api("/api/evaluate", { body: { scenario_id: state.scenarioId, agent_id: state.agentId, episodes: state.evalRuns } }); }
  catch (e) { toast("Could not start the evaluation: " + e.message); $("#evalcfg").hidden = false; $("#evalprogress").hidden = true; return; }
  state.evalId = run.id; const began = Date.now();
  const tick = async () => {
    let r; try { r = await api("/api/evaluate/" + run.id); } catch (e) { clearInterval(state.evalPoll); toast(e.message); return; }
    if (r.state === "running") {
      $$("#chips .chip").forEach((c, i) => c.classList.toggle("on", i < r.finished));
      $("#evalbar").style.width = (r.finished / r.total) * 100 + "%";
      $("#evaltext").textContent = `${r.finished} of ${r.total} done · ${Math.round((Date.now() - began) / 1000)} s`;
    } else {
      clearInterval(state.evalPoll); $("#evalprogress").hidden = true; $("#evalcfg").hidden = false;
      if (r.state === "done") renderResult(r); else toast("The evaluation failed: " + (r.message || "unknown error").split("\n").pop(), 9000);
    }
  };
  state.evalPoll = setInterval(tick, 1800); tick();
}
function evalEstimate() {
  const min = Math.max(1, Math.round((5 + state.evalRuns * 3 * 1.6) / 60));   // measured: ~1.6 s per run per controller
  $("#evaltime").textContent = `About ${min} minute${min > 1 ? "s" : ""}`;
}
function bindEval() {
  evalEstimate();
  $("#startEval").addEventListener("click", startEval);
}

/* ───────────── step 4: training ───────────── */
function trainEstimate() {
  const ep = +$("#tr-ep").value, sd = +$("#tr-seeds").value;
  $("#o-tr-ep").textContent = ep; $("#o-tr-seeds").textContent = sd;
  $("#tr-est").textContent = `About ${Math.round(sd * (ep * TRAIN_SECONDS_PER_EPISODE + TRAIN_SECONDS_PER_SEED) / 60)} minutes on a laptop.`;
}
function sparkline(vals) {
  if (!vals.length) return ""; const W = 900, H = 140, L = 10, T = 8, B = 8, lo = Math.min(...vals), hi = Math.max(...vals), span = hi - lo || 1;
  const x = (i) => L + (W - 2 * L) * i / Math.max(vals.length - 1, 1), y = (v) => H - B - (H - T - B) * (v - lo) / span;
  return `<polyline fill="none" stroke="#2a78d6" stroke-width="${c.key === "dqn" ? 3.6 : 2}" stroke-linejoin="round" points="${vals.map((v, i) => x(i).toFixed(1) + "," + y(v).toFixed(1)).join(" ")}"/>`;
}
async function startTrain() {
  $("#traincfg").hidden = true; $("#trainresult").hidden = true; $("#trainprogress").hidden = false; $("#trtitle").textContent = "Training…";
  let job;
  try { await ensureScenario(); job = await api("/api/train", { body: { scenario_id: state.scenarioId, episodes: +$("#tr-ep").value, seeds: +$("#tr-seeds").value } }); }
  catch (e) { toast("Could not start training: " + e.message); $("#traincfg").hidden = false; $("#trainprogress").hidden = true; return; }
  state.trainId = job.id; $("#cancelTrain").disabled = false; $("#cancelTrain").textContent = "Cancel training";
  const tick = async () => {
    let r; try { r = await api("/api/train/" + job.id); } catch (e) { clearInterval(state.trainPoll); toast(e.message); return; }
    const s = r.status, eps = Math.max(s.episodes || 1, 1), seeds = Math.max((s.seeds || []).length, 1);
    if (s.state === "queued" || s.state === "running") {
      const done = (s.seed_index || 0) * eps + (s.episode || 0); $("#trbar").style.width = Math.min(100, 100 * done / (seeds * eps)) + "%";
      $("#trtext").textContent = `${s.message || "Starting"} · ${s.stage || ""} · episode ${s.episode || 0} of ${eps}`; $("#trchart").innerHTML = sparkline(s.rewards || []);
    } else {
      clearInterval(state.trainPoll); $("#trainprogress").hidden = true; $("#traincfg").hidden = false;
      if (s.state === "done" && r.result) renderTrained(r);
      else if (s.state === "cancelled") toast("Training was cancelled. No agent was kept.");
      else toast("Training " + (s.state === "stalled" ? "stopped reporting" : "failed") + (s.message ? ": " + s.message : ""), 9000);
    }
  };
  state.trainPoll = setInterval(tick, 2000); tick();
}
function renderTrained(r) {
  const res = r.result, ref = res.reference_waiting, root = $("#trainresult");
  root.innerHTML = `<div class="card trainres"><h3>Training finished</h3>
    <table><tr><th>Training attempt</th><th class="n">Vehicles waiting on check runs</th></tr>
    ${res.seeds.map((s) => `<tr><td>Attempt ${+s.seed + 1}${s.seed === res.chosen_seed ? " (best, kept)" : ""}</td><td class="n">${num(s.mean_total_waiting)}</td></tr>`).join("")}
    <tr><td>${CTRL_NAME.fixed}, same runs</td><td class="n">${num(ref.fixed)}</td></tr><tr><td>${CTRL_NAME.rule}, same runs</td><td class="n">${num(ref.rule)}</td></tr></table>
    <p class="hint" style="margin:10px 0"></p><button class="cta" id="useAgent">Use this agent in the comparison →</button></div>`;
  $(".hint", root).textContent = res.note; root.hidden = false;
  $("#useAgent", root).addEventListener("click", async () => { await loadAgents(r.agent_id); goStep(2); startCompare(); });
  loadAgents(r.agent_id);
}
function bindTrain() {
  ["#tr-ep", "#tr-seeds"].forEach((s) => $(s).addEventListener("input", trainEstimate)); trainEstimate();
  $("#startTrain").addEventListener("click", startTrain);
  $("#cancelTrain").addEventListener("click", async () => { try { await api(`/api/train/${state.trainId}/cancel`, { method: "POST" }); $("#cancelTrain").disabled = true; $("#cancelTrain").textContent = "Cancelling… this can take up to a minute"; toast("Cancelling…"); } catch (e) { toast(e.message); } });
}

/* ───────────── plan the day: a three-step form, then results ───────────── */
const DAY_DEFAULT = [
  { label: "Night", hours: "22:00-06:00", rates: { east: 40, north: 60, west: 40, south: 60 } },
  { label: "Morning rush", hours: "07:00-10:00", rates: { east: 200, north: 400, west: 200, south: 400 } },
  { label: "Midday", hours: "10:00-16:00", rates: { east: 150, north: 250, west: 150, south: 250 } },
  { label: "Evening rush", hours: "16:00-19:00", rates: { east: 350, north: 250, west: 350, south: 250 } },
];
const dayRoads = () => roadsOf(state.t.phases);
const DAY_MAX = 8, HOURS_RE = /^\d{1,2}:\d{2}-\d{1,2}:\d{2}$/;
const ROAD_COLOR = { east: "var(--road-east)", north: "var(--road-north)", west: "var(--road-west)", south: "var(--road-south)" };
state.day = structuredClone(DAY_DEFAULT); state.dayRuns = 30; state.dayStep = 1; state.dayId = null;
const total = (p, roads = dayRoads()) => roads.reduce((s, a) => s + (+p.rates[a] || 0), 0);
const RATE_MAX = 1500, MAX_PERIOD_HOURS = 16;
const dayName = (p, i) => p.label.trim() || `Part ${i + 1}`;
function clockMinutes(s) {
  const m = /^(\d{1,2}):(\d{2})$/.exec(s.trim()); if (!m) return null;
  const h = +m[1], mi = +m[2];
  return mi <= 59 && h <= 24 && (h < 24 || mi === 0) ? h * 60 + mi : null;
}
/* same rule as the server: two real times of day, not equal, at most 16 hours (or the whole day); may cross midnight */
function hoursProblem(text) {
  const bits = text.trim().split("-"); if (bits.length !== 2) return true;
  const a = clockMinutes(bits[0]), b = clockMinutes(bits[1]); if (a === null || b === null || a === b) return true;
  const span = ((b - a) % 1440 + 1440) % 1440 || 1440;
  return !(span <= MAX_PERIOD_HOURS * 60 || (a === 0 && b === 1440));
}
function fieldProblem(input) {
  const tr = input.closest("tr"), i = +tr.dataset.i, p = state.day[i];
  if (input.dataset.f === "hours") {
    return p.hours.trim() && hoursProblem(p.hours)
      ? `"${dayName(p, i)}": the hours "${p.hours.trim()}" are not usable. Write two times of the day like 07:00-10:00 (up to ${MAX_PERIOD_HOURS} hours long, or across midnight like 22:00-06:00), or leave them empty.` : "";
  }
  if (input.dataset.r) {
    const raw = String(input.value).trim();
    return /^\d+$/.test(raw) && +raw <= RATE_MAX ? ""
      : `"${dayName(p, i)}": ${cap(input.dataset.r)} must be a whole number of vehicles per hour from 0 to ${RATE_MAX.toLocaleString("en-US")} (type 0 if no vehicles use that road).`;
  }
  return "";
}
const fmt = (n) => Math.round(n).toLocaleString("en-US");
const showErr = (id, msg) => { const e = $("#" + id); e.hidden = !msg; e.textContent = msg ? "⚠ " + msg : ""; };

function initDay() {
  if (!$("#dayrunning").hidden || !$("#dayresult").hidden) return;      // a run or its results are on screen: leave them
  $("#dayform").hidden = false; renderDayJunction(); renderDayRows(); paneTo(state.dayStep); loadSavedPlans();
}
function paneTo(n) {
  state.dayStep = n;
  $$("#dayform .pane").forEach((p) => { p.hidden = +p.dataset.pane !== n; });
  $$("#daystepper li").forEach((li) => {
    const k = +li.dataset.s; li.classList.toggle("done", k < n);
    if (k === n) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
  });
  if (n === 3) renderReview();
  showSaved();
  window.scrollTo({ top: 0 });
}
function renderRound() {
  const phases = phaseList(), g = phases.map((p) => +state.t.green[p.key] || 0), p = planText();
  $("#roundbar").innerHTML = phases.map((ph, i) => `<i style="flex:${g[i]};background:${ROAD_COLOR[ph.key] || "var(--data-current)"}" title="${ph.label}: ${g[i]} s"><span>${g[i] >= 18 ? ph.label[0] + " " + g[i] + "s" : ""}</span></i><i class="yellow" style="flex:${YELLOW}" title="yellow ${YELLOW} s"></i>`).join("");
  $("#roundsecs").textContent = p.cycle + " s"; $("#redsecs").textContent = p.reds;
}
function renderDayJunction() {
  const jn = junctionOf(state.t.phases), info = JUNCTIONS[jn];
  $$("#junctionshape button").forEach((b) => { b.classList.toggle("on", b.dataset.v === jn); });
  $("#daylayout").innerHTML = info.layouts.map(([v, label]) => `<button data-v="${v}">${label}</button>`).join("");
  $$("#daylayout button").forEach((b) => b.classList.toggle("on", b.dataset.v === state.t.phases));
  const hints = {
    one_road_at_a_time: "Each road gets its own green in turn (east, north, west, south) while the other three wait. This is the usual arrangement at a Kathmandu junction.",
    pairs: "North and south get green together, then east and west get green together.",
    t_one_road_at_a_time: "Each road gets its own green in turn (east, west, south) while the other two wait.",
    t_major_together: "East and west (the through road) get green together, then the south side road gets its own green.",
  };
  $("#daylayouthint").textContent = hints[state.t.phases];
  const tpl = $("#importTraffic a[download]"); if (tpl) tpl.href = jn === "three_way" ? "/api/templates/traffic_t.csv" : "/api/templates/traffic.csv";
  $("#junctionhint").textContent = jn === "three_way" ? "A T junction: a through road (east and west) with one side road joining it from the south. The tuning of the smart timing was done on a four-way junction, so treat its advice here as a first estimate." : "";
  $("#daygreens").innerHTML = phaseList().map((p) => `<label>${p.label}<input type="number" inputmode="numeric" min="5" max="180" step="1" data-k="${p.key}" value="${state.t.green[p.key]}" aria-describedby="greenerr"></label>`).join("");
  $$("#daygreens input").forEach((i) => i.addEventListener("input", () => {
    const v = +i.value, ok = Number.isInteger(v) && v >= 5 && v <= 180;
    i.setAttribute("aria-invalid", ok ? "false" : "true");
    if (ok) { state.t.green[i.dataset.k] = v; renderRound(); store.set({ t: state.t }); if ($$("#daygreens input").every((x) => x.getAttribute("aria-invalid") !== "true")) showErr("greenerr", ""); }
  }));
  $$("#daygreens input").forEach((i) => i.addEventListener("blur", () => {
    if (i.getAttribute("aria-invalid") === "true") showErr("greenerr", "Each green must be a whole number of seconds from 5 to 180. The round shown above still uses the last good value.");
  }));
  renderRound();
}
function validateJunction() {
  const bad = $$("#daygreens input").filter((i) => i.getAttribute("aria-invalid") === "true" || !(Number.isInteger(+i.value) && +i.value >= 5 && +i.value <= 180));
  bad.forEach((i) => i.setAttribute("aria-invalid", "true"));
  showErr("greenerr", bad.length ? "Each green must be a whole number of seconds from 5 to 180." : "");
  return !bad.length;
}
function renderDayRows() {
  const body = $("#daytable tbody"); body.innerHTML = "";
  const roads = dayRoads();
  $("#daytable thead tr").innerHTML = `<th scope="col">Part of the day</th><th scope="col">Hours <small>(optional)</small></th>${roads.map((a) => `<th scope="col">${cap(a)}</th>`).join("")}<th scope="col">All roads</th><th scope="col"><span class="sr">Remove</span></th>`;
  const top = Math.max(...state.day.map((p) => total(p)), 100);
  state.day.forEach((p, i) => {
    const tr = el("tr");
    tr.innerHTML = `<td><input data-i="${i}" data-f="label" aria-label="Name of this part of the day" maxlength="40"></td><td><input data-i="${i}" data-f="hours" aria-label="Hours, for example 07:00-10:00" placeholder="07:00-10:00" maxlength="11"></td>` +
      roads.map((a) => `<td><input type="number" inputmode="numeric" min="0" max="1500" step="10" placeholder="0" data-i="${i}" data-r="${a}" aria-label="${cap(a)} vehicles per hour"></td>`).join("") +
      `<td><div class="total"><b></b><span><i></i></span></div></td><td><button class="ghost icon" data-del="${i}" aria-label="Remove this part of the day" ${state.day.length <= 2 ? "disabled" : ""}>×</button></td>`;
    $('[data-f="label"]', tr).value = p.label; $('[data-f="hours"]', tr).value = p.hours;
    roads.forEach((a) => { $(`[data-r="${a}"]`, tr).value = p.rates[a]; });
    tr.dataset.i = i; body.append(tr);
  });
  refreshTotals(); $("#dayAdd").disabled = state.day.length >= DAY_MAX; dayEstimate();
}
function refreshTotals() {
  const top = Math.max(...state.day.map((p) => total(p)), 100);
  $$("#daytable tbody tr").forEach((tr) => { const t = total(state.day[+tr.dataset.i]); $(".total b", tr).textContent = fmt(t); $(".total i", tr).style.width = Math.max(2, 100 * t / top) + "%"; });
}
function validateTraffic() {
  const problems = [];
  $$("#daytable tbody tr").forEach((tr) => {
    const p = state.day[+tr.dataset.i], before = problems.length;
    $$("input[data-r], input[data-f=hours]", tr).forEach((inp) => { const msg = fieldProblem(inp); inp.setAttribute("aria-invalid", msg ? "true" : "false"); if (msg) problems.push(msg); });
    if (problems.length === before && total(p) <= 0) { problems.push(`"${dayName(p, +tr.dataset.i)}" has no vehicles. Enter at least one road.`); $$("input[data-r]", tr).forEach((x) => x.setAttribute("aria-invalid", "true")); }
  });
  showErr("trafficerr", problems.length ? problems[0] + (problems.length > 1 ? ` (${problems.length - 1} more to fix.)` : "") : "");
  const bad = $('#daytable [aria-invalid="true"]'); if (bad) bad.focus();
  return !problems.length;
}
const isExample = () => JSON.stringify(state.day.map((d) => [d.label, d.hours, dayRoads().map((a) => +d.rates[a])])) === JSON.stringify(DAY_DEFAULT.map((d) => [d.label, d.hours, dayRoads().map((a) => d.rates[a])]));
function renderReview() {
  const p = planText(), phases = phaseList();
  let note = $("#examplenote"); if (!note) { note = el("p", { id: "examplenote", className: "note-warn" }); $("#sumtraffic").parentElement.append(note); }
  note.hidden = !isExample(); note.textContent = "These are the example numbers that came with the form. Go back and replace them with counts from your junction, or the advice is for a made-up junction.";
  $("#sumjunction").innerHTML = `<dt>Junction</dt><dd>${JUNCTIONS[junctionOf(state.t.phases)].label}</dd><dt>Lights</dt><dd>${(JUNCTIONS[junctionOf(state.t.phases)].layouts.find((l) => l[0] === state.t.phases) || [0, ""])[1]}</dd><dt>Green now</dt><dd>${phases.map((x) => `${x.label} ${state.t.green[x.key]} s`).join(", ")}</dd><dt>Full round</dt><dd>${p.cycle} s</dd><dt>Wait on red</dt><dd>${p.reds}</dd>`;
  $("#sumtraffic").innerHTML = state.day.map(() => "<dt></dt><dd></dd>").join("");
  $$("#sumtraffic dt").forEach((d, i) => { d.textContent = state.day[i].label || `Part ${i + 1}`; });
  $$("#sumtraffic dd").forEach((d, i) => { d.textContent = `${fmt(total(state.day[i]))} vehicles per hour` + (state.day[i].hours ? `, ${state.day[i].hours}` : ""); });
  dayEstimate();
}
function dayEstimate() {
  const n = state.day.length, min = Math.max(1, Math.round((10 + (state.dayRuns * 3 + 6 * 4) * 1.7 * Math.ceil(n / 5)) / 60));
  $("#daytime").textContent = `About ${min} minute${min > 1 ? "s" : ""} for ${n} parts of the day. Each option is tested many times on different random traffic, so the answer is not down to luck. You can leave the page open.`;
}
function bindDay() {
  { const card = $("#daytable").closest(".card"), head = card.querySelector(".card-head") || card.firstElementChild;
    head.insertAdjacentElement("afterend", importPanel({ id: "importTraffic", endpoint: "/api/import/traffic", template: "/api/templates/traffic.csv", what: "traffic", layout: () => state.t.phases,
      onData: (a) => { state.day = a.periods.map((p) => ({ label: p.label, hours: p.hours, rates: p.rates })); renderDayRows(); return `Filled in ${state.day.length} parts of the day. Check the numbers in the table.`; } })); }
  $("#daylayout").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; state.t.phases = b.dataset.v; renderDayJunction(); store.set({ t: state.t }); });
  $("#junctionshape").addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b || b.dataset.v === junctionOf(state.t.phases)) return;
    state.t.phases = JUNCTIONS[b.dataset.v].layouts[0][0];
    renderDayJunction(); renderDayRows(); renderRound(); store.set({ t: state.t });
  });
  $("#daytable").addEventListener("input", (e) => {
    const t = e.target, p = state.day[+t.dataset.i]; if (!p) return;
    if (t.dataset.f) p[t.dataset.f] = t.value; else if (t.dataset.r) p.rates[t.dataset.r] = t.value;
    t.setAttribute("aria-invalid", "false"); refreshTotals();
  });
  /* check a box when you leave it, and say so right there */
  $("#daytable").addEventListener("focusout", (e) => {
    const t = e.target; if (!t.dataset || !(t.dataset.f === "hours" || t.dataset.r) || !state.day[+t.dataset.i]) return;
    const msg = fieldProblem(t); t.setAttribute("aria-invalid", msg ? "true" : "false");
    if (msg) { showErr("trafficerr", msg); state.errFor = t; } else if (state.errFor === t) { showErr("trafficerr", ""); state.errFor = null; }
  });
  $("#daytable").addEventListener("click", (e) => { const b = e.target.closest("[data-del]"); if (b && state.day.length > 2) { state.day.splice(+b.dataset.del, 1); renderDayRows(); } });
  const blank = (n) => ({ label: `Part ${n}`, hours: "", rates: { east: "", north: "", west: "", south: "" } });
  $("#dayAdd").addEventListener("click", () => { state.day.push(blank(state.day.length + 1)); renderDayRows(); });
  $("#dayDefault").addEventListener("click", () => { state.day = structuredClone(DAY_DEFAULT); renderDayRows(); });
  $("#dayClear").addEventListener("click", () => { state.day = [blank(1), blank(2)]; renderDayRows(); });
  $("#dayruns").addEventListener("change", (e) => { state.dayRuns = +e.target.value; dayEstimate(); });
  $("#daystepper").addEventListener("click", (e) => { const li = e.target.closest("li.done"); if (li) paneTo(+li.dataset.s); });
  $$("#dayform [data-next]").forEach((b) => b.addEventListener("click", () => { if (state.dayStep === 1 && !validateJunction()) return; if (state.dayStep === 2 && !validateTraffic()) return; paneTo(state.dayStep + 1); }));
  $("#savedmore").addEventListener("click", (e) => { $$("#savedlist li[hidden]").forEach((li) => { li.hidden = false; }); e.target.hidden = true; });
  $("#savedlist").addEventListener("click", (e) => { const b = e.target.closest("[data-open]"); if (b) openPlan(b.dataset.open); });
  $$("#dayform [data-back]").forEach((b) => b.addEventListener("click", () => paneTo(state.dayStep - 1)));
  $("#startDay").addEventListener("click", startDay);
}
/* the plan's id lives in the address (#plan=...), so a refresh or a bookmark brings the same plan back */
const planHash = (id) => history.replaceState(null, "", id ? "#plan=" + id : location.pathname + location.search);
async function startDay() {
  showErr("dayerr", ""); $("#dayresult").hidden = true;
  let run;
  try {
    run = await api("/api/day", { body: { junction_name: $("#junctionName").value, prepared_by: $("#preparedBy").value, periods: state.day.map((p) => ({ ...p, rates: Object.fromEntries(dayRoads().map((a) => [a, +p.rates[a] || 0])) })), phases: state.t.phases, current_green: state.t.green, mix_pct: state.t.mix, turns_pct: state.t.turns, episodes: state.dayRuns } });
  } catch (e) { showErr("dayerr", e.message); toast("Could not start: " + e.message); return; }
  planHash(run.id); watchDay(run.id, true);
}
function watchDay(id, fresh) {
  $("#dayform").hidden = true; $("#dayresult").hidden = true; $("#dayrunning").hidden = false; $("#daybar").style.width = "4%"; $("#daytext").textContent = "Starting…";
  const began = Date.now(), minutes = Math.max(1, Math.round((10 + (state.dayRuns * 3 + 6 * 4) * 1.7 * Math.ceil(state.day.length / 5)) / 60));
  clearInterval(state.dayPoll);
  const tick = async () => {
    let r;
    try { r = await api("/api/day/" + id); }
    catch (e) {
      clearInterval(state.dayPoll); planHash(""); $("#dayrunning").hidden = true; $("#dayform").hidden = false; paneTo(1);
      toast(fresh ? e.message : "That saved plan is no longer available. You can run it again.", 8000); return;
    }
    if (r.state === "running") {
      $("#daybar").style.width = Math.max(4, (r.finished / r.total) * 100) + "%";
      $("#daytext").textContent = `${r.finished} of ${r.total} parts of the day finished · ${Math.round((Date.now() - began) / 1000)} seconds so far. The bar moves each time a part of the day is finished, so it can stay still for a while${fresh ? ` (about ${minutes} minute${minutes > 1 ? "s" : ""} in all, longer if the computer is busy)` : ""}.`;
    } else {
      clearInterval(state.dayPoll); $("#dayrunning").hidden = true;
      if (r.state === "done") { state.dayId = id; renderDay(r); }
      else { planHash(""); $("#dayform").hidden = false; paneTo(3); showErr("dayerr", "Something went wrong. Try again."); toast("Something went wrong: " + (r.message || "unknown error").split("\n").pop(), 9000); }
    }
  };
  state.dayId = id; state.dayPoll = setInterval(tick, 2000); tick();
}
/* saved plans: the ones already run, newest first */
async function loadSavedPlans() {
  let list = [];
  try { list = (await api("/api/days")).plans; } catch (_) { /* the list is a convenience; the form still works without it */ }
  state.savedCount = list.length; showSaved();
  $("#savedlist").innerHTML = "";
  list.forEach((pl, k) => {
    const li = el("li", {}, `<div><b></b><span class="muted"></span><p class="hint"></p></div><button class="ghost" data-open="${pl.id}">Open</button>`);
    $("b", li).textContent = pl.title;
    $(".muted", li).textContent = [pl.created, `${pl.parts} parts of the day`, pl.prepared_by && "by " + pl.prepared_by].filter(Boolean).join(" · ");
    $(".hint", li).textContent = pl.headline;
    $("button", li).setAttribute("aria-label", `Open the saved plan for ${pl.title}`);
    if (pl.approval === "approved") $("b", li).insertAdjacentHTML("afterend", ' <span class="pill good">Approved</span>');
    if (k >= SAVED_SHOWN) li.hidden = true;
    $("#savedlist").append(li);
  });
  const more = $("#savedmore"); more.hidden = list.length <= SAVED_SHOWN; more.textContent = `Show ${list.length - SAVED_SHOWN} older plans`; more.setAttribute("aria-expanded", "false");
}
const SAVED_SHOWN = 5;
/* the list belongs to the first step only, so it never pushes the traffic table down */
function showSaved() { $("#savedplans").hidden = !(state.savedCount && state.dayStep === 1); }
function openPlan(id) { goStep(5); planHash(id); watchDay(id, false); }

const lessText = (v) => (Math.round(v) === 0 ? "no change" : v < 0 ? `${Math.round(-v)}% less` : `${Math.round(v)}% more`);
const pillFor = (v) => `<span class="pill ${Math.round(v) < 0 ? "good" : Math.round(v) > 0 ? "bad" : "flat"}">${lessText(v)}</span>`;
function greenBar(p) {
  const phases = phaseList(state.viewLayout);
  return `<div class="greenbar" aria-hidden="true">${p.retimed.green_seconds.map((v, i) => `<i style="flex:${v};background:${ROAD_COLOR[phases[i].key] || "var(--data-current)"}"><span>${phases[i].label[0]} ${Math.round(v)}</span></i>`).join("")}</div>`;
}
function niceMax(v) { const raw = v * 1.1 / 4, pow = Math.pow(10, Math.floor(Math.log10(raw || 1))), f = raw / pow, step = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * pow; return { step, max: step * 4 }; }
function waitChart(a) {
  const W = 640, H = 280, L = 44, R = 12, T = 12, B = 44, n = a.periods.length;
  const vals = a.periods.map((p) => [p.evidence.current.mean, p.without_detectors.mean, p.with_detectors.mean]);
  const { step, max } = niceMax(Math.max(...vals.flat(), 1)), gw = (W - L - R) / n, bw = Math.min(30, gw / 4.2), gap = 4, y = (v) => T + (H - T - B) * (1 - v / max);
  let o = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Bar chart of average vehicles waiting for each part of the day, under today's timing, the timer change and smart timing. The table below has the same figures.">`;
  for (let k = 0; k <= 4; k++) { const v = step * k; o += `<line class="axis" x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}"/><text class="tick" x="${L - 8}" y="${y(v) + 4}" text-anchor="end">${v % 1 ? v.toFixed(1) : v}</text>`; }
  vals.forEach((g, i) => {
    const x0 = L + i * gw + (gw - (3 * bw + 2 * gap)) / 2;
    g.forEach((v, k) => {
      const x = x0 + k * (bw + gap), h = Math.max(1, y(0) - y(v));
      o += `<rect class="bar-${["current", "timer", "sensors"][k]}" x="${x}" y="${y(v)}" width="${bw}" height="${h}" rx="3"><title>${["Today's timing", "Timer change", "Smart timing"][k]}: ${v.toFixed(1)} vehicles waiting</title></rect>`;
      if (n <= 5) o += `<text class="val" x="${x + bw / 2}" y="${y(v) - 4}" text-anchor="middle">${v < 10 ? v.toFixed(1) : Math.round(v)}</text>`;
    });
    const name = a.periods[i].label.length > 14 ? a.periods[i].label.slice(0, 13) + "…" : a.periods[i].label;
    o += `<text class="cat" x="${L + i * gw + gw / 2}" y="${H - B + 20}" text-anchor="middle">${name.replace(/&/g, "&amp;").replace(/</g, "&lt;")}</text>`;
  });
  return o + "</svg>";
}
function renderDay(r) {
  const a = r.advice, root = $("#dayresult"), s = a.summary; state.viewLayout = a.layout; const phases = phaseList(a.layout);
  const changed = a.periods.filter((p) => p.without_detectors.choice !== "current").length, nd = s.change_without_detectors_pct, wd = s.change_with_detectors_pct;
  const sensorsHelp = wd < nd - 5;
  const rows = a.periods.map((p) => {
    const t = p.without_detectors, d = p.with_detectors, keep = t.choice === "current";
    const timer = keep ? `<span class="cell-title">Keep today's timing</span><small>already fine for this traffic</small>`
      : `<span class="cell-title">Set greens to ${p.retimed.green_seconds.map(Math.round).join(" / ")} s</span><small>a ${p.retimed.cycle_seconds} s round</small>${greenBar(p)}`;
    const sens = d.choice === t.choice ? `<span class="muted">Same as the timer change</span>` : `<span class="cell-title">Smart timing</span> ${pillFor(d.change_pct)}<small>green goes to the road with more vehicles waiting</small>`;
    return `<tr><td><span class="cell-title"></span><small class="hrs"></small></td><td class="n">${fmt(total(p, roadsOf(a.layout)))}</td><td>${timer}</td><td>${keep ? '<span class="pill flat">no change</span>' : pillFor(t.change_pct)}</td><td>${sens}</td></tr>`;
  }).join("");
  const minGreen = a.min_green || 15;
  root.innerHTML = `<div class="page-actions"><button class="ghost" id="editDay">← Change the inputs</button><a class="ghost" href="${r.report_url}" target="_blank" rel="noopener">Open the full report</a></div>
    <div class="card approval" id="approvalbox"></div>
    <div class="tabs" role="tablist" aria-label="Results"><button role="tab" id="t-rec" aria-controls="p-rec" aria-selected="true">Recommendations</button><button role="tab" id="t-imp" aria-controls="p-imp" aria-selected="false" tabindex="-1">Did it work?</button></div>
    <div role="tabpanel" id="p-rec" aria-labelledby="t-rec">
      <p class="result-lead" id="resultlead"></p>
      <div class="tiles">
        <div class="tile"><span class="tile-label">Parts of the day to change</span><span class="tile-value">${changed} of ${a.periods.length}</span><span class="tile-sub">${changed ? "the rest are already fine" : "today's timing is fine everywhere"}</span></div>
        <div class="tile"><span class="tile-label">Less waiting over the day</span><span class="tile-value">${Math.round(-nd)}%</span><span class="tile-sub">by changing the timer only</span></div>
        <div class="tile"><span class="tile-label">With vehicle sensors</span><span class="tile-value">${Math.round(-wd)}%</span><span class="tile-sub">${sensorsHelp ? "smart timing where it clearly helps" : "about the same as the timer change"}</span></div>
      </div>
      <div class="results-grid">
        <div class="card chart-card"><div class="card-head"><h3>Vehicles waiting, by part of the day</h3><div class="legend"><span><i style="background:var(--data-current)"></i>Today's timing</span><span><i style="background:var(--data-timer)"></i>Timer change</span><span><i style="background:var(--data-sensors)"></i>Smart timing</span></div></div>${waitChart(a)}<p class="hint">Average vehicles waiting in the simulation. Lower is better.</p></div>
        <div class="card"><h3>Before you apply it</h3><ul class="checklist">
          <li><span aria-hidden="true">✓</span><span><b>How sure:</b> ${a.confidence}, ${a.episodes} test runs per option.</span></li>
          <li><span aria-hidden="true">✓</span><span><b>Pedestrians:</b> every green is at least ${minGreen} s so people can cross. Crossings themselves are not modelled.</span></li>
          <li><span aria-hidden="true">✓</span><span><b>Order of greens:</b> ${phases.map((p) => p.label).join(" / ")}.</span></li>
          <li><span aria-hidden="true">✓</span><span><b>Check it:</b> have an engineer review it and try it on site, then use “Did it work?” to compare.</span></li></ul></div>
      </div>
      <div class="card table-card"><h3>Recommended timing</h3><div class="table-wrap"><table><thead><tr><th scope="col">Part of the day</th><th scope="col" class="n">Vehicles / hour</th><th scope="col">Change the timer</th><th scope="col">Less waiting</th><th scope="col">With vehicle sensors</th></tr></thead><tbody>${rows}</tbody></table></div></div>
    </div>
    <div role="tabpanel" id="p-imp" aria-labelledby="t-imp" hidden></div>`;
  $("#resultlead").innerHTML = changed === 0 ? "<b>Your current timing is already fine</b> for this traffic in every part of the day."
    : `<b>Change the timing in ${changed} of ${a.periods.length} parts of the day.</b> A new timer alone gives about ${Math.round(-nd)}% less waiting over the day` + (sensorsHelp ? `, and about ${Math.round(-wd)}% with vehicle sensors.` : ".");
  $$("tbody tr", $("#p-rec")).forEach((tr, i) => { $(".cell-title", tr).textContent = a.periods[i].label; $(".hrs", tr).textContent = a.periods[i].hours || ""; });
  $("#editDay").addEventListener("click", () => { planHash(""); loadSavedPlans(); root.hidden = true; $("#dayform").hidden = false; $("#step5 .page-header h1").textContent = "Plan the day"; $("#step5 .page-header p").textContent = "Traffic changes through the day, so one timing is rarely right all day. Answer a few questions and get a recommended timing for each part of the day."; paneTo(3); });
  const tabs = $$('[role=tab]', root), show = (k) => tabs.forEach((t, i) => { const on = i === k; t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1; $("#" + t.getAttribute("aria-controls")).hidden = !on; });
  tabs.forEach((t, i) => { t.addEventListener("click", () => show(i)); t.addEventListener("keydown", (e) => { if (e.key === "ArrowRight" || e.key === "ArrowLeft") { const k = (i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length; show(k); tabs[k].focus(); } }); });
  state.approval = r.approval || null; renderApproval(state.approval);
  renderImpactForm($("#p-imp"), r, a);
  root.hidden = false; window.scrollTo({ top: 0 });
  $("#step5 .page-header h1").textContent = "Your recommendations"; $("#step5 .page-header p").textContent = "Tested on simulated traffic for each part of the day. Use the second tab to check, after you apply it, whether it worked.";
}
function renderImpactForm(panel, r, a) {
  panel.innerHTML = `<p class="hint impact-help">Come back here once the new timing has been running for at least a week. Every few minutes, count the vehicles stopped at a red on all four roads together, at the same hours before and after the change. Take at least 5 counts each time (10 or more is better) for each part of the day you changed, and separate the numbers with commas.</p>
    <div class="card"><div class="card-head"><h3>What did you apply?</h3><div class="seg" id="appliedwhat" role="group" aria-label="What did you apply?"><button data-v="without_detectors" class="on">The timer change only</button><button data-v="with_detectors">Smart timing with sensors</button></div></div>
      <div class="table-wrap"><table class="impact-grid" id="impacttable"><thead><tr><th scope="col">Part of the day</th><th scope="col">Counts before the change</th><th scope="col">Counts after the change</th><th scope="col">Vehicles / hour after <small>(optional)</small></th></tr></thead><tbody></tbody></table></div>
      <div class="actions-row"><button class="cta" id="checkImpact">Check against the prediction</button><span class="field-error" id="impacterr" role="alert"></span></div></div>
    <div id="impactresult" hidden></div>`;
  let applied = "without_detectors";
  const imported = {};                                       // counts read from a spreadsheet, kept when the table is redrawn
  const norm = (s) => String(s).trim().toLowerCase();
  const putImported = () => $$("#impacttable tbody tr[data-label]", panel).forEach((tr) => {
    const c = imported[norm(tr.dataset.label)]; if (!c) return;
    $('[data-l="before"]', tr).value = c.before.join(", "); $('[data-l="after"]', tr).value = c.after.join(", "); $('[data-l="total"]', tr).value = c.vph_after || "";
  });
  $("#impacttable", panel).closest(".card").insertBefore(importPanel({ id: "importCounts", endpoint: "/api/import/counts", template: "/api/templates/counts.csv", what: "counts",
    onData: (a) => {
      Object.keys(imported).forEach((k) => delete imported[k]);
      Object.entries(a.parts).forEach(([k, v]) => { imported[norm(k)] = v; });
      putImported();
      const known = new Set($$("#impacttable tbody tr[data-label]", panel).map((tr) => norm(tr.dataset.label)));
      const skipped = Object.keys(a.parts).filter((k) => !known.has(norm(k)));
      return `Filled in counts for ${Object.keys(a.parts).length - skipped.length} parts of the day.` + (skipped.length ? ` Not used (no such part of the day to check): ${skipped.join(", ")}.` : "");
    } }), $("#impacttable", panel).closest(".table-wrap"));
  const fill = () => {
    const body = $("#impacttable tbody", panel); body.innerHTML = "";
    a.periods.filter((p) => p[applied].choice !== "current").forEach((p) => {
      const tr = el("tr");
      tr.innerHTML = `<td><span class="cell-title"></span><small></small></td><td><input data-l="before" placeholder="14, 11, 16, 9, 13" aria-label="Counts before"></td><td><input data-l="after" placeholder="6, 8, 5, 7, 6" aria-label="Counts after"></td><td><input type="number" min="0" data-l="total" aria-label="Vehicles per hour after"></td>`;
      $(".cell-title", tr).textContent = p.label; $("small", tr).textContent = `predicted ${lessText(p[applied].change_pct)} waiting`; tr.dataset.label = p.label;
      body.append(tr);
    });
    putImported();
    if (!body.children.length) body.innerHTML = `<tr><td colspan="4"><div class="empty"><h3>Nothing to check here</h3><p>The plan says to keep today's timing in every part of the day.</p></div></td></tr>`;
  };
  fill();
  $("#appliedwhat", panel).addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; applied = b.dataset.v; $$("#appliedwhat button", panel).forEach((x) => x.classList.toggle("on", x === b)); fill(); });
  $("#checkImpact", panel).addEventListener("click", async () => {
    const periods = $$("#impacttable tbody tr[data-label]", panel).map((tr) => ({ label: tr.dataset.label, applied, before: $('[data-l="before"]', tr).value, after: $('[data-l="after"]', tr).value, total_vehicles_per_hour_after: +$('[data-l="total"]', tr).value || 0 }));
    $("#impacterr", panel).textContent = "";
    try { renderImpact(panel, await api(`/api/day/${state.dayId}/impact`, { body: { periods } })); }
    catch (e) { $("#impacterr", panel).textContent = "⚠ " + e.message; }
  });
}
function renderImpact(panel, res) {
  const box = $("#impactresult", panel), pill = (o) => `<span class="pill ${["matches"].includes(o) ? "good" : o === "less_than_predicted" ? "warn" : o === "worse" ? "bad" : "flat"}">${res.texts[o]}</span>`;
  const rows = res.periods.map((p) => `<tr><td class="cell-title"></td><td class="n">${p.predicted_change_pct === undefined ? "–" : lessText(p.predicted_change_pct)}</td><td class="n">${p.observed_change_pct === undefined ? "–" : lessText(p.observed_change_pct)}</td><td>${pill(p.outcome)}</td></tr>`).join("");
  box.innerHTML = `<div class="card table-card section"><h3>Did it work?</h3><p class="result-lead" style="padding:0 var(--space-6)"></p><div class="table-wrap"><table><thead><tr><th scope="col">Part of the day</th><th scope="col" class="n">Predicted</th><th scope="col" class="n">Counted</th><th scope="col">What it means</th></tr></thead><tbody>${rows}</tbody></table></div></div>
    <div class="actions-row"><a class="ghost" href="${res.report_url}" target="_blank" rel="noopener">Open the impact report</a></div>`;
  $(".result-lead", box).textContent = res.headline; $$("tbody .cell-title", box).forEach((c, i) => { c.textContent = res.periods[i].label; });
  box.hidden = false;
}

/* ───────────── start ───────────── */
/* ───────────── sign-in, roles, approval ───────────── */
const can = (role) => !!(state.me && state.me.user && (state.me.user.role === role || state.me.user.role === "admin"));
const NAME_RULE = 'pattern="[a-z0-9][a-z0-9._\\-]{2,39}" title="3 to 40 characters: lower-case letters, digits, . _ -"';

/* the sign-in / sign-up page: a whole page, not a pop-up. `mode` is login, signup, setup or password */
function showGate(mode) {
  const f = $("#gateForm"), gate = $("#gate");
  if (!gate.hidden && f.dataset.mode === mode) return;          // a late failed request must not wipe what the person is typing
  if (!gate.hidden && mode === "login" && f.dataset.mode === "signup") return;   // ...nor flip "create account" back to "sign in"
  const field = (n, label, type = "text", extra = "", hint = "") => `<div class="field"><label for="g-${n}">${label}</label><input id="g-${n}" name="${n}" type="${type}" ${extra}>${hint ? `<small class="hint" id="g-${n}-hint">${hint}</small>` : ""}</div>`;
  const pw = (n, label, autocomplete, hint) => field(n, label, "password", `required minlength=10 autocomplete="${autocomplete}"${hint ? ` aria-describedby="g-${n}-hint"` : ""}`, hint);
  const show = `<label class="check showpw"><input type="checkbox" id="g-show"> Show password</label>`;
  const tabs = `<div class="tabs auth-tabs" role="tablist" aria-label="Sign in or create an account">
      <button type="button" role="tab" id="tab-login" aria-selected="${mode === "login"}" data-mode="login">Sign in</button>
      <button type="button" role="tab" id="tab-signup" aria-selected="${mode === "signup"}" data-mode="signup">Create account</button></div>`;
  const must = state.me && state.me.user && state.me.user.must_change;
  const forms = {
    login: { title: "Welcome back", lead: "Sign in to watch the demo.", tabs: true, submit: "Sign in",
      body: field("username", "User name", "text", 'autocomplete="username" required autocapitalize="none" spellcheck="false"') + field("password", "Password", "password", 'autocomplete="current-password" required') + show },
    signup: { title: "Create your account", lead: "It takes a few seconds. You can then watch the demo and train an agent.", tabs: true, submit: "Create account",
      body: field("name", "Full name", "text", 'required maxlength=60 autocomplete="name"') + field("username", "User name", "text", `required autocapitalize="none" spellcheck="false" autocomplete="username" ${NAME_RULE} aria-describedby="g-username-hint"`, "3 to 40 characters: lower-case letters, digits, . _ -")
        + pw("password", "Password", "new-password", "At least 10 characters. Avoid common words and your own name.") + show },
    setup: { title: "Turn on sign-in", lead: "This creates the first account, an admin. After this, everyone signs in or creates an account.", tabs: false, submit: "Create admin account",
      body: field("name", "Your full name", "text", "required maxlength=60") + field("username", "User name", "text", `required autocapitalize="none" autocomplete="username" ${NAME_RULE} aria-describedby="g-username-hint"`, "3 to 40 characters: lower-case letters, digits, . _ -") + pw("password", "Password", "new-password", "At least 10 characters.") + show },
    password: { title: must ? "Choose your own password" : "Change your password", lead: must ? "An admin set a temporary password. Choose one only you know." : "", tabs: false, submit: "Save password",
      body: field("old", "Current password", "password", 'required autocomplete="current-password"') + pw("new", "New password", "new-password", "At least 10 characters.") + show },
  }[mode];
  f.innerHTML = `${forms.tabs ? tabs : ""}<h2 id="gateTitle">${forms.title}</h2>${forms.lead ? `<p class="auth-lead">${forms.lead}</p>` : ""}
    <div class="auth-fields">${forms.body}</div>
    <p class="field-error" role="alert" hidden></p>
    <button class="cta wide" type="submit">${forms.submit}</button>
    ${mode === "password" && !must ? '<button class="ghost wide" type="button" id="gateCancel">Cancel</button>' : ""}`;
  f.dataset.mode = mode; gate.hidden = false; document.body.classList.add("gated");
  const first = $("input", f); if (first) first.focus();
  const sh = $("#g-show"); if (sh) sh.addEventListener("change", () => $$("input[type=password], input[data-pw]", f).forEach((i) => { i.type = sh.checked ? "text" : "password"; i.dataset.pw = "1"; }));
  const cancel = $("#gateCancel"); if (cancel) cancel.onclick = () => { gate.hidden = true; document.body.classList.remove("gated"); };
  $$("[data-mode]", f).forEach((b) => b.addEventListener("click", () => { f.dataset.mode = ""; showGate(b.dataset.mode); }));
}
$("#gateForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = e.currentTarget, err = $(".field-error", f), mode = f.dataset.mode;
  err.hidden = true;
  if (!f.checkValidity()) {
    const bad = $("input:invalid", f); err.hidden = false;
    err.textContent = "⚠ " + (bad && bad.validity.patternMismatch ? "The user name must be 3 to 40 characters: lower-case letters, digits, . _ -" : bad && bad.validity.tooShort ? "The password must be at least 10 characters." : "Please fill in every field."); if (bad) bad.focus(); return;
  }
  const v = Object.fromEntries(new FormData(f)), btn = $("button[type=submit]", f); btn.disabled = true;
  try {
    if (mode === "login") await api("/api/auth/login", { body: v });
    else if (mode === "signup") await api("/api/auth/signup", { body: v });
    else if (mode === "setup") await api("/api/auth/setup", { body: v });
    else await api("/api/auth/password", { body: v });
    if (mode !== "password") { location.hash = ""; location.reload(); return; }       // start afresh now that the person is known
    $("#gate").hidden = true; document.body.classList.remove("gated"); await loadMe();
  } catch (x) { err.hidden = false; err.textContent = "⚠ " + x.message; btn.disabled = false; }
});
async function loadMe() {
  try { state.me = await api("/api/auth/me"); } catch (_) { return; }
  const { enabled, user } = state.me;
  $("#account").hidden = !user; $("#opennote").hidden = enabled;
  const admin = !!user && user.role === "admin";
  document.body.classList.toggle("is-admin", admin);
  if (user) { $("#whoName").textContent = user.name; $("#whoRole").textContent = user.role; }
  if ($("#approvalbox")) renderApproval(state.approval);
  if (enabled && !user) showGate("login"); else if (user && user.must_change) { $("#gateForm").dataset.mode = ""; showGate("password"); }
}
$("#signOut").addEventListener("click", async () => { try { await api("/api/auth/logout", { method: "POST" }); } catch (_) {} location.hash = ""; location.reload(); });
$("#turnOn").addEventListener("click", () => showGate("setup"));

/* ───────────── admin: people and roles ───────────── */
const ACTION_TEXT = { login: "signed in", logout: "signed out", login_failed: "wrong password", login_blocked: "sign-in blocked", locked: "locked after wrong passwords", user_added: "account created", role_changed: "role changed",
  user_disabled: "switched off", user_enabled: "switched on", password_reset: "password reset", password_changed: "changed own password", plan_approved: "approved a plan", approval_withdrawn: "withdrew approval", refused: "refused" };
const admin = { users: [], activity: [], query: "" };
function renderAdmin() {
  const users = admin.users, active = users.filter((u) => !u.disabled).length;
  const todays = new Set(admin.activity.filter((a) => a.action === "login" && a.at.startsWith(new Date().toLocaleDateString("sv-SE"))).map((a) => a.who)).size;
  $("#adminstats").innerHTML = [["People", users.length, "accounts in total"], ["Admins", users.filter((u) => u.role === "admin").length, "can manage roles"], ["Switched off", users.length - active, "cannot sign in"], ["Signed in today", todays, "different people"]]
    .map(([l, v, s]) => `<div class="tile"><span class="tile-label">${l}</span><span class="tile-value">${v}</span><span class="tile-sub">${s}</span></div>`).join("");
  const last = {}; admin.activity.forEach((a) => { if (a.action === "login" && !last[a.who]) last[a.who] = a.at; });
  const q = admin.query.trim().toLowerCase(), shown = users.filter((u) => !q || u.username.includes(q) || u.name.toLowerCase().includes(q));
  const body = $("#usertable tbody"); body.innerHTML = "";
  shown.forEach((u) => {
    const tr = el("tr", {}, `<td><span class="cell-title"></span><small class="hrs"></small></td><td><select aria-label="Role"><option value="user">user</option><option value="admin">admin</option></select></td><td></td><td class="muted"></td><td><div class="row-actions"><button class="ghost" data-act="toggle"></button><button class="ghost" data-act="reset">Reset password</button></div></td>`);
    $(".cell-title", tr).textContent = u.name; $(".hrs", tr).textContent = "@" + u.username;
    const sel = $("select", tr); sel.value = u.role; sel.setAttribute("aria-label", `Role for ${u.username}`);
    $$("td", tr)[2].innerHTML = `<span class="pill ${u.disabled ? "bad" : "good"}">${u.disabled ? "Switched off" : "Active"}</span>`;
    $$("td", tr)[3].textContent = last[u.username] || "Never";
    $("[data-act=toggle]", tr).textContent = u.disabled ? "Switch on" : "Switch off";
    const confirmRow = (html, onYes) => {
      const old = tr.nextElementSibling; if (old && old.classList.contains("inline-row")) old.remove();
      const row = el("tr", { className: "inline-row" }, `<td colspan="5"><form class="inline-form">${html}<button class="cta" type="submit">Confirm</button><button class="ghost" type="button" data-cancel>Cancel</button><span class="field-error" role="alert" hidden></span></form></td>`);
      tr.after(row); const input = $("input", row); (input || $("button", row)).focus();
      $("[data-cancel]", row).onclick = () => { row.remove(); sel.value = u.role; };
      $("form", row).onsubmit = async (e) => { e.preventDefault(); try { await onYes($("input", row) && $("input", row).value); toast("Saved."); await loadAdmin(); } catch (x) { const m = $(".field-error", row); m.hidden = false; m.textContent = "⚠ " + x.message; } };
    };
    sel.addEventListener("change", () => {
      const to = sel.value;
      confirmRow(`<p>${to === "admin" ? `Make <b></b> an admin? An admin can see everyone and change roles.` : `Make <b></b> a regular user? They lose access to this page.`}</p>`, () => api(`/api/admin/users/${u.username}/role`, { body: { role: to } }));
      $("b", tr.nextElementSibling).textContent = u.name;
    });
    $("[data-act=toggle]", tr).addEventListener("click", () => confirmRow(`<p>${u.disabled ? "Switch" : "Switch off"} <b></b>${u.disabled ? " back on?" : "? They are signed out and cannot sign in until you switch them on."}</p>`, () => api(`/api/admin/users/${u.username}/disabled`, { body: { disabled: !u.disabled } })));
    $("[data-act=toggle]", tr).addEventListener("click", () => { $("b", tr.nextElementSibling).textContent = u.name; });
    $("[data-act=reset]", tr).addEventListener("click", () => {
      confirmRow(`<label>Temporary password for <b></b><input type="password" required minlength="10" autocomplete="new-password"></label><small class="hint">At least 10 characters. They must choose their own at the next sign-in.</small>`, (pw) => api(`/api/admin/users/${u.username}/password`, { body: { password: pw } }));
      $("b", tr.nextElementSibling).textContent = u.name;
    });
    body.append(tr);
  });
  $("#usercount").textContent = shown.length ? `Showing ${shown.length} of ${users.length} people.` : "No one matches that search.";
  const act = $("#activitytable tbody"); act.innerHTML = "";
  admin.activity.forEach((a) => { const tr = el("tr", {}, "<td></td><td></td><td></td><td></td>"); const c = tr.querySelectorAll("td"); c[0].textContent = a.at; c[1].textContent = a.who; c[2].textContent = ACTION_TEXT[a.action] || a.action.replace(/_/g, " "); c[3].textContent = [a.target !== a.who ? a.target : "", a.note, a.role].filter(Boolean).join(" · "); act.append(tr); });
}
async function loadAdmin() {
  const [{ users }, { activity }] = await Promise.all([api("/api/admin/users"), api("/api/admin/activity")]);
  admin.users = users; admin.activity = activity; renderAdmin();
}
$("#usersearch").addEventListener("input", (e) => { admin.query = e.target.value; renderAdmin(); });
$$('[role=tab][data-tab]').forEach((b) => b.addEventListener("click", () => {
  $$('[role=tab][data-tab]').forEach((x) => { const on = x === b; x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1; $("#panel-" + x.dataset.tab).hidden = !on; });
}));
$('.tabs[aria-label="Admin sections"]').addEventListener("keydown", (e) => {
  if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
  const tabs = $$('[role=tab][data-tab]'), i = tabs.findIndex((x) => x.getAttribute("aria-selected") === "true"), n = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length]; n.click(); n.focus();
});

/* approval of a finished plan: shown to everyone, given or withdrawn by an engineer or admin */
function renderApproval(ap) {
  const box = $("#approvalbox"); if (!box) return;
  const signed = state.me && state.me.enabled;
  const approved = ap && ap.status === "approved";
  let html = approved ? `<p><span class="pill good">Approved</span> by <b></b> (${ap.role}) on ${ap.at}.${ap.note ? " Note: <i></i>" : ""}</p>`
    : ap ? `<p><span class="pill warn">Approval withdrawn</span> by <b></b> on ${ap.at}.</p>` : `<p><span class="pill flat">Not approved yet</span> <span class="hint">An engineer approves a plan once they have reviewed it.</span></p>`;
  if (!signed && !ap) html = `<p><span class="pill flat">Not approved yet</span> <span class="hint">Turn on sign-in so that an engineer can approve this plan under their own name.</span></p>`;
  box.innerHTML = html + (can("admin") ? `<div class="actions-row"><label class="grow">Note (optional)<input id="approvalNote" maxlength="300"></label><button class="cta" id="approveBtn">${approved ? "Approve again" : "Approve this plan"}</button>${approved ? '<button class="ghost" id="withdrawBtn">Withdraw approval</button>' : ""}</div>` : "");
  if (ap && $("b", box)) { $("b", box).textContent = ap.name; const i = $("i", box); if (i) i.textContent = ap.note; }
  const send = async (what) => { try { const r = await api(`/api/day/${state.dayId}/${what}`, { body: { note: $("#approvalNote").value } }); renderApproval(r.approval); } catch (x) { toast(x.message); } };
  const a = $("#approveBtn"); if (a) a.addEventListener("click", () => send("approve"));
  const w = $("#withdrawBtn"); if (w) w.addEventListener("click", () => send("withdraw"));
}

bindDay();
bindTraffic(); bindCompare(); bindEval(); bindTrain(); buildTrio();
loadAgents().catch((e) => toast("Could not load the agents: " + e.message));
goStep(0);
const openFromAddress = () => { const m = /^#plan=([a-f0-9]{6,32})$/.exec(location.hash); if (m && m[1] !== state.dayId) openPlan(m[1]); };
openFromAddress();
window.addEventListener("hashchange", openFromAddress);        // a plan link pasted into a tab that is already open


/* ───────────── accessibility helpers ───────────── */
function syncA11y() {
  $$(".seg > button").forEach((b) => b.setAttribute("aria-pressed", b.classList.contains("on") ? "true" : "false"));
  $$(".bar").forEach((bar) => {
    const i = $("i", bar); if (!i) return;
    bar.setAttribute("role", "progressbar"); bar.setAttribute("aria-valuemin", "0"); bar.setAttribute("aria-valuemax", "100");
    bar.setAttribute("aria-valuenow", String(Math.round(parseFloat(i.style.width) || 0)));
    const owner = bar.closest(".card, #dayrunning"); const h = owner && $("h3", owner);
    if (!bar.getAttribute("aria-label")) bar.setAttribute("aria-label", h ? h.textContent : "Progress");
  });
  ["daytext", "evaltext", "trtext", "watchtext"].forEach((id) => { const e = document.getElementById(id); if (e) { e.setAttribute("aria-live", "polite"); e.setAttribute("role", "status"); } });
  /* a table that scrolls sideways on a phone must be reachable and scrollable from the keyboard */
  $$(".table-wrap").forEach((w) => { if (w.hasAttribute("tabindex")) return; const owner = w.closest(".card"); const h = owner && $("h3", owner);
    w.setAttribute("tabindex", "0"); w.setAttribute("role", "region"); w.setAttribute("aria-label", (h ? h.textContent : "Table") + " (scrolls sideways)"); });
  $$("#substeps button[disabled]").forEach((b) => { b.title = "Finish the earlier step first"; });
  /* screens whose only headings are h1 then h3: read the h3 as a second-level heading */
  $$(".step").forEach((s) => { if (!$("h2", s)) $$("h3", s).forEach((h) => h.setAttribute("aria-level", "2")); });
}
new MutationObserver(syncA11y).observe(document.body, { subtree: true, childList: true, attributes: true, attributeFilter: ["class", "style", "disabled"] });
syncA11y();
loadMe();
