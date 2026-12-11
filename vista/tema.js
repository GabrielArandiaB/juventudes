// Modo claro o nocturno. Se guarda la elección en el navegador.
// Va en <head> sin defer para aplicar el tema antes de pintar la página.
(function () {
  const CLAVE = "obs-tema";
  const raiz = document.documentElement;
  let guardado = null;
  try { guardado = localStorage.getItem(CLAVE); } catch (e) {}

  function aplicar(tema) {
    if (tema === "claro") raiz.dataset.tema = "claro";
    else delete raiz.dataset.tema;
    document.querySelectorAll("img[data-logo]").forEach(img => {
      img.src = tema === "claro" ? "assets/logo-claro.svg" : "assets/logo-oscuro.svg";
    });
    document.querySelectorAll(".selector-tema button").forEach(boton => {
      boton.setAttribute("aria-pressed", String(boton.dataset.tema === tema));
    });
  }

  const actual = () => (raiz.dataset.tema === "claro" ? "claro" : "nocturno");
  if (guardado === "claro") raiz.dataset.tema = "claro";

  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".obs-marca img").forEach(img => img.setAttribute("data-logo", ""));
    aplicar(actual());
    document.querySelectorAll(".selector-tema button").forEach(boton => {
      boton.addEventListener("click", () => {
        try { localStorage.setItem(CLAVE, boton.dataset.tema); } catch (e) {}
        aplicar(boton.dataset.tema);
      });
    });
  });
})();
