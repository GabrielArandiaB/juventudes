// Serie nacional de largo plazo con líneas por desagregación (sexo, área, quintil, edad...).
// Lee todas las filas del indicador: una por año y combinación, con «total» en lo que no se desagrega.

export const layout = { minWidth: 280, minHeight: 300 };

// Paleta categórica validada (skill de visualización de datos, validate_palette.js):
// modo oscuro sobre #1a1f24 pasa todas las pruebas; modo claro sobre #ffffff pasa
// con aviso de contraste, que se compensa con etiquetas visibles y la tabla de datos.
// Los colores siguen a la categoría, nunca a su posición en el gráfico.
const RANURAS = 6;
const FIJOS = { hombre: 1, mujer: 2, urbana: 1, rural: 2, Q5: 1, Q1: 2 };
const MEDIDAS = new Set(["gestion", "numerador", "denominador", "valor"]);

const estilo = `
  .visualization:has(.serie-nacional) { display: block; column-span: all; }
  .serie-nacional { display: grid; gap: 10px;
    --sn1: #338ced; --sn2: #e76624; --sn3: #00a888; --sn4: #d28e05; --sn5: #e24d8b; --sn6: #0aac23; --sn-ref: var(--muted); }
  :root[data-tema="claro"] .serie-nacional {
    --sn1: #257de0; --sn2: #f47230; --sn3: #00b894; --sn4: #f2a600; --sn5: #ee7fac; --sn6: #008a17; }
  .serie-nacional .sn-titulo { margin: 0; font-size: 14px; font-weight: 600; color: var(--ink); }
  .serie-nacional .sn-botones { display: flex; flex-wrap: wrap; gap: 6px; }
  .serie-nacional .sn-botones button { min-height: 32px; border: 1px solid var(--line); background: transparent; color: var(--ink);
    border-radius: 999px; padding: 4px 12px; font: inherit; font-size: 13px; cursor: pointer; }
  .serie-nacional .sn-botones button:hover { border-color: var(--ink); }
  .serie-nacional .sn-botones button[aria-pressed="true"] { background: var(--ink); color: var(--background); border-color: var(--ink); }
  .serie-nacional .sn-grafico { position: relative; border-radius: 6px; }
  .serie-nacional .sn-grafico:focus-visible { outline: 2px solid var(--foco, var(--accent)); outline-offset: 4px; }
  .serie-nacional svg { display: block; width: 100%; height: auto; overflow: visible; touch-action: pan-y; }
  .serie-nacional .sn-tip { position: absolute; top: 0; z-index: 3; min-width: 150px; padding: 8px 10px; border: 1px solid var(--line);
    border-radius: 8px; background: var(--background); color: var(--ink); font-size: 12px; line-height: 1.45;
    box-shadow: 0 6px 18px rgba(0,0,0,.18); pointer-events: none; }
  .serie-nacional .sn-tip b { display: block; margin-bottom: 2px; font-size: 13px; }
  .serie-nacional .sn-tip div { display: flex; align-items: center; gap: 6px; }
  .serie-nacional .sn-tip i, .serie-nacional .sn-leyenda i { flex: 0 0 auto; display: inline-block; width: 12px; height: 3px; border-radius: 2px; background: var(--c); }
  .serie-nacional .sn-tip span { flex: 1; color: var(--muted); }
  .serie-nacional .sn-tip em { font-style: normal; font-weight: 600; font-variant-numeric: tabular-nums; }
  .serie-nacional .sn-leyenda { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 12px; color: var(--ink); }
  .serie-nacional .sn-leyenda span { display: inline-flex; align-items: center; gap: 6px; }
  .serie-nacional .sn-nota { margin: 0; font-size: 12px; color: var(--muted); }
  .serie-nacional .sn-tabla summary { width: fit-content; font-size: 12.5px; color: var(--accent); }
  .serie-nacional .sn-tabla-caja { max-height: 280px; overflow: auto; margin-top: 6px; border: 1px solid var(--line); border-radius: 8px; }
  .serie-nacional table { width: 100%; border-collapse: collapse; font-size: 12px; }
  .serie-nacional th, .serie-nacional td { padding: 5px 10px; border-bottom: 1px solid var(--line); text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .serie-nacional th { position: sticky; top: 0; background: var(--background); color: var(--muted); font-weight: 500; }
  .serie-nacional th:first-child, .serie-nacional td:first-child { text-align: left; }
  .serie-nacional tr.sn-proy td { color: var(--muted); font-style: italic; }
`;

let estiloCargado = false;
function cargarEstilo() {
  if (estiloCargado) return;
  document.querySelectorAll('style[data-componente="serie-nacional"]').forEach(e => e.remove());
  const el = document.createElement("style");
  el.dataset.componente = "serie-nacional";
  el.textContent = estilo;
  document.head.append(el);
  estiloCargado = true;
}

const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

export async function render({ rows, todas, dimensiones = [], etiqueta_total = "Bolivia", unidad = "%", decimales = 1, proyeccion_desde = null, inicial = null }) {
  cargarEstilo();
  const filas = (todas ?? rows).map(r => ({ ...r, gestion: Number(r.gestion), valor: r.valor === "" ? null : Number(r.valor) }))
    .filter(r => Number.isFinite(r.gestion) && r.valor != null && Number.isFinite(r.valor));
  const columnas = Object.keys(filas[0] ?? {}).filter(c => !MEDIDAS.has(c));
  const esTotal = (r, salvo) => columnas.every(c => c === salvo || r[c] === "total" || r[c] === undefined);
  const fmt = v => v.toLocaleString("es-BO", { minimumFractionDigits: decimales, maximumFractionDigits: decimales });
  const conUnidad = v => `${fmt(v)}${unidad === "%" ? "%" : unidad}`;

  const total = filas.filter(r => esTotal(r)).sort((a, b) => a.gestion - b.gestion);
  const reales = proyeccion_desde ? total.filter(r => r.gestion < proyeccion_desde) : total;
  const ultimo = reales.at(-1) ?? total.at(-1);

  const raiz = document.createElement("div");
  raiz.className = "serie-nacional";
  raiz.innerHTML = `
    <p class="sn-titulo">Evolución en Bolivia, ${total[0]?.gestion ?? ""}–${total.at(-1)?.gestion ?? ""}</p>
    <div class="sn-botones" role="group" aria-label="Ver la serie por"></div>
    <div class="sn-grafico"></div>
    <div class="sn-leyenda"></div>
    <p class="sn-nota"></p>
    <details class="sn-tabla"><summary>Ver los datos en tabla</summary><div class="sn-tabla-caja"></div></details>`;

  const dims = dimensiones.filter(d => columnas.includes(d.columna)
    && filas.some(r => r[d.columna] !== "total" && esTotal(r, d.columna)));
  const botones = raiz.querySelector(".sn-botones");
  // Por defecto se abre la primera desagregación; «inicial: "total"» abre solo la línea de Bolivia.
  const indiceInicial = !dims.length || inicial === "total" ? 0 : 1;
  const opciones = [{ columna: null, nombre: "Solo Bolivia" }, ...dims];
  opciones.forEach((d, i) => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = d.columna ? `Por ${d.nombre.toLowerCase()}` : d.nombre;
    b.setAttribute("aria-pressed", String(i === indiceInicial));
    b.addEventListener("click", () => {
      botones.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
      dibujar(d);
    });
    botones.append(b);
  });
  if (!dims.length) botones.hidden = true;

  // Cada categoría recibe su ranura una sola vez, según el orden de las etiquetas.
  function color(columna, cat, i) {
    const r = FIJOS[cat] ?? (i % RANURAS) + 1;
    return `var(--sn${r})`;
  }

  const grafico = raiz.querySelector(".sn-grafico");
  let actuales = [];

  function dibujar(dim) {
    const lineas = [];
    if (dim?.columna) {
      const cats = [...new Set(filas.filter(r => r[dim.columna] !== "total" && esTotal(r, dim.columna)).map(r => r[dim.columna]))];
      const orden = Object.keys(dim.etiquetas ?? {});
      cats.sort((a, b) => (orden.indexOf(a) + 1 || 99) - (orden.indexOf(b) + 1 || 99));
      cats.forEach((c, i) => lineas.push({
        nombre: dim.etiquetas?.[c] ?? c,
        color: color(dim.columna, c, i),
        puntos: filas.filter(r => r[dim.columna] === c && esTotal(r, dim.columna)).sort((a, b) => a.gestion - b.gestion),
      }));
    }
    // La línea de Bolivia: color propio si va sola; gris y fina como referencia si hay desagregación.
    lineas.unshift({ nombre: etiqueta_total, color: dim?.columna ? "var(--sn-ref)" : "var(--sn1)", puntos: total, ref: Boolean(dim?.columna) });
    actuales = lineas;
    grafico.innerHTML = svg(lineas) + `<div class="sn-tip" hidden aria-live="polite"></div>`;
    grafico.tabIndex = 0;
    grafico.setAttribute("role", "group");
    grafico.setAttribute("aria-label", `Gráfico de ${etiqueta_total}. Usa las flechas izquierda y derecha para recorrer los años.`);
    raiz.querySelector(".sn-leyenda").innerHTML = lineas.map(l =>
      `<span><i style="--c:${l.color}"></i>${esc(l.nombre)}</span>`).join("");
    raiz.querySelector(".sn-tabla-caja").innerHTML = tabla(lineas);
    const primero = reales[0];
    const cambio = primero && ultimo && primero !== ultimo ? ultimo.valor - primero.valor : null;
    raiz.querySelector(".sn-nota").textContent = cambio == null ? "" :
      `${etiqueta_total}: ${conUnidad(primero.valor)} en ${primero.gestion} y ${conUnidad(ultimo.valor)} en ${ultimo.gestion} `
      + `(${cambio > 0 ? "+" : ""}${fmt(cambio)} ${unidad === "%" ? "puntos" : unidad.trim()}).`
      + (proyeccion_desde ? ` Desde ${proyeccion_desde}, proyección.` : "");
  }

  function tabla(lineas) {
    const anios = [...new Set(lineas.flatMap(l => l.puntos.map(p => p.gestion)))].sort((a, b) => b - a);
    const valor = (l, a) => l.puntos.find(p => p.gestion === a)?.valor;
    return `<table><caption class="sn-oculto" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Valores por año</caption>
      <thead><tr><th scope="col">Año</th>${lineas.map(l => `<th scope="col">${esc(l.nombre)}</th>`).join("")}</tr></thead><tbody>`
      + anios.map(a => `<tr${proyeccion_desde && a >= proyeccion_desde ? ' class="sn-proy"' : ""}><td>${a}${proyeccion_desde && a >= proyeccion_desde ? " (proy.)" : ""}</td>`
        + lineas.map(l => { const v = valor(l, a); return `<td>${v == null ? "—" : conUnidad(v)}</td>`; }).join("") + "</tr>").join("")
      + "</tbody></table>";
  }

  // Geometría del último dibujo, para la guía vertical y el globo.
  let geo = null;

  function svg(lineas) {
    // En pantallas angostas el dibujo es más chico en unidades, así el texto se ve del mismo tamaño.
    const angosto = window.innerWidth < 600;
    const W = angosto ? 360 : 640, H = angosto ? 250 : 270, m = { izq: 34, der: angosto ? 50 : 64, arr: 12, aba: 26 };
    const todosPuntos = lineas.flatMap(l => l.puntos);
    if (todosPuntos.length < 2) return "";
    const anios = todosPuntos.map(p => p.gestion), vals = todosPuntos.map(p => p.valor);
    const x0 = Math.min(...anios), x1 = Math.max(...anios);
    let y1 = Math.max(...vals), y0 = Math.min(...vals);
    y0 = y0 < 0.35 * y1 ? 0 : y0 - (y1 - y0) * 0.15;
    y1 = y1 + (y1 - y0) * 0.08;
    if (unidad === "%" && y1 > 100) y1 = 100;
    const x = a => m.izq + (a - x0) / Math.max(1, x1 - x0) * (W - m.izq - m.der);
    const y = v => m.arr + (1 - (v - y0) / Math.max(1e-9, y1 - y0)) * (H - m.arr - m.aba);
    geo = { W, H, m, x, y, anios: [...new Set(anios)].sort((a, b) => a - b) };
    const paso = (() => { const r = (y1 - y0) / 4; const p = 10 ** Math.floor(Math.log10(r)); return [1, 2, 2.5, 5, 10].map(k => k * p).find(k => k >= r) ?? r; })();
    const marcas = [];
    for (let v = Math.ceil(y0 / paso) * paso; v <= y1 + 1e-9; v += paso) marcas.push(v);
    const pasoX = Math.max(1, Math.ceil((x1 - x0) / (angosto ? 4 : 7) / 5) * 5) || 1;
    const marcasX = [];
    for (let a = Math.ceil(x0 / pasoX) * pasoX; a <= x1; a += pasoX) marcasX.push(a);
    if (!marcasX.includes(x0) && marcasX[0] - x0 >= pasoX / 2) marcasX.unshift(x0);
    if (!marcasX.includes(x1) && x1 - marcasX.at(-1) >= pasoX / 2) marcasX.push(x1);
    const fmtEje = v => v.toLocaleString("es-BO", { maximumFractionDigits: paso < 1 ? 1 : 0 });
    let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Evolución de ${esc(etiqueta_total)} de ${x0} a ${x1}. Los valores están en la tabla de datos.">`;
    if (proyeccion_desde && proyeccion_desde <= x1) {
      s += `<rect x="${x(proyeccion_desde)}" y="${m.arr}" width="${x(x1) - x(proyeccion_desde)}" height="${H - m.arr - m.aba}" fill="var(--muted)" opacity="0.08"></rect>
        <text x="${x(proyeccion_desde) + 6}" y="${m.arr + 12}" font-size="11" fill="var(--muted)">Proyección</text>`;
    }
    // Rejilla discreta: líneas finas y continuas en el color de los bordes.
    marcas.forEach(v => { s += `<line x1="${m.izq}" x2="${W - m.der}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)" stroke-width="1"></line>
      <text x="${m.izq - 6}" y="${y(v) + 4}" text-anchor="end" font-size="11" fill="var(--muted)">${fmtEje(v)}</text>`; });
    marcasX.forEach(a => { s += `<text x="${x(a)}" y="${H - 6}" text-anchor="middle" font-size="11" fill="var(--muted)">${a}</text>`; });
    const etiquetas = [];
    lineas.forEach(l => {
      if (!l.puntos.length) return;
      const ancho = l.ref ? 1.5 : 2;
      const tramo = (pts, extra) => pts.length > 1 ? `<polyline points="${pts.map(p => `${x(p.gestion)},${y(p.valor)}`).join(" ")}" fill="none" stroke="${l.color}" stroke-width="${ancho}" stroke-linejoin="round" stroke-linecap="round" ${extra}></polyline>` : "";
      const real = proyeccion_desde ? l.puntos.filter(p => p.gestion < proyeccion_desde) : l.puntos;
      const proy = proyeccion_desde ? l.puntos.filter(p => p.gestion >= proyeccion_desde - 5) : [];
      // Solo la proyección va punteada.
      s += tramo(real, "") + tramo(proy, 'stroke-dasharray="2 4"');
      // Marcas de 8 px con anillo del color de fondo, solo en series cortas.
      if (l.puntos.length <= 12 && !l.ref) s += l.puntos.map(p => `<circle cx="${x(p.gestion)}" cy="${y(p.valor)}" r="4" fill="${l.color}" stroke="var(--background)" stroke-width="2"></circle>`).join("");
      const fin = l.puntos.at(-1);
      s += `<circle cx="${x(fin.gestion)}" cy="${y(fin.valor)}" r="4" fill="${l.color}" stroke="var(--background)" stroke-width="2"></circle>`;
      etiquetas.push({ y: y(fin.valor), texto: conUnidad(fin.valor), x: x(fin.gestion) });
    });
    // Etiquetas finales en color de texto (el punto de color identifica la serie), sin encimarse.
    etiquetas.sort((a, b) => a.y - b.y);
    for (let i = 1; i < etiquetas.length; i++) if (etiquetas[i].y - etiquetas[i - 1].y < 13) etiquetas[i].y = etiquetas[i - 1].y + 13;
    etiquetas.forEach(e => { s += `<text x="${e.x + 8}" y="${e.y + 4}" font-size="11.5" font-weight="600" fill="var(--ink)">${e.texto}</text>`; });
    s += `<g class="sn-guia" visibility="hidden"><line y1="${m.arr}" y2="${H - m.aba}" stroke="var(--muted)" stroke-width="1"></line></g>`;
    s += `<rect class="sn-captura" x="${m.izq}" y="0" width="${W - m.izq - m.der}" height="${H - m.aba}" fill="transparent"></rect>`;
    return s + "</svg>";
  }

  // Guía vertical y globo con todos los valores del año más cercano.
  let indiceGuia = -1;
  function mostrar(i) {
    if (!geo || !geo.anios.length) return;
    indiceGuia = Math.max(0, Math.min(geo.anios.length - 1, i));
    const anio = geo.anios[indiceGuia];
    const svgEl = grafico.querySelector("svg"), guia = grafico.querySelector(".sn-guia"), tip = grafico.querySelector(".sn-tip");
    if (!svgEl || !guia || !tip) return;
    const gx = geo.x(anio);
    guia.querySelectorAll("circle").forEach(c => c.remove());
    guia.querySelector("line").setAttribute("x1", gx);
    guia.querySelector("line").setAttribute("x2", gx);
    const filasTip = [];
    actuales.forEach(l => {
      const p = l.puntos.find(q => q.gestion === anio);
      if (!p) return;
      const c = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      Object.entries({ cx: gx, cy: geo.y(p.valor), r: 4.5, fill: l.color, stroke: "var(--background)", "stroke-width": 2 }).forEach(([k, v]) => c.setAttribute(k, v));
      guia.append(c);
      filasTip.push(`<div><i style="--c:${l.color}"></i><span>${esc(l.nombre)}</span><em>${conUnidad(p.valor)}</em></div>`);
    });
    guia.setAttribute("visibility", "visible");
    tip.innerHTML = `<b>${anio}${proyeccion_desde && anio >= proyeccion_desde ? " (proyección)" : ""}</b>${filasTip.join("") || "<div><span>Sin dato ese año</span></div>"}`;
    tip.hidden = false;
    const escala = svgEl.clientWidth / geo.W;
    const px = gx * escala, anchoTip = tip.offsetWidth;
    tip.style.left = `${px + 12 + anchoTip > grafico.clientWidth ? Math.max(0, px - 12 - anchoTip) : px + 12}px`;
  }
  function ocultar() {
    grafico.querySelector(".sn-guia")?.setAttribute("visibility", "hidden");
    const tip = grafico.querySelector(".sn-tip");
    if (tip) tip.hidden = true;
  }
  function desdePuntero(ev) {
    const svgEl = grafico.querySelector("svg");
    if (!svgEl || !geo) return;
    const caja = svgEl.getBoundingClientRect();
    const ux = (ev.clientX - caja.left) * geo.W / caja.width;
    let mejor = 0;
    geo.anios.forEach((a, i) => { if (Math.abs(geo.x(a) - ux) < Math.abs(geo.x(geo.anios[mejor]) - ux)) mejor = i; });
    mostrar(mejor);
  }
  grafico.addEventListener("pointermove", desdePuntero);
  grafico.addEventListener("pointerdown", desdePuntero);
  grafico.addEventListener("pointerleave", ocultar);
  grafico.addEventListener("blur", ocultar);
  grafico.addEventListener("keydown", ev => {
    if (!geo) return;
    const ultimoI = geo.anios.length - 1;
    const mapa = { ArrowLeft: indiceGuia < 0 ? ultimoI : indiceGuia - 1, ArrowRight: indiceGuia < 0 ? ultimoI : indiceGuia + 1, Home: 0, End: ultimoI };
    if (ev.key in mapa) { ev.preventDefault(); mostrar(mapa[ev.key]); }
    else if (ev.key === "Escape") ocultar();
  });

  dibujar(indiceInicial ? dims[0] : null);
  return raiz;
}
