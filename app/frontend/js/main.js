// main.js
const API_URL = "http://127.0.0.1:8000/api";

// Verificar si hay token al cargar index.html
if (window.location.pathname.endsWith("index.html")) {
  const token = localStorage.getItem("authToken");
  if (!token) {
    window.location.href = "/"; // si no hay token, volver a login
  }
}

// Botón de logout
document.getElementById("logoutBtn")?.addEventListener("click", () => {
  localStorage.removeItem("authToken"); // borrar token
  window.location.href = "/"; // redirigir a auth.html
});

// Helper para renderizar listas en pantalla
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

  container.appendChild(ul); // aquí sí corresponde
}
