from fastapi import APIRouter, HTTPException
from datetime import datetime
from app.storage import read_json, write_json
from app.api.history import HISTORY_FILE

router = APIRouter()

SONGS_FILE = "data/songs.json"


@router.post("/play/{user_id}/{song_id}")
def play_song(user_id: int, song_id: int):
    # 1️⃣ Cargar canciones
    songs_data = read_json(SONGS_FILE)
    songs_list = songs_data.get("songs", [])

    song = next((s for s in songs_list if s["id"] == song_id), None)
    if not song:
        raise HTTPException(status_code=404, detail="Canción no encontrada")

    # 2️⃣ Registrar en historial
    history_data = read_json(HISTORY_FILE)

    if "history" not in history_data or "next_id" not in history_data:
        history_data = {"next_id": 1, "history": []}

    entry = {
        "id": history_data["next_id"],
        "user_id": user_id,
        "song_id": song_id,
        "title": song["title"],
        "artist": song["artist"],
        "origin": song.get("origin", "server"),
        "played_at": datetime.utcnow().isoformat()
    }

    history_data["history"].append(entry)
    history_data["next_id"] += 1

    write_json(HISTORY_FILE, history_data)

    # 3️⃣ Respuesta
    return {
        "message": f"Reproduciendo {song['title']}",
        "song": song,
        "played_at": entry["played_at"]
    }
