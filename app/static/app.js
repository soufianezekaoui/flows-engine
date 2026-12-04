"use strict";
// Sécurité : données insérées via textContent / attributs SVG uniquement (jamais innerHTML).
const $ = (id) => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";
const decisions = new Map();
const st = { cls: "all", q: "", rule: "", inv: "" };
let findings = [];

const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
const cls = (f) => f.status === "PASS" ? "pass" : f.status === "NOT_CHECKED" ? "nc" : f.status === "REVIEW" ? "warn" : f.severity === "HIGH" ? "crit" : "warn";
const invKey = (f) => [f.invoice_id, f.legal_entity, f.supplier_id].join(" · ");
const COLORS = { pass: "#2ecc71", warn: "#f39c12", crit: "#e74c3c", nc: "#8795a1" };
const LABELS = { pass: "Conformes", warn: "Avertissements", crit: "Critiques", nc: "Non contrôlés" };
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const setMsg = (t) => { $("msg").textContent = t || ""; };

function count(node, target, suffix = "") {
  if (reduce || target === 0) { node.textContent = target + suffix; return; }
  const t0 = performance.now();
  const tick = (t) => { const p = Math.min((t - t0) / 700, 1); node.textContent = Math.round(target * p) + suffix; if (p < 1) requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
}

function tally(list) { const c = { pass: 0, warn: 0, crit: 0, nc: 0 }; list.forEach((f) => c[cls(f)]++); return c; }

function renderKpis() {
  const c = tally(findings), n = findings.length;
  count($("k-pass"), n ? Math.round((c.pass / n) * 100) : 0, " %");
  $("s-pass").textContent = c.pass + " sur " + n + " contrôles";
  count($("k-crit"), c.crit); count($("k-warn"), c.warn); count($("k-nc"), c.nc);
  renderDonut(c, n);
}

function renderDonut(c, n) {
  const box = $("donut"); box.replaceChildren();
  const svg = document.createElementNS(NS, "svg"); svg.setAttribute("viewBox", "0 0 160 160");
  const R = 60, C = 2 * Math.PI * R; let off = 0;
  const ring = (color, len, o) => {
    const k = document.createElementNS(NS, "circle");

    for (const [a, v] of Object.entries({ cx: 80, cy: 80, r: R, fill: "none", stroke: color, "stroke-width": 18, "stroke-dasharray": len + " " + (C - len), "stroke-dashoffset": -o })) k.setAttribute(a, v);
    svg.append(k);
  };
  ring("#dde3e8", C, 0);

  if (n) for (const k of ["pass", "warn", "crit", "nc"]) { const len = (c[k] / n) * C; if (len) { ring(COLORS[k], len, off); off += len; } }
  const t = document.createElementNS(NS, "text"); t.setAttribute("x", 80); t.setAttribute("y", 90); t.setAttribute("text-anchor", "middle");
  t.textContent = n ? Math.round((c.pass / n) * 100) + "%" : "–"; svg.append(t); box.append(svg);
  const lg = $("legend"); lg.replaceChildren();

  for (const k of ["pass", "warn", "crit", "nc"]) { const li = el("li"); const i = el("i"); i.style.background = COLORS[k]; li.append(i, LABELS[k], el("b", null, c[k])); lg.append(li); }
}

function renderRules() {
  const box = $("rules"); box.replaceChildren();
  const g = {}; findings.forEach((f) => { (g[f.rule_id] ||= []).push(f); });

  for (const [rule, list] of Object.entries(g).sort()) {
    const c = tally(list), b = el("button", "row" + (st.rule === rule ? " sel" : "")); b.type = "button";
    const track = el("span", "track");

    for (const k of ["pass", "warn", "crit", "nc"]) { if (!c[k]) continue; const s = el("span", "seg-" + k); s.style.width = (c[k] / list.length) * 100 + "%"; s.title = LABELS[k] + " : " + c[k]; track.append(s); }
    b.append(el("span", null, rule), track, el("b", null, list.length));
    b.onclick = () => { st.rule = st.rule === rule ? "" : rule; renderRules(); renderRows(); };
    box.append(b);
  }
}

function renderRisk() {
  const box = $("risk"); box.replaceChildren();
  const g = {}; findings.forEach((f) => { const k = cls(f); if (k === "pass") return; const e = (g[invKey(f)] ||= { crit: 0, other: 0 }); k === "crit" ? e.crit++ : e.other++; });
  const top = Object.entries(g).sort((a, b) => (b[1].crit * 3 + b[1].other) - (a[1].crit * 3 + a[1].other)).slice(0, 6);

  if (!top.length) { box.append(el("p", "hint", "Aucune facture à risque.")); return; }

  for (const [k, e] of top) {
    const b = el("button", "rk" + (st.inv === k ? " sel" : "")); b.type = "button";
    const tags = el("span"); if (e.crit) tags.append(el("span", "bd b-crit", e.crit + " crit.")); if (e.other) tags.append(" ", el("span", "bd b-warn", e.other + " autre"));
    b.append(el("span", null, k), tags);
    b.onclick = () => { st.inv = st.inv === k ? "" : k; renderRisk(); renderRows(); };
    box.append(b);
  }
}

function decisionCell(f) {
  const td = el("td"); if (f.status === "PASS") return td;
  const key = [invKey(f), f.erp, f.rule_id].join("|");
  const draw = () => {
    td.replaceChildren(); const d = decisions.get(key);

    if (d) { td.append(el("span", "dec " + (d === "Validée" ? "v" : "r"), d)); return; }
    const v = el("button", "btn sm valid", "Valider la transaction"), r = el("button", "btn sm reject", "Rejeter et bloquer");
    v.type = r.type = "button"; v.onclick = () => { decisions.set(key, "Validée"); draw(); }; r.onclick = () => { decisions.set(key, "Rejetée"); draw(); };
    td.append(v, " ", r);
  }; draw(); return td;
}

function renderRows() {
  const q = st.q.trim().toLowerCase();
  const list = findings.filter((f) => (st.cls === "all" || cls(f) === st.cls) && (!st.rule || f.rule_id === st.rule) && (!st.inv || invKey(f) === st.inv)
    && (!q || [f.invoice_id, f.rule_id, f.message, f.erp, f.supplier_id].join(" ").toLowerCase().includes(q)));
  $("count").textContent = list.length;
  document.querySelectorAll(".chip[data-cls]").forEach((b) => b.classList.toggle("on", b.dataset.cls === st.cls));
  document.querySelectorAll(".kpi").forEach((b) => b.classList.toggle("sel", b.dataset.cls === st.cls));
  const tags = $("chips"); tags.replaceChildren();

  for (const [k, v] of [["rule", st.rule], ["inv", st.inv]]) if (v) { const b = el("button", "chip tag", v + " ✕"); b.type = "button"; b.onclick = () => { st[k] = ""; renderRules(); renderRisk(); renderRows(); }; tags.append(b); }
  const body = $("rows"); body.replaceChildren();

  if (!list.length) { const tr = el("tr"), td = el("td", "empty", findings.length ? "Aucun constat pour ce filtre." : "Chargez un lot puis lancez les contrôles."); td.colSpan = 8; tr.append(td); body.append(tr); return; }
  list.forEach((f, i) => {
    const tr = el("tr"); tr.style.animationDelay = Math.min(i, 12) * 25 + "ms";
    const others = f.related_erps.filter((e) => e !== f.erp.trim().toUpperCase());
    tr.append(el("td", "mono", invKey(f)), el("td", null, f.erp + (others.length ? " (aussi : " + others.join(", ") + ")" : "")), el("td", "mono", f.rule_id + " v" + f.rule_version));
    const s = el("td"); s.append(el("span", "bd b-" + cls(f), f.status + (f.severity ? " · " + f.severity : ""))); tr.append(s);
    tr.append(el("td", "num", f.expected ?? "–"), el("td", "num", f.observed ?? "–"), el("td", null, f.message), decisionCell(f)); body.append(tr);
  });
}

async function api(path, options) {
  const res = await fetch(path, options);
  
  if (!res.ok) throw new Error(res.status === 422 ? "Données invalides : vérifiez le format JSON et les champs." : "Erreur serveur (" + res.status + ").");
  return res.json();
}

$("load").onclick = async () => { setMsg(""); try { $("json").value = JSON.stringify(await api("/demo/invoices"), null, 2); $("run").disabled = false; } catch (e) { setMsg(e.message); $("sec-input").open = true; } };
$("json").oninput = () => { $("run").disabled = !$("json").value.trim(); };
$("run").onclick = async () => {
  setMsg(""); let payload;
  try { payload = JSON.parse($("json").value); } catch { $("sec-input").open = true; setMsg("JSON illisible."); return; }
  try {
    findings = (await api("/analyze", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) })).findings;
    decisions.clear(); Object.assign(st, { cls: "all", q: "", rule: "", inv: "" }); $("q").value = "";
    renderKpis(); renderRules(); renderRisk(); renderRows();
  } catch (e) { $("sec-input").open = true; setMsg(e.message); }
};
document.querySelectorAll("[data-cls]").forEach((b) => b.addEventListener("click", () => { st.cls = st.cls === b.dataset.cls && b.classList.contains("kpi") ? "all" : b.dataset.cls; renderRows(); if (b.classList.contains("kpi")) $("sec-table").scrollIntoView({ behavior: reduce ? "auto" : "smooth" }); }));
$("q").oninput = (e) => { st.q = e.target.value; renderRows(); };

const root = document.documentElement;
function theme(t) { root.dataset.theme = t; $("theme").textContent = t === "dark" ? "Mode clair" : "Mode sombre"; $("theme").setAttribute("aria-pressed", String(t === "dark")); try { localStorage.setItem("fq-theme", t); } catch { /* stockage indisponible */ } }
let saved = null; try { saved = localStorage.getItem("fq-theme"); } catch { /* ignoré */ }
theme(saved || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
$("theme").onclick = () => theme(root.dataset.theme === "dark" ? "light" : "dark");
document.querySelectorAll("nav a").forEach((a) => a.addEventListener("click", () => { document.querySelectorAll("nav a").forEach((x) => x.classList.toggle("on", x === a)); }));
