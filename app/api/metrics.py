from fastapi import APIRouter, HTTPException
from app.storage import read_json, write_json

router = APIRouter()
METRICS_FILE = "data/metrics.json"

# Obtener métricas de un usuario
@router.get("/{user_id}")
def get_metrics(user_id: int):
    data = read_json(METRICS_FILE)
    user_metrics = next((u for u in data.get("users", []) if u["user_id"] == user_id), None)
    if not user_metrics:
        # Crear métricas por defecto si no existen
        user_metrics = {
            "user_id": user_id,
            "bandwidth_used_mb": 0,
            "bandwidth_saved_mb": 0,
            "co2_saved_kg": 0.0
        }
        data.setdefault("users", []).append(user_metrics)
        write_json(METRICS_FILE, data)
    return user_metrics

# Actualizar métricas (opcional, simulación)
@router.patch("/{user_id}")
def update_metrics(user_id: int, bandwidth_used_mb: float = 0, bandwidth_saved_mb: float = 0, co2_saved_kg: float = 0.0):
    data = read_json(METRICS_FILE)
    user_metrics = next((u for u in data.get("users", []) if u["user_id"] == user_id), None)
    if not user_metrics:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    user_metrics["bandwidth_used_mb"] += bandwidth_used_mb
    user_metrics["bandwidth_saved_mb"] += bandwidth_saved_mb
    user_metrics["co2_saved_kg"] += co2_saved_kg
    write_json(METRICS_FILE, data)
    return {"message": "Métricas actualizadas", "metrics": user_metrics}
