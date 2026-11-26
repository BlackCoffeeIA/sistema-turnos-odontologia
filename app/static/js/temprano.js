// Se carga en <head> sin defer: marca que hay JavaScript antes de pintar la página
// (los menús móviles se pliegan solo si .js está presente). Es un archivo y no un
// <script> inline porque la política de contenido (CSP) bloquea los scripts inline.
document.documentElement.classList.add("js");
