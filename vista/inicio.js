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
  ["152", "indicadores"],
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
