"""Descarga de contratos de SECOP II desde la API abierta de datos.gov.co (Socrata).

Solo se piden las columnas que usa el análisis. Se dejan fuera los datos personales
que publica el conjunto (cuentas bancarias, documentos de representantes legales,
supervisores y ordenadores del gasto).
"""

from __future__ import annotations

import logging
import time
from collections.abc import Iterator

import pandas as pd
import requests

URL = "https://www.datos.gov.co/resource/jbjy-vk9h.json"

COLUMNAS = [
    "id_contrato",
    "nombre_entidad",
    "nit_entidad",
    "ciudad",
    "orden",
    "sector",
    "estado_contrato",
    "tipo_de_contrato",
    "modalidad_de_contratacion",
    "justificacion_modalidad_de",
    "objeto_del_contrato",
    "codigo_de_categoria_principal",
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "tipodocproveedor",
    "documento_proveedor",
    "proveedor_adjudicado",
    "es_pyme",
    "valor_del_contrato",
    "valor_pagado",
    "dias_adicionados",
    "urlproceso",
]

log = logging.getLogger(__name__)


def _filtro(departamento: str, desde: str, hasta: str | None) -> str:
    condiciones = [f"departamento = '{departamento}'", f"fecha_de_firma >= '{desde}'"]
    if hasta:
        condiciones.append(f"fecha_de_firma < '{hasta}'")
    return " AND ".join(condiciones)


def paginas(
    departamento: str = "Santander",
    desde: str = "2021-01-01",
    hasta: str | None = None,
    tamano: int = 50_000,
    sesion: requests.Session | None = None,
) -> Iterator[list[dict]]:
    """Recorre la consulta por páginas, en orden estable, y entrega cada página."""
    sesion = sesion or requests.Session()
    params = {
        "$select": ",".join(COLUMNAS),
        "$where": _filtro(departamento, desde, hasta),
        "$order": "id_contrato",
        "$limit": tamano,
    }
    desplazamiento = 0
    while True:
        params["$offset"] = desplazamiento
        for intento in range(4):
            try:
                r = sesion.get(URL, params=params, timeout=120)
                r.raise_for_status()
                break
            except requests.RequestException as e:
                espera = 2**intento * 5
                log.warning("Fallo la página %s (%s); reintento en %ss", desplazamiento, e, espera)
                time.sleep(espera)
        else:
            raise RuntimeError(f"No se pudo descargar la página con offset {desplazamiento}")
        filas = r.json()
        if not filas:
            return
        log.info("Página con offset %s: %s filas", desplazamiento, len(filas))
        yield filas
        if len(filas) < tamano:
            return
        desplazamiento += tamano


def descargar(**kwargs) -> pd.DataFrame:
    """Descarga todas las páginas y las junta en un DataFrame con las columnas en texto."""
    marcos = [pd.DataFrame(p) for p in paginas(**kwargs)]
    if not marcos:
        return pd.DataFrame(columns=COLUMNAS)
    df = pd.concat(marcos, ignore_index=True)
    return df.reindex(columns=COLUMNAS)
