from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, constr
from typing import List, Optional, Dict, Any
from app.storage import read_json, write_json
import os

router = APIRouter()

PLAYLISTS_FILE = "data/playlists.json"
SONGS_FILE = "data/songs.json"

# Estructuras por defecto
DEFAULT_PLAYLISTS = {"next_id": 1, "playlists": []}
DEFAULT_SONGS = {
    "next_id": 6,
    "songs": [
        {"id": 1, "title": "Song of Storms", "artist": "Koji Kondo"},
        {"id": 2, "title": "Lost Woods", "artist": "Koji Kondo"},
        {"id": 3, "title": "Gerudo Valley", "artist": "Koji Kondo"},
        {"id": 4, "title": "Zelda's Lullaby", "artist": "Koji Kondo"},
        {"id": 5, "title": "Great Fairy Fountain", "artist": "Koji Kondo"},
    ],
}

def load_playlists() -> Dict[str, Any]:
    data = read_json(PLAYLISTS_FILE)
    if not data or "playlists" not in data:
        write_json(PLAYLISTS_FILE, DEFAULT_PLAYLISTS)
        return DEFAULT_PLAYLISTS.copy()
    return data

def load_songs() -> Dict[str, Any]:
    data = read_json(SONGS_FILE)
    if not data or "songs" not in data:
        # Si no existe, inicializamos con las fakeSongs del frontend para sincronizar
        write_json(SONGS_FILE, DEFAULT_SONGS)
        return DEFAULT_SONGS.copy()
    return data

class PlaylistCreateRequest(BaseModel):
    name: constr(min_length=3)
    song_ids: Optional[List[int]] = []

class PlaylistUpdateRequest(BaseModel):
    name: Optional[str] = None
    song_ids: Optional[List[int]] = None

class AddSongRequest(BaseModel):
    song_id: int

@router.post("/")
def create_playlist(user_id: int = Query(...), req: PlaylistCreateRequest = None):
    playlists = load_playlists()
    songs = load_songs()["songs"]

    # Validar song_ids si vienen
    if req and req.song_ids:
        valid_ids = {s["id"] for s in songs}
        if not set(req.song_ids).issubset(valid_ids):
            raise HTTPException(status_code=400, detail="Algunas canciones no existen")

    new = {
        "id": playlists["next_id"],
        "user_id": user_id,
        "name": req.name if req else "Nueva Playlist",
        "song_ids": (req.song_ids if req else []) or [],
    }
    playlists["playlists"].append(new)
    playlists["next_id"] += 1
    write_json(PLAYLISTS_FILE, playlists)
    return {"message": "Playlist creada correctamente", "playlist_id": new["id"]}

@router.get("/{user_id}")
def list_playlists(user_id: int):
    playlists = load_playlists()
    return [p for p in playlists["playlists"] if p["user_id"] == user_id]

@router.patch("/{playlist_id}")
def update_playlist(playlist_id: int, req: PlaylistUpdateRequest, user_id: int = Query(...)):
    playlists = load_playlists()
    playlist = next((p for p in playlists["playlists"] if p["id"] == playlist_id), None)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")
    if playlist["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="No autorizado")

    if req.name is not None:
        playlist["name"] = req.name

    if req.song_ids is not None:
        songs = load_songs()["songs"]
        valid_ids = {s["id"] for s in songs}
        if not set(req.song_ids).issubset(valid_ids):
            raise HTTPException(status_code=400, detail="Algunas canciones no existen")
        playlist["song_ids"] = req.song_ids

    write_json(PLAYLISTS_FILE, playlists)
    return {"message": "Playlist actualizada correctamente"}

@router.delete("/{playlist_id}")
def delete_playlist(playlist_id: int, user_id: int = Query(...)):
    playlists = load_playlists()
    playlist = next((p for p in playlists["playlists"] if p["id"] == playlist_id), None)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")
    if playlist["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="No autorizado")

    playlists["playlists"] = [p for p in playlists["playlists"] if p["id"] != playlist_id]
    write_json(PLAYLISTS_FILE, playlists)
    return {"message": "Playlist eliminada correctamente"}

@router.post("/{playlist_id}/songs")
def add_song_to_playlist(playlist_id: int, req: AddSongRequest, user_id: int = Query(...)):
    playlists = load_playlists()
    songs_data = load_songs()["songs"]

    playlist = next((p for p in playlists["playlists"] if p["id"] == playlist_id), None)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")
    if playlist["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="No autorizado")

    # Validar existencia de la canción
    if not any(s["id"] == req.song_id for s in songs_data):
        raise HTTPException(status_code=400, detail="La canción no existe")

    if req.song_id not in playlist["song_ids"]:
        playlist["song_ids"].append(req.song_id)

    write_json(PLAYLISTS_FILE, playlists)
    return {"message": "Canción agregada correctamente", "playlist_id": playlist_id, "song_id": req.song_id}

@router.get("/{playlist_id}/songs")
def list_playlist_songs(playlist_id: int, user_id: int = Query(...)):
    playlists = load_playlists()
    songs_data = load_songs()["songs"]

    playlist = next((p for p in playlists["playlists"] if p["id"] == playlist_id), None)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")
    if playlist["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="No autorizado")

    id_to_song = {s["id"]: s for s in songs_data}
    return [id_to_song[sid] for sid in playlist["song_ids"] if sid in id_to_song]

# ============================================================
# ELIMINAR UNA CANCIÓN DE LA PLAYLIST
# ============================================================
@router.delete("/{playlist_id}/songs/{song_id}")
def remove_song_from_playlist(playlist_id: int, song_id: int, user_id: int = Query(...)):
    playlists = load_playlists()

    playlist = next((p for p in playlists["playlists"] if p["id"] == playlist_id), None)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")

    if playlist["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="No autorizado")

    if song_id not in playlist["song_ids"]:
        raise HTTPException(status_code=400, detail="La canción no está en la playlist")

    playlist["song_ids"] = [s for s in playlist["song_ids"] if s != song_id]
    write_json(PLAYLISTS_FILE, playlists)

    return {"message": "Canción eliminada de la playlist", "playlist_id": playlist_id, "song_id": song_id}


# ============================================================
# REPRODUCIR PLAYLIST COMPLETA (retorna lista ordenada)
# ============================================================
@router.get("/{playlist_id}/play")
def play_playlist(playlist_id: int, user_id: int = Query(...)):
    playlists = load_playlists()
    songs_data = load_songs()["songs"]

    playlist = next((p for p in playlists["playlists"] if p["id"] == playlist_id), None)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")

    if playlist["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="No autorizado")

    id_map = {s["id"]: s for s in songs_data}
    ordered = [id_map[sid] for sid in playlist["song_ids"] if sid in id_map]

    return {
        "message": "Playlist lista para reproducirse",
        "playlist_id": playlist_id,
        "songs": ordered
    }


# ============================================================
# OBTENER PLAYLIST EXPANDIDA (para frontend)
# ============================================================
@router.get("/{playlist_id}/detail")
def playlist_detail(playlist_id: int, user_id: int = Query(...)):
    playlists = load_playlists()
    songs_data = load_songs()["songs"]

    playlist = next((p for p in playlists["playlists"] if p["id"] == playlist_id), None)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")

    if playlist["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="No autorizado")

    id_map = {s["id"]: s for s in songs_data}
    expanded = [id_map[sid] for sid in playlist["song_ids"] if sid in id_map]

    return {
        "id": playlist["id"],
        "name": playlist["name"],
        "songs": expanded
    }
