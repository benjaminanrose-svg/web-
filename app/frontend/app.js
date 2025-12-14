const API_URL = "http://127.0.0.1:8000";

// Helper para renderizar listas
function renderList(containerId, items) {
  const container = document.getElementById(containerId);
  container.innerHTML = "";
  if (!items || items.length === 0) {
    container.innerHTML = "<p>No hay datos</p>";
    return;
  }
  const ul = document.createElement("ul");
  items.forEach(item => {
    const li = document.createElement("li");
    li.textContent = JSON.stringify(item);
    ul.appendChild(li);
  });
  container.appendChild(ul);
}

// ----------------------------
// Usuarios
// ----------------------------
async function loadUsers() {
  const res = await fetch(`${API_URL}/users`);
  const data = await res.json();
  renderList("users", data);
}

// ----------------------------
// Registro
// ----------------------------
document.getElementById("signupForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const username = document.getElementById("signupUsername").value;
  const email = document.getElementById("signupEmail").value;
  const password = document.getElementById("signupPassword").value;

  const res = await fetch(`${API_URL}/users/signup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, email, password })
  });

  const data = await res.json();
  document.getElementById("signupResult").textContent = JSON.stringify(data);
});

// ----------------------------
// Login
// ----------------------------
document.getElementById("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const username_or_email = document.getElementById("loginUserOrEmail").value;
  const password = document.getElementById("loginPassword").value;

  const res = await fetch(`${API_URL}/users/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username_or_email, password })
  });

  const data = await res.json();
  document.getElementById("loginResult").textContent = JSON.stringify(data);

  // Guardar token en localStorage
  if (res.ok && data.token) {
    localStorage.setItem("authToken", data.token);
  }
});

// ----------------------------
// Canciones
// ----------------------------
async function loadSongs() {
  const res = await fetch(`${API_URL}/songs`);
  const data = await res.json();
  renderList("songs", data);
}

// ----------------------------
// Playlists
// ----------------------------
async function loadPlaylists() {
  const token = localStorage.getItem("authToken");
  const res = await fetch(`${API_URL}/playlists`, {
    headers: token ? { "Authorization": `Bearer ${token}` } : {}
  });
  const data = await res.json();
  renderList("playlists", data);
}
