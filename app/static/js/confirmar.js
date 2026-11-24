// Pide confirmación antes de enviar formularios con data-confirmar (por ejemplo, cancelar un turno).
document.addEventListener("submit", (evento) => {
  const mensaje = evento.target.dataset.confirmar;
  if (mensaje && !window.confirm(mensaje)) evento.preventDefault();
});
