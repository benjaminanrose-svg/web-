from fastapi import APIRouter, HTTPException
from app.storage import read_json
from app.api.songs import SONGS_FILE  # Reutilizamos la constante de songs.py

router = APIRouter()

# Listar canciones disponibles para karaoke
@router.get("/songs")
def list_karaoke_songs():
    data = read_json(SONGS_FILE)
    # Solo canciones con letra y tracks
    karaoke_songs = [s for s in data.get("songs", []) if s.get("lyrics") and s.get("tracks")]
    return karaoke_songs

# Obtener detalles de una canción específica para karaoke
@router.get("/songs/{song_id}")
def get_karaoke_song(song_id: int):
    data = read_json(SONGS_FILE)
    song = next((s for s in data.get("songs", []) if s["id"] == song_id), None)
    if not song or not song.get("lyrics") or not song.get("tracks"):
        raise HTTPException(status_code=404, detail="Canción no encontrada o no compatible con karaoke")
    return song
