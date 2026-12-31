
const el = id => document.getElementById(id);
const categories = {
  income: ["Salary", "Other income"],
  expense: ["Housing", "Food", "Transport", "Shopping", "Entertainment", "Health", "Education", "Other"]
};
const format = cents => (cents / 100).toLocaleString("en-PL", {style: "currency", currency: "PLN"});
const today = new Date();
const localDate = d => [d.getFullYear(), String(d.getMonth()+1).padStart(2,"0"), String(d.getDate()).padStart(2,"0")].join("-");
let transactions = [];
let editing = null;
let loadVersion = 0;
el("month").value = localDate(today).slice(0,7);
el("date").value = localDate(today);

async function api(url, method="GET", body) {
  const options = {method};
  if (body !== undefined) {
    options.headers = {"Content-Type":"application/json"};
    options.body = JSON.stringify(body);
  }
  const response = await fetch(url, options);
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new Error(data.error || "Request failed. Please try again.");
  }
  return response.status === 204 ? null : response.json();
}

function message(text, error=false) {
  el("message").textContent = text;
  el("message").classList.toggle("error", error);
}

function setCategories() {
  el("category").replaceChildren();
  categories[el("type").value].forEach(category => {
    const option = document.createElement("option");
    option.value = category;
    option.textContent = category;
    el("category").append(option);
  });
}

function resetForm() {
  editing = null;
  el("transaction-form").reset();
  el("date").value = localDate(new Date());
  setCategories();
  el("form-heading").textContent = "Add transaction";
  el("save").textContent = "Add transaction";
  el("cancel").hidden = true;
}

function startEdit(t) {
  editing = t.id;
  el("title").value = t.title;
  el("type").value = t.type;
  setCategories();
  el("category").value = t.category;
  el("amount").value = (t.amount_cents / 100).toFixed(2);
  el("date").value = t.date;
  el("form-heading").textContent = "Edit transaction";
  el("save").textContent = "Save changes";
  el("cancel").hidden = false;
  el("title").focus();
}

function displayTransactions() {
  const query = el("search").value.trim().toLowerCase();
  const kind = el("filter").value;
  const sort = el("sort").value;

  const filtered = transactions.filter(t => (kind === "all" || t.type === kind) &&
    (t.title + " " + t.category).toLowerCase().includes(query));

  // Sort transactions by the selected amount order.
  if (sort === "highest") {
    filtered.sort((a, b) => b.amount_cents - a.amount_cents);
  } else if (sort === "lowest") {
    filtered.sort((a, b) => a.amount_cents - b.amount_cents);
  }

  el("transactions").replaceChildren();
  for (const t of filtered) {
    const row = document.createElement("tr");
    [t.date, t.title, t.category, (t.type === "income" ? "+" : "−") + format(t.amount_cents)].forEach((value,i) => {
      const cell = document.createElement("td");
      cell.textContent = value;
      if (i === 3) cell.className = t.type === "income" ? "positive" : "negative";
      row.append(cell);
    });
    const actions = document.createElement("td");
    const edit = document.createElement("button");
    edit.textContent = "Edit"; edit.className = "secondary";
    edit.onclick = () => startEdit(t);
    const remove = document.createElement("button");
    remove.textContent = "Delete"; remove.className = "delete";
    remove.onclick = async () => {
      if (!confirm("Delete this transaction?")) return;
      try {
        await api("/api/transactions/" + t.id, "DELETE");
        if (editing === t.id) resetForm();
        await refresh();
        message("Transaction deleted.");
      } catch (error) { message(error.message, true); }
    };
    actions.append(edit, remove);
    row.append(actions);
    el("transactions").append(row);
  }
  el("empty").hidden = filtered.length !== 0;
  el("count").textContent = `Showing ${filtered.length} of ${transactions.length} transactions`;
}

function displaySummary(s) {
  for (const key of ["income", "expense", "balance"]) el(key).textContent = format(s[key]);
  el("balance").className = s.balance < 0 ? "negative" : "positive";
  el("budget").value = s.budget === null ? "" : (s.budget / 100).toFixed(2);
  const percent = s.budget > 0 ? Math.min(100, s.expense / s.budget * 100) : s.expense > 0 && s.budget === 0 ? 100 : 0;
  el("budget-bar").style.width = percent + "%";
  el("budget-bar").classList.toggle("over", s.budget !== null && s.expense > s.budget);
  el("budget-status").textContent = s.budget === null ? "Set a monthly budget to track spending."
    : s.expense > s.budget ? "Budget exceeded by " + format(s.expense - s.budget)
    : format(s.budget - s.expense) + " remaining";
  el("category-chart").replaceChildren();

  if (!s.categories.length) el("category-chart").textContent = "No expenses this month.";

  s.categories.forEach(c => {
    const row = document.createElement("div"); row.className = "chart-row";
    const label = document.createElement("div"); label.className = "chart-label";
    const name = document.createElement("span"); name.textContent = c.category;
    const value = document.createElement("span"); value.textContent = format(c.total);
    label.append(name, value);
    const track = document.createElement("div"); track.className = "chart-track";
    const fill = document.createElement("div"); fill.className = "chart-fill";
    fill.style.width = (c.total / s.expense * 100) + "%";
    track.append(fill); row.append(label, track); el("category-chart").append(row);
  });
}

async function refresh() {
  const version = ++loadVersion;
  const month = encodeURIComponent(el("month").value);
  const [list, summary] = await Promise.all([api("/api/transactions?month=" + month), api("/api/summary?month=" + month)]);
  if (version !== loadVersion) return;
  transactions = list;
  displayTransactions();
  displaySummary(summary);
}

el("type").addEventListener("change", setCategories);
el("cancel").addEventListener("click", resetForm);
el("search").addEventListener("input", displayTransactions);
el("sort").addEventListener("change", displayTransactions);

el("clear").addEventListener("click", () => {
  el("search").value = "";
  el("filter").value = "all";
  el("sort").value = "newest";
  displayTransactions();
});

el("filter").addEventListener("change", displayTransactions);

el("month").addEventListener("change", () => {
  if (!el("month").value) { el("month").value = localDate(new Date()).slice(0,7); }
  resetForm();
  refresh().catch(error => message(error.message, true));
});

el("transaction-form").addEventListener("submit", async event => {
  event.preventDefault();
  const data = {title: el("title").value, type: el("type").value, amount: el("amount").value, category: el("category").value, date: el("date").value};
  const id = editing;
  el("save").disabled = true;
  try {
    await api("/api/transactions" + (id === null ? "" : "/" + id), id === null ? "POST" : "PUT", data);
    el("month").value = data.date.slice(0,7);
    resetForm();
    await refresh();
    message(id === null ? "Transaction added." : "Transaction updated.");
  } catch (error) { message(error.message, true); }
  finally { el("save").disabled = false; }
});

el("budget-form").addEventListener("submit", async event => {
  event.preventDefault();
  try {
    await api("/api/budgets/" + el("month").value, "PUT", {amount: el("budget").value});
    await refresh();
    message("Budget saved.");
  } catch (error) { message(error.message, true); }
});

setCategories();
refresh().catch(error => message(error.message, true));
