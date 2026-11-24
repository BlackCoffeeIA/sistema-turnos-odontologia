// Carga los horarios realmente disponibles desde /api/disponibilidad.
// Es solo una ayuda visual: el servidor vuelve a validar el horario al reservar.
(function () {
  const form = document.getElementById("form-turno");
  if (!form) return;

  const selectHora = document.getElementById("hora");
  const estado = document.getElementById("hora-estado");
  const campoFecha = form.querySelector("[name=fecha]");
  const campoProfesional = form.querySelector("[name=profesional_dni]");
  const campoServicio = form.querySelector("[name=servicio_id]");
  const excluir = form.dataset.excluir;
  let pedidoActual = 0;

  function opcionUnica(texto) {
    selectHora.replaceChildren(new Option(texto, ""));
  }

  async function cargarHorarios() {
    const params = new URLSearchParams({ fecha: campoFecha.value });
    if (excluir) {
      params.set("excluir", excluir);
    } else {
      params.set("profesional", campoProfesional.value);
      params.set("servicio", campoServicio.value);
    }
    if (!campoFecha.value || (!excluir && (!campoProfesional.value || !campoServicio.value))) {
      opcionUnica(excluir ? "Elegí una fecha" : "Elegí profesional, servicio y fecha");
      estado.textContent = "";
      return;
    }

    const numero = ++pedidoActual;
    opcionUnica("Buscando horarios…");
    try {
      const respuesta = await fetch(`${form.dataset.api}?${params}`, { headers: { Accept: "application/json" } });
      if (numero !== pedidoActual) return; // llegó una respuesta vieja
      if (!respuesta.ok) throw new Error();
      const datos = await respuesta.json();

      if (datos.horarios.length === 0) {
        opcionUnica("Sin horarios libres");
        estado.textContent = "No hay horarios disponibles ese día. Probá con otra fecha.";
        return;
      }
      const seleccionada = selectHora.dataset.seleccionada;
      selectHora.replaceChildren(
        new Option("Elegí un horario", ""),
        ...datos.horarios.map((h) => new Option(h, h, false, h === seleccionada))
      );
      estado.textContent = `${datos.horarios.length} horario(s) disponible(s).`;
    } catch {
      opcionUnica("No se pudieron cargar los horarios");
      estado.textContent = "Revisá tu conexión e intentá de nuevo.";
    }
  }

  [campoFecha, campoProfesional, campoServicio].forEach((campo) => {
    if (campo) campo.addEventListener("change", cargarHorarios);
  });
  cargarHorarios();
})();
