from fastapi import APIRouter, HTTPException, Form
from pydantic import BaseModel, EmailStr, HttpUrl, constr
from typing import List, Optional
import bcrypt, secrets
from app.storage import read_json, write_json

router = APIRouter()
USERS_FILE = "data/users.json"

# ----------------------------
# Modelos de request
# ----------------------------
class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str

class SignupRequest(BaseModel):
    username: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    username_or_email: str
    password: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class Preferences(BaseModel):
    # En Pydantic v2 se usa "pattern" en vez de "regex"
    language: constr(pattern="^(es|en|pt)$") = "es"
    notifications: bool = True

class ProfileResponse(BaseModel):
    id: int
    username: str
    email: str
    name: str
    avatar_url: Optional[HttpUrl] = None
    preferences: Preferences

class ProfileUpdateRequest(BaseModel):
    name: Optional[constr(min_length=3)]
    avatar_url: Optional[HttpUrl]
    preferences: Optional[Preferences]

# ----------------------------
# Helpers
# ----------------------------
def check_master(user_roles: List[str]):
    if "master" not in user_roles:
        raise HTTPException(status_code=403, detail="No autorizado")

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())

# ----------------------------
# E_001: Cambio de contraseña
# ----------------------------
@router.patch("/{user_id}/password")
def change_password(user_id: int, req: PasswordChangeRequest):
    data = read_json(USERS_FILE)
    user = next((u for u in data.get("users", []) if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if "master" not in user.get("roles", []):
        raise HTTPException(status_code=403, detail="No autorizado")
    if not verify_password(req.current_password, user["password_hash"]):
        raise HTTPException(status_code=400, detail="Contraseña actual incorrecta")
    if len(req.new_password) < 8:
        raise HTTPException(status_code=400, detail="La nueva contraseña debe tener al menos 8 caracteres")
    user["password_hash"] = hash_password(req.new_password)
    write_json(USERS_FILE, data)
    return {"message": "Contraseña actualizada correctamente"}

# ----------------------------
# E_003: Registro de usuario
# ----------------------------
@router.post("/signup")
def signup(req: SignupRequest):
    data = read_json(USERS_FILE)
    if "users" not in data:
        data = {"next_id": 1, "users": []}
    # Validaciones únicas
    if any(u["username"].lower() == req.username.lower() for u in data["users"]):
        raise HTTPException(status_code=400, detail="Username ya existe")
    if any(u["email"].lower() == req.email.lower() for u in data["users"]):
        raise HTTPException(status_code=400, detail="Email ya registrado")
    if len(req.password) < 8:
        raise HTTPException(status_code=400, detail="La contraseña debe tener al menos 8 caracteres")
    # Crear usuario
    new_user = {
        "id": data["next_id"],
        "username": req.username,
        "email": req.email,
        "password_hash": hash_password(req.password),
        "roles": ["client"],
        "name": req.username,
        "avatar_url": None,
        "preferences": {"language": "es", "notifications": True},
    }
    data["users"].append(new_user)
    data["next_id"] += 1
    write_json(USERS_FILE, data)
    return {"message": "Usuario registrado correctamente", "user_id": new_user["id"]}

# ----------------------------
# E_003: Login
# ----------------------------
@router.post("/login")
def login(req: LoginRequest):
    data = read_json(USERS_FILE)
    user = next(
        (u for u in data.get("users", []) 
         if u["username"].lower() == req.username_or_email.lower() 
         or u["email"].lower() == req.username_or_email.lower()),
        None
    )
    if not user or not verify_password(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    # Generar token temporal (simulación)
    token = secrets.token_urlsafe(16)
    return {"message": "Login exitoso", "token": token, "user_id": user["id"], "roles": user["roles"]}

# ----------------------------
# E_003: Recuperación de contraseña
# ----------------------------
@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest):
    data = read_json(USERS_FILE)
    user = next((u for u in data.get("users", []) if u["email"].lower() == req.email.lower()), None)
    if not user:
        raise HTTPException(status_code=404, detail="Email no encontrado")
    # Generar contraseña temporal y mostrar en consola (simulación)
    temp_password = secrets.token_urlsafe(8)
    user["password_hash"] = hash_password(temp_password)
    write_json(USERS_FILE, data)
    print(f"[Simulación] Contraseña temporal para {user['email']}: {temp_password}")
    return {"message": "Se ha generado una contraseña temporal. Revisa la consola para verla (simulación)."}

# ----------------------------
# Endpoints de perfil (E_004)
# ----------------------------
@router.get("/{user_id}", response_model=ProfileResponse)
def get_profile(user_id: int):
    data = read_json(USERS_FILE)
    user = next((u for u in data.get("users", []) if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return {
        "id": user["id"],
        "username": user["username"],
        "email": user["email"],
        "name": user.get("name", ""),
        "avatar_url": user.get("avatar_url"),
        "preferences": user.get("preferences", {"language": "es", "notifications": True}),
    }

@router.patch("/{user_id}")
def update_profile(user_id: int, req: ProfileUpdateRequest):
    data = read_json(USERS_FILE)
    user = next((u for u in data.get("users", []) if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # Actualizar campos si se entregan
    if req.name:
        user["name"] = req.name
    if req.avatar_url:
        user["avatar_url"] = str(req.avatar_url)
    if req.preferences:
        user["preferences"] = req.preferences.dict()

    write_json(USERS_FILE, data)
    return {"message": "Perfil actualizado correctamente"}
