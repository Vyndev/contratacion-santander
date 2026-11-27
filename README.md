# Contratación pública en Santander (SECOP II)

Pipeline de datos que descarga cada semana los contratos públicos de Santander desde la API abierta de SECOP II, los limpia, los carga en DuckDB, los analiza con SQL y publica un reporte con hallazgos y señales para revisar. Incluye un tablero interactivo en Streamlit.

**[Ver el reporte más reciente →](reporte/REPORTE.md)**

![Contratación directa con personas por mes](reporte/garantias.png)

## Hallazgos

- **240 mil contratos y $21,7 billones** firmados desde 2021 por 311 entidades del departamento.
- **El 82 % de los contratos son de contratación directa, pero suman solo el 35 % del valor**: son sobre todo contratos de prestación de servicios con personas, con una mediana de $13,9 millones.
- **La Ley de Garantías se ve en los datos.** Antes de las elecciones presidenciales de 2022 y 2026, las entidades firman en enero la contratación directa de casi todo el semestre (13.645 contratos en enero de 2022 frente a unos 480 al mes entre febrero y junio).
- **Las 10 entidades más grandes suman el 73 % del valor.** El índice de Herfindahl-Hirschman muestra entidades donde un solo proveedor recibe más del 80 % de lo contratado con empresas.
- **Unos 750 contratos con empresas activan al menos una señal para revisar**: contratación directa de más de $1.000 millones, valor atípico para su tipo, adiciones de plazo más largas que el contrato original o un proveedor dominante. Son señales para una segunda mirada, no indicios de irregularidad.

## Cómo funciona

```
API de datos.gov.co (Socrata)  →  extraer.py     descarga paginada con reintentos, solo las columnas necesarias
                               →  transformar.py tipos, modalidades normalizadas, seudonimización de personas naturales
                               →  DuckDB         tabla de contratos + vistas
                               →  sql/*.sql      consultas analíticas (concentración, señales, series)
                               →  reporte.py     REPORTE.md + figuras + senales.csv
GitHub Actions (lunes 6 a. m.) corre las pruebas y el pipeline, y publica el reporte actualizado
```

| Carpeta | Contenido |
|---|---|
| `src/secop/` | Extracción, transformación, carga y reporte |
| `sql/` | Consultas en SQL: resumen anual, modalidades, serie mensual, entidades, concentración (HHI) y señales |
| `app.py` | Tablero en Streamlit con filtros por año, ciudad, entidad y modalidad |
| `tests/` | Pruebas con pytest (transformación, seudonimización y reglas de señales) |
| `.github/workflows/` | Actualización semanal automática |

## Uso

```bash
uv sync
uv run python -m secop todo          # descarga (~240 mil contratos, unos 2 minutos), carga y reporte
uv run streamlit run app.py          # tablero en http://localhost:8501
uv run pytest
```

`python -m secop actualizar --desde 2023-01-01` cambia el periodo descargado.

## Datos personales

SECOP publica nombres, documentos y cuentas bancarias de los contratistas. Este proyecto no descarga cuentas bancarias ni datos de representantes legales o supervisores. A los contratistas que son personas naturales se les reemplaza el nombre por "Persona natural" y el documento por un hash con sal, así el análisis de concentración funciona sin exponer a nadie. El archivo público de señales tampoco incluye el nombre del proveedor.

## Tecnologías

Python, pandas, DuckDB, SQL, matplotlib, Plotly, Streamlit, pytest, GitHub Actions, uv.

---

Kevin Sneider Vera Galvis · [LinkedIn](https://www.linkedin.com/in/kevin-vera-230875210/)
