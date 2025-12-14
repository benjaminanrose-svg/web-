// songs.js

let songsList = [];
let currentIndex = -1;

const audio = document.getElementById("audioPlayer");
const nowPlaying = document.getElementById("nowPlaying");
const btnPrev = document.getElementById("btnPrev");
const btnPlayPause = document.getElementById("btnPlayPause");
const btnStop = document.getElementById("btnStop");
const btnNext = document.getElementById("btnNext");
const progressBar = document.getElementById("progressBar");
const currentTimeEl = document.getElementById("currentTime");
const durationEl = document.getElementById("duration");
const volumeControl = document.getElementById("volumeControl");
const playerError = document.getElementById("playerError");

// ======================================
// CARGAR CANCIONES
// ======================================
async function loadSongs() {
  try {
    const res = await fetch(`${API_URL}/songs`);
    const data = await res.json();

    songsList = data.songs || [];
    renderSongs(songsList);
  } catch (err) {
    showPlayerError("No se pudieron cargar las canciones.");
  }
}

// ======================================
// MOSTRAR CANCIONES + BOTONES PLAY / ADD
// ======================================
function renderSongs(list) {
  const container = document.getElementById("songs");
  container.innerHTML = "";

  if (!list || list.length === 0) {
    container.innerHTML = "<p>No hay canciones disponibles.</p>";
    return;
  }

  list.forEach((song, index) => {
    const item = document.createElement("div");
    item.className = "song-item";

    item.innerHTML = `
      <p><strong>${song.title}</strong> – ${song.artist}</p>
      <div style="display:flex; gap:6px;">
        <button class="btnPlay">▶</button>
        <button class="btnAdd">➕</button>
      </div>
    `;

    item.querySelector(".btnPlay").addEventListener("click", () => {
      playByIndex(index);
    });

    item.querySelector(".btnAdd").addEventListener("click", () => {
      openAddToPlaylistModal(song.id);
    });

    container.appendChild(item);
  });
}

// ======================================
// REPRODUCCIÓN
// ======================================
function playByIndex(index) {
  clearPlayerError();

  if (!songsList[index]) {
    showPlayerError("Canción no disponible.");
    return;
  }

  currentIndex = index;
  const song = songsList[index];

  let src = song.filename ? `/audio/${song.filename}` : song.url;

  if (!src) {
    showPlayerError("La canción no tiene archivo asociado.");
    return;
  }

  audio.src = src;
  audio.currentTime = 0;
  nowPlaying.textContent = `🎧 Reproduciendo: ${song.title} – ${song.artist}`;

  audio.play()
    .then(() => {
      updatePlayPauseButton();
      registerHistory(song);
    })
    .catch(() => showPlayerError("Error al reproducir audio."));
}

function playCurrent() {
  if (currentIndex < 0 && songsList.length > 0) {
    playByIndex(0);
    return;
  }

  audio.play().then(updatePlayPauseButton);
}

function pauseCurrent() {
  audio.pause();
  updatePlayPauseButton();
}

function stopCurrent() {
  audio.pause();
  audio.currentTime = 0;
  updatePlayPauseButton();
}

function playNext() {
  if (!songsList.length) return;
  const nextIndex = (currentIndex + 1) % songsList.length;
  playByIndex(nextIndex);
}

function playPrev() {
  if (!songsList.length) return;
  const prevIndex = (currentIndex - 1 + songsList.length) % songsList.length;
  playByIndex(prevIndex);
}

function updatePlayPauseButton() {
  btnPlayPause.textContent = audio.paused ? "▶️ Play" : "⏸ Pausa";
}

// ======================================
// EVENTOS DEL AUDIO
// ======================================
audio.addEventListener("timeupdate", () => {
  if (!audio.duration) return;
  progressBar.max = audio.duration;
  progressBar.value = audio.currentTime;
  currentTimeEl.textContent = formatTime(audio.currentTime);
  durationEl.textContent = formatTime(audio.duration);
});

audio.addEventListener("loadedmetadata", () => {
  durationEl.textContent = formatTime(audio.duration);
});

audio.addEventListener("ended", playNext);

audio.addEventListener("error", () =>
  showPlayerError("No se pudo cargar la canción.")
);

// ======================================
// CONTROLES
// ======================================
btnPlayPause.addEventListener("click", () => {
  if (audio.paused) playCurrent();
  else pauseCurrent();
});

btnStop.addEventListener("click", stopCurrent);
btnNext.addEventListener("click", playNext);
btnPrev.addEventListener("click", playPrev);

progressBar.addEventListener("input", () => {
  audio.currentTime = parseFloat(progressBar.value);
});

volumeControl.addEventListener("input", () => {
  audio.volume = parseFloat(volumeControl.value);
});

// ======================================
// UTILIDADES
// ======================================
function formatTime(seconds) {
  const s = Math.floor(seconds % 60);
  const m = Math.floor(seconds / 60);
  return `${m}:${s < 10 ? "0" + s : s}`;
}

function showPlayerError(message) {
  playerError.textContent = message;
}

function clearPlayerError() {
  playerError.textContent = "";
}

// ======================================
// REGISTRO AUTOMÁTICO DE HISTORIAL
// ======================================
async function registerHistory(song) {
  try {
    await fetch(
      `${API_URL}/history?user_id=1&song_id=${song.id}&title=${encodeURIComponent(
        song.title
      )}&artist=${encodeURIComponent(song.artist)}&origin=server`,
      { method: "POST" }
    );
  } catch (err) {
    console.warn("No se pudo registrar historial.");
  }
}
