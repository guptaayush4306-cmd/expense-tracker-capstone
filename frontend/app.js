// Local development address. We will change this for the Nginx deployment.
const API_URL = "/api";

const form = document.getElementById("expense-form");
const list = document.getElementById("expense-list");
const message = document.getElementById("message");
const total = document.getElementById("total");
const emptyState = document.getElementById("empty-state");
const saveButton = document.getElementById("save-button");

const currency = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
});

function showMessage(text, isError = false) {
  message.textContent = text;
  message.classList.toggle("error", isError);
}

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, options);

  if (!response.ok) {
    throw new Error(`Request failed (${response.status}). Check backend logs.`);
  }

  return response.json();
}

async function loadExpenses() {
  const expenses = await apiRequest("/expenses");

  list.replaceChildren();
  let totalPaise = 0;

  for (const expense of expenses) {
    const row = document.createElement("tr");

    for (const value of [
      expense.title,
      expense.category,
      currency.format(Number(expense.amount)),
    ]) {
      const cell = document.createElement("td");
      cell.textContent = value;
      row.appendChild(cell);
    }

    const actionCell = document.createElement("td");
    const deleteButton = document.createElement("button");

    deleteButton.textContent = "Delete";
    deleteButton.className = "delete-button";
    deleteButton.type = "button";
    deleteButton.addEventListener("click", () => {
      deleteExpense(expense.id, deleteButton);
    });

    actionCell.appendChild(deleteButton);
    row.appendChild(actionCell);
    list.appendChild(row);

    totalPaise += Math.round(Number(expense.amount) * 100);
  }

  total.textContent = currency.format(totalPaise / 100);
  emptyState.hidden = expenses.length !== 0;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const title = document.getElementById("title").value.trim();

  if (!title) {
    showMessage("Enter an expense description.", true);
    return;
  }

  const expense = {
    title,
    amount: document.getElementById("amount").value,
    category: document.getElementById("category").value,
  };

  saveButton.disabled = true;

  try {
    await apiRequest("/expenses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(expense),
    });

    form.reset();
    showMessage("Expense saved.");

    try {
      await loadExpenses();
    } catch {
      showMessage("Expense saved, but refreshing failed. Click Refresh list.", true);
    }
  } catch (error) {
    showMessage(error.message, true);
  } finally {
    saveButton.disabled = false;
  }
});

async function deleteExpense(id, button) {
  button.disabled = true;

  try {
    await apiRequest(`/expenses/${id}`, { method: "DELETE" });
    showMessage("Expense deleted.");

    try {
      await loadExpenses();
    } catch {
      showMessage("Expense deleted, but refreshing failed. Click Refresh list.", true);
    }
  } catch (error) {
    showMessage(error.message, true);
  } finally {
    button.disabled = false;
  }
}

async function refreshExpenses() {
  showMessage("Loading expenses...");

  try {
    await loadExpenses();
    showMessage("");
  } catch (error) {
    showMessage(error.message, true);
  }
}

document.getElementById("refresh-button")
  .addEventListener("click", refreshExpenses);

refreshExpenses();