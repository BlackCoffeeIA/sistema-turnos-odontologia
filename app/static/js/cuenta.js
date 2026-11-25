// Alta de cuentas: los datos del profesional solo se muestran si el rol elegido es Profesional.
// Sin JavaScript el bloque queda siempre visible (y el servidor ignora esos campos para otros roles).
(function () {
  const rol = document.getElementById("rol");
  const grupo = document.querySelector("[data-solo-rol]");
  if (!rol || !grupo) return;

  function actualizar() {
    grupo.hidden = rol.value !== grupo.dataset.soloRol;
  }

  rol.addEventListener("change", actualizar);
  actualizar();
})();
