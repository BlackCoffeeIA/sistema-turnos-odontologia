// «Estás acá» en la web pública: al bajar, se marca la parada visible en la
// línea de recorrido y su enlace del menú (aria-current="location").
(function () {
  const paradas = [...document.querySelectorAll(".parada[id]")];
  if (!paradas.length || !("IntersectionObserver" in window)) return;
  const enlaces = new Map(
    paradas.map((p) => [p.id, document.querySelector(`.nav-principal a[href$="#${p.id}"]`)])
  );

  function marcar(id) {
    paradas.forEach((p) => p.classList.toggle("activa", p.id === id));
    enlaces.forEach((enlace, clave) => {
      if (!enlace) return;
      if (clave === id) enlace.setAttribute("aria-current", "location");
      else enlace.removeAttribute("aria-current");
    });
  }

  // La parada activa es la que cruza una franja horizontal en el tercio superior de la pantalla.
  const observador = new IntersectionObserver(
    (entradas) => {
      const visibles = entradas.filter((e) => e.isIntersecting);
      if (visibles.length) marcar(visibles[0].target.id);
    },
    { rootMargin: "-30% 0px -60% 0px" }
  );
  paradas.forEach((p) => observador.observe(p));
})();

// Menús desplegables de la web pública y del panel (solo en pantallas chicas).
// Sin JavaScript, el CSS deja los menús siempre visibles.
document.querySelectorAll("[data-menu]").forEach((boton) => {
  const menu = document.getElementById(boton.dataset.menu);
  if (!menu) return;

  const cerrar = () => {
    menu.classList.remove("abierta");
    boton.setAttribute("aria-expanded", "false");
  };

  boton.addEventListener("click", () => {
    const abierto = menu.classList.toggle("abierta");
    boton.setAttribute("aria-expanded", String(abierto));
  });

  // Al tocar un enlace interno (#servicios, etc.) el menú se cierra.
  menu.addEventListener("click", (evento) => {
    if (evento.target.closest("a")) cerrar();
  });

  document.addEventListener("keydown", (evento) => {
    if (evento.key === "Escape" && menu.classList.contains("abierta")) {
      cerrar();
      boton.focus();
    }
  });
});
