"use strict";
// Sécurité : toutes les données serveur/utilisateur sont insérées via textContent (jamais innerHTML).
const $ = (id) => document.getElementById(id);
const decisions = new Map();
let findings = [];

function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text !== undefined && text !== null) n.textContent = text;
  return n;
}

function setMsg(t) { $("msg").textContent = t || ""; }

function renderCards(list) {
  const pass = list.filter((f) => f.status === "PASS").length;
  const crit = list.filter((f) => f.status === "ANOMALY" && f.severity === "HIGH").length;
  const warn = list.filter((f) => f.status === "REVIEW" || (f.status === "ANOMALY" && f.severity !== "HIGH")).length;
  const nc = list.filter((f) => f.status === "NOT_CHECKED").length;
  $("k-pass").textContent = list.length ? Math.round((pass / list.length) * 100) + " %" : "–";
  $("k-crit").textContent = list.length ? crit : "–";
  $("k-warn").textContent = list.length ? warn : "–";
  $("k-nc").textContent = list.length ? nc : "–";
}

function decisionCell(f) {
  const td = el("td");
  
  if (f.status === "PASS") return td;
  const key = [f.invoice_id, f.erp, f.legal_entity, f.supplier_id, f.rule_id].join("|");
  const draw = () => {
    td.replaceChildren();
    const d = decisions.get(key);
    if (d) { td.append(el("span", "dec " + (d === "Validée" ? "v" : "r"), d)); return; }
    const v = el("button", "btn sm valid", "Valider la transaction");
    const r = el("button", "btn sm reject", "Rejeter et bloquer");
    v.type = r.type = "button";
    v.onclick = () => { decisions.set(key, "Validée"); draw(); };
    r.onclick = () => { decisions.set(key, "Rejetée"); draw(); };
    td.append(v, " ", r);
  };
  draw();
  return td;
}

function renderRows() {
  const filter = $("filter").value;
  const list = filter ? findings.filter((f) => f.status === filter) : findings;
  const body = $("rows");
  body.replaceChildren();

  if (!list.length) {
    const tr = el("tr"); const td = el("td", "empty", "Aucun constat à afficher."); td.colSpan = 8;
    tr.append(td); body.append(tr); return;
  }

  for (const f of list) {
    const tr = el("tr");
    tr.append(el("td", "mono", f.invoice_id + " · " + f.legal_entity + " · " + f.supplier_id));
    const others = f.related_erps.filter((e) => e !== f.erp.trim().toUpperCase());
    tr.append(el("td", null, f.erp + (others.length ? " (aussi : " + others.join(", ") + ")" : "")));
    tr.append(el("td", "mono", f.rule_id + " v" + f.rule_version));
    const st = el("td"); st.append(el("span", "badge b-" + f.status, f.status + (f.severity ? " · " + f.severity : "")));
    tr.append(st);
    tr.append(el("td", "num", f.expected ?? "–"));
    tr.append(el("td", "num", f.observed ?? "–"));
    tr.append(el("td", null, f.message));
    tr.append(decisionCell(f));
    body.append(tr);
  }
}

async function api(path, options) {
  const res = await fetch(path, options);

  if (!res.ok) {
    const detail = res.status === 422 ? "Données invalides : vérifiez le format JSON et les champs." : "Erreur serveur (" + res.status + ").";
    throw new Error(detail);
  }
  return res.json();
}

$("load").addEventListener("click", async () => {
  setMsg("");
  try {
    $("json").value = JSON.stringify(await api("/demo/invoices"), null, 2);
    $("run").disabled = false;
  } catch (e) { setMsg(e.message); }
});

$("json").addEventListener("input", () => { $("run").disabled = !$("json").value.trim(); });

$("run").addEventListener("click", async () => {
  setMsg("");
  let payload;
  try { payload = JSON.parse($("json").value); } catch { setMsg("JSON illisible."); return; }
  try {
    const data = await api("/analyze", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    findings = data.findings; decisions.clear();
    renderCards(findings); renderRows();
  } catch (e) { setMsg(e.message); }
});

$("filter").addEventListener("change", renderRows);
