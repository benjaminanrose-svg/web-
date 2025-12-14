import os, json, bcrypt, secrets
from pathlib import Path
from datetime import datetime

# --- crear directorios ---
dirs = ["app/api", "data", "tests"]
for d in dirs:
    Path(d).mkdir(parents=True, exist_ok=True)

# --- storage.py funcional ---
storage_code = '''import json
from pathlib import Path
from threading import Lock

lock = Lock()

def read_json(path):
    path_obj = Path(path)
    if not path_obj.exists():
        return {}
    with lock:
        with open(path_obj, "r", encoding="utf-8") as f:
            return json.load(f)

def write_json(path, data):
    path_obj = Path(path)
    with lock:
        tmp = path_obj.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        tmp.replace(path_obj)
'''

Path("app/storage.py").write_text(storage_code, encoding="utf-8")

# --- startup.py funcional ---
startup_code = '''from datetime import datetime
import secrets, bcrypt
from app.storage import read_json, write_json

USERS_FILE = "data/users.json"

def create_master_user():
    data = read_json(USERS_FILE)
    if "users" not in data:
        data = {"next_id":1,"users":[]}

    if len(data["users"]) == 0:
        password = secrets.token_urlsafe(12)
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        master_user = {
            "id": data["next_id"],
            "username": "admin",
            "email": "admin@example.com",
            "password_hash": password_hash,
            "roles": ["master"],
            "name": "Administrador",
            "avatar_url": None,
            "preferences": {"language":"es","notifications":True},
            "created_at": datetime.utcnow().isoformat()
        }
        data["users"].append(master_user)
        data["next_id"] += 1
        write_json(USERS_FILE, data)
        print(f"Usuario master creado: admin / {password}")
'''

Path("app/startup.py").write_text(startup_code, encoding="utf-8")

# --- main.py funcional ---
main_code = '''from fastapi import FastAPI
from app.startup import create_master_user

app = FastAPI(title="EchoVibe")

@app.on_event("startup")
async def startup_event():
    create_master_user()

@app.get("/")
def root():
    return {"message":"EchoVibe API funcionando"}
'''

Path("app/main.py").write_text(main_code, encoding="utf-8")

# --- JSON vacíos ---
json_files = {
    "data/users.json":{"next_id":1,"users":[]},
    "data/songs.json":{"next_id":1,"songs":[]},
    "data/playlists.json":{"next_id":1,"playlists":[]},
    "data/mini_stations.json":{"stations":[]},
    "data/metrics.json":{"metrics":[]}
}

for path, content in json_files.items():
    Path(path).write_text(json.dumps(content, indent=2, ensure_ascii=False), encoding="utf-8")

print("✅ Proyecto inicializado correctamente.")
print("Ejecuta con: uvicorn app.main:app --reload")
