import pandas as pd

from secop import base, transformar
from secop.extraer import COLUMNAS


def crudo(**cambios):
    fila = {c: None for c in COLUMNAS} | {
        "id_contrato": "C1", "nombre_entidad": "ENTIDAD", "tipodocproveedor": "Cédula de Ciudadanía",
        "documento_proveedor": "123", "proveedor_adjudicado": "Juan Pérez",
        "modalidad_de_contratacion": "Contratación Directa (con ofertas)", "valor_del_contrato": "1000",
        "fecha_de_firma": "2024-01-15T00:00:00.000", "fecha_de_inicio_del_contrato": "2024-01-16T00:00:00.000",
        "fecha_de_fin_del_contrato": "2024-03-16T00:00:00.000", "es_pyme": "No", "estado_contrato": "terminado",
        "urlproceso": "{'url': 'https://community.secop.gov.co/x'}", "tipo_de_contrato": "Prestación de servicios",
    }
    fila.update(cambios)
    return pd.DataFrame([fila])


def test_persona_natural_se_seudonimiza():
    df = transformar.transformar(crudo(), sal="s")
    assert df.loc[0, "proveedor"] == "Persona natural"
    assert df.loc[0, "id_proveedor"].startswith("PN-")
    assert "123" not in df.loc[0, "id_proveedor"]
    assert df.loc[0, "id_proveedor"] == transformar.seudonimo("123", "s")


def test_empresa_conserva_nombre_y_nit():
    df = transformar.transformar(crudo(tipodocproveedor="NIT", documento_proveedor="900", proveedor_adjudicado="ACME SAS"))
    assert df.loc[0, ["proveedor", "id_proveedor", "tipo_proveedor"]].tolist() == ["ACME SAS", "900", "Persona jurídica"]


def test_tipos_modalidad_y_duracion():
    df = transformar.transformar(crudo())
    r = df.loc[0]
    assert r["modalidad"] == "Contratación directa" and not r["competitiva"]
    assert r["valor"] == 1000 and r["duracion_dias"] == 60 and r["anio"] == 2024
    assert r["estado_contrato"] == "Terminado"
    assert r["url"] == "https://community.secop.gov.co/x"


def test_descarta_duplicados_y_fechas_invalidas():
    df = transformar.transformar(pd.concat([crudo(), crudo(), crudo(id_contrato="C2", fecha_de_firma="no")]))
    assert df["id_contrato"].tolist() == ["C1"]


def test_alertas_en_base_de_prueba():
    filas = [
        crudo(id_contrato=f"E{i}", tipodocproveedor="NIT", documento_proveedor=str(i % 3),
              proveedor_adjudicado=f"EMP{i % 3}", valor_del_contrato=str(10_000_000 + i), modalidad_de_contratacion="Mínima cuantía")
        for i in range(40)
    ]
    filas.append(crudo(id_contrato="GRANDE", tipodocproveedor="NIT", documento_proveedor="9",
                       proveedor_adjudicado="GRANDE SAS", valor_del_contrato=str(2e9)))
    df = transformar.transformar(pd.concat(filas))
    con = base.conectar(":memory:")
    base.cargar(con, df)
    a = base.consulta(con, "alertas", umbral_directa=1e9, valor_minimo=1e12)
    assert a["id_contrato"].tolist() == ["GRANDE"]
    assert bool(a.loc[0, "directa_alto_valor"])
