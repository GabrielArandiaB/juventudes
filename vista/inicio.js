const CLAVES = [
  ["i078_pobreza_ingreso", "#d7261e"],
  ["i038_no_estudian_ni_trabajan", "#f5c400"],
  ["i062_acuerdo_laboral_verbal", "#d7261e"],
  ["i016_secundaria_concluida_jovenes", "#1f9a3a"],
];
const esc = t => String(t ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const fmt = v => v.toLocaleString("es-BO", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

const [resumen, evidencia] = await Promise.all([
  fetch("datos/resumen.json").then(r => r.json()),
  fetch("datos/evidencia.json").then(r => r.json()).catch(() => null),
]);
const porSlug = new Map(resumen.indicadores.map(i => [i.slug, i]));
const publicados = (evidencia?.evidencia ?? []).filter(e => e.estado === "publicado");

document.getElementById("stats").innerHTML = [
  ["2,6 M", "jóvenes de 16 a 28 años"],
  ["179", "indicadores"],
  [String(publicados.length), "estudios revisados"],
].map(([n, l]) => `<div class="stat"><b>${n}</b><span>${l}</span></div>`).join("");

document.getElementById("claves").innerHTML = CLAVES.map(([slug, color]) => {
  const ind = porSlug.get(slug);
  if (!ind) return "";
  let pie = ind.fuente;
  if (ind.cambio?.significativo) {
    pie = `${ind.cambio.diferencia > 0 ? "Subió" : "Bajó"} ${fmt(Math.abs(ind.cambio.diferencia))} puntos desde ${ind.cambio.desde} · ${ind.fuente}`;
  }
  return `<a class="clave" style="--c:${color};text-decoration:none;color:inherit" href="datos.html#breve">
    <b>${fmt(ind.bolivia)}%</b><p>${esc(ind.frase.replace("{n}", Math.round(ind.bolivia)))}</p><small>${esc(pie)}</small></a>`;
}).join("");

const institucion = e => e.institucion;
document.getElementById("ultimos").innerHTML = [...publicados]
  .sort((a, b) => b.ingreso.localeCompare(a.ingreso))
  .slice(0, 3)
  .map(e => `<a class="post" href="${e.url ? esc(e.url) : "evidencia.html#estudios"}">
    <span class="lab">${esc(e.anio)} · ${esc(institucion(e))}</span><h3>${esc(e.titulo)}</h3><p>${esc(e.resumen)}</p></a>`)
  .join("");

// ---------- ¿Qué mejora y qué empeora? (inspirado en mauforonda.github.io/precios) ----------
const UMBRAL = 0.5; // cambios menores a medio punto (o 0,5 por 10.000) se tratan como "casi igual"
const fmtCambio = v => v.toLocaleString("es-BO", { minimumFractionDigits: 1, maximumFractionDigits: 1, signDisplay: "exceptZero" });
const unidad = ind => (ind.u && ind.u !== "%" ? ind.u.trim() : "%");
const valorTxt = (v, ind) => `${fmt(v)}${unidad(ind) === "%" ? "%" : ""}`;

function filaCambio(ind) {
  const serie = (ind.serie ?? []).filter(p => p.ok !== false && p.v != null);
  if (serie.length < 2) return null;
  const c = ind.cambio;
  const enSerie = anio => serie.find(p => p.anio === anio);
  const antes = (c && enSerie(c.desde)) || serie[0];
  const ahora = (c && enSerie(c.hasta)) || serie[serie.length - 1];
  if (antes.anio === ahora.anio) return null;
  const dif = ahora.v - antes.v;
  let grupo;
  if ((c && !c.significativo) || Math.abs(dif) < UMBRAL) grupo = "igual";
  else if (!ind.polaridad) grupo = "otros";
  else grupo = dif * ind.polaridad > 0 ? "mejora" : "empeora";
  return { ind, serie, antes, ahora, dif, grupo };
}

function miniSerie(serie, grupo) {
  const xs = serie.map(p => p.anio), vs = serie.map(p => p.v);
  const [x0, x1, v0, v1] = [Math.min(...xs), Math.max(...xs), Math.min(...vs), Math.max(...vs)];
  const x = a => 3 + (a - x0) / Math.max(1, x1 - x0) * 74;
  const y = v => 19 - (v1 > v0 ? (v - v0) / (v1 - v0) : 0.5) * 16;
  const color = { mejora: "var(--grn2)", empeora: "#ff6b63", otros: "#6fa8e8", igual: "var(--soft)" }[grupo];
  const ultimo = serie[serie.length - 1];
  return `<svg class="mini" viewBox="0 0 84 22" aria-hidden="true">
    <polyline points="${serie.map(p => `${x(p.anio).toFixed(1)},${y(p.v).toFixed(1)}`).join(" ")}" fill="none" stroke="${color}" stroke-width="1.6" stroke-linejoin="round"></polyline>
    <circle cx="${x(ultimo.anio).toFixed(1)}" cy="${y(ultimo.v).toFixed(1)}" r="2.4" fill="${color}"></circle></svg>`;
}

const filasCambio = resumen.indicadores.map(filaCambio).filter(Boolean);
const GRUPOS = [
  ["mejora", "Mejoran"],
  ["empeora", "Empeoran"],
  ["otros", "Otros cambios"],
  ["igual", "Sin cambio claro"],
  ["todos", "Todos"],
];
const vistaCambios = { grupo: "empeora", orden: "cambio", sentido: -1, todos: false };
const MAX_FILAS = 8;

function pintarCambios() {
  const { grupo, orden, sentido } = vistaCambios;
  const clave = {
    nombre: f => f.ind.nombre,
    antes: f => f.antes.v,
    ahora: f => f.ahora.v,
    cambio: f => Math.abs(f.dif),
  }[orden];
  const lista = filasCambio
    .filter(f => grupo === "todos" || f.grupo === grupo)
    .sort((a, b) => {
      const [x, y] = [clave(a), clave(b)];
      return sentido * (typeof x === "string" ? x.localeCompare(y, "es") : x - y);
    });
  const visibles = vistaCambios.todos ? lista : lista.slice(0, MAX_FILAS);
  const flecha = f => (f.dif > 0 ? "↗" : "↘");
  document.querySelector("#cambios-tabla tbody").innerHTML = visibles.map(f => `
    <tr class="g-${f.grupo}">
      <td><a href="catalogo.html#${esc(f.ind.slug)}">${esc(f.ind.nombre)}</a><small>${esc(f.ind.fuente)}</small></td>
      <td class="num">${valorTxt(f.antes.v, f.ind)}<small>${f.antes.anio}</small></td>
      <td class="num">${valorTxt(f.ahora.v, f.ind)}<small>${f.ahora.anio}</small></td>
      <td class="num var">${fmtCambio(f.dif)} ${flecha(f)}<small>${unidad(f.ind) === "%" ? "puntos" : unidad(f.ind)}</small></td>
      <td class="serie-col">${miniSerie(f.serie, f.grupo)}</td>
    </tr>`).join("") || `<tr><td colspan="5" class="vacio">Por ahora ningún indicador cae en este grupo. Elige «Todos» para ver la lista completa.</td></tr>`;
  const mas = document.getElementById("cambios-mas");
  mas.hidden = lista.length <= MAX_FILAS;
  mas.textContent = vistaCambios.todos ? "Mostrar solo los primeros" : `Ver los ${lista.length} indicadores`;
  document.querySelectorAll("#cambios-filtros button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.grupo === grupo)));
  // aria-sort va en la celda de encabezado; la clase "orden" muestra la flecha en el botón.
  document.querySelectorAll("#cambios-tabla th button").forEach(b => {
    const th = b.closest("th"), activo = b.dataset.orden === orden;
    if (activo) th.setAttribute("aria-sort", sentido < 0 ? "descending" : "ascending");
    else th.removeAttribute("aria-sort");
    b.classList.toggle("orden", activo);
  });
}

document.getElementById("cambios-filtros").innerHTML = GRUPOS.map(([id, nombre]) => {
  const n = id === "todos" ? filasCambio.length : filasCambio.filter(f => f.grupo === id).length;
  return `<button type="button" class="filtro f-${id}" data-grupo="${id}">${nombre} <span>${n}</span></button>`;
}).join("");
document.querySelectorAll("#cambios-filtros button").forEach(b => b.addEventListener("click", () => {
  vistaCambios.grupo = b.dataset.grupo;
  vistaCambios.todos = false;
  pintarCambios();
}));
document.querySelectorAll("#cambios-tabla th button").forEach(b => b.addEventListener("click", () => {
  const orden = b.dataset.orden;
  vistaCambios.sentido = vistaCambios.orden === orden ? -vistaCambios.sentido : (orden === "nombre" ? 1 : -1);
  vistaCambios.orden = orden;
  pintarCambios();
}));
document.getElementById("cambios-mas").addEventListener("click", () => {
  vistaCambios.todos = !vistaCambios.todos;
  pintarCambios();
});
pintarCambios();
