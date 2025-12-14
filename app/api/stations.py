# app/api/stations.py
from fastapi import APIRouter, HTTPException
from app.storage import read_json, write_json

router = APIRouter()
STATIONS_FILE = "data/stations.json"

# Inicial
def load_stations():
    data = read_json(STATIONS_FILE)
    if "stations" not in data:
        data = {"stations": []}
    return data


# =====================================================
# LISTAR EMISORAS (activos y no activos)
# =====================================================
@router.get("/")
def get_stations():
    return load_stations()


# =====================================================
# SIMULAR ACTIVAR UNA EMISORA
# =====================================================
@router.post("/start")
def start_station(name: str, song_title: str, song_artist: str):
    data = load_stations()

    station = {
        "name": name,
        "song_title": song_title,
        "song_artist": song_artist,
        "active": True
    }

    data["stations"] = [s for s in data["stations"] if s["name"] != name]
    data["stations"].append(station)

    write_json(STATIONS_FILE, data)

    return {"message": "Emisora iniciada", "station": station}


# =====================================================
# SIMULAR DETENER UNA EMISORA
# =====================================================
@router.post("/stop")
def stop_station(name: str):
    data = load_stations()

    for st in data["stations"]:
        if st["name"] == name:
            st["active"] = False

    write_json(STATIONS_FILE, data)

    return {"message": "Emisora detenida"}
