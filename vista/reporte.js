// Reporte de situación de la juventud por municipio o departamento.
// Usa los mismos datos de la portada (datos/resumen.json) y, para los
// departamentos, el Índice de Progreso de la Juventud (datos/ipj.json).
const $ = s => document.querySelector(s);
const fmt = (v, d = 1) => v == null ? "—" : v.toLocaleString("es-BO", { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (v, ind) => v == null ? "—" : `${fmt(v)}${ind?.u ?? "%"}`;
const miles = v => Math.round(v).toLocaleString("es-BO");
const esc = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const sinTilde = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
const MIN_JOVENES = 2000;

const [datos, ipj, version] = await Promise.all([
  fetch("datos/resumen.json").then(r => r.json()),
  fetch("datos/ipj.json").then(r => r.json()).catch(() => null),
  fetch("datos/version.json").then(r => r.json()).catch(() => null),
]);
const DEP = datos.departamentos, MUN = datos.municipios, IND = datos.indicadores;
const nombreTema = Object.fromEntries(datos.temas.map(t => [t.id, t.nombre]));
const etiquetaMun = c => `${MUN[c][0]} (${DEP[MUN[c][1]]})`;

// ---------- selector ----------
$("#sel-dep").innerHTML = Object.entries(DEP).map(([c, n]) => `<option value="${c}">${esc(n)}</option>`).join("");
const munOrden = Object.keys(MUN).sort((a, b) => MUN[a][0].localeCompare(MUN[b][0], "es"));
$("#lista-mun").innerHTML = munOrden.map(c => `<option value="${esc(etiquetaMun(c))}">`).join("");
$("#form-dep").addEventListener("submit", e => { e.preventDefault(); location.search = `?nivel=departamento&codigo=${$("#sel-dep").value}`; });
$("#form-mun").addEventListener("submit", e => {
  e.preventDefault();
  const q = sinTilde($("#sel-mun").value);
  const c = munOrden.find(k => sinTilde(etiquetaMun(k)) === q) ?? munOrden.find(k => sinTilde(MUN[k][0]) === q);
  if (!c) { $("#aviso-mun").hidden = false; return; }
  location.search = `?nivel=municipio&codigo=${c}`;
});

const params = new URLSearchParams(location.search);
const nivel = params.get("nivel"), codigo = params.get("codigo");
const valido = (nivel === "municipio" && MUN[codigo]) || (nivel === "departamento" && DEP[codigo]);
if (valido) generar(nivel, codigo);

// ---------- reporte ----------
function valorTerritorio(ind, nv, c) {
  if (nv === "municipio") return ind.mun?.[c] ?? null;
  const d = ind.dep[c];
  return d && d.ok ? d.v : null;
}
function desvio(ind, nv) {
  const vals = nv === "municipio"
    ? Object.entries(ind.mun ?? {}).filter(([c]) => (MUN[c]?.[2] ?? 0) >= MIN_JOVENES).map(([, v]) => v)
    : Object.values(ind.dep).filter(d => d.ok).map(d => d.v);
  if (vals.length < 3) return null;
  const m = vals.reduce((a, b) => a + b, 0) / vals.length;
  return Math.sqrt(vals.reduce((a, b) => a + (b - m) ** 2, 0) / vals.length) || null;
}
function celdaDif(ind, v) {
  if (v == null) return `<td class="n">—</td>`;
  const d = v - ind.bolivia;
  const signo = `${d > 0 ? "+" : d < 0 ? "−" : ""}${fmt(Math.abs(d))}`;
  if (!ind.polaridad || Math.abs(d) < 0.5) return `<td class="n">${signo}</td>`;
  const mejor = (d > 0) === (ind.polaridad > 0);
  return `<td class="n ${mejor ? "mejor-t" : "peor-t"}">${signo}</td>`;
}

function generar(nv, c) {
  const esMun = nv === "municipio";
  const depC = esMun ? String(MUN[c][1]) : c;
  const nombre = esMun ? MUN[c][0] : DEP[c];
  const jovenes = esMun ? MUN[c][2] : Object.values(MUN).filter(m => String(m[1]) === c).reduce((a, m) => a + m[2], 0);
  const totalPais = Object.values(MUN).reduce((a, m) => a + m[2], 0);
  document.title = `Reporte de ${nombre} · Observatorio Plurinacional de la Juventud`;
  $("#elegir").hidden = true;
  $("#reporte").hidden = false;
  $("#r-nombre").textContent = esMun ? `Municipio de ${nombre}` : `Departamento de ${nombre}`;
  $("#r-sub").textContent = esMun
    ? `Departamento de ${DEP[depC]} · ${miles(jovenes)} personas de 16 a 28 años (Censo 2024)`
    : `${miles(jovenes)} personas de 16 a 28 años (Censo 2024): ${fmt(100 * jovenes / totalPais)}% de la juventud de Bolivia`;
  const hoy = new Date().toLocaleDateString("es-BO", { day: "numeric", month: "long", year: "numeric" });
  $("#r-fecha").textContent = `Emitido el ${hoy}${version ? ` · Datos versión ${version.version}, actualizados el ${version.fecha_datos_texto}` : ""}.`;

  // Filas: indicadores con valor para el territorio
  const filasCenso = [], filasEnc = [];
  for (const ind of IND) {
    if (esMun && !ind.encuesta) {
      if (!ind.mun) continue;
      const v = valorTerritorio(ind, "municipio", c);
      const dv = ind.dep[depC];
      filasCenso.push({ ind, v, dep: dv?.ok ? dv.v : null });
    } else if (esMun) {
      const dv = ind.dep[depC];
      filasEnc.push({ ind, v: dv?.ok ? dv.v : null });
    } else {
      const v = valorTerritorio(ind, "departamento", c);
      (ind.encuesta ? filasEnc : filasCenso).push({ ind, v });
    }
  }

  // Dónde está mejor y peor: distancia a Bolivia medida en desvíos entre territorios
  const comparables = (esMun ? filasCenso : [...filasCenso, ...filasEnc])
    .filter(f => f.v != null && f.ind.polaridad && !f.ind.avisos.includes("techo") && !f.ind.avisos.includes("piso"))
    .map(f => {
      const sd = desvio(f.ind, nv);
      return sd ? { ...f, z: f.ind.polaridad * (f.v - f.ind.bolivia) / sd } : null;
    }).filter(Boolean);
  const mejores = comparables.filter(f => f.z > 0.25).sort((a, b) => b.z - a.z).slice(0, 6);
  const peores = comparables.filter(f => f.z < -0.25).sort((a, b) => a.z - b.z).slice(0, 6);
  const itemRes = f => `<li><span>${esc(f.ind.nombre)} <small>· ${esc(f.ind.fuente)}</small></span><span><b>${pct(f.v, f.ind)}</b> <small>Bolivia ${pct(f.ind.bolivia, f.ind)}</small></span></li>`;
  $("#r-resumen").innerHTML = `
    <div class="tarjeta2"><h2 class="peor-t">Dónde necesita más atención</h2>${peores.length ? `<ul class="lista-res">${peores.map(itemRes).join("")}</ul>` : `<p class="nota">No hay indicadores claramente peores que el promedio de Bolivia.</p>`}</div>
    <div class="tarjeta2"><h2 class="mejor-t">Dónde está mejor que Bolivia</h2>${mejores.length ? `<ul class="lista-res">${mejores.map(itemRes).join("")}</ul>` : `<p class="nota">No hay indicadores claramente mejores que el promedio de Bolivia.</p>`}</div>`;

  // Cifras clave
  const CLAVES = ["i016_secundaria_concluida_jovenes", "i038_no_estudian_ni_trabajan", "i033_internet_hogar", "i089_saneamiento_adecuado", "i095_cobertura_seguro_salud", "i078_pobreza_ingreso"];
  const claves = CLAVES.map(s => IND.find(i => i.slug === s)).filter(Boolean)
    .filter(ind => !(esMun && ind.encuesta))
    .map(ind => ({ ind, v: valorTerritorio(ind, nv, c) }))
    .filter(x => x.v != null).slice(0, 5);
  $("#r-claves").innerHTML = `<div class="claves">${claves.map(x => `<div><b>${pct(x.v, x.ind)}</b><span>${esc(x.ind.nombre)} · Bolivia ${pct(x.ind.bolivia, x.ind)}</span></div>`).join("")}</div>`;

  // Índice de Progreso de la Juventud (solo departamentos)
  if (!esMun && ipj) {
    const i = Number(c) - 1, p = ipj.dep.ipj[i];
    const rank = ipj.dep.ipj.map((x, j) => [j, x[1]]).sort((a, b) => b[1] - a[1]).findIndex(x => x[0] === i) + 1;
    const dif = p[1] - p[0];
    $("#r-ipj").hidden = false;
    $("#r-ipj").innerHTML = `<h2>Índice de Progreso de la Juventud</h2>
      <div class="claves">
        <div><b>${fmt(p[1])}</b><span>puntos de 100 en 2024, puesto ${rank} de 9 (Bolivia ${fmt(ipj.nac.ipj[1])})</span></div>
        <div><b>${dif > 0 ? "+" : dif < 0 ? "−" : ""}${fmt(Math.abs(dif))}</b><span>puntos de cambio desde 2020 (${fmt(p[0])})</span></div>
        ${ipj.dimn.map((d, j) => `<div><b>${fmt(ipj.dep.dim[i][j])}</b><span>${esc(d)} (Bolivia ${fmt(ipj.nac.dim[j][1])})</span></div>`).join("")}
      </div>
      <p class="nota">Save the Children Bolivia e IISEC-UCB, jóvenes de 18 a 28 años. <a class="no-imprimir" href="indice.html?departamento=${c}#departamentos">Ver el perfil completo</a></p>`;
  }

  // Tablas por tema
  const porTema = filas => {
    const grupos = new Map();
    for (const f of filas) {
      const t = f.ind.temas[0];
      if (!grupos.has(t)) grupos.set(t, []);
      grupos.get(t).push(f);
    }
    return [...grupos.entries()].sort((a, b) => datos.temas.findIndex(t => t.id === a[0]) - datos.temas.findIndex(t => t.id === b[0]));
  };
  const tabla = (filas, conDep, titulo, nota) => {
    if (!filas.length) return "";
    const cols = conDep ? 5 : 4;
    let h = `<h2>${titulo}</h2>${nota ? `<p class="nota" style="margin:0 0 8px">${nota}</p>` : ""}<div class="caja"><table class="tabla2"><thead><tr><th>Indicador</th><th class="n">${esc(nombre)}</th>${conDep ? `<th class="n">${esc(DEP[depC])}</th>` : ""}<th class="n">Bolivia</th><th class="n">Frente a Bolivia</th></tr></thead><tbody>`;
    for (const [t, fs] of porTema(filas)) {
      h += `<tr class="tema"><td colspan="${cols}">${esc(nombreTema[t] ?? t)}</td></tr>`;
      h += fs.map(f => `<tr><td>${esc(f.ind.nombre)}<small>${esc(f.ind.fuente)}</small></td><td class="n">${pct(f.v, f.ind)}</td>${conDep ? `<td class="n">${pct(f.dep, f.ind)}</td>` : ""}<td class="n">${pct(f.ind.bolivia, f.ind)}</td>${celdaDif(f.ind, f.v)}</tr>`).join("");
    }
    return h + "</tbody></table></div>";
  };
  $("#r-censo").innerHTML = tabla(filasCenso, esMun, esMun ? "Indicadores del municipio" : "Indicadores del Censo 2024 y de los registros de salud", esMun ? "Censo 2024 y registros de salud (SNIS). En «Frente a Bolivia», diferencia en puntos porcentuales o, en las tasas, en atenciones por 10.000." : "Los registros de salud (SNIS) cuentan atenciones en establecimientos, no casos totales.");
  $("#r-encuestas").innerHTML = tabla(filasEnc, false, esMun ? `Indicadores de encuesta: valor del departamento de ${DEP[depC]}` : "Indicadores de encuesta",
    esMun ? "Las encuestas del INE no permiten estimar valores por municipio. Estas cifras son del departamento y sirven como referencia." : "Encuesta de Hogares, Encuesta Continua de Empleo y EDSA. Solo se muestran las cifras con precisión suficiente.");

  const v = version?.version ?? "";
  $("#r-cita").textContent = `Cómo citar: Dirección Plurinacional de la Juventud (${new Date().getFullYear()}). Reporte de situación de la juventud: ${esMun ? "municipio de " + nombre + ", " + DEP[depC] : "departamento de " + nombre}. Observatorio Plurinacional de la Juventud${v ? `, versión ${v}` : ""}, con datos del INE. Consultado el ${hoy}.`;

  // Acciones
  $("#b-pdf").addEventListener("click", () => window.print());
  $("#b-csv").addEventListener("click", () => {
    const filas = [["tema", "indicador", "slug", "fuente", "territorio", "valor_territorio", "valor_departamento", "valor_bolivia", "diferencia_con_bolivia"]];
    for (const f of [...filasCenso, ...filasEnc]) {
      const enc = esMun && f.ind.encuesta;
      filas.push([nombreTema[f.ind.temas[0]] ?? "", f.ind.nombre, f.ind.slug, f.ind.fuente, enc ? DEP[depC] : nombre,
        f.v ?? "", f.dep ?? "", f.ind.bolivia, f.v == null ? "" : Math.round((f.v - f.ind.bolivia) * 10) / 10]);
    }
    const csv = filas.map(r => r.map(x => { const s = String(x); return /[",\n;]/.test(s) ? `"${s.replaceAll('"', '""')}"` : s; }).join(",")).join("\n");
    const url = URL.createObjectURL(new Blob(["\ufeff", csv], { type: "text/csv;charset=utf-8" }));
    const a = Object.assign(document.createElement("a"), { href: url, download: `reporte_juventud_${nv}_${c}_${sinTilde(nombre).replace(/[^a-z0-9]+/g, "_")}.csv` });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  });
}
