from fastapi import APIRouter, HTTPException
from app.storage import read_json, write_json
from uuid import uuid4
from datetime import datetime
SHARED_FILE = "data/shared_playlists.json"
PLAYLISTS_FILE = "data/playlists.json"

router = APIRouter()

# Generar enlace / código QR
@router.post("/{playlist_id}/share")
def share_playlist(playlist_id: int):
    playlists_data = read_json(PLAYLISTS_FILE)
    playlist = next((p for p in playlists_data.get("playlists", []) if p["id"] == playlist_id), None)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")

    shared_data = read_json(SHARED_FILE)
    if "shared" not in shared_data:
        shared_data = {"next_id": 1, "shared": []}

    share_uuid = str(uuid4())
    entry = {
        "id": shared_data["next_id"],
        "playlist_id": playlist_id,
        "share_uuid": share_uuid,
        "created_at": datetime.utcnow().isoformat()
    }
    shared_data["next_id"] += 1
    shared_data["shared"].append(entry)
    write_json(SHARED_FILE, shared_data)

    # Retornar enlace para el cliente
    return {"share_link": f"http://localhost:8000/playlists/shared/{share_uuid}", "share_uuid": share_uuid}

# Obtener playlist compartida por UUID
@router.get("/shared/{share_uuid}")
def get_shared_playlist(share_uuid: str):
    shared_data = read_json(SHARED_FILE)
    entry = next((s for s in shared_data.get("shared", []) if s["share_uuid"] == share_uuid), None)
    if not entry:
        raise HTTPException(status_code=404, detail="Enlace no válido")

    playlists_data = read_json(PLAYLISTS_FILE)
    playlist = next((p for p in playlists_data.get("playlists", []) if p["id"] == entry["playlist_id"]), None)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")

    return playlist
