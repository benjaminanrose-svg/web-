// stations.js
const STATION_POLL_INTERVAL = 3000; // cada 3 segundos
let lastActiveStations = [];

// ============================
// Cargar beep
// ============================
const beep = new Audio("/audio/notify.wav");

function playBeep() {
  beep.currentTime = 0;
  beep.play().catch(() => {});
}

// ============================
// Crear notificación visual
// ============================
function spawnNotification(title, message) {
  const box = document.getElementById("notificationBox");

  const div = document.createElement("div");
  div.className = "noti";

  div.innerHTML = `
    <strong>${title}</strong>
    <p>${message}</p>
    <button class="closeNoti">Cerrar</button>
  `;

  div.querySelector(".closeNoti").addEventListener("click", () => {
    div.remove();
  });

  box.appendChild(div);

  // Auto-eliminar después de 6 segundos
  setTimeout(() => div.remove(), 6000);
}

// ============================
// Detectar estaciones activas
// ============================
async function pollStations() {
  try {
    const res = await fetch(`${API_URL}/stations`);
    const data = await res.json();

    const activeStations = (data.stations || []).filter(s => s.active);

    // --------------------------
    // Detectar nuevas emisoras
    // --------------------------
    activeStations.forEach(st => {
      const exists = lastActiveStations.some(s => s.name === st.name);

      if (!exists) {
        spawnNotification(
          "Nueva Emisora Cercana",
          `${st.name} está transmitiendo "${st.song_title}" – ${st.song_artist}`
        );
        playBeep();
      }
    });

    // --------------------------
    // Detectar emisoras que se apagaron
    // --------------------------
    lastActiveStations.forEach(st => {
      const stillActive = activeStations.some(a => a.name === st.name);

      if (!stillActive) {
        spawnNotification(
          "Emisora Finalizada",
          `${st.name} dejó de transmitir`
        );
        playBeep();
      }
    });

    lastActiveStations = activeStations;

  } catch (err) {
    console.error("Error revisando emisoras:", err);
  }
}

// Iniciar escucha
setInterval(pollStations, STATION_POLL_INTERVAL);
pollStations();
