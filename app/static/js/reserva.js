// Recorrido de la reserva: marca como hechos los pasos completos y
// extiende el primero que falta («Estás acá» + qué hacer). Es solo una guía visual.
(function () {
  const form = document.getElementById("form-turno");
  const pasos = form ? [...form.querySelectorAll(".pasos-reserva [data-paso]")] : [];
  if (!pasos.length) return;

  function actualizar() {
    let actualMarcado = false;
    pasos.forEach((paso) => {
      const campo = form.querySelector(`[name="${paso.dataset.paso}"]`);
      const completo = Boolean(campo && campo.value);
      const esActual = !completo && !actualMarcado;
      paso.classList.toggle("hecho", completo);
      paso.classList.toggle("actual", esActual);
      if (esActual) {
        actualMarcado = true;
        paso.setAttribute("aria-current", "step");
      } else {
        paso.removeAttribute("aria-current");
      }
    });
  }

  form.addEventListener("input", actualizar);
  form.addEventListener("change", actualizar);
  // El selector de horarios se llena por fetch: observar cuando cambia su contenido.
  const hora = form.querySelector("[name=hora]");
  if (hora) new MutationObserver(actualizar).observe(hora, { childList: true });
  actualizar();
})();
