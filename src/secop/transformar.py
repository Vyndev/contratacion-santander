"""Limpieza y tipado de los contratos descargados.

Los contratistas que son personas naturales se seudonimizan: su documento se
reemplaza por un hash con sal y su nombre por "Persona natural". Así el análisis
de concentración sigue funcionando sin publicar datos personales.
"""

from __future__ import annotations

import hashlib
import os

import pandas as pd

DOCS_EMPRESA = {"NIT"}

MODALIDADES = {
    "contratación directa": "Contratación directa",
    "contratación directa (con ofertas)": "Contratación directa",
    "contratación régimen especial": "Régimen especial",
    "contratación régimen especial (con ofertas)": "Régimen especial",
    "mínima cuantía": "Mínima cuantía",
    "selección abreviada subasta inversa": "Selección abreviada",
    "selección abreviada de menor cuantía": "Selección abreviada",
    "seleccion abreviada menor cuantia sin manifestacion interes": "Selección abreviada",
    "concurso de méritos abierto": "Concurso de méritos",
    "licitación pública": "Licitación pública",
    "licitación pública obra publica": "Licitación pública",
}

# Modalidades en las que normalmente compiten varios oferentes.
COMPETITIVAS = {"Mínima cuantía", "Selección abreviada", "Concurso de méritos", "Licitación pública"}


def seudonimo(documento: str, sal: str) -> str:
    return "PN-" + hashlib.sha256(f"{sal}:{documento}".encode()).hexdigest()[:12]


def _numero(serie: pd.Series) -> pd.Series:
    return pd.to_numeric(serie, errors="coerce")


def _fecha(serie: pd.Series) -> pd.Series:
    return pd.to_datetime(serie, errors="coerce").dt.tz_localize(None)


def transformar(crudo: pd.DataFrame, sal: str | None = None) -> pd.DataFrame:
    sal = sal if sal is not None else os.environ.get("SECOP_SAL", "secop-santander")
    df = crudo.copy()

    df = df.drop_duplicates("id_contrato")
    for c in ["valor_del_contrato", "valor_pagado", "dias_adicionados"]:
        df[c] = _numero(df[c]).fillna(0)
    for c in ["fecha_de_firma", "fecha_de_inicio_del_contrato", "fecha_de_fin_del_contrato"]:
        df[c] = _fecha(df[c])

    df["estado_contrato"] = df["estado_contrato"].str.strip().str.capitalize()
    mod = df["modalidad_de_contratacion"].fillna("").str.strip().str.lower()
    df["modalidad"] = mod.map(MODALIDADES).fillna("Otra")
    df["competitiva"] = df["modalidad"].isin(COMPETITIVAS)
    df["es_pyme"] = df["es_pyme"].eq("Si")

    empresa = df["tipodocproveedor"].isin(DOCS_EMPRESA)
    df["tipo_proveedor"] = empresa.map({True: "Persona jurídica", False: "Persona natural"})
    doc = df["documento_proveedor"].fillna("").astype(str).str.strip()
    df["id_proveedor"] = doc.where(empresa, doc.map(lambda d: seudonimo(d, sal)))
    df["proveedor"] = df["proveedor_adjudicado"].where(empresa, "Persona natural")

    duracion = (df["fecha_de_fin_del_contrato"] - df["fecha_de_inicio_del_contrato"]).dt.days
    df["duracion_dias"] = duracion.where(duracion >= 0)
    df["anio"] = df["fecha_de_firma"].dt.year.astype("Int64")
    df["mes"] = df["fecha_de_firma"].dt.month.astype("Int64")
    df["url"] = df["urlproceso"].str.extract(r"(https?://[^'\"}]+)", expand=False)

    columnas = [
        "id_contrato", "nombre_entidad", "nit_entidad", "ciudad", "orden", "sector",
        "estado_contrato", "tipo_de_contrato", "modalidad", "modalidad_de_contratacion",
        "competitiva", "justificacion_modalidad_de", "objeto_del_contrato",
        "codigo_de_categoria_principal", "fecha_de_firma", "fecha_de_inicio_del_contrato",
        "fecha_de_fin_del_contrato", "duracion_dias", "anio", "mes", "tipo_proveedor",
        "id_proveedor", "proveedor", "es_pyme", "valor_del_contrato", "valor_pagado",
        "dias_adicionados", "url",
    ]
    df = df[columnas].rename(columns={
        "valor_del_contrato": "valor",
        "fecha_de_firma": "fecha_firma",
        "fecha_de_inicio_del_contrato": "fecha_inicio",
        "fecha_de_fin_del_contrato": "fecha_fin",
        "justificacion_modalidad_de": "justificacion_modalidad",
        "objeto_del_contrato": "objeto",
        "codigo_de_categoria_principal": "categoria_unspsc",
        "nombre_entidad": "entidad",
        "modalidad_de_contratacion": "modalidad_original",
    })
    return df.dropna(subset=["fecha_firma"]).reset_index(drop=True)
