// Nuevo turno (personal y profesionales): al escribir un DNI completo, muestra
// el nombre del paciente para confirmar que es la persona correcta.
// Es solo una ayuda: el servidor vuelve a validar el DNI al reservar.
(function () {
  const form = document.getElementById("form-turno");
  const campo = document.getElementById("cliente_dni");
  const salida = document.getElementById("paciente-nombre");
  if (!form || !campo || !salida) return;

  let pedido = 0;

  function mostrar(texto, encontrado) {
    salida.hidden = !texto;
    salida.textContent = texto;
    salida.classList.toggle("no-encontrado", !encontrado);
  }

  async function consultar() {
    const dni = campo.value.replace(/[.\s-]/g, "");
    if (!/^\d{7,8}$/.test(dni)) {
      mostrar("", true);
      return;
    }
    const numero = ++pedido;
    try {
      const respuesta = await fetch(`${form.dataset.apiPaciente}?dni=${encodeURIComponent(dni)}`, {
        headers: { Accept: "application/json" },
      });
      if (numero !== pedido) return; // llegó tarde: el DNI ya cambió
      const datos = await respuesta.json();
      if (respuesta.ok) mostrar(`Paciente: ${datos.nombre}`, true);
      else mostrar(datos.error || "No encontramos un paciente con ese DNI.", false);
    } catch (error) {
      if (numero === pedido) mostrar("No pudimos verificar el DNI. Igual lo vamos a validar al reservar.", false);
    }
  }

  campo.addEventListener("input", consultar);
  if (campo.value) consultar();
})();
