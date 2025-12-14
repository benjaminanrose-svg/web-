from datetime import datetime
import secrets, bcrypt
from app.storage import read_json, write_json

USERS_FILE = "data/users.json"

def create_master_user():
    data = read_json(USERS_FILE)
    if "users" not in data:
        data = {"next_id": 1, "users": []}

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
            "preferences": {"language": "es", "notifications": True},
            "created_at": datetime.utcnow().isoformat()
        }
        data["users"].append(master_user)
        data["next_id"] += 1
        write_json(USERS_FILE, data)
        print(f"Usuario master creado: admin / {password}")
