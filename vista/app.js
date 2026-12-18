import { cargarComponente } from "./componentes/registro.js";

// El repositorio de datos se declara en index.html (<meta name="repositorio">)
// para que una copia institucional apunte a sus propios archivos.
export const RAW_ROOT = document.querySelector('meta[name="repositorio"]')?.content
  ?? "https://raw.githubusercontent.com/mauforonda/juventudes/refs/heads/main/";
const INDEX_URL = "indice.json";
const CALIDAD_URL = "datos/calidad.json";
const TRAMOS = {
  "16-28": [16, 28],
  "16-24": [16, 24],
  "25-28": [25, 28],
  "16-18": [16, 18],
  "19-24": [19, 24],
};
const NIVELES = {
  confiable: ["Confiable", "cv de hasta 15%"],
  precaucion: ["Usar con cautela", "cv entre 15% y 30%"],
  no_confiable: ["No confiable", "cv mayor a 30%"],
  insuficiente: ["Muestra insuficiente", "menos de 30 casos"],
  sin_cv: ["Sin dato de precisión", ""],
};
const MUNICIPALITIES_URL = `${RAW_ROOT}diccionarios/municipios.csv`;
// El contador se declara en index.html (<meta name="contador">); vacío lo desactiva.
const COUNTER_URL = document.querySelector('meta[name="contador"]')?.content ?? "";
const BATCH_SIZE = 30;
const TABLE_BATCH_SIZE = 60;

function count(path) {
  if (!COUNTER_URL) return;
  fetch(COUNTER_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ path }),
    keepalive: true,
  }).catch(() => {});
}

count("/");

function countIndicatorCsv(url) {
  const match = url.match(/\/indicadores\/([^/]+)\/resultados\.csv(?:[?#]|$)/);
  if (!match) return;

  count(`/indicador/${match[1]}`);
}

const input = document.querySelector("#search input");
const clearButton = document.querySelector("#search button");
const searchBox = document.querySelector("#search");
const catalogue = document.querySelector("#catalogue");
const groups = document.querySelector("#groups");
const list = document.querySelector("#datasets");
const empty = document.querySelector("#empty");
const catalogueSentinel = document.querySelector("#catalogue-sentinel");

let indicators = [];
let filtered = [];
let shown = 0;
let municipalityMaps = { municipalities: new Map(), departments: new Map() };
let datasetActivo = null;
let grupoActivo = null;
let calidad = { indicadores: {} };
let resumenes = new Map();
let tramoActivo = "16-28";
const tramoSelect = document.querySelector("#tramo");

const normalize = value => String(value ?? "")
  .normalize("NFD")
  .replace(/[\u0300-\u036f]/g, "")
  .toLocaleLowerCase("es");

function parseCsv(text) {
  const rows = [[]];
  let value = "";
  let quoted = false;

  for (let index = 0; index < text.length; index += 1) {
    const character = text[index];
    if (character === '"' && quoted && text[index + 1] === '"') {
      value += '"';
      index += 1;
    } else if (character === '"') {
      quoted = !quoted;
    } else if (character === "," && !quoted) {
      rows.at(-1).push(value);
      value = "";
    } else if ((character === "\n" || character === "\r") && !quoted) {
      if (character === "\r" && text[index + 1] === "\n") index += 1;
      rows.at(-1).push(value);
      value = "";
      rows.push([]);
    } else {
      value += character;
    }
  }
  rows.at(-1).push(value);
  return rows.filter(row => row.some(cell => cell !== ""));
}

function formatValue(value, column) {
  const clean = String(value ?? "").trim();
  if (!clean) return "—";
  if (column === "codigo_municipio") {
    return municipalityMaps.municipalities.get(clean) ?? clean;
  }
  if (column === "departamento" || column === "codigo_departamento") {
    return municipalityMaps.departments.get(clean) ?? clean;
  }
  if (/^-?\d+\.\d+$/.test(clean)) {
    return Number(clean).toLocaleString("es-BO", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  }
  return clean;
}

async function fetchChecked(url, type = "text") {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`No se pudo cargar ${url} (${response.status})`);
  const data = type === "json" ? await response.json() : await response.text();
  countIndicatorCsv(url);
  return data;
}

async function loadMunicipalityMaps() {
  const rows = parseCsv(await fetchChecked(MUNICIPALITIES_URL));
  const [headers, ...values] = rows;
  const position = Object.fromEntries(headers.map((header, index) => [header, index]));
  const municipalities = new Map();
  const departments = new Map();

  values.forEach(row => {
    municipalities.set(row[position.codigo_municipio], row[position.municipio]);
    departments.set(row[position.codigo_departamento], row[position.departamento]);
    departments.set(row[position.departamento], row[position.departamento]);
  });
  municipalityMaps = { municipalities, departments };
}

function metadataMarkup(ficha, slug) {
  const gestiones = calidad.indicadores[slug]?.gestiones ?? [];
  const desagregaciones = ficha.desagregaciones ? [].concat(ficha.desagregaciones).join(", ") : "";
  // Primero lo que necesita cualquier lector; después, el detalle del cálculo.
  // Todo va en una sola lista: la ficha ya está dentro de un desplegable.
  const fields = [
    ["Qué mide", ficha.objetivo],
    ["A quiénes cubre", ficha.poblacion_objetivo],
    ["Fuente", ficha.fuente],
    ["Años disponibles", gestiones.join(", ")],
    ["Unidad de medida", ficha.unidad_medida],
    ["Definición operativa", ficha.descripcion_operativa],
    ["Cómo se calcula", ficha.metodo],
    ["Desagregaciones", desagregaciones],
  ].filter(([, value], i) => i < 4 || value);
  const dl = document.createElement("dl");
  dl.className = "metadata-grid";
  fields.forEach(([label, value]) => {
    const item = document.createElement("div");
    const dt = document.createElement("dt");
    const dd = document.createElement("dd");
    dt.textContent = label;
    dd.textContent = value || "—";
    item.append(dt, dd);
    dl.append(item);
  });
  return dl;
}

const pct = valor => valor == null ? "—" : `${valor.toLocaleString("es-BO", { minimumFractionDigits: 1, maximumFractionDigits: 1 })}%`;

function intervalo(dato) {
  if (dato?.valor == null || dato.cv == null) return "";
  const margen = 1.96 * dato.cv * dato.valor;
  const fmt = valor => valor.toLocaleString("es-BO", { maximumFractionDigits: 1 });
  return `entre ${fmt(Math.max(0, dato.valor - margen))} y ${fmt(Math.min(100, dato.valor + margen))}`;
}

function etiquetaNivel(nivel) {
  const [texto, detalle] = NIVELES[nivel] ?? [nivel, ""];
  const span = document.createElement("span");
  span.className = `nivel nivel-${nivel}`;
  span.textContent = texto;
  if (detalle) span.title = detalle;
  return span;
}

function calidadMarkup(slug) {
  const info = calidad.indicadores[slug];
  if (!info) return null;
  const section = document.createElement("section");
  section.className = "calidad-section";
  info.avisos?.forEach(aviso => {
    const p = document.createElement("p");
    p.className = `aviso aviso-${aviso.tipo}`;
    p.textContent = aviso.texto;
    section.append(p);
  });
  const encuesta = info.encuesta;
  const grupo = encuesta?.grupos?._;
  if (grupo) {
    const titulo = document.createElement("h3");
    titulo.textContent = "Precisión del dato";
    const intro = document.createElement("p");
    intro.className = "nota";
    const bolivia = grupo.bolivia;
    intro.textContent = `Es una encuesta: cada cifra es una estimación con margen de error. `
      + `En Bolivia el valor es ${pct(bolivia.valor)}; con 95% de confianza está ${intervalo(bolivia)}. `
      + `Los valores marcados como no confiables no deben usarse para comparar ni para decidir.`;
    const tabla = document.createElement("table");
    tabla.className = "tabla-calidad";
    tabla.innerHTML = "<thead><tr><th>Territorio o grupo</th><th>Valor</th><th>Rango probable (95%)</th><th>Casos</th><th>Confiabilidad</th></tr></thead><tbody></tbody>";
    const cuerpo = tabla.querySelector("tbody");
    const fila = (nombre, dato) => {
      const tr = document.createElement("tr");
      [nombre, pct(dato.valor), intervalo(dato).replace("entre ", "").replace(" y ", " – ") || "—", dato.n.toLocaleString("es-BO")].forEach(texto => {
        const td = document.createElement("td");
        td.textContent = texto;
        tr.append(td);
      });
      const td = document.createElement("td");
      td.append(etiquetaNivel(dato.nivel));
      tr.append(td);
      if (dato.nivel === "no_confiable" || dato.nivel === "insuficiente") tr.className = "debil";
      cuerpo.append(tr);
    };
    fila("Bolivia", bolivia);
    Object.entries(grupo.departamento)
      .sort((a, b) => Number(a[0]) - Number(b[0]))
      .forEach(([codigo, dato]) => fila(municipalityMaps.departments.get(codigo) ?? codigo, dato));
    Object.entries(grupo.area).forEach(([clave, dato]) => fila(`Área ${clave}`, dato));
    Object.entries(grupo.sexo).forEach(([clave, dato]) => fila(clave === "mujer" ? "Mujeres" : "Hombres", dato));
    Object.entries(grupo.edad).forEach(([clave, dato]) => fila(`${clave.replace("-", " a ")} años`, dato));
    const pie = document.createElement("p");
    pie.className = "nota";
    pie.textContent = encuesta.exacto
      ? "La precisión de Bolivia, los departamentos, el área y el sexo se calculó con los microdatos y el diseño muestral (estratos y conglomerados). La de los tramos de edad es aproximada."
      : `La precisión de cada agregado es aproximada (efecto de diseño ${String(encuesta.deff).replace(".", ",")}), a partir de la precisión publicada por celda. Será exacta cuando el cálculo se rehaga con los microdatos.`;
    const wrap = document.createElement("div");
    wrap.className = "table-wrap";
    wrap.append(tabla);
    section.append(titulo, intro, wrap, pie);
  } else if (encuesta) {
    const p = document.createElement("p");
    p.className = "nota";
    p.textContent = "Es una encuesta con resultados por categoría. Revisa la columna cv de la tabla: por encima de 0,30 el valor no es confiable.";
    section.append(p);
  }
  return section.childElementCount ? section : null;
}

function graficoSerie(puntos, u = "%") {
  const ancho = 520, alto = 180, margen = { izq: 40, der: 16, arr: 14, aba: 26 };
  const validos = puntos.filter(p => p.valor != null && p.nivel !== "insuficiente");
  if (validos.length < 2) return null;
  const bajos = validos.map(p => p.valor - 1.96 * (p.cv ?? 0) * p.valor);
  const altos = validos.map(p => p.valor + 1.96 * (p.cv ?? 0) * p.valor);
  const tope = u === "%" ? 100 : Infinity;
  let min = Math.max(0, Math.min(...bajos)), max = Math.min(tope, Math.max(...altos));
  if (max - min < 4) { min = Math.max(0, min - 2); max = Math.min(tope, max + 2); }
  const anios = validos.map(p => p.anio);
  const x = anio => margen.izq + (anio - anios[0]) / Math.max(1, anios.at(-1) - anios[0]) * (ancho - margen.izq - margen.der);
  const y = valor => margen.arr + (1 - (valor - min) / (max - min)) * (alto - margen.arr - margen.aba);
  const banda = validos.map((p, i) => `${x(p.anio)},${y(altos[i])}`).join(" ")
    + " " + validos.map((p, i) => `${x(p.anio)},${y(bajos[i])}`).reverse().join(" ");
  const linea = validos.map(p => `${x(p.anio)},${y(p.valor)}`).join(" ");
  const fmt = v => v.toLocaleString("es-BO", { maximumFractionDigits: 1 });
  const svg = `<svg viewBox="0 0 ${ancho} ${alto}" role="img" aria-label="Evolución del valor de Bolivia">
    <polygon points="${banda}" fill="var(--accent)" opacity="0.12"></polygon>
    <polyline points="${linea}" fill="none" stroke="var(--accent)" stroke-width="2"></polyline>
    ${validos.map(p => `<circle cx="${x(p.anio)}" cy="${y(p.valor)}" r="3.5" fill="${p.nivel === "no_confiable" ? "var(--background)" : "var(--accent)"}" stroke="var(--accent)"></circle>
      <text x="${x(p.anio)}" y="${y(p.valor) - 8}" text-anchor="middle" font-size="11" fill="var(--ink)">${fmt(p.valor)}${u === "%" ? "%" : ""}</text>
      <text x="${x(p.anio)}" y="${alto - 8}" text-anchor="middle" font-size="11" fill="var(--muted)">${p.anio}</text>`).join("")}
    <text x="4" y="${y(max) + 4}" font-size="10" fill="var(--muted)">${fmt(max)}${u === "%" ? "%" : ""}</text>
    <text x="4" y="${y(min) + 4}" font-size="10" fill="var(--muted)">${fmt(min)}${u === "%" ? "%" : ""}</text>
  </svg>`;
  const div = document.createElement("div");
  div.className = "grafico-serie";
  div.innerHTML = svg;
  return div;
}

function serieMarkup(slug) {
  const serie = calidad.indicadores[slug]?.serie?._;
  if (!serie || Object.keys(serie).length < 2) return null;
  const anios = Object.keys(serie).map(Number).sort((a, b) => a - b);
  const section = document.createElement("section");
  section.className = "calidad-section serie-section";
  const titulo = document.createElement("h3");
  titulo.textContent = `Evolución ${anios[0]}–${anios.at(-1)}`;
  const usables = anios.filter(a => serie[a].bolivia && serie[a].bolivia.nivel !== "insuficiente");
  if (usables.length < 2) return null;
  const primero = serie[usables[0]].bolivia, ultimo = serie[usables.at(-1)].bolivia;
  const registro = primero.cv == null;
  const u = (calidad.indicadores[slug]?.escala ?? 100) === 100 ? "%" : " por 10.000";
  const diferencia = ultimo.valor - primero.valor;
  const se = Math.sqrt(((primero.cv ?? 0) * primero.valor) ** 2 + ((ultimo.cv ?? 0) * ultimo.valor) ** 2);
  const significativo = registro || (se && Math.abs(diferencia) > 1.96 * se);
  const nota = document.createElement("p");
  nota.className = "nota";
  const fmt = v => v.toLocaleString("es-BO", { maximumFractionDigits: 1 });
  nota.textContent = `En Bolivia pasó de ${fmt(primero.valor)}${u} en ${usables[0]} a ${fmt(ultimo.valor)}${u} en ${usables.at(-1)} `
    + `(${diferencia > 0 ? "+" : ""}${fmt(diferencia)} ${u === "%" ? "puntos" : "por 10.000"}). `
    + (registro ? "Es un registro administrativo: no tiene margen de error de muestra, pero depende de la cobertura y del registro de los servicios." : significativo ? "" : "La diferencia es pequeña y puede deberse al margen de error.");
  nota.title = "La banda sombreada es el rango probable al 95%. Faltan años cuando la pregunta no era comparable o la muestra era insuficiente; un punto vacío indica un valor poco confiable.";
  section.append(titulo, nota);
  const grafico = graficoSerie(anios.map(anio => ({ anio, ...serie[anio].bolivia })), u);
  if (grafico) section.append(grafico);
  const tabla = document.createElement("table");
  tabla.className = "tabla-calidad";
  tabla.innerHTML = `<thead><tr><th>Departamento</th>${anios.map(a => `<th>${a}</th>`).join("")}</tr></thead><tbody></tbody>`;
  const cuerpo = tabla.querySelector("tbody");
  const codigos = [...new Set(anios.flatMap(a => Object.keys(serie[a].departamento)))].sort((a, b) => a - b);
  const filas = [["Bolivia", anios.map(a => serie[a].bolivia)],
    ...codigos.map(c => [municipalityMaps.departments.get(c) ?? c, anios.map(a => serie[a].departamento[c])])];
  filas.forEach(([nombre, datos]) => {
    const tr = document.createElement("tr");
    const th = document.createElement("td");
    th.textContent = nombre;
    tr.append(th);
    datos.forEach(dato => {
      const td = document.createElement("td");
      td.textContent = dato?.valor == null ? "—" : `${fmt(dato.valor)}${u === "%" ? "%" : ""}`;
      if (dato && ["no_confiable", "insuficiente"].includes(dato.nivel)) {
        td.className = "gris";
        td.title = "Valor poco confiable";
      }
      tr.append(td);
    });
    cuerpo.append(tr);
  });
  const wrap = document.createElement("div");
  wrap.className = "table-wrap";
  wrap.append(tabla);
  section.append(desplegable("Ver la evolución por departamento", wrap));
  return section;
}

function desplegable(titulo, contenido) {
  const details = document.createElement("details");
  details.className = "desplegable";
  const summary = document.createElement("summary");
  summary.textContent = titulo;
  details.append(summary, contenido);
  return details;
}

function resumenMarkup(slug) {
  const ind = resumenes.get(slug);
  if (!ind) return null;
  const section = document.createElement("section");
  section.className = "resumen-simple";
  const v = ind.bolivia;
  const fmt = x => x.toLocaleString("es-BO", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const peor = Object.entries(ind.dep).filter(([, d]) => d.ok)
    .sort((a, b) => (ind.polaridad === 1 ? 1 : -1) * (a[1].v - b[1].v))[0];
  const u = ind.u && ind.u.trim() !== "%" ? ind.u : "%";
  section.innerHTML = `<div class="cifra">${fmt(v)}${u}</div><p class="frase"></p><p class="nota"></p>`;
  section.querySelector(".frase").textContent = ind.frase.replace("{n}", Math.round(v));
  const partes = [`Bolivia, ${ind.fuente}.`];
  if (peor) partes.push(`${ind.polaridad ? "Situación más difícil" : "Valor más alto"}: ${municipalityMaps.departments.get(peor[0]) ?? peor[0]} (${fmt(peor[1].v)}${u}).`);
  section.querySelector(".nota").textContent = partes.join(" ");
  return section;
}

function filtrarTramo(objects) {
  const [desde, hasta] = TRAMOS[tramoActivo];
  if (tramoActivo === "16-28") return objects;
  return objects.filter(row => {
    if (row.edad === undefined || row.edad === "") return true;
    const edad = Number(row.edad);
    return edad >= desde && edad <= hasta;
  });
}

function descargarCsv(rows, slug) {
  const csv = rows.map(row => row.map(value => {
    const clean = String(value ?? "");
    return /[",\n\r]/.test(clean) ? `"${clean.replaceAll('"', '""')}"` : clean;
  }).join(",")).join("\r\n");
  const url = URL.createObjectURL(new Blob(["\ufeff", csv], { type: "text/csv;charset=utf-8" }));
  const enlace = document.createElement("a");
  enlace.href = url;
  enlace.download = `${slug}.csv`;
  enlace.click();
  setTimeout(() => URL.revokeObjectURL(url), 0);
}

function resultsTable(rows, fieldDescriptions = {}, slug) {
  const [headers = [], ...values] = rows;
  const section = document.createElement("section");
  section.className = "results-section";

  const wrapper = document.createElement("div");
  wrapper.className = "table-wrap";
  wrapper.tabIndex = 0;
  wrapper.setAttribute("role", "region");
  wrapper.setAttribute("aria-label", "Tabla de resultados");
  const table = document.createElement("table");
  const thead = document.createElement("thead");
  const headerRow = document.createElement("tr");
  headers.forEach(header => {
    const th = document.createElement("th");
    th.scope = "col";
    th.textContent = header.replaceAll("_", " ");
    if (fieldDescriptions[header]) th.title = fieldDescriptions[header];
    headerRow.append(th);
  });
  thead.append(headerRow);
  const tbody = document.createElement("tbody");
  const sentinelRow = document.createElement("tr");
  sentinelRow.className = "table-sentinel";
  const sentinelCell = document.createElement("td");
  sentinelCell.colSpan = Math.max(headers.length, 1);
  sentinelRow.append(sentinelCell);
  tbody.append(sentinelRow);
  table.append(thead, tbody);
  wrapper.append(table);
  section.append(wrapper);
  const download = document.createElement("button");
  download.className = "download-button";
  download.type = "button";
  download.textContent = "descarga";
  download.addEventListener("click", () => descargarCsv(rows, slug));
  section.append(download);

  let rowIndex = 0;
  const renderRows = () => {
    const fragment = document.createDocumentFragment();
    values.slice(rowIndex, rowIndex + TABLE_BATCH_SIZE).forEach(row => {
      const tr = document.createElement("tr");
      headers.forEach((header, columnIndex) => {
        const td = document.createElement("td");
        td.textContent = formatValue(row[columnIndex], header);
        if (header === "cv" && Number(row[columnIndex]) > 0.3) {
          td.className = "cv-alto";
          td.title = "Coeficiente de variación mayor a 30%: valor no confiable";
        }
        tr.append(td);
      });
      fragment.append(tr);
    });
    rowIndex = Math.min(rowIndex + TABLE_BATCH_SIZE, values.length);
    tbody.insertBefore(fragment, sentinelRow);
    sentinelRow.hidden = rowIndex >= values.length;
  };

  const observer = new IntersectionObserver(entries => {
    if (entries[0].isIntersecting && rowIndex < values.length) renderRows();
  }, { root: wrapper, rootMargin: "0px 0px 160px" });
  observer.observe(sentinelRow);
  renderRows();
  return section;
}

async function visualizations(config, rows, version = "", todas = rows) {
  if (!config) return null;
  const section = document.createElement("section");
  section.className = "visualizations";
  for (const definition of config) {
    const modulo = await cargarComponente(definition.tipo, version);
    const component = document.createElement("article");
    component.className = "visualization";
    if (modulo.layout) {
      component.style.minWidth = `${modulo.layout.minWidth}px`;
      component.style.minHeight = `${modulo.layout.minHeight}px`;
    }
    component.append(await modulo.render({ rows, todas, ...definition, version }));
    section.append(component);
  }
  return section;
}

async function actualizarVisualizaciones(version = "") {
  if (!datasetActivo?.article.classList.contains("open")) return;
  const section = await visualizations(datasetActivo.config, filtrarTramo(datasetActivo.rows), version, datasetActivo.todas);
  const nota = datasetActivo.article.querySelector(".tramo-nota");
  if (nota) {
    nota.hidden = tramoActivo === "16-28" || !datasetActivo.rows.some(row => row.edad !== undefined);
    nota.textContent = `Gráficos para jóvenes de ${tramoActivo.replace("-", " a ")} años.`;
  }
  const anterior = datasetActivo.article.querySelector(".visualizations");
  if (section?.childElementCount) {
    if (anterior) anterior.replaceWith(section);
    else datasetActivo.article.querySelector(".results-section").before(section);
  } else {
    anterior?.remove();
  }
}

async function actualizarConfiguracion(version) {
  if (!datasetActivo) return;
  const url = `configuraciones/${datasetActivo.indicator.slug}.json?v=${version}`;
  try {
    datasetActivo.config = await fetchChecked(url, "json");
  } catch {
    datasetActivo.config = null;
  }
  await actualizarVisualizaciones(version);
}

async function openDataset(article, indicator) {
  const button = article.querySelector(".dataset-summary");
  const shell = article.querySelector(".details-shell");
  const content = article.querySelector(".details-content");
  const opening = !article.classList.contains("open");

  article.classList.toggle("open", opening);
  button.setAttribute("aria-expanded", String(opening));
  if (!opening || article.dataset.loaded) return;

  content.innerHTML = '<div class="loading" role="status" aria-label="Cargando el indicador"><span></span></div>';
  try {
    const base = `${RAW_ROOT}indicadores/${indicator.slug}/`;
    const [ficha, csvText, config] = await Promise.all([
      fetchChecked(`${base}ficha.json`, "json"),
      fetchChecked(`${base}resultados.csv`),
      indicator.tiene_config
        ? fetchChecked(`configuraciones/${indicator.slug}.json`, "json")
        : Promise.resolve(null),
    ]);
    const rows = parseCsv(csvText);
    const [headers = [], ...values] = rows;
    const todas = values.map(row => Object.fromEntries(headers.map((header, index) => [header, row[index]])));
    // Los gráficos muestran la última gestión; la evolución va aparte.
    const ultima = Math.max(...todas.map(row => Number(row.gestion)).filter(Number.isFinite));
    const objects = Number.isFinite(ultima) ? todas.filter(row => Number(row.gestion) === ultima) : todas;
    const metadata = document.createElement("section");
    metadata.className = "metadata-section";
    metadata.append(metadataMarkup(ficha, indicator.slug));
    let visualizationSection = null;
    try {
      visualizationSection = await visualizations(config, filtrarTramo(objects), "", todas);
    } catch (error) {
      console.error(error);
    }
    // Primero lo esencial en lenguaje simple; lo técnico va en desplegables.
    const resumen = resumenMarkup(indicator.slug);
    content.replaceChildren(...(resumen ? [resumen] : []));
    const avisoTramo = document.createElement("p");
    avisoTramo.className = "nota tramo-nota";
    avisoTramo.hidden = tramoActivo === "16-28" || !objects.some(row => row.edad !== undefined);
    avisoTramo.textContent = `Gráficos para jóvenes de ${tramoActivo.replace("-", " a ")} años.`;
    content.append(avisoTramo);
    if (visualizationSection && visualizationSection.childElementCount) {
      content.append(visualizationSection);
    }
    // Las series nacionales ya muestran su evolución en el gráfico de líneas.
    const seccionSerie = calidad.indicadores[indicator.slug]?.nacional ? null : serieMarkup(indicator.slug);
    if (seccionSerie) content.append(seccionSerie);
    const tecnico = document.createElement("div");
    tecnico.className = "tecnico";
    tecnico.append(desplegable("Ficha técnica: definición, población y método", metadata));
    const seccionCalidad = calidadMarkup(indicator.slug);
    if (seccionCalidad) tecnico.append(desplegable("Precisión del dato y advertencias", seccionCalidad));
    tecnico.append(desplegable("Tabla de datos y descarga", resultsTable(rows, ficha.campos, indicator.slug)));
    content.append(tecnico);
    datasetActivo = { article, config, ficha, indicator, rows: objects, todas };
    article.dataset.loaded = "true";
  } catch (error) {
    content.innerHTML = "";
    const message = document.createElement("p");
    message.className = "error";
    message.innerHTML = "No se pudo cargar este indicador. Suele ser un corte de conexión: revisa tu internet, "
      + "cierra el indicador y vuelve a abrirlo. Si sigue fallando, sus datos están en "
      + '<a href="descargas.html">Datos abiertos</a>.';
    message.setAttribute("role", "alert");
    content.append(message);
    console.error(error);
  }
  shell.addEventListener("transitionend", () => {
    if (opening) shell.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }, { once: true });
}

function createDataset(indicator) {
  const article = document.createElement("article");
  article.className = "dataset";
  const detailsId = `details-${indicator.slug}`;
  article.innerHTML = `
    <button class="dataset-summary" type="button" aria-expanded="false" aria-controls="${detailsId}">
      <span class="top"><span class="name"></span><svg class="chevron" viewBox="0 0 16 16" aria-hidden="true"><path d="m4 6 4 4 4-4"></path></svg></span>
      <span class="page"></span>
      <span class="meta"></span>
    </button>
    <div class="details-shell" id="${detailsId}">
      <div class="details-content"></div>
    </div>`;
  article.querySelector(".name").textContent = indicator.nombre;
  article.querySelector(".page").textContent = indicator.definicion_conceptual;
  article.querySelector(".meta").textContent = indicator.fuente;
  const avisos = calidad.indicadores[indicator.slug]?.avisos ?? [];
  const insignias = [];
  if (avisos.some(aviso => aviso.tipo === "revisar_calculo")) insignias.push(["revisar", "Revisar cálculo"]);
  insignias.forEach(([clase, texto]) => {
    const span = document.createElement("span");
    span.className = `insignia insignia-${clase}`;
    span.textContent = texto;
    article.querySelector(".meta").append(" ", span);
  });
  article.querySelector(".dataset-summary").addEventListener("click", () => openDataset(article, indicator));
  return article;
}

function renderIndicators() {
  const batch = filtered.slice(shown, shown + BATCH_SIZE);
  const fragment = document.createDocumentFragment();
  batch.forEach(indicator => fragment.append(createDataset(indicator)));
  shown += batch.length;
  list.append(fragment);
}

function renderGroups(data) {
  const grupos = data.espacios_politica.map(grupo => ({ ...grupo, tipo: "espacio" }));
  const fragment = document.createDocumentFragment();
  grupos.forEach(grupo => {
    const button = document.createElement("button");
    button.className = "group-button";
    button.type = "button";
    button.textContent = grupo.nombre;
    button.setAttribute("aria-pressed", "false");
    button.addEventListener("click", () => {
      const clave = `${grupo.tipo}:${grupo.id}`;
      grupoActivo = grupoActivo?.clave === clave ? null : { clave, indicadores: new Set(grupo.indicadores) };
      groups.querySelectorAll(".group-button").forEach(elemento => {
        elemento.classList.toggle("selected", elemento === button && grupoActivo !== null);
        elemento.setAttribute("aria-pressed", String(elemento === button && grupoActivo !== null));
      });
      search();
    });
    fragment.append(button);
  });
  groups.replaceChildren(fragment);
}

function search() {
  const query = normalize(input.value.trim());
  const subset = grupoActivo
    ? indicators.filter(indicator => grupoActivo.indicadores.has(indicator.slug))
    : indicators;
  filtered = subset.filter(indicator => normalize([
    indicator.nombre,
    indicator.definicion_conceptual,
    indicator.fuente,
  ].join(" ")).includes(query));
  shown = 0;
  list.replaceChildren();
  catalogue.scrollTop = 0;
  searchBox.classList.toggle("has-value", Boolean(input.value));
  empty.hidden = filtered.length > 0;
  renderIndicators();
}

new IntersectionObserver(entries => {
  if (entries[0].isIntersecting) renderIndicators();
}, { root: catalogue, rootMargin: "0px 0px 300px" }).observe(catalogueSentinel);

input.addEventListener("input", search);
clearButton.addEventListener("click", () => {
  input.value = "";
  input.focus();
  search();
});

if (["localhost", "127.0.0.1", "::1"].includes(location.hostname)) {
  const liveReload = new EventSource("/__livereload");
  liveReload.addEventListener("message", async event => {
    const change = JSON.parse(event.data);
    if (change.tipo === "componente") await actualizarVisualizaciones(change.version);
    else if (change.tipo === "configuracion" && change.slugs.includes(datasetActivo?.indicator.slug)) {
      await actualizarConfiguracion(change.version);
    }
    else if (change.tipo === "recargar") location.reload();
  });
}

function abrirDesdeHash() {
  const slug = decodeURIComponent(location.hash.slice(1));
  const indicador = indicators.find(item => item.slug === slug);
  if (!indicador) return;
  input.value = indicador.nombre;
  search();
  const article = list.querySelector(".dataset");
  if (article) openDataset(article, indicador);
}

window.addEventListener("hashchange", abrirDesdeHash);

tramoSelect?.addEventListener("change", async () => {
  tramoActivo = tramoSelect.value;
  await actualizarVisualizaciones();
});

Promise.all([
  fetchChecked(INDEX_URL, "json"),
  loadMunicipalityMaps(),
  fetchChecked(CALIDAD_URL, "json").then(datos => { calidad = datos; }).catch(() => {}),
  fetchChecked("datos/resumen.json", "json")
    .then(datos => { resumenes = new Map(datos.indicadores.map(i => [i.slug, i])); })
    .catch(() => {}),
]).then(([data]) => {
  indicators = Object.values(data.indicadores).sort((a, b) =>
    a.slug.localeCompare(b.slug, "es", { numeric: true }));
  renderGroups(data);
  search();
  abrirDesdeHash();
}).catch(error => {
  empty.hidden = false;
  empty.textContent = "No se pudo cargar la lista de indicadores. Suele ser un corte de conexión: revisa tu internet y recarga la página.";
  console.error(error);
});
