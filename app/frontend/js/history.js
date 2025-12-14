const HISTORY_API = `${API_URL}/history`;

// ===============================
// Cargar historial
// ===============================
async function loadHistory() {
  const userId = getUserId();
  const res = await fetch(`${HISTORY_API}?user_id=${userId}`);
  const data = await res.json();
  renderHistory(data);
}

function renderHistory(list) {
  const box = document.getElementById("history");
  box.innerHTML = "";

  if (!list.length) {
    box.innerHTML = "<p>No hay historial disponible.</p>";
    return;
  }

  list.forEach(entry => {
    const div = document.createElement("div");
    div.className = "song-item";

    div.innerHTML = `
      <p>
        <strong>${entry.title}</strong> – ${entry.artist}<br>
        <small style="opacity:.6;">${entry.played_at}</small>
      </p>
      <button onclick="deleteEntry(${entry.id})" style="
        padding:6px 10px;
        background:#ff5a5a;
        border:1px solid #aa3b3b;
        border-radius:8px;
        color:white;
        font-size:12px;
        cursor:pointer;
      ">
        🗑
      </button>
    `;

    box.appendChild(div);
  });
}


// ===============================
// LIMPIAR HISTORIAL COMPLETO  (E)
// ===============================
async function clearHistory() {
  const userId = getUserId();

  if (!confirm("¿Seguro que quieres borrar TODO el historial?")) {
    return;
  }

  const res = await fetch(`${HISTORY_API}/clear?user_id=${userId}&confirm=true`, {
    method: "DELETE"
  });

  const data = await res.json();

  if (!res.ok) {
    alert("Error: " + (data.detail || "No se pudo borrar el historial"));
    return;
  }

  alert("Historial borrado correctamente.");
  loadHistory();
}

async function deleteEntry(entryId) {
  if (!confirm("¿Eliminar esta entrada del historial?")) return;

  const res = await fetch(`${HISTORY_API}/${entryId}?confirm=true`, {
    method: "DELETE"
  });

  const data = await res.json();

  if (!res.ok) {
    alert("Error al eliminar: " + (data.detail || "Desconocido"));
    return;
  }

  alert("Entrada eliminada.");
  loadHistory(); // refrescar lista
}


// ===============================
// Utilidad: obtener ID del usuario
// ===============================
function getUserId() {
  // SIMPLE: puedes ajustarlo si usas JWT real
  const token = localStorage.getItem("authToken");
  return token ? 1 : 1;  // por ahora siempre user 1
}
