"""Genera reporte/REPORTE.md con figuras y la lista de señales en CSV."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from secop import base  # noqa: E402

SALIDA = Path("reporte")
UMBRAL_DIRECTA = 1e9  # $1.000 millones
VALOR_MINIMO = 5e9  # entidades con más de $5.000 millones contratados con empresas

AZUL, GRIS, NARANJA = "#1F4E79", "#9AA5B1", "#D9822B"
plt.rcParams.update({
    "figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "font.size": 9,
})


def _pesos(v: float) -> str:
    """Valor en miles de millones con separadores colombianos."""
    return f"${v:,.0f}".replace(",", ".") + " mil millones"


def _n(v: float) -> str:
    return f"{v:,.0f}".replace(",", ".")


def _pct(v: float) -> str:
    return f"{100 * v:.1f} %".replace(".", ",")


def _tabla(df: pd.DataFrame) -> str:
    return df.to_markdown(index=False, disable_numparse=True)


def figura_garantias(mensual: pd.DataFrame, ruta: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.bar(mensual["mes"], mensual["contratos"], width=25, color=AZUL)
    for inicio, fin, rotulo in [("2022-01-29", "2022-06-19", "Ley de Garantías 2022"),
                                ("2026-01-31", "2026-06-21", "Ley de Garantías 2026")]:
        ax.axvspan(pd.Timestamp(inicio), pd.Timestamp(fin), color=NARANJA, alpha=0.15)
        ax.text(pd.Timestamp(inicio), ax.get_ylim()[1] * 0.92, " " + rotulo, color=NARANJA, fontsize=8)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_ylabel("Contratos firmados")
    ax.set_title("Contratación directa con personas naturales por mes", loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def figura_modalidades(modalidades: pd.DataFrame, ruta: Path) -> None:
    m = modalidades.sort_values("valor_mm")
    fig, ax = plt.subplots(figsize=(8, 3.0))
    ax.barh(m["modalidad"], m["valor_mm"] / 1000, color=[AZUL if v == "Contratación directa" else GRIS for v in m["modalidad"]])
    for y, (v, n) in enumerate(zip(m["valor_mm"] / 1000, m["contratos"])):
        ax.text(v, y, f"  {v:.1f}".replace(".", ",") + f" billones · {_n(n)} contratos", va="center", fontsize=8)
    ax.set_xlabel("Valor contratado (billones de pesos)")
    ax.set_xlim(0, m["valor_mm"].max() / 1000 * 1.45)
    ax.set_title("Valor contratado por modalidad", loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def generar() -> Path:
    SALIDA.mkdir(exist_ok=True)
    with base.conectar(solo_lectura=True) as con:
        total = con.execute("SELECT count(*), sum(valor)/1e9, min(fecha_firma), max(fecha_firma) FROM v_contratos").fetchone()
        anual = base.consulta(con, "resumen_anual")
        modalidades = base.consulta(con, "modalidades")
        mensual = base.consulta(con, "mensual_garantias")
        entidades = base.consulta(con, "entidades", limite=10)
        concentracion = base.consulta(con, "concentracion", limite=10, valor_minimo=VALOR_MINIMO)
        alertas = base.consulta(con, "alertas", umbral_directa=UMBRAL_DIRECTA, valor_minimo=VALOR_MINIMO)

    figura_garantias(mensual, SALIDA / "garantias.png")
    figura_modalidades(modalidades, SALIDA / "modalidades.png")
    alertas.drop(columns=["proveedor"]).to_csv(SALIDA / "senales.csv", index=False)

    n, valor, desde, hasta = total
    directa = modalidades.set_index("modalidad").loc["Contratación directa"]
    pct_directa_n = directa["contratos"] / modalidades["contratos"].sum()
    m = mensual.set_index("mes")["contratos"]
    ene22, feb_jun22 = m.get(pd.Timestamp("2022-01-01"), 0), m[pd.Timestamp("2022-02-01"):pd.Timestamp("2022-06-01")].mean()

    t_anual = anual.assign(
        contratos=anual["contratos"].map(_n),
        valor=anual["valor_mm"].map(_pesos),
        directa_n=anual["pct_directa_n"].map(_pct),
        directa_valor=anual["pct_directa_valor"].map(_pct),
    )[["anio", "contratos", "valor", "directa_n", "directa_valor"]]
    t_anual.columns = ["Año", "Contratos", "Valor", "% directa (número)", "% directa (valor)"]

    t_ent = entidades.assign(
        contratos=entidades["contratos"].map(_n),
        valor=entidades["valor_mm"].map(_pesos),
        directa=entidades["pct_directa_n"].map(_pct),
        competitiva=entidades["pct_competitiva_valor"].map(_pct),
    )[["entidad", "contratos", "valor", "directa", "competitiva"]]
    t_ent.columns = ["Entidad", "Contratos", "Valor", "% directa (número)", "% competitiva (valor)"]

    t_con = concentracion.assign(
        hhi=concentracion["hhi"].map(_n),
        valor=concentracion["valor_mm"].map(_pesos),
        cuota=concentracion["cuota_mayor"].map(_pct),
    )[["entidad", "proveedores", "valor", "hhi", "proveedor_mayor", "cuota"]]
    t_con.columns = ["Entidad", "Proveedores", "Valor con empresas", "HHI", "Proveedor principal", "Cuota"]

    conteo = alertas[["directa_alto_valor", "valor_atipico", "adicion_larga", "proveedor_dominante"]].sum()

    texto = f"""# Contratación pública en Santander: reporte automático

*Generado el {date.today():%Y-%m-%d} a partir de SECOP II (datos.gov.co). Se regenera cada semana.*

**Alcance:** {_n(n)} contratos con valor mayor que cero firmados entre {desde:%Y-%m-%d} y {hasta:%Y-%m-%d} por entidades de Santander, por {_pesos(valor)}.

## Hallazgos principales

1. **La contratación directa es la regla en número, no en valor.** El {_pct(pct_directa_n)} de los contratos son directos, pero suman el {_pct(directa['pct_valor'])} del valor: casi todos son contratos de prestación de servicios con personas (mediana de {str(round(directa["mediana_millones"], 1)).replace(".", ",")} millones).
2. **La Ley de Garantías se ve en los datos.** En enero de 2022 se firmaron {_n(ene22)} contratos directos con personas, y entre febrero y junio, en promedio {_n(feb_jun22)} al mes. En 2026 se repite el patrón. Las entidades adelantan la contratación de todo el año antes de que entre la restricción.
3. **Pocas entidades concentran el gasto.** Las diez entidades de la tabla de abajo suman el {_pct(entidades['valor_mm'].sum() / valor)} del valor.
4. **{_n(len(alertas))} contratos con empresas tienen al menos una señal para revisar** (detalle en [`senales.csv`](senales.csv)).

![Contratación directa con personas por mes](garantias.png)

![Valor por modalidad](modalidades.png)

## Evolución anual

{_tabla(t_anual)}

## Entidades con mayor valor contratado

{_tabla(t_ent)}

## Concentración de proveedores

Índice de Herfindahl-Hirschman (HHI) de lo que cada entidad contrata con personas jurídicas, para entidades con más de {_pesos(VALOR_MINIMO / 1e9)}. Un HHI mayor que 2.500 indica alta concentración. En entidades pequeñas o de servicios públicos (aseo, acueducto) la concentración puede deberse a que hay un solo operador posible.

{_tabla(t_con)}

## Señales para revisar

Son reglas simples sobre contratos con personas jurídicas. **No son indicios de irregularidad**: marcan contratos que merecen una segunda mirada.

| Señal | Regla | Contratos |
|---|---|---|
| Directa de alto valor | Contratación directa por más de {_pesos(UMBRAL_DIRECTA / 1e9)} | {_n(conteo['directa_alto_valor'])} |
| Valor atípico | Más de 3 desviaciones estándar (en logaritmo) sobre el valor típico de su tipo y modalidad | {_n(conteo['valor_atipico'])} |
| Adición larga | Días adicionados mayores que la duración original | {_n(conteo['adicion_larga'])} |
| Proveedor dominante | El proveedor concentra más del 50 % de lo contratado con empresas por la entidad | {_n(conteo['proveedor_dominante'])} |

## Notas de método

- Fuente: [SECOP II - Contratos Electrónicos](https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h), filtrado por departamento = Santander.
- Las modalidades se agrupan en siete categorías; "competitiva" incluye mínima cuantía, selección abreviada, concurso de méritos y licitación pública.
- Los contratistas personas naturales se seudonimizan (hash con sal) y no se publican sus nombres.
- El año en curso está incompleto.
"""
    ruta = SALIDA / "REPORTE.md"
    ruta.write_text(texto)
    return ruta
