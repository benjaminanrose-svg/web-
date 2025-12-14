from fastapi import APIRouter
from app.storage import read_json

router = APIRouter()
SONGS_FILE = "data/songs.json"

# ===========================================
# LISTAR CANCIONES (solo lectura)
# ===========================================
@router.get("/")
def list_songs():
    data = read_json(SONGS_FILE)
    return {"songs": data.get("songs", [])}
