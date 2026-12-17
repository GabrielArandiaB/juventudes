// Muestra en todas las páginas la versión de los datos y la fecha de la última
// actualización del sitio. datos/version.json lo escribe construir_abiertos.py.
fetch("datos/version.json")
  .then(r => (r.ok ? r.json() : null))
  .then(v => {
    const el = document.getElementById("obs-actualizado");
    if (!v || !el) return;
    el.innerHTML = `Datos versión ${v.version} · Actualizado el ${v.fecha_sitio_texto} · <a href="acerca.html#calendario">Próximas actualizaciones</a>`;
  })
  .catch(() => {});
