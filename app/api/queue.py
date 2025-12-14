from fastapi import APIRouter
from typing import List
from pydantic import BaseModel

router = APIRouter()

# Cola temporal por usuario (memoria)
user_queues = {}

class QueueSong(BaseModel):
    song_id: int
    title: str
    artist: str

# Obtener cola de usuario
@router.get("/{user_id}", response_model=List[QueueSong])
def get_queue(user_id: int):
    return user_queues.get(user_id, [])

# Agregar canción a la cola
@router.post("/{user_id}/add")
def add_to_queue(user_id: int, song: QueueSong):
    if user_id not in user_queues:
        user_queues[user_id] = []
    user_queues[user_id].append(song)
    return {"message": "Canción agregada a la cola", "queue": user_queues[user_id]}

# Eliminar canción de la cola
@router.delete("/{user_id}/remove/{song_id}")
def remove_from_queue(user_id: int, song_id: int):
    queue = user_queues.get(user_id, [])
    user_queues[user_id] = [s for s in queue if s.song_id != song_id]
    return {"message": "Canción eliminada", "queue": user_queues[user_id]}

# Reordenar cola (recibir lista completa reordenada)
@router.put("/{user_id}/reorder")
def reorder_queue(user_id: int, new_queue: List[QueueSong]):
    user_queues[user_id] = new_queue
    return {"message": "Cola reordenada", "queue": user_queues[user_id]}
