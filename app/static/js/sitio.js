// Web pública: al bajar, el enlace del menú de la sección visible queda
// subrayado (aria-current="location").
(function () {
  const enlacesMenu = [...document.querySelectorAll('.nav-principal ul a[href*="#"]')];
  const secciones = enlacesMenu
    .map((a) => document.getElementById(a.hash.slice(1)))
    .filter(Boolean);
  if (!secciones.length || !("IntersectionObserver" in window)) return;
  const enlaces = new Map(secciones.map((s) => [s.id, enlacesMenu.find((a) => a.hash === `#${s.id}`)]));

  function marcar(id) {
    enlaces.forEach((enlace, clave) => {
      if (!enlace) return;
      if (clave === id) enlace.setAttribute("aria-current", "location");
      else enlace.removeAttribute("aria-current");
    });
  }

  // La sección activa es la que cruza una franja horizontal en el tercio superior de la pantalla.
  const observador = new IntersectionObserver(
    (entradas) => {
      const visibles = entradas.filter((e) => e.isIntersecting);
      if (visibles.length) marcar(visibles[0].target.id);
    },
    { rootMargin: "-30% 0px -60% 0px" }
  );
  secciones.forEach((s) => observador.observe(s));

  // El pie (#contacto) nunca llega a la franja: al llegar al final de la página se marca el último enlace.
  const ultima = secciones[secciones.length - 1].id;
  window.addEventListener("scroll", () => {
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) marcar(ultima);
  }, { passive: true });

  // Al tocar un enlace del menú, se marca enseguida (sin esperar al scroll).
  enlacesMenu.forEach((a) => a.addEventListener("click", () => marcar(a.hash.slice(1))));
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

// Selects que aplican el filtro al cambiar (reemplaza a onchange="", que la CSP bloquea).
document.querySelectorAll("select[data-autoenviar]").forEach((select) => {
  select.addEventListener("change", () => select.form.requestSubmit());
});
