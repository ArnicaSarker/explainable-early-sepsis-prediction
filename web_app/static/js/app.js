/* Front end for the local sepsis app. All predictions come from the Python server (app.py). */

const $ = id => document.getElementById(id);
const pct = p => (p * 100).toFixed(p < 0.1 ? 2 : 1) + "%";
const sleep = ms => new Promise(r => setTimeout(r, ms));
let INFO = null;

// Variables shown in the entry table: [model name, label, unit shown, section]
const ROWS = [
  ["heart_rate", "Heart rate", "bpm", "Vital signs"],
  ["resp_rate", "Respiratory rate", "/min"],
  ["temperature", "Temperature", "°C"],
  ["spo2", "SpO₂", "%"],
  ["sbp", "Systolic BP", "mmHg"],
  ["dbp", "Diastolic BP", "mmHg"],
  ["gcs_eye", "GCS eye", "1 to 4", "Neurological (GCS)"],
  ["gcs_verbal", "GCS verbal", "1 to 5"],
  ["gcs_motor", "GCS motor", "1 to 6"],
  ["lactate", "Lactate", "mmol/L", "Laboratory and fluids"],
  ["wbc", "WBC", "×10⁹/L"],
  ["platelets", "Platelets", "×10⁹/L"],
  ["creatinine", "Creatinine", "mg/dL"],
  ["bilirubin_total", "Bilirubin", "mg/dL"],
  ["urine_output", "Urine output", "mL/h"],
  ["fio2", "FiO₂", "%"],
];

// Example patients (invented values): {var: [now, 6 h ago]}
const PRESETS = {
  stable: { v: { heart_rate: [78, 80], resp_rate: [15, 15], temperature: [36.8, 36.9], spo2: [98, 98], sbp: [124, 120],
                 dbp: [72, 70], gcs_eye: [4, 4], gcs_verbal: [5, 5], gcs_motor: [6, 6], lactate: [1.1, 1.2], wbc: [7.5, 7.8],
                 platelets: [240, 245], creatinine: [0.8, 0.8], bilirubin_total: [0.6, 0.6], urine_output: [90, 85], fio2: [21, 21] },
            icu_hour: 60, lab_hours: 12, lactate_since: 20 },
  watch:  { v: { heart_rate: [98, 86], resp_rate: [21, 17], temperature: [37.9, 37.2], spo2: [95, 97], sbp: [112, 122],
                 dbp: [64, 70], gcs_eye: [4, 4], gcs_verbal: [5, 5], gcs_motor: [6, 6], lactate: [1.8, 1.3], wbc: [11.8, 9.0],
                 platelets: [190, 215], creatinine: [1.0, 0.9], bilirubin_total: [0.8, 0.8], urine_output: [60, 80], fio2: [30, 21] },
            icu_hour: 30, lab_hours: 4, lactate_since: 4 },
  high:   { v: { heart_rate: [112, 92], resp_rate: [26, 18], temperature: [38.6, 37.4], spo2: [92, 96], sbp: [98, 120],
                 dbp: [52, 68], gcs_eye: [3, 4], gcs_verbal: [4, 5], gcs_motor: [6, 6], lactate: [3.2, 1.6], wbc: [15.5, 10.0],
                 platelets: [120, 180], creatinine: [1.8, 1.1], bilirubin_total: [1.6, 1.0], urine_output: [25, 70], fio2: [45, 30] },
            icu_hour: 10, lab_hours: 2, lactate_since: 1 },
};

const GROUPS = { sofa: ["SOFA variables", "#2a78d6"], lab: ["Other labs", "#1aa87a"],
                 vital: ["Vital signs", "#8c8c8c"], timing: ["Timing (care process)", "#e8673c"] };
const LEVEL_COLOR = { low: "#2e8b57", moderate: "#d08a1c", high: "#c0392b" };

// FiO2 may be stored as a fraction (0.21) or in % (21) depending on preprocessing; detect from the typical value
const fio2Factor = () => (INFO && INFO.typical.fio2 != null && INFO.typical.fio2 <= 1.5) ? 0.01 : 1;
const shown = (v, x) => x == null ? "" : (v === "fio2" ? +(x / fio2Factor()).toFixed(0) : +(+x).toFixed(1));

// ------------------------------------------------------------------ start-up
async function init() {
  buildRows();
  try {
    INFO = await (await fetch("/api/info")).json();
  } catch (e) {
    INFO = { ok: false, error: "Server not reachable. Start it with: python app.py" };
  }
  if (!INFO.ok) {
    showError(INFO.error);
    return;
  }
  $("thrLow").textContent = `< ${pct(INFO.thr_moderate)}`;
  $("thrMod").textContent = `${pct(INFO.thr_moderate)} to ${pct(INFO.thr_alarm)}`;
  $("thrHigh").textContent = `≥ ${pct(INFO.thr_alarm)} (alarm)`;
  for (const [v] of ROWS) {
    const t = INFO.typical[v];
    document.querySelector(`[name="${v}_now"]`).placeholder = t == null ? "" : `typical ${shown(v, t)}`;
  }
  const sel = $("patientSelect");
  sel.innerHTML = INFO.patients.map(p =>
    `<option value="${p.id}">${p.label}${p.onset_hour != null ? ` (sepsis onset at hour ${p.onset_hour})` : " (no sepsis)"}</option>`).join("");
  loadPreset("watch");
}

function buildRows() {
  $("entryRows").innerHTML = ROWS.map(([v, label, unit, sec]) =>
    (sec ? `<tr class="sec"><td colspan="4">${sec}</td></tr>` : "") +
    `<tr><td>${label}</td><td class="unit">${unit}</td>
       <td><input type="number" step="any" name="${v}_now"></td>
       <td><input type="number" step="any" name="${v}_before"></td></tr>`).join("");
}

function loadPreset(name) {
  const p = PRESETS[name], f = $("patientForm").elements;
  for (const [v, [now, before]] of Object.entries(p.v)) { f[`${v}_now`].value = now; f[`${v}_before`].value = before; }
  f.icu_hour.value = p.icu_hour; f.lab_hours.value = p.lab_hours; f.lactate_since.value = p.lactate_since;
  document.querySelectorAll(".chip").forEach(c => c.classList.toggle("active", c.dataset.preset === name));
}

function readForm() {
  const f = $("patientForm").elements, values = {};
  const num = el => el.value === "" ? null : parseFloat(el.value);
  for (const [v] of ROWS) {
    let now = num(f[`${v}_now`]), before = num(f[`${v}_before`]);
    if (now == null) continue;
    if (v === "fio2") { now *= fio2Factor(); if (before != null) before *= fio2Factor(); }
    values[v] = { now, before };
  }
  // MAP is a model variable too: derive it from systolic and diastolic pressure
  if (values.sbp && values.dbp) {
    const m = (s, d) => (s == null || d == null) ? null : (s + 2 * d) / 3;
    values.map = { now: m(values.sbp.now, values.dbp.now),
                   before: m(values.sbp.before ?? values.sbp.now, values.dbp.before ?? values.dbp.now) };
  }
  if (values.lactate) values.lactate.since = num(f.lactate_since);
  return { values, icu_hour: num(f.icu_hour), lab_hours: num(f.lab_hours) };
}

// ------------------------------------------------------------------ panels
function show(id) {
  for (const p of ["emptyState", "loading", "result", "errorBox"]) $(p).classList.toggle("hidden", p !== id);
}
function showError(msg) { $("errorBox").innerHTML = `<b>Problem:</b> ${msg}`; show("errorBox"); }

let T0 = 0;
async function withLoading(promise) {
  T0 = performance.now();
  show("loading");
  $("xaiEmpty").classList.remove("hidden"); $("waterfall").innerHTML = ""; $("oneLine").classList.add("hidden");
  const steps = document.querySelectorAll("#steps li");
  steps.forEach(s => s.className = "");
  const anim = (async () => {
    for (const s of steps) { s.className = "active"; await sleep(450); s.className = "done"; }
  })();
  const [res] = await Promise.all([promise, anim]);
  await sleep(200);
  return res;
}

// ------------------------------------------------------------------ actions
$("patientForm").addEventListener("submit", async e => {
  e.preventDefault();
  if (!INFO || !INFO.ok) return;
  $("predictBtn").disabled = true;
  const res = await withLoading(fetch("/api/predict", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(readForm()),
  }).then(r => r.json()).catch(() => ({ ok: false, error: "server error" })));
  $("predictBtn").disabled = false;
  res.ok ? render(res) : showError(res.error);
});

document.querySelectorAll("[data-preset]").forEach(b => b.addEventListener("click", () => loadPreset(b.dataset.preset)));
$("resetBtn").addEventListener("click", () => {
  $("patientForm").reset(); document.querySelectorAll(".chip").forEach(c => c.classList.remove("active")); show("emptyState");
});

document.querySelectorAll(".tab").forEach(t => t.addEventListener("click", () => {
  document.querySelectorAll(".tab").forEach(x => x.classList.toggle("active", x === t));
  const patients = t.dataset.tab === "patients";
  $("manualCard").classList.toggle("hidden", patients);
  $("patientsCard").classList.toggle("hidden", !patients);
  show("emptyState");
  if (patients && INFO && INFO.ok) loadPatient();
}));

// ------------------------------------------------------------------ real test patients
let CURVE = null;
async function loadPatient() {
  const pid = $("patientSelect").value;
  CURVE = await (await fetch(`/api/patient/${encodeURIComponent(pid)}`)).json();
  const s = $("hourSlider");
  s.min = 0; s.max = CURVE.hours.length - 1;
  s.value = Math.max(0, CURVE.hours.indexOf(CURVE.selected_hour));
  drawCurve();
}
$("patientSelect").addEventListener("change", loadPatient);
$("hourSlider").addEventListener("input", drawCurve);
window.addEventListener("resize", drawCurve);
$("explainBtn").addEventListener("click", async () => {
  const pid = $("patientSelect").value, h = CURVE.hours[+$("hourSlider").value];
  const res = await withLoading(fetch(`/api/patient/${encodeURIComponent(pid)}/${h}`).then(r => r.json()));
  res.ok ? render(res) : showError(res.error);
});

function drawCurve() {
  if (!CURVE) return;
  const box = $("curve"), W = Math.max(320, box.clientWidth - 16), H = Math.max(220, box.clientHeight - 6), L = 48, R = 12, T = 12, B = 34;
  const hs = CURVE.hours, rs = CURVE.risk, n = hs.length;
  const ymax = Math.max(INFO.thr_alarm * 1.6, ...rs) * 1.08;
  const x = h => L + (h - hs[0]) / Math.max(1, hs[n - 1] - hs[0]) * (W - L - R);
  const y = r => T + (1 - r / ymax) * (H - T - B);
  const i = +$("hourSlider").value;
  $("hourOut").textContent = `Hour ${hs[i]} · ${pct(rs[i])}`;
  let svg = `<svg viewBox="0 0 ${W} ${H}" font-family="Times New Roman, Times, serif" font-size="12">`;
  // positive windows (true label = 1) shaded
  hs.forEach((h, k) => { if (CURVE.label[k]) svg += `<rect x="${x(h) - 2}" y="${T}" width="4" height="${H - T - B}" fill="#fde3e1"/>`; });
  for (let k = 0; k <= 4; k++) {
    const v = ymax * k / 4;
    svg += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="#eef1f5"/>
            <text x="${L - 6}" y="${y(v) + 4}" text-anchor="end" fill="#6b7785">${(v * 100).toFixed(1)}%</text>`;
  }
  for (const [t, c, lab, xa, an] of [[INFO.thr_alarm, "#d64541", "alarm threshold", W - R, "end"],
                                     [INFO.thr_moderate, "#f2a93b", "moderate", L + 4, "start"]])
    svg += `<line x1="${L}" x2="${W - R}" y1="${y(t)}" y2="${y(t)}" stroke="${c}" stroke-dasharray="5 4"/>
            <text x="${xa}" y="${y(t) - 4}" text-anchor="${an}" fill="${c}">${lab}</text>`;
  if (CURVE.onset_hour != null && CURVE.onset_hour <= hs[n - 1] + 6) {
    const xo = Math.min(x(CURVE.onset_hour), W - R);
    svg += `<line x1="${xo}" x2="${xo}" y1="${T}" y2="${H - B}" stroke="#7a1f1a" stroke-width="1.5"/>
            <text x="${xo - 4}" y="${T + 10}" text-anchor="end" fill="#7a1f1a">sepsis onset</text>`;
  }
  svg += `<polyline fill="none" stroke="#2a5d9f" stroke-width="2" points="${hs.map((h, k) => `${x(h)},${y(rs[k])}`).join(" ")}"/>`;
  svg += `<circle cx="${x(hs[i])}" cy="${y(rs[i])}" r="5" fill="#2a5d9f" stroke="#fff" stroke-width="2"/>`;
  const step = Math.max(1, Math.ceil(n / 8));
  hs.forEach((h, k) => { if (k % step === 0) svg += `<text x="${x(h)}" y="${H - B + 16}" text-anchor="middle" fill="#6b7785">${h}</text>`; });
  svg += `<text x="${(L + W) / 2}" y="${H - 4}" text-anchor="middle" fill="#6b7785">ICU hour (shaded: true positive windows)</text></svg>`;
  $("curve").innerHTML = svg;
}

// ------------------------------------------------------------------ result rendering
const LEVEL_TEXT = {
  low: "Risk is below the moderate threshold. Continue routine monitoring.",
  moderate: "Risk is raised but below the alarm threshold. Review the patient and repeat measurements soon.",
  high: "Risk is above the alarm threshold. The system would raise an alert for clinical review.",
};

function render(res) {
  show("result");
  const lvl = res.level;
  $("levelBadge").textContent = { low: "Low risk", moderate: "Moderate risk", high: "High risk" }[lvl];
  $("levelBadge").style.color = LEVEL_COLOR[lvl];
  $("gaugeValue").textContent = pct(res.risk);
  $("gaugeValue").style.background = LEVEL_COLOR[lvl];
  $("levelText").textContent = "probability of sepsis in the next 6 hours";
  document.querySelectorAll(".seg").forEach(s => s.classList.remove("on"));
  document.querySelector(".seg." + { low: "low", moderate: "mod", high: "high" }[lvl]).classList.add("on");
  if (res.true_label == null) {
    $("factLabel").textContent = "ICU hour";
    $("factValue").textContent = $("patientForm").elements.icu_hour.value;
  } else {
    $("factLabel").textContent = "Actual outcome";
    $("factValue").textContent = res.true_label ? "sepsis within 6 h" : "no sepsis";
  }
  $("xaiEmpty").classList.add("hidden");
  $("oneLine").classList.remove("hidden");

  // top 5 variables by SHAP
  const items = res.variables.slice(0, 5);
  const maxAbs = Math.max(0.5, ...items.map(c => Math.abs(c.phi)));   // fixed minimum scale: small effects look small
  $("waterfall").innerHTML = items.map(c => {
    const w = Math.abs(c.phi) / maxAbs * 50, up = c.phi >= 0;
    const val = c.value == null ? "not yet measured" : (c.var === "fio2" ? shown("fio2", c.value) + "%" : c.value);
    const lab = c.var === "timing" ? `Test timing <span>(care process)</span>` : `${c.label} <span>= ${val}</span>`;
    return `<div class="wf-row"><div class="wf-label">${lab}</div>
      <div class="wf-track"><div class="wf-mid"></div>
      <div class="wf-bar ${up ? "up" : "down"}" style="${up ? "left" : "right"}:50%;width:0" data-w="${w}%"></div></div>
      <div class="wf-num ${up ? "up" : "down"}">${up ? "\u2191 raises" : "\u2193 lowers"}</div></div>`;
  }).join("");
  requestAnimationFrame(() => document.querySelectorAll(".wf-bar").forEach(b => b.style.width = b.dataset.w));

  // one-sentence explanation
  const ups = res.variables.filter(v => v.phi > 0.05).slice(0, 2).map(v => v.label);
  const downs = res.variables.filter(v => v.phi < -0.05).slice(0, 2).map(v => v.label);
  let txt;
  if (res.level === "low")
    txt = ups.length ? `Risk is low. Only small upward effects come from <b>${ups.join(" and ")}</b>` : "Risk is low and nothing pushes it up strongly";
  else
    txt = ups.length ? `Risk is pushed up mainly by <b>${ups.join(" and ")}</b>` : "Nothing is pushing the risk up strongly";
  txt += downs.length ? `, while <b>${downs.join(" and ")}</b> ${downs.length > 1 ? "keep" : "keeps"} it lower.` : ".";
  $("oneLine").innerHTML = txt;
}

init();
