// users.js

// Mostrar mensajes bonitos
function showMessage(elementId, message, type = "info") {
  const el = document.getElementById(elementId);
  el.style.padding = "10px";
  el.style.borderRadius = "8px";

  if (type === "error") {
    el.style.color = "#ff6b6b";
  } else if (type === "success") {
    el.style.color = "#4ade80";
  } else {
    el.style.color = "#d1d1d1";
  }

  el.textContent = message;
}

// ======================================================
// REGISTRO
// ======================================================
document.getElementById("signupForm")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const username = document.getElementById("signupUsername").value;
  const email = document.getElementById("signupEmail").value;
  const password = document.getElementById("signupPassword").value;

  const res = await fetch(`${API_URL}/users/signup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, email, password })
  });

  const data = await res.json();

  if (!res.ok) {
    showMessage("signupResult", data.detail || "Error al registrarse", "error");
    return;
  }

  showMessage("signupResult", "Registro exitoso. Ahora puedes iniciar sesión.", "success");
});

// ======================================================
// LOGIN
// ======================================================
document.getElementById("loginForm")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const username_or_email = document.getElementById("loginUserOrEmail").value;
  const password = document.getElementById("loginPassword").value;

  const res = await fetch(`${API_URL}/users/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username_or_email, password })
  });

  const data = await res.json();

  if (!res.ok || !data.token) {
    showMessage("loginResult", data.detail || "Credenciales incorrectas", "error");
    return;
  }

  // Guardar token
  localStorage.setItem("authToken", data.token);

  // Mostrar mensaje previo a redirección
  showMessage("loginResult", "Ingreso exitoso. Redirigiendo...", "success");

  // ← CORREGIDO: faltaba cerrar el setTimeout
  setTimeout(() => {
    window.location.href = "/index.html";

  }, 800);
});
