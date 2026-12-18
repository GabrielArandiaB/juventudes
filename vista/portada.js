const DESTACADOS = [
  "i078_pobreza_ingreso",
  "i038_no_estudian_ni_trabajan",
  "i062_acuerdo_laboral_verbal",
  "i016_secundaria_concluida_jovenes",
  "i092_inseguridad_alimentaria",
  "i110_malestar_emocional_frecuente",
  "i128_embarazo_adolescencia",
  "i135_discriminacion_ultimo_anio",
  "i033_internet_hogar",
];
const CLAVES = DESTACADOS.slice(0, 4);
const FICHA_MUNICIPIO = [
  "i016_secundaria_concluida_jovenes",
  "i038_no_estudian_ni_trabajan",
  "i042_desempleo_juvenil",
  "i033_internet_hogar",
  "i087_acceso_agua_red",
  "i095_cobertura_seguro_salud",
];
const FICHA_DEPARTAMENTO = [
  "i078_pobreza_ingreso",
  "i038_no_estudian_ni_trabajan",
  "i062_acuerdo_laboral_verbal",
  "i092_inseguridad_alimentaria",
  "i110_malestar_emocional_frecuente",
  "i135_discriminacion_ultimo_anio",
];
const MIN_JOVENES_RANKING = 2000;

const $ = selector => document.querySelector(selector);
const fmt = (v, d = 1) => v == null ? "—" : v.toLocaleString("es-BO", { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (v, ind) => v == null ? "—" : `${fmt(v)}${ind?.u ?? "%"}`;
const frase = (ind, v) => ind.frase.replace("{n}", Math.round(v));
const esc = texto => String(texto).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

const [datos, topoMun, topoDep] = await Promise.all([
  fetch("datos/resumen.json").then(r => r.json()),
  fetch("datos/municipios_mini.topo.json").then(r => r.json()),
  fetch("datos/departamentos.json").then(r => r.json()),
]);
const porSlug = new Map(datos.indicadores.map(i => [i.slug, i]));
const DEP = datos.departamentos;
const MUN = datos.municipios;
const nombreTema = Object.fromEntries(datos.temas.map(t => [t.id, t.nombre]));

function textoCambio(ind) {
  const c = ind.cambio;
  if (!c) return "";
  if (!c.significativo) return `Sin cambio claro desde ${c.desde}.`;
  const verbo = c.diferencia > 0 ? "Subió" : "Bajó";
  return `${verbo} ${fmt(Math.abs(c.diferencia))} puntos desde ${c.desde}.`;
}

function claseCambio(ind) {
  const c = ind.cambio;
  if (!c?.significativo || !ind.polaridad) return "";
  return c.diferencia * ind.polaridad < 0 ? "sube" : "baja";
}

// ---------- Cifras clave ----------
$("#claves")?.replaceChildren(...CLAVES.map(slug => porSlug.get(slug)).filter(Boolean).map(ind => {
  const div = document.createElement("div");
  div.className = "clave";
  div.innerHTML = `<div class="num ${ind.polaridad < 0 ? "peor" : ""}">${pct(ind.bolivia, ind)}</div>
    <div class="txt">${esc(frase(ind, ind.bolivia))}</div>
    <div class="ten ${claseCambio(ind)}">${esc(textoCambio(ind) || `${ind.fuente}`)}</div>`;
  return div;
}));

// ---------- Mapa ----------
const sel = $("#ind-sel");
const temasOrden = datos.temas.map(t => t.id);
temasOrden.forEach(tema => {
  const grupo = document.createElement("optgroup");
  grupo.label = nombreTema[tema];
  // Las series que solo existen para Bolivia no tienen mapa.
  datos.indicadores.filter(i => i.temas[0] === tema && !i.nacional).forEach(i => grupo.append(new Option(i.nombre, i.slug)));
  if (grupo.children.length) sel.append(grupo);
});

const estado = { slug: "i038_no_estudian_ni_trabajan", nivel: "municipio", seleccion: null };
let mapa = null;
const tip = $("#tip");

function valoresActuales(ind, nivel) {
  if (nivel === "municipio") return ind.mun ?? {};
  return Object.fromEntries(Object.entries(ind.dep).map(([c, d]) => [c, d.ok ? d.v : null]));
}

function nombreTerritorio(codigo, nivel) {
  if (nivel === "departamento") return DEP[codigo];
  const m = MUN[codigo];
  return m ? `${m[0]} (${DEP[m[1]]})` : codigo;
}

function peores(ind, nivel, cuantos = 5) {
  const valores = Object.entries(valoresActuales(ind, nivel)).filter(([c, v]) => v != null
    && (nivel === "departamento" || (MUN[c]?.[2] ?? 0) >= MIN_JOVENES_RANKING));
  const signo = ind.polaridad === 1 ? 1 : -1;
  return valores.sort((a, b) => signo * (a[1] - b[1])).slice(0, cuantos);
}

// ---------- Leyenda: histograma con los colores del mapa ----------
// Los mismos colores que componentes/mapa3d.js (colorPara), en hexadecimal.
const COLORES = { rojo: "#d1495b", neutro: "#e9e4d8", verde: "#2a9d8f", azulClaro: "#cfe3f5", azul: "#1d5fa8" };
const aRgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mezclar = (a, b, t) => {
  const [x, y] = [aRgb(a), aRgb(b)];
  return `rgb(${x.map((c, i) => Math.round(c + (y[i] - c) * t)).join(",")})`;
};
function colorLeyenda(valor, referencia, polaridad, minimo, maximo) {
  if (!polaridad) return mezclar(COLORES.azulClaro, COLORES.azul, maximo > minimo ? (valor - minimo) / (maximo - minimo) : 0.5);
  const rango = Math.max(Math.abs(maximo - referencia), Math.abs(referencia - minimo), 1e-6);
  const t = Math.max(-1, Math.min(1, (valor - referencia) / rango)) * polaridad;
  return t >= 0 ? mezclar(COLORES.neutro, COLORES.verde, t) : mezclar(COLORES.neutro, COLORES.rojo, -t);
}

let ultimaLeyenda = null;
function pintarLeyenda(ind, valores, minimo, maximo, corto) {
  ultimaLeyenda = [ind, valores, minimo, maximo, corto];
  const W = 272, H = 58, BASE = 46, IZQ = 4, DER = W - 4;
  const lista = Object.entries(valores).filter(([, v]) => v != null);
  const x = v => IZQ + Math.max(0, Math.min(1, maximo > minimo ? (v - minimo) / (maximo - minimo) : 0.5)) * (DER - IZQ);
  const color = v => colorLeyenda(v, ind.bolivia, ind.polaridad, minimo, maximo);
  const elegido = estado.seleccion != null ? valores[estado.seleccion] : null;
  const nombres = estado.nivel === "municipio" ? "municipios" : "departamentos";
  let marcas = "";
  if (estado.nivel === "municipio") {
    // Histograma: cada barra junta municipios con valores parecidos.
    const N = 24, ancho = (maximo - minimo) / N || 1;
    const cuentas = Array(N).fill(0);
    lista.forEach(([, v]) => { cuentas[Math.max(0, Math.min(N - 1, Math.floor((v - minimo) / ancho)))] += 1; });
    const tope = Math.max(...cuentas, 1);
    const paso = (DER - IZQ) / N;
    const binElegido = elegido != null ? Math.max(0, Math.min(N - 1, Math.floor((elegido - minimo) / ancho))) : -1;
    marcas = cuentas.map((n, i) => {
      if (!n) return "";
      const h = Math.max(2, (n / tope) * (BASE - 6));
      const desde = minimo + i * ancho, hasta = desde + ancho;
      return `<rect x="${(IZQ + i * paso + 0.5).toFixed(1)}" y="${(BASE - h).toFixed(1)}" width="${(paso - 1).toFixed(1)}" height="${h.toFixed(1)}"
        rx="1" fill="${color(desde + ancho / 2)}" ${i === binElegido ? 'stroke="var(--ink)" stroke-width="1.5"' : ""}>
        <title>${n} ${n === 1 ? "municipio" : "municipios"} entre ${corto(desde)} y ${corto(hasta)}</title></rect>`;
    }).join("");
  } else {
    // Pocos territorios: un punto por departamento, que se puede tocar.
    marcas = lista.sort((a, b) => a[1] - b[1]).map(([codigo, v], i) =>
      `<circle class="punto-dep" data-codigo="${codigo}" cx="${x(v).toFixed(1)}" cy="${(BASE - 12 - (i % 3) * 11).toFixed(1)}" r="6"
        fill="${color(v)}" stroke="${codigo === estado.seleccion ? "var(--ink)" : "rgba(0,0,0,.35)"}" stroke-width="${codigo === estado.seleccion ? 2 : 1}">
        <title>${esc(DEP[codigo])}: ${corto(v)}</title></circle>`).join("");
  }
  const xb = x(ind.bolivia).toFixed(1);
  const referencia = `<line x1="${xb}" x2="${xb}" y1="2" y2="${BASE + 3}" stroke="var(--ink)" stroke-width="1" stroke-dasharray="2 2" opacity=".8"></line>`;
  const marcaElegido = elegido != null
    ? `<path d="M${x(elegido).toFixed(1)} ${BASE + 2} l-5 8 h10 z" fill="var(--yel, #f5c400)"></path>` : "";
  const nombreElegido = estado.seleccion != null
    ? (estado.nivel === "municipio" ? MUN[estado.seleccion]?.[0] : DEP[estado.seleccion]) : null;
  $("#leyenda").innerHTML = `
    <svg class="histo" viewBox="0 0 ${W} ${H}" role="img" aria-label="Cómo se reparten los ${nombres} según el indicador">
      <line x1="${IZQ}" x2="${DER}" y1="${BASE + 0.5}" y2="${BASE + 0.5}" stroke="var(--line)"></line>
      ${marcas}${referencia}${marcaElegido}
    </svg>
    <div class="extremos"><span>${lista.some(([, v]) => v < minimo) ? "≤ " : ""}${corto(minimo)}</span><span class="ref">┆ Bolivia ${corto(ind.bolivia)}</span><span>${lista.some(([, v]) => v > maximo) ? "≥ " : ""}${corto(maximo)}</span></div>
    <p class="leyenda-nota${nombreElegido && elegido != null ? "" : " explica"}">${nombreElegido && elegido != null
      ? `<span class="tri-elegido">▲</span> ${esc(nombreElegido)}: ${corto(elegido)}`
      : estado.nivel === "municipio" ? "Cada barra junta municipios con valores parecidos: más alta, más municipios."
      : "Cada punto es un departamento. Tócalo para ver su ficha."}</p>`;
  $("#leyenda").querySelectorAll(".punto-dep").forEach(p => p.addEventListener("click", () => elegir(p.dataset.codigo)));
}

function actualizarMapa() {
  const ind = porSlug.get(estado.slug);
  if (!ind.mun && estado.nivel === "municipio") estado.nivel = "departamento";
  $("#n-mun").disabled = !ind.mun;
  $("#n-mun").setAttribute("aria-pressed", String(estado.nivel === "municipio"));
  $("#n-dep").setAttribute("aria-pressed", String(estado.nivel === "departamento"));
  $("#nota-nivel").textContent = (ind.mun
    ? `${ind.fuente}.`
    : `${ind.fuente}. Las encuestas solo permiten comparar departamentos.`)
    + (ind.registro ? " Registro de atenciones en salud: el municipio es el del establecimiento; no mide cuántos adolescentes viven la situación." : "")
    + (ind.u && ind.u !== "%" ? " Valores por cada 10.000 adolescentes de 15 a 19 años." : "");
  const valores = valoresActuales(ind, estado.nivel);
  const corto = v => ind.u && ind.u !== "%" ? fmt(v) : pct(v, ind);
  const rango = mapa?.pintar({ valores, referencia: ind.bolivia, polaridad: ind.polaridad, nivel: estado.nivel });
  const numeros = Object.values(valores).filter(v => v != null);
  // Igual que el mapa: del percentil 2 al 98 cuando hay muchos territorios.
  const orden = [...numeros].sort((a, b) => a - b), corte = orden.length >= 30 ? Math.floor(orden.length * 0.02) : 0;
  const minimo = rango?.minimo ?? orden[corte], maximo = rango?.maximo ?? orden[orden.length - 1 - corte];
  pintarLeyenda(ind, valores, minimo, maximo, corto);
  const titulo = ind.polaridad ? "Situación más difícil" : "Valores más altos";
  $("#rank-t").textContent = `${titulo}${estado.nivel === "municipio" ? " (municipios con 2.000 jóvenes o más)" : ""}`;
  $("#rank").replaceChildren(...peores(ind, estado.nivel).map(([codigo, v]) => {
    const li = document.createElement("li");
    li.innerHTML = `${esc(nombreTerritorio(codigo, estado.nivel))} <span class="v">${pct(v, ind)}</span>`;
    li.addEventListener("click", () => elegir(codigo));
    return li;
  }));
  if (estado.seleccion) mostrarFicha(estado.seleccion);
}

function filaOtro(slug, codigo, nivel) {
  const ind = porSlug.get(slug);
  if (!ind) return "";
  const v = nivel === "municipio" ? ind.mun?.[codigo] : (ind.dep[codigo]?.ok ? ind.dep[codigo].v : null);
  if (v == null) return "";
  return `<div class="otro"><b>${pct(v, ind)}</b>${esc(ind.nombre)} <span class="v">(Bolivia ${pct(ind.bolivia, ind)})</span></div>`;
}

function mostrarFicha(codigo) {
  const ind = porSlug.get(estado.slug);
  const nivel = estado.nivel;
  const v = valoresActuales(ind, nivel)[codigo];
  const ficha = $("#ficha");
  const nombre = nivel === "municipio" ? MUN[codigo]?.[0] : DEP[codigo];
  const sub = nivel === "municipio"
    ? `Municipio de ${DEP[MUN[codigo]?.[1]]} · ${(MUN[codigo]?.[2] ?? 0).toLocaleString("es-BO")} jóvenes`
    : "Departamento";
  let comparacion = "";
  if (v != null) {
    const dif = v - ind.bolivia;
    comparacion = Math.abs(dif) < 0.5 ? "Casi igual que el promedio de Bolivia" :
      `${fmt(Math.abs(dif))} ${ind.u && ind.u !== "%" ? "por 10.000" : "puntos"} ${dif > 0 ? "más" : "menos"} que el promedio de Bolivia (${pct(ind.bolivia, ind)})`;
    if (nivel === "municipio") {
      const dep = ind.dep[MUN[codigo]?.[1]];
      if (dep?.ok) comparacion += ` y ${v > dep.v ? "más alto" : v < dep.v ? "más bajo" : "igual"} que ${DEP[MUN[codigo][1]]} (${pct(dep.v, ind)})`;
    }
    comparacion += ".";
  }
  const otros = (nivel === "municipio" ? FICHA_MUNICIPIO : FICHA_DEPARTAMENTO)
    .filter(s => s !== ind.slug).map(s => filaOtro(s, codigo, nivel)).join("");
  ficha.innerHTML = `<h3>${esc(nombre ?? codigo)}</h3><p class="sub">${esc(sub)}</p>
    ${v == null ? `<p class="frase">Sin dato suficiente para este indicador.</p>` : `
      <div class="grande">${pct(v, ind)}</div>
      <p class="frase">${esc(`En ${nombre}: ${frase(ind, v).charAt(0).toLowerCase()}${frase(ind, v).slice(1)}`)}</p>
      <p class="compara">${esc(comparacion)}</p>`}
    ${otros ? `<p class="eyebrow" style="margin-top:18px">Otros datos de ${esc(nombre)}</p><div class="otros">${otros}</div>` : ""}
    <p class="ficha-acciones"><a class="ficha-boton" href="reporte.html?nivel=${nivel}&codigo=${codigo}">Descargar el reporte de ${esc(nombre ?? codigo)} (PDF)</a></p>`;
  ficha.hidden = false;
}

function elegir(codigo) {
  estado.seleccion = codigo;
  mapa?.seleccionar(codigo);
  if (ultimaLeyenda) pintarLeyenda(...ultimaLeyenda);
  mostrarFicha(codigo);
  $("#ficha").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

try {
  // Misma versión que portada.js, para que el navegador no use un mapa guardado de antes.
  const { crearMapa3D } = await import(`./componentes/mapa3d.js${new URL(import.meta.url).search}`);
  mapa = crearMapa3D($("#lienzo"), {
    topoMunicipios: topoMun,
    topoDepartamentos: topoDep,
    alSeleccionar: codigo => elegir(codigo),
    alPasar: (codigo, evento) => {
      if (!codigo) { tip.hidden = true; return; }
      const ind = porSlug.get(estado.slug);
      const v = valoresActuales(ind, estado.nivel)[codigo];
      const rect = $("#lienzo").getBoundingClientRect();
      tip.textContent = `${nombreTerritorio(codigo, estado.nivel)}: ${v == null ? "sin dato" : pct(v, ind)}`;
      tip.style.left = `${Math.min(evento.clientX - rect.left + 12, rect.width - 180)}px`;
      tip.style.top = `${evento.clientY - rect.top + 12}px`;
      tip.hidden = false;
    },
  });
} catch (error) {
  console.error(error);
}
if (!mapa) $("#sin-3d").hidden = false;

sel.value = estado.slug;
sel.addEventListener("change", () => { estado.slug = sel.value; actualizarMapa(); });
// Flechas para pasar al indicador anterior o siguiente, como en el atlas urbano.
function pasoIndicador(delta) {
  const opciones = [...sel.options];
  const i = opciones.findIndex(o => o.value === sel.value);
  sel.value = opciones[(i + delta + opciones.length) % opciones.length].value;
  estado.slug = sel.value;
  actualizarMapa();
}
$("#ind-ant").addEventListener("click", () => pasoIndicador(-1));
$("#ind-sig").addEventListener("click", () => pasoIndicador(1));

// En pantallas angostas, el selector y la leyenda flotan sobre el mapa.
const angosta = window.matchMedia("(max-width: 820px)");
function ubicarControl() {
  const control = $("#control");
  if (angosta.matches) {
    control.classList.add("flotante");
    $("#lienzo").append(control);
  } else {
    control.classList.remove("flotante");
    $("#panel").prepend(control);
  }
}
angosta.addEventListener("change", ubicarControl);
ubicarControl();
$("#n-mun").addEventListener("click", () => { estado.nivel = "municipio"; estado.seleccion = null; $("#ficha").hidden = true; actualizarMapa(); });
$("#n-dep").addEventListener("click", () => { estado.nivel = "departamento"; estado.seleccion = null; $("#ficha").hidden = true; actualizarMapa(); });
const bGiro = $("#b-giro");
bGiro.addEventListener("click", () => {
  const activo = bGiro.getAttribute("aria-pressed") !== "true";
  bGiro.setAttribute("aria-pressed", String(activo));
  mapa?.girar(activo);
});
$("#b-arriba").addEventListener("click", () => { mapa?.desdeArriba(); bGiro.setAttribute("aria-pressed", "false"); });
$("#b-mas").addEventListener("click", () => mapa?.zoom(0.8));
$("#b-menos").addEventListener("click", () => mapa?.zoom(1.25));

const lista = $("#lista-mun");
Object.entries(MUN).sort((a, b) => a[1][0].localeCompare(b[1][0], "es"))
  .forEach(([codigo, m]) => lista.append(new Option(`${m[0]} (${DEP[m[1]]})`, `${m[0]} (${DEP[m[1]]})`)));
$("#busca").addEventListener("change", evento => {
  const texto = evento.target.value;
  const encontrado = Object.entries(MUN).find(([, m]) => `${m[0]} (${DEP[m[1]]})` === texto);
  if (!encontrado) return;
  const ind = porSlug.get(estado.slug);
  if (!ind.mun) {
    estado.slug = "i038_no_estudian_ni_trabajan";
    sel.value = estado.slug;
  }
  estado.nivel = "municipio";
  actualizarMapa();
  elegir(encontrado[0]);
});

actualizarMapa();

// ---------- Indicadores en breve ----------
function sparkline(serie, polaridad) {
  if (!serie || serie.length < 2) return "";
  const xs = serie.map(p => p.anio), vs = serie.map(p => p.v);
  const minX = Math.min(...xs), maxX = Math.max(...xs);
  const minV = Math.min(...vs), maxV = Math.max(...vs);
  const x = a => 4 + (a - minX) / Math.max(1, maxX - minX) * 232;
  const y = v => 28 - (maxV > minV ? (v - minV) / (maxV - minV) : 0.5) * 22;
  const puntos = serie.map(p => `${x(p.anio)},${y(p.v)}`).join(" ");
  return `<svg class="sparkline" viewBox="0 0 240 34" aria-hidden="true">
    <polyline points="${puntos}" fill="none" stroke="var(--accent)" stroke-width="2"></polyline>
    ${serie.map(p => `<circle cx="${x(p.anio)}" cy="${y(p.v)}" r="2.5" fill="var(--accent)"></circle>`).join("")}
    <text x="2" y="33" font-size="9" fill="var(--muted)">${minX}</text>
    <text x="238" y="33" font-size="9" fill="var(--muted)" text-anchor="end">${maxX}</text>
  </svg>`;
}

function textoBrecha(ind) {
  const partes = [];
  const s = ind.brechas?.sexo, a = ind.brechas?.area;
  if (s?.confiable && Math.abs(s.diferencia) >= 2) {
    partes.push(`<li><b>Mujeres y hombres:</b> ${fmt(Math.abs(s.diferencia))} puntos ${s.diferencia > 0 ? "más en mujeres" : "más en hombres"}</li>`);
  }
  if (a?.confiable && Math.abs(a.diferencia) >= 2) {
    partes.push(`<li><b>Campo y ciudad:</b> ${fmt(Math.abs(a.diferencia))} puntos ${a.diferencia > 0 ? "más en el área rural" : "más en el área urbana"}</li>`);
  }
  return partes.join("");
}

function tarjeta(ind) {
  const art = document.createElement("article");
  art.className = "tarjeta";
  const [peor] = peores(ind, "departamento", 1);
  const etiquetaPeor = ind.polaridad ? "Situación más difícil" : "Valor más alto";
  art.innerHTML = `
    <div class="fila"><span class="num">${pct(ind.bolivia, ind)}</span><span class="nombre">${esc(ind.nombre)}</span></div>
    <p class="frase">${esc(frase(ind, ind.bolivia))}</p>
    <ul>
      ${peor ? `<li><b>${etiquetaPeor}:</b> ${esc(DEP[peor[0]])} (${pct(peor[1], ind)})</li>` : ""}
      ${textoBrecha(ind)}
      ${ind.cambio ? `<li class="${claseCambio(ind)}"><b>Tendencia:</b> ${esc(textoCambio(ind))}</li>` : ""}
    </ul>
    ${sparkline(ind.serie, ind.polaridad)}
    <div class="acciones">
      ${ind.nacional ? `<a href="catalogo.html#${ind.slug}">Ver la serie completa</a>` : `<button type="button" data-mapa="${ind.slug}">Ver en el mapa</button>`}
      ${ind.nacional ? "" : `<a href="catalogo.html#${ind.slug}">Ficha técnica</a>`}
      <span class="fuente">${esc(ind.fuente)}</span>
    </div>`;
  art.querySelector("[data-mapa]")?.addEventListener("click", () => {
    estado.slug = ind.slug;
    sel.value = ind.slug;
    estado.nivel = ind.mun ? "municipio" : "departamento";
    estado.seleccion = null;
    $("#ficha").hidden = true;
    actualizarMapa();
    $("#mapa").scrollIntoView({ behavior: "smooth" });
  });
  return art;
}

const botonesTema = [["destacados", "Destacados"], ...temasOrden
  .filter(t => datos.indicadores.some(i => i.temas.includes(t)))
  .map(t => [t, nombreTema[t]])];
function mostrarTema(tema) {
  $("#temas").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.tema === tema)));
  const lista = tema === "destacados"
    ? DESTACADOS.map(s => porSlug.get(s)).filter(Boolean)
    : datos.indicadores.filter(i => i.temas.includes(tema))
      .sort((a, b) => (b.polaridad !== 0) - (a.polaridad !== 0));
  $("#tarjetas").replaceChildren(...lista.map(tarjeta));
}
$("#temas").replaceChildren(...botonesTema.map(([id, nombre]) => {
  const b = document.createElement("button");
  b.className = "chip";
  b.dataset.tema = id;
  b.textContent = nombre;
  b.addEventListener("click", () => mostrarTema(id));
  return b;
}));
mostrarTema("destacados");
