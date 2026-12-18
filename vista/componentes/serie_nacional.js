// Serie nacional de largo plazo con líneas por desagregación (sexo, área, quintil, edad...).
// Lee todas las filas del indicador: una por año y combinación, con «total» en lo que no se desagrega.

export const layout = { minWidth: 280, minHeight: 300 };

const COLORES = ["#e4572e", "#2e86ab", "#f3a712", "#6a994e", "#a23b72", "#7d8597"];
const FIJOS = { mujer: "#e4572e", hombre: "#2e86ab", urbana: "#2e86ab", rural: "#f3a712", Q1: "#e4572e", Q5: "#2e86ab" };
const MEDIDAS = new Set(["gestion", "numerador", "denominador", "valor"]);

const estilo = `
  .visualization:has(.serie-nacional) { display: block; column-span: all; }
  .serie-nacional { display: grid; gap: 10px; }
  .serie-nacional .sn-titulo { margin: 0; font-size: 14px; font-weight: 600; color: var(--ink); }
  .serie-nacional .sn-cabecera { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
  .serie-nacional .sn-cifra { font-size: 2rem; font-weight: 500; line-height: 1.1; color: var(--accent); }
  .serie-nacional .sn-etq { color: var(--muted); font-size: 12px; }
  .serie-nacional .sn-botones { display: flex; flex-wrap: wrap; gap: 6px; }
  .serie-nacional .sn-botones button { border: 1px solid var(--line); background: transparent; color: var(--ink);
    border-radius: 999px; padding: 4px 11px; font: inherit; font-size: 12.5px; cursor: pointer; }
  .serie-nacional .sn-botones button[aria-pressed="true"] { background: var(--ink); color: var(--background); border-color: var(--ink); }
  .serie-nacional svg { width: 100%; height: auto; overflow: visible; }
  .serie-nacional .sn-leyenda { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 12px; color: var(--muted); }
  .serie-nacional .sn-leyenda span::before { content: ""; display: inline-block; width: 14px; height: 3px; border-radius: 2px;
    background: var(--c); vertical-align: middle; margin-right: 6px; }
  .serie-nacional .sn-leyenda .sn-ref::before { background: none; border-top: 2px dashed var(--muted); height: 0; }
  .serie-nacional .sn-nota { margin: 0; font-size: 12px; color: var(--muted); }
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
    <p class="sn-nota"></p>`;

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

  function dibujar(dim) {
    const lineas = [];
    if (dim?.columna) {
      const cats = [...new Set(filas.filter(r => r[dim.columna] !== "total" && esTotal(r, dim.columna)).map(r => r[dim.columna]))];
      const orden = Object.keys(dim.etiquetas ?? {});
      cats.sort((a, b) => (orden.indexOf(a) + 1 || 99) - (orden.indexOf(b) + 1 || 99));
      cats.forEach((c, i) => lineas.push({
        nombre: dim.etiquetas?.[c] ?? c,
        color: FIJOS[c] ?? COLORES[i % COLORES.length],
        puntos: filas.filter(r => r[dim.columna] === c && esTotal(r, dim.columna)).sort((a, b) => a.gestion - b.gestion),
      }));
    }
    const ref = { nombre: etiqueta_total, color: dim?.columna ? "var(--muted)" : "var(--accent)", puntos: total, ref: Boolean(dim?.columna) };
    lineas.unshift(ref);
    raiz.querySelector(".sn-grafico").innerHTML = svg(lineas);
    raiz.querySelector(".sn-leyenda").innerHTML = lineas.map(l =>
      `<span class="${l.ref ? "sn-ref" : ""}" style="--c:${l.color}">${esc(l.nombre)}</span>`).join("");
    const primero = reales[0];
    const cambio = primero && ultimo && primero !== ultimo ? ultimo.valor - primero.valor : null;
    raiz.querySelector(".sn-nota").textContent = cambio == null ? "" :
      `${etiqueta_total}: ${conUnidad(primero.valor)} en ${primero.gestion} y ${conUnidad(ultimo.valor)} en ${ultimo.gestion} `
      + `(${cambio > 0 ? "+" : ""}${fmt(cambio)} ${unidad === "%" ? "puntos" : unidad.trim()}).`
      + (proyeccion_desde ? ` Desde ${proyeccion_desde}, proyección.` : "");
  }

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
    const paso = (() => { const r = (y1 - y0) / 4; const p = 10 ** Math.floor(Math.log10(r)); return [1, 2, 2.5, 5, 10].map(k => k * p).find(k => k >= r) ?? r; })();
    const marcas = [];
    for (let v = Math.ceil(y0 / paso) * paso; v <= y1 + 1e-9; v += paso) marcas.push(v);
    const pasoX = Math.max(1, Math.ceil((x1 - x0) / (angosto ? 4 : 7) / 5) * 5) || 1;
    const marcasX = [];
    for (let a = Math.ceil(x0 / pasoX) * pasoX; a <= x1; a += pasoX) marcasX.push(a);
    if (!marcasX.includes(x0) && marcasX[0] - x0 >= pasoX / 2) marcasX.unshift(x0);
    if (!marcasX.includes(x1) && x1 - marcasX.at(-1) >= pasoX / 2) marcasX.push(x1);
    const fmtEje = v => v.toLocaleString("es-BO", { maximumFractionDigits: paso < 1 ? 1 : 0 });
    let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Evolución en Bolivia de ${x0} a ${x1}">`;
    if (proyeccion_desde && proyeccion_desde <= x1) {
      s += `<rect x="${x(proyeccion_desde)}" y="${m.arr}" width="${x(x1) - x(proyeccion_desde)}" height="${H - m.arr - m.aba}" fill="var(--muted)" opacity="0.08"></rect>
        <text x="${x(proyeccion_desde) + 6}" y="${m.arr + 12}" font-size="11" fill="var(--muted)">Proyección</text>`;
    }
    marcas.forEach(v => { s += `<line x1="${m.izq}" x2="${W - m.der}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)" stroke-width="1"></line>
      <text x="${m.izq - 6}" y="${y(v) + 4}" text-anchor="end" font-size="11" fill="var(--muted)">${fmtEje(v)}</text>`; });
    marcasX.forEach(a => { s += `<text x="${x(a)}" y="${H - 6}" text-anchor="middle" font-size="11" fill="var(--muted)">${a}</text>`; });
    const etiquetas = [];
    lineas.forEach(l => {
      if (!l.puntos.length) return;
      const tramo = (pts, extra) => pts.length > 1 ? `<polyline points="${pts.map(p => `${x(p.gestion)},${y(p.valor)}`).join(" ")}" fill="none" stroke="${l.color}" stroke-width="${l.ref ? 1.5 : 2.4}" stroke-linejoin="round" ${extra}></polyline>` : "";
      const real = proyeccion_desde ? l.puntos.filter(p => p.gestion < proyeccion_desde) : l.puntos;
      const proy = proyeccion_desde ? l.puntos.filter(p => p.gestion >= proyeccion_desde - 5) : [];
      s += tramo(real, l.ref ? 'stroke-dasharray="4 3"' : "") + tramo(proy, 'stroke-dasharray="2 4"');
      s += l.puntos.map(p => `<circle cx="${x(p.gestion)}" cy="${y(p.valor)}" r="${l.puntos.length > 30 ? 1.6 : 2.6}" fill="${l.color}"><title>${esc(l.nombre)}, ${p.gestion}: ${conUnidad(p.valor)}</title></circle>`).join("");
      const fin = l.puntos.at(-1);
      etiquetas.push({ y: y(fin.valor), texto: conUnidad(fin.valor), color: l.color, x: x(fin.gestion) });
    });
    etiquetas.sort((a, b) => a.y - b.y);
    for (let i = 1; i < etiquetas.length; i++) if (etiquetas[i].y - etiquetas[i - 1].y < 13) etiquetas[i].y = etiquetas[i - 1].y + 13;
    etiquetas.forEach(e => { s += `<text x="${e.x + 6}" y="${e.y + 4}" font-size="11.5" font-weight="600" fill="${e.color}">${e.texto}</text>`; });
    return s + "</svg>";
  }

  dibujar(indiceInicial ? dims[0] : null);
  return raiz;
}
