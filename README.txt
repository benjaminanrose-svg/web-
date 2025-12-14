# Instalar
# Linux / macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate

pip install fastapi uvicorn pydantic bcrypt python-multipart qrcode pillow

# Iniciar aplicación con
uvicorn app.main:app --reload

# Para utilizar los endpoints con HTML form es encesario usar JS para interceptar evento submit y prearar la invocación al endpoint

# Ejemplo de HTML
<form id="signupForm">
  <input type="text" name="username" placeholder="Username" required>
  <input type="email" name="email" placeholder="Email" required>
  <input type="password" name="password" placeholder="Password" required>
  <button type="submit">Registrar</button>
</form>
<div id="message"></div>

"Ejemplo de JS
document.getElementById("signupForm").addEventListener("submit", async (e) => {
  e.preventDefault(); // Evita recargar la página

  const formData = new FormData(e.target);          // Captura los datos del form
  const body = Object.fromEntries(formData.entries()); // Convierte a objeto JS

  const res = await fetch("/users/signup", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(body)  // Envía como JSON
  });

  const data = await res.json();
  document.getElementById("message").textContent = 
      res.ok ? "Usuario creado: " + data.user_id : "Error: " + data.detail;
});

# Ejemplo de archivo con letras de canción
"lyrics": [
  {"time": 0, "text": "Primer verso"},
  {"time": 5, "text": "Siguiente línea"},
  {"time": 10, "text": "Coro..."}
]

# Épicas E_007 y E_012 se simulan en lado cliente. 
# E007: La reproducción de música se simula con un temporizador JS en tiempo real ajustado a la duración de la canción que se reproduce. 
# E_012: Las notificaciones de emisoras online offline se simula en el lado cliente.

