const API_BASE = "http://localhost:8000";

export async function getDashboard() {
  const res = await fetch(`${API_BASE}/api/dashboard`);
  return res.json();
}

export async function uploadVideos(files) {
  const data = new FormData();
  Array.from(files).forEach((file) => data.append("files", file));
  const res = await fetch(`${API_BASE}/api/videos/upload`, {
    method: "POST",
    body: data
  });
  return res.json();
}

export async function listVideos() {
  const res = await fetch(`${API_BASE}/api/videos`);
  return res.json();
}

export async function processModule1(payload) {
  const res = await fetch(`${API_BASE}/api/module1/process`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  return res.json();
}

export async function processModule2(payload) {
  const res = await fetch(`${API_BASE}/api/module2/process`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  return res.json();
}

export async function processModule3(payload) {
  const res = await fetch(`${API_BASE}/api/module3/process`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  return res.json();
}

export async function processModule4(payload) {
  const res = await fetch(`${API_BASE}/api/module4/process`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  return res.json();
}

export async function askAssistant(message) {
  const res = await fetch(`${API_BASE}/api/module5/assistant`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message })
  });
  return res.json();
}
