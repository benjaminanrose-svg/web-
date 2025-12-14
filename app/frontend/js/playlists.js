// playlists.js

const USER_ID = 1;

// ==========================================================
// LISTAR PLAYLISTS
// ==========================================================
async function loadPlaylists() {
  const res = await fetch(`${API_URL}/playlists/${USER_ID}`);
  const playlists = await res.json();

  window._cachedPlaylists = playlists; // <- IMPORTANTE

  const box = document.getElementById("playlists");
  box.innerHTML = "";

  if (!playlists.length) {
    box.innerHTML = "<p>No tienes playlists.</p>";
    return playlists;
  }

  playlists.forEach(p => {
    const div = document.createElement("div");
    div.className = "song-item";

    div.innerHTML = `
      <p><strong>${p.name}</strong> (ID: ${p.id})</p>
      <div>
        <button onclick="viewPlaylist(${p.id})">Ver</button>
        <button onclick="deletePlaylist(${p.id})">Eliminar</button>
      </div>
    `;

    box.appendChild(div);
  });

  return playlists;
}

// ==========================================================
// CREAR PLAYLIST
// ==========================================================
document.getElementById("createPlaylistForm")?.addEventListener("submit", async (e) => {
  e.preventDefault();

  const name = document.getElementById("playlistName").value;

  await fetch(`${API_URL}/playlists?user_id=${USER_ID}`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ name })
  });

  loadPlaylists();
});

// ==========================================================
// BORRAR PLAYLIST
// ==========================================================
async function deletePlaylist(id) {
  await fetch(`${API_URL}/playlists/${id}?user_id=${USER_ID}`, {
    method: "DELETE"
  });

  loadPlaylists();
  document.getElementById("playlistSongs").innerHTML = "";
}

// ==========================================================
// VER PLAYLIST
// ==========================================================
async function viewPlaylist(id) {
  const res = await fetch(`${API_URL}/playlists/${id}/songs?user_id=${USER_ID}`);
  const songs = await res.json();

  const box = document.getElementById("playlistSongs");
  box.innerHTML = `<h4>Playlist ID ${id}</h4>`;

  if (!songs.length) {
    box.innerHTML += "<p>Playlist vacía.</p>";
    return;
  }

  songs.forEach(song => {
    const div = document.createElement("div");
    div.className = "song-item";
    div.innerHTML = `<p>${song.title} – ${song.artist}</p>`;
    box.appendChild(div);
  });
}

// ==========================================================
// AGREGAR CANCIÓN A PLAYLIST
// ==========================================================
let songPendingToAdd = null;

function openAddToPlaylistModal(songId) {
  songPendingToAdd = songId;

  const playlists = window._cachedPlaylists || [];

  const select = document.getElementById("playlistSelect");
  select.innerHTML = "";

  playlists.forEach(p => {
    const opt = document.createElement("option");
    opt.value = p.id;
    opt.textContent = p.name;
    select.appendChild(opt);
  });

  document.getElementById("addToPlaylistModal").style.display = "block";
}

function closeAddToPlaylistModal() {
  document.getElementById("addToPlaylistModal").style.display = "none";
  songPendingToAdd = null;
}

document.getElementById("btnConfirmAdd").addEventListener("click", async () => {
  const playlistId = document.getElementById("playlistSelect").value;
  if (!playlistId || !songPendingToAdd) return;

  await fetch(`${API_URL}/playlists/${playlistId}/songs?user_id=${USER_ID}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ song_id: songPendingToAdd })
  });

  closeAddToPlaylistModal();
  alert("Canción agregada correctamente.");

  viewPlaylist(playlistId);
});
