"""Tablero de contratación pública en Santander. Uso: streamlit run app.py"""

import pandas as pd
import plotly.express as px
import streamlit as st

from secop import base

st.set_page_config(page_title="Contratación pública en Santander", layout="wide")


@st.cache_resource
def conexion():
    return base.conectar(solo_lectura=True)


@st.cache_data
def contratos() -> pd.DataFrame:
    return conexion().execute(
        "SELECT entidad, ciudad, modalidad, tipo_de_contrato, tipo_proveedor, anio, mes, fecha_firma, valor "
        "FROM v_contratos"
    ).df()


df = contratos()
st.title("Contratación pública en Santander")
st.caption("Fuente: SECOP II, datos.gov.co. Contratos con valor mayor que cero firmados desde 2021.")

with st.sidebar:
    st.header("Filtros")
    anios = st.slider("Años", int(df.anio.min()), int(df.anio.max()), (int(df.anio.min()), int(df.anio.max())))
    ciudades = st.multiselect("Ciudad", sorted(df.ciudad.dropna().unique()))
    entidades = st.multiselect("Entidad", sorted(df.entidad.unique()))
    modalidades = st.multiselect("Modalidad", sorted(df.modalidad.unique()))

f = df[df.anio.between(*anios)]
if ciudades:
    f = f[f.ciudad.isin(ciudades)]
if entidades:
    f = f[f.entidad.isin(entidades)]
if modalidades:
    f = f[f.modalidad.isin(modalidades)]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Contratos", f"{len(f):,}".replace(",", "."))
c2.metric("Valor", f"${f.valor.sum() / 1e9:,.0f} mil M".replace(",", "."))
c3.metric("% contratación directa", f"{100 * (f.modalidad == 'Contratación directa').mean():.1f} %".replace(".", ","))
c4.metric("Entidades", f"{f.entidad.nunique():,}".replace(",", "."))

mensual = f.groupby([pd.Grouper(key="fecha_firma", freq="MS"), "modalidad"]).size().reset_index(name="contratos")
st.plotly_chart(
    px.bar(mensual, x="fecha_firma", y="contratos", color="modalidad",
           title="Contratos firmados por mes", labels={"fecha_firma": ""}),
    width="stretch",
)

izq, der = st.columns(2)
por_mod = f.groupby("modalidad").valor.sum().div(1e9).sort_values().reset_index()
izq.plotly_chart(px.bar(por_mod, x="valor", y="modalidad", orientation="h",
                        title="Valor por modalidad (miles de millones)", labels={"valor": "", "modalidad": ""}),
                 width="stretch")
top = f.groupby("entidad").valor.sum().div(1e9).nlargest(10).sort_values().reset_index()
der.plotly_chart(px.bar(top, x="valor", y="entidad", orientation="h",
                        title="Entidades con mayor valor (miles de millones)", labels={"valor": "", "entidad": ""}),
                 width="stretch")

st.subheader("Concentración de proveedores (empresas)")
st.dataframe(base.consulta(conexion(), "concentracion", limite=25, valor_minimo=5e9), width="stretch")
