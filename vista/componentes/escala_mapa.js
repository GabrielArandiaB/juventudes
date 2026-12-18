// Escala de color del mapa 3D y de su leyenda (histograma). Un solo lugar para
// los dos, así la leyenda muestra exactamente los colores del mapa.
//
// Divergente (indicadores con polaridad): rojo = peor que Bolivia, gris = como
// Bolivia, verde azulado = mejor. Polos validados con validate_palette.js de la
// skill de visualización de datos en los dos modos: pasan banda de luminosidad,
// croma, contraste y separación para daltonismo (ΔE 11,2 en claro y 12,0 en
// oscuro; mínimo 8). El punto medio es un gris que se distingue del fondo
// (contraste de al menos 2:1) pero no llama la atención.
//
// Secuencial (indicadores descriptivos, sin mejor ni peor): un solo tono azul.
// En modo oscuro se invierte el ancla: los valores altos son los más claros.
// Las dos rampas pasan las pruebas de luminosidad monótona y contraste.

const ESCALAS = {
  claro: { mal: "#c8452f", neutro: "#b3b2ac", bien: "#008a79", bajo: "#93b9e0", alto: "#1d5fa8", sinDato: "#dcdcdc" },
  nocturno: { mal: "#e86c4a", neutro: "#4f545a", bien: "#2fb0a0", bajo: "#2f5c8c", alto: "#a6d1f5", sinDato: "#2a3036" },
};

export const temaActual = () => (document.documentElement.dataset.tema === "claro" ? "claro" : "nocturno");
export const coloresEscala = (tema = temaActual()) => ESCALAS[tema];

const aRgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const aHex = rgb => "#" + rgb.map(c => Math.round(c).toString(16).padStart(2, "0")).join("");
function mezclar(a, b, t) {
  const [x, y] = [aRgb(a), aRgb(b)];
  return aHex(x.map((c, i) => c + (y[i] - c) * t));
}

// Devuelve el color en hexadecimal (sRGB) para un valor.
export function colorEscala(valor, referencia, polaridad, minimo, maximo, tema = temaActual()) {
  const e = ESCALAS[tema];
  if (valor == null || !Number.isFinite(valor)) return e.sinDato;
  if (!polaridad) {
    const t = maximo > minimo ? Math.max(0, Math.min(1, (valor - minimo) / (maximo - minimo))) : 0.5;
    return mezclar(e.bajo, e.alto, t);
  }
  const rango = Math.max(Math.abs(maximo - referencia), Math.abs(referencia - minimo), 1e-6);
  const t = Math.max(-1, Math.min(1, (valor - referencia) / rango)) * polaridad; // + mejor
  return t >= 0 ? mezclar(e.neutro, e.bien, t) : mezclar(e.neutro, e.mal, -t);
}
