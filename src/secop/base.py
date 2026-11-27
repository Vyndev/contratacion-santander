"""Base de datos analítica en DuckDB."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

RUTA_BD = Path("datos/secop.duckdb")
RUTA_SQL = Path(__file__).resolve().parents[2] / "sql"


def conectar(ruta: Path | str = RUTA_BD, solo_lectura: bool = False) -> duckdb.DuckDBPyConnection:
    if str(ruta) != ":memory:":
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(ruta), read_only=solo_lectura)


def cargar(con: duckdb.DuckDBPyConnection, contratos: pd.DataFrame) -> int:
    """Reemplaza la tabla de contratos y recrea las vistas de sql/vistas.sql."""
    con.register("contratos_df", contratos)
    con.execute("CREATE OR REPLACE TABLE contratos AS SELECT * FROM contratos_df")
    con.unregister("contratos_df")
    con.execute((RUTA_SQL / "vistas.sql").read_text())
    return con.execute("SELECT count(*) FROM contratos").fetchone()[0]


def consulta(con: duckdb.DuckDBPyConnection, nombre: str, **params) -> pd.DataFrame:
    """Ejecuta sql/<nombre>.sql con parámetros con nombre ($param)."""
    texto = (RUTA_SQL / f"{nombre}.sql").read_text()
    return con.execute(texto, params or None).df()
