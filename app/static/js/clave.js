// Botón "ojito" de los campos de contraseña: muestra u oculta lo escrito.
// aria-pressed le dice al lector de pantalla si la contraseña está visible.
document.querySelectorAll("[data-ver-clave]").forEach((boton) => {
  const campo = document.getElementById(boton.dataset.verClave);
  if (!campo) return;
  boton.hidden = false;
  boton.addEventListener("click", () => {
    const visible = campo.type === "password";
    campo.type = visible ? "text" : "password";
    boton.setAttribute("aria-pressed", String(visible));
    campo.focus();
  });
  // Al enviar vuelve a ocultarse, para que el navegador no la guarde ni la muestre como texto común.
  campo.form?.addEventListener("submit", () => {
    campo.type = "password";
    boton.setAttribute("aria-pressed", "false");
  });
});
