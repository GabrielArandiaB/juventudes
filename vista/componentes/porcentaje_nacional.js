const porcentaje = valor => `${valor.toLocaleString("es-BO", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}%`;

export const layout = { minWidth: 55, minHeight: 55 };

export async function render({ rows, numerador, denominador, escala = 100, version = "" }) {
  const { crearTarjetaNumero } = await import(`./comun/tarjeta_numero.js${version ? `?v=${version}` : ""}`);
  const totales = rows.reduce((total, row) => ({
    numerador: total.numerador + Number(row[numerador]),
    denominador: total.denominador + Number(row[denominador]),
  }), { numerador: 0, denominador: 0 });
  const valor = totales.denominador ? escala * totales.numerador / totales.denominador : 0;
  return crearTarjetaNumero({ clase: "porcentaje_nacional", valor, etiqueta: escala === 100 ? "a nivel nacional" : `por cada ${escala.toLocaleString("es-BO")}, a nivel nacional`, formatear: escala === 100 ? porcentaje : v => v.toLocaleString("es-BO", { maximumFractionDigits: 1 }) });
}
