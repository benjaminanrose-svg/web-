from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime
from app.storage import read_json, write_json

router = APIRouter()
HISTORY_FILE = "data/history.json"


# ============================================================
# UTILIDAD: asegurar estructura inicial
# ============================================================
def load_history():
    data = read_json(HISTORY_FILE)
    if "history" not in data or "next_id" not in data:
        data = {"next_id": 1, "history": []}
    return data


# ============================================================
# 1) REGISTRAR CANCIÓN EN HISTORIAL (TP-E013-01)
# ============================================================
@router.post("/")
def add_history(user_id: int, song_id: int, title: str, artist: str, origin: str):
    data = load_history()

    # Evitar duplicados consecutivos (TP-E013-N03)
    if data["history"]:
        last = data["history"][-1]
        if (
            last["user_id"] == user_id
            and last["song_id"] == song_id
            and last["origin"] == origin
        ):
            return {"message": "Duplicado evitado", "entry": last}

    entry = {
        "id": data["next_id"],
        "user_id": user_id,
        "song_id": song_id,
        "title": title,
        "artist": artist,
        "origin": origin,
        "played_at": datetime.utcnow().isoformat()
    }

    data["next_id"] += 1
    data["history"].append(entry)
    write_json(HISTORY_FILE, data)

    return {"message": "Registrado", "entry": entry}


# ============================================================
# 2) OBTENER HISTORIAL (filtros: fecha + origen)
# ============================================================
@router.get("/", response_model=List[dict])
def get_history(
    user_id: int,
    origin: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    data = load_history()
    history = [h for h in data["history"] if h["user_id"] == user_id]

    # Filtro por origen
    if origin:
        history = [h for h in history if h["origin"] == origin]

    # Validación de fechas (TP-E013-N02)
    try:
        if start_date:
            datetime.fromisoformat(start_date)
            history = [h for h in history if h["played_at"] >= start_date]

        if end_date:
            datetime.fromisoformat(end_date)
            history = [h for h in history if h["played_at"] <= end_date]

    except ValueError:
        raise HTTPException(status_code=400, detail="Formato de fecha inválido")

    # Orden cronológico (TP-E013-02)
    history.sort(key=lambda x: x["played_at"], reverse=True)
    return history


# ============================================================
# 3) REPRODUCIR DESDE HISTORIAL (TP-E013-05)
# ============================================================
@router.get("/replay/{entry_id}")
def replay_from_history(entry_id: int):
    data = load_history()

    entry = next((h for h in data["history"] if h["id"] == entry_id), None)
    if not entry:
        raise HTTPException(status_code=404, detail="Entrada no encontrada")

    return {
        "message": "Listo para reproducir",
        "song_info": {
            "song_id": entry["song_id"],
            "title": entry["title"],
            "artist": entry["artist"],
            "origin": entry["origin"]
        }
    }


# ============================================================
# 4) ELIMINAR UNA ENTRADA (TP-E013-06 + N04)
# ============================================================
@router.delete("/{entry_id}")
def delete_history_entry(entry_id: int, confirm: bool = False):
    if not confirm:
        raise HTTPException(
            status_code=400,
            detail="Se requiere confirmación explícita para eliminar"
        )

    data = load_history()

    history = data["history"]
    new_history = [h for h in history if h["id"] != entry_id]

    if len(history) == len(new_history):
        raise HTTPException(status_code=404, detail="Entrada no encontrada")

    data["history"] = new_history
    write_json(HISTORY_FILE, data)

    return {"message": "Entrada eliminada"}


# ============================================================
# 5) LIMPIAR HISTORIAL COMPLETO (TP-E013-07 + N05)
# ============================================================
@router.delete("/clear")
def clear_history(user_id: int, confirm: bool = False):
    if not confirm:
        raise HTTPException(
            status_code=400,
            detail="Confirmación requerida para borrar todo"
        )

    data = load_history()

    before = len(data["history"])
    data["history"] = [h for h in data["history"] if h["user_id"] != user_id]
    after = len(data["history"])

    if before == after:
        raise HTTPException(
            status_code=500,
            detail="Fallo al limpiar historial. No se hicieron cambios."
        )

    write_json(HISTORY_FILE, data)
    return {"message": "Historial limpiado correctamente"}


# ============================================================
# 6) VERIFICAR PERSISTENCIA (TP-E013-08)
# ============================================================
@router.get("/status")
def history_status():
    data = load_history()
    return {
        "entries": len(data["history"]),
        "next_id": data["next_id"]
    }
