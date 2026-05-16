const api = "http://127.0.0.1:8000";

async function addExpense() {
  const title = document.getElementById("title").value;
  const amount = parseFloat(document.getElementById("amount").value);
  const category = document.getElementById("category").value || undefined;

  const payload = { title, amount, category };
  const res = await fetch(`${api}/expenses`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  document.getElementById("expenses").textContent = JSON.stringify(data, null, 2);
}

async function loadExpenses() {
  const res = await fetch(`${api}/expenses`);
  const data = await res.json();
  document.getElementById("expenses").textContent = JSON.stringify(data, null, 2);
}

async function trainModel() {
  const examples = document.getElementById("trainExamples").value.split(",");
  const labels = document.getElementById("trainLabels").value.split(",");

  const payload = { examples, labels };
  const res = await fetch(`${api}/ml/train`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  document.getElementById("mlResult").textContent = JSON.stringify(data, null, 2);
}

async function predictCategory() {
  const title = document.getElementById("predictTitle").value;

  const payload = { title };
  const res = await fetch(`${api}/ml/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  document.getElementById("mlResult").textContent = JSON.stringify(data, null, 2);
}

async function searchRAG() {
  const query = document.getElementById("ragQuery").value;

  const payload = { query };
  const res = await fetch(`${api}/rag/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  document.getElementById("ragResult").textContent = JSON.stringify(data, null, 2);
}

document.getElementById("addBtn").addEventListener("click", addExpense);
document.getElementById("loadBtn").addEventListener("click", loadExpenses);
document.getElementById("trainBtn").addEventListener("click", trainModel);
document.getElementById("predictBtn").addEventListener("click", predictCategory);
document.getElementById("ragBtn").addEventListener("click", searchRAG);
