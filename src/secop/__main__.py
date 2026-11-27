"""Uso: python -m secop [actualizar|reporte|todo] [--desde AAAA-MM-DD]"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from secop import base, extraer, transformar

RUTA_CRUDO = Path("datos/crudo.parquet")


def actualizar(desde: str) -> None:
    crudo = extraer.descargar(desde=desde)
    RUTA_CRUDO.parent.mkdir(parents=True, exist_ok=True)
    crudo.to_parquet(RUTA_CRUDO, index=False)
    limpio = transformar.transformar(crudo)
    with base.conectar() as con:
        n = base.cargar(con, limpio)
    logging.info("Base actualizada: %s contratos", n)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="secop")
    p.add_argument("accion", choices=["actualizar", "reporte", "todo"], nargs="?", default="todo")
    p.add_argument("--desde", default="2021-01-01")
    a = p.parse_args()
    if a.accion in ("actualizar", "todo"):
        actualizar(a.desde)
    if a.accion in ("reporte", "todo"):
        from secop import reporte

        reporte.generar()


if __name__ == "__main__":
    main()
