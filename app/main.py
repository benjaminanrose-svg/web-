from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.startup import create_master_user
from app.api import users, songs, playlist, stations, metrics, karaoke, history, player, share_playlist, queue

app = FastAPI(title="EchoVibe")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================================
# SERVIR FRONTEND
# ================================
app.mount("/static", StaticFiles(directory="app/frontend"), name="static")

# ================================
# SERVIR AUDIOS LOCALES
# ================================
app.mount("/audio", StaticFiles(directory="app/frontend/audio"), name="audio")

# ================================
# LOGIN EN LA RAÍZ
# ================================
@app.get("/")
def root():
    return FileResponse("app/frontend/auth.html")

# ================================
# INDEX SERVIDO SIN /static/
# ================================
@app.get("/index.html")
def index_html():
    return FileResponse("app/frontend/index.html")

# OPCIONAL: RUTA /home
@app.get("/home")
def home():
    return FileResponse("app/frontend/index.html")

# ================================
# API
# ================================
app.include_router(users.router,        prefix="/api/users",     tags=["Usuarios"])
app.include_router(songs.router,        prefix="/api/songs",     tags=["Canciones"])
app.include_router(playlist.router,     prefix="/api/playlists", tags=["Playlists"])
app.include_router(stations.router,     prefix="/api/stations",  tags=["Mini-Emisoras"])
app.include_router(metrics.router,      prefix="/api/metrics",   tags=["Métricas"])
app.include_router(karaoke.router,      prefix="/api/karaoke",   tags=["Karaoke"])
app.include_router(history.router,      prefix="/api/history",   tags=["Historial"])
app.include_router(player.router,       prefix="/api/player",    tags=["Reproductor"])
app.include_router(share_playlist.router, prefix="/api/share",   tags=["Compartir Playlists"])
app.include_router(queue.router,        prefix="/api/queue",     tags=["Cola Temporal"])

@app.on_event("startup")
async def startup_event():
    create_master_user()
