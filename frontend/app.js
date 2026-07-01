const API_BASE = "http://localhost:8000";

let assetsCache = [];

// ---------- generic helpers ----------

async function apiGet(path) {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(await describeError(res));
  return res.json();
}

async function apiPost(path, body) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(await describeError(res));
  return res.json();
}

async function describeError(res) {
  try {
    const data = await res.json();
    return data.detail ? JSON.stringify(data.detail) : res.statusText;
  } catch {
    return res.statusText;
  }
}

function formDataToObject(form) {
  const data = new FormData(form);
  const obj = {};
  for (const [key, value] of data.entries()) {
    obj[key] = value;
  }
  return obj;
}

// Strip blank optional fields (e.g. fx_rate_to_aud) so the backend treats them as absent.
function cleanPayload(obj, optionalNumericFields = []) {
  const cleaned = { ...obj };
  for (const field of optionalNumericFields) {
    if (cleaned[field] === "" || cleaned[field] === undefined) {
      delete cleaned[field];
    } else {
      cleaned[field] = Number(cleaned[field]);
    }
  }
  return cleaned;
}

function money(value) {
  return Number(value).toFixed(2);
}

// ---------- tab switching ----------

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab").forEach((t) => t.classList.add("hidden"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.remove("hidden");
  });
});

// ---------- assets ----------

async function loadAssets() {
  assetsCache = await apiGet("/assets");
  const tbody = document.querySelector("#table-assets tbody");
  tbody.innerHTML = "";
  for (const a of assetsCache) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${a.ticker}</td><td>${a.name}</td><td>${a.currency}</td>`;
    tbody.appendChild(tr);
  }

  const select = document.querySelector('#form-transaction select[name="asset_id"]');
  const currentValue = select.value;
  select.innerHTML = "";
  for (const a of assetsCache) {
    const opt = document.createElement("option");
    opt.value = a.id;
    opt.textContent = `${a.ticker} (${a.currency})`;
    select.appendChild(opt);
  }
  if (currentValue) select.value = currentValue;
}

document.getElementById("form-asset").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target;
  await apiPost("/assets", formDataToObject(form));
  form.reset();
  await loadAssets();
});

// ---------- transactions ----------

function assetLabel(assetId) {
  const a = assetsCache.find((x) => x.id === Number(assetId));
  return a ? a.ticker : `#${assetId}`;
}

async function loadTransactions() {
  const txns = await apiGet("/transactions");
  const tbody = document.querySelector("#table-transactions tbody");
  tbody.innerHTML = "";
  for (const t of txns) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${t.date}</td><td>${assetLabel(t.asset_id)}</td><td>${t.type}</td>
      <td class="num">${t.quantity}</td><td class="num">${money(t.unit_price)}</td>
      <td>${t.currency}</td><td class="num">${t.fx_rate_to_aud.toFixed(4)}</td>`;
    tbody.appendChild(tr);
  }
}

document.getElementById("form-transaction").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target;
  const payload = cleanPayload(formDataToObject(form), ["fx_rate_to_aud"]);
  payload.asset_id = Number(payload.asset_id);
  payload.quantity = Number(payload.quantity);
  payload.unit_price = Number(payload.unit_price);
  await apiPost("/transactions", payload);
  form.reset();
  await loadTransactions();
});

// ---------- income ----------

async function loadDividends() {
  const rows = await apiGet("/dividends");
  const tbody = document.querySelector("#table-dividends tbody");
  tbody.innerHTML = "";
  for (const r of rows) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${r.date}</td><td>${r.source}</td><td class="num">${money(r.amount)}</td>
      <td>${r.currency}</td><td class="num">${money(r.franking_credit)}</td>`;
    tbody.appendChild(tr);
  }
}

document.getElementById("form-dividend").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target;
  const payload = cleanPayload(formDataToObject(form), ["fx_rate_to_aud"]);
  payload.amount = Number(payload.amount);
  payload.franking_credit = Number(payload.franking_credit || 0);
  await apiPost("/dividends", payload);
  form.reset();
  await loadDividends();
});

async function loadInterest() {
  const rows = await apiGet("/interest");
  const tbody = document.querySelector("#table-interest tbody");
  tbody.innerHTML = "";
  for (const r of rows) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${r.date}</td><td>${r.source}</td><td class="num">${money(r.amount)}</td><td>${r.currency}</td>`;
    tbody.appendChild(tr);
  }
}

document.getElementById("form-interest").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target;
  const payload = cleanPayload(formDataToObject(form), ["fx_rate_to_aud"]);
  payload.amount = Number(payload.amount);
  await apiPost("/interest", payload);
  form.reset();
  await loadInterest();
});

async function loadSalary() {
  const rows = await apiGet("/salary");
  const tbody = document.querySelector("#table-salary tbody");
  tbody.innerHTML = "";
  for (const r of rows) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${r.date}</td><td>${r.source}</td><td class="num">${money(r.amount)}</td><td>${r.currency}</td>`;
    tbody.appendChild(tr);
  }
}

document.getElementById("form-salary").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target;
  const payload = cleanPayload(formDataToObject(form), ["fx_rate_to_aud"]);
  payload.amount = Number(payload.amount);
  await apiPost("/salary", payload);
  form.reset();
  await loadSalary();
});

// ---------- deductions ----------

async function loadDeductions() {
  const rows = await apiGet("/deductions");
  const tbody = document.querySelector("#table-deductions tbody");
  tbody.innerHTML = "";
  for (const r of rows) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${r.date}</td><td>${r.category}</td><td class="num">${money(r.amount_aud)}</td><td>${r.description || ""}</td>`;
    tbody.appendChild(tr);
  }
}

document.getElementById("form-deduction").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target;
  const payload = formDataToObject(form);
  payload.amount_aud = Number(payload.amount_aud);
  await apiPost("/deductions", payload);
  form.reset();
  await loadDeductions();
});

// ---------- CSV import ----------

document.getElementById("form-import").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target;
  const kind = form.kind.value;
  const file = form.file.files[0];
  const resultEl = document.getElementById("import-result");
  resultEl.textContent = "Importing...";
  resultEl.className = "";

  const body = new FormData();
  body.append("file", file);

  try {
    const res = await fetch(`${API_BASE}/import/${kind}`, { method: "POST", body });
    if (!res.ok) throw new Error(await describeError(res));
    const data = await res.json();
    resultEl.textContent = `Imported ${data.imported} row(s).`;
    form.reset();
    await Promise.all([
      loadAssets(),
      loadTransactions(),
      loadDividends(),
      loadInterest(),
      loadSalary(),
    ]);
  } catch (err) {
    resultEl.textContent = `Error: ${err.message}`;
    resultEl.className = "error";
  }
});

// ---------- reports ----------

document.getElementById("form-report").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fy = e.target.financial_year.value;
  const output = document.getElementById("report-output");
  output.innerHTML = "Loading...";
  try {
    const report = await apiGet(`/reports/${fy}`);
    renderReport(report);
  } catch (err) {
    output.innerHTML = `<p class="error">Error: ${err.message}</p>`;
  }
});

document.getElementById("btn-export-csv").addEventListener("click", () => {
  const fy = document.querySelector('#form-report input[name="financial_year"]').value;
  if (!fy) return;
  window.location.href = `${API_BASE}/reports/${fy}/export.csv`;
});

function renderReport(report) {
  const output = document.getElementById("report-output");

  const summaryRows = [
    ["Total taxable capital gain (AUD)", report.total_taxable_capital_gain_aud],
    ["Total capital loss (AUD)", report.total_capital_loss_aud],
    ["Total interest (AUD)", report.total_interest_aud],
    ["Total dividends (AUD)", report.total_dividends_aud],
    ["Total franking credits (AUD)", report.total_franking_credits_aud],
    ["Total salary (AUD)", report.total_salary_aud],
    ["Total deductions (AUD)", report.total_deductions_aud],
    ["Net taxable position (AUD)", report.net_taxable_position_aud],
  ];

  let html = `<h3>Summary — ${report.financial_year}</h3><div class="summary-grid">`;
  for (const [label, value] of summaryRows) {
    html += `<div>${label}</div><div>${money(value)}</div>`;
  }
  html += "</div>";

  html += `<h3>Capital Gains Events</h3>`;
  if (report.capital_gains_events.length === 0) {
    html += "<p>No capital gains events in this financial year.</p>";
  } else {
    html += `<table><thead><tr><th>Asset</th><th>Buy Date</th><th>Sell Date</th>
      <th class="num">Qty</th><th class="num">Proceeds</th><th class="num">Cost Base</th>
      <th class="num">Gross Gain</th><th>Discount</th><th class="num">Taxable Gain</th></tr></thead><tbody>`;
    for (const ev of report.capital_gains_events) {
      html += `<tr><td>${ev.asset_ticker}</td><td>${ev.buy_date}</td><td>${ev.sell_date}</td>
        <td class="num">${ev.quantity}</td><td class="num">${money(ev.proceeds_aud)}</td>
        <td class="num">${money(ev.cost_base_aud)}</td><td class="num">${money(ev.gross_gain_aud)}</td>
        <td>${ev.discount_applied ? "Yes" : "No"}</td><td class="num">${money(ev.taxable_gain_aud)}</td></tr>`;
    }
    html += "</tbody></table>";
  }

  output.innerHTML = html;
}

// ---------- init ----------

async function init() {
  await loadAssets();
  await Promise.all([
    loadTransactions(),
    loadDividends(),
    loadInterest(),
    loadSalary(),
    loadDeductions(),
  ]);
  try {
    const { financial_year } = await apiGet("/reports/current-financial-year");
    document.querySelector('#form-report input[name="financial_year"]').value = financial_year;
  } catch {
    // FX/report API unreachable at load time; user can still type a FY manually.
  }
}

init();
