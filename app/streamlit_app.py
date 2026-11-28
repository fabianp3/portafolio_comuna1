"""Tablero · Población de 60 años y más en la Comuna 1 Popular (Medellín).

Ejecutar desde la raíz del proyecto:  streamlit run app/streamlit_app.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "src"))
import pronostico as pr

st.set_page_config(page_title="Población 60+ · Comuna 1 Popular", layout="wide")

COLOR_HIST, COLOR_OFICIAL, COLOR_PRON = "#6b7280", "#2563eb", "#dc2626"
SEXOS = {"Total": "total", "Hombres": "hombres", "Mujeres": "mujeres"}
COL_ANUAL = {"total": "pob_60_mas", "hombres": "pob_60_mas_hombres", "mujeres": "pob_60_mas_mujeres"}


@st.cache_data
def cargar():
    completo = pd.read_csv(BASE / "data" / "intermedios" / "comuna1_popular_largo_quinquenal_2018_2026.csv")
    ent = completo[completo["periodo"] == "entrenamiento"].copy()
    anual = pd.read_csv(BASE / "data" / "procesados" / "tabla_anual_entrenamiento_2018_2026.csv").set_index("anio")
    oficial = pd.read_csv(BASE / "data" / "procesados" / "comuna1_popular_anual_2027_2030_validacion.csv").set_index("anio")
    pron = pr.pronostico_final(ent)
    rmse_val = pd.read_csv(BASE / "tablas" / "comparacion_modelos_comun.csv", index_col=0).loc["Cohortes (por sexo)", "RMSE"]
    grupos = pr.proyectar_grupos(ent)
    real_g = completo[(completo["periodo"] == "validacion") & (completo["edad_min"] >= 60)][
        ["sexo", "edad_min", "grupo_edad", "anio", "poblacion"]].rename(columns={"poblacion": "oficial"})
    grupos = grupos.merge(real_g, on=["sexo", "edad_min", "anio"])
    return completo, anual, oficial, pron, rmse_val, grupos


completo, anual, oficial, pron, rmse_val, grupos = cargar()

st.title("Población de 60 años y más · Comuna 1 Popular, Medellín")
st.caption("Pronóstico 2027–2030 con el modelo de cohortes por sexo, comparado con la proyección oficial "
           "(DANE / Planeación Medellín, actualización del 30-jul-2025).")
st.warning("**Son proyecciones oficiales, no datos observados.** El modelo subestima los cuatro años "
           "(−0,8 % en 2027, −1,5 % en 2030): lea el pronóstico como una **cota inferior**.", icon="⚠️")

with st.sidebar:
    st.header("Filtros")
    etiqueta = st.radio("Sexo", list(SEXOS), index=0)
    sexo = SEXOS[etiqueta]
    st.divider()
    st.caption("Los intervalos se muestran solo como orientación: no son intervalos de probabilidad "
               "(el valor oficial cae dentro en 0 de 4 años el rango de sensibilidad y en 1 de 4 el empírico).")

t1, t2, t3, t4 = st.tabs(["Proyección", "Pirámide poblacional", "Grupos de edad 60+", "Modelo y límites"])

# ------------------------------------------------------------------ 1. Proyección
with t1:
    col = COL_ANUAL[sexo]
    hist, real, pred = anual[col], oficial[col], pron[sexo]
    err = (pred / real - 1) * 100

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("60+ en 2026 (oficial)", f"{hist.iloc[-1]:,.0f}".replace(",", "."))
    c2.metric("2030 oficial", f"{real.loc[2030]:,.0f}".replace(",", "."), f"{real.loc[2030] / hist.iloc[-1] - 1:+.1%} vs 2026")
    c3.metric("2030 pronóstico", f"{pred.loc[2030]:,.0f}".replace(",", "."), f"{pred.loc[2030] / hist.iloc[-1] - 1:+.1%} vs 2026")
    c4.metric("Error 2030", f"{err.loc[2030]:+.1f} %", help="(pronóstico − oficial) / oficial")

    cb1, cb2 = st.columns(2)
    ver_rango = cb1.checkbox("Rango de sensibilidad", value=True,
                             help="Todas las razones de cohorte en su mínimo y su máximo histórico.")
    ver_emp = cb2.checkbox("±1,96·RMSE de validación (solo total)", value=(sexo == "total"), disabled=(sexo != "total"),
                           help="RMSE del modelo en la validación walk-forward (99,7), simétrico.")

    fig = go.Figure()
    if ver_rango:
        fig.add_trace(go.Scatter(x=list(pred.index) + list(pred.index[::-1]),
                                 y=list(pron[f"{sexo}_bajo"]) + list(pron[f"{sexo}_alto"][::-1]),
                                 fill="toself", fillcolor="rgba(220,38,38,0.12)", line=dict(width=0),
                                 name="Rango de sensibilidad", hoverinfo="skip"))
    if ver_emp and sexo == "total":
        fig.add_trace(go.Scatter(x=list(pred.index) + list(pred.index[::-1]),
                                 y=list(pred - 1.96 * rmse_val) + list(pred[::-1] + 1.96 * rmse_val),
                                 fill="toself", fillcolor="rgba(245,158,11,0.15)", line=dict(width=0),
                                 name="±1,96·RMSE", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=hist.index, y=hist, name="Entrenamiento (oficial)", line=dict(color=COLOR_HIST)))
    fig.add_trace(go.Scatter(x=real.index, y=real, name="Oficial 2027–2030", mode="lines+markers", line=dict(color=COLOR_OFICIAL)))
    fig.add_trace(go.Scatter(x=pred.index, y=pred, name="Pronóstico", mode="lines+markers",
                             line=dict(color=COLOR_PRON, dash="dash"), marker=dict(symbol="square")))
    fig.add_vline(x=2026.5, line_dash="dot", line_color="#9ca3af")
    fig.update_layout(height=430, margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Personas", hovermode="x unified",
                      legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig, width="stretch")

    tabla = pd.DataFrame({"Oficial": real, "Pronóstico": pred.round(0), "Error": (pred - real).round(0), "Error %": err.round(2)})
    tabla.index.name = "Año"
    st.dataframe(tabla, width="stretch")

# ------------------------------------------------------------------ 2. Pirámide
with t2:
    anios = sorted(completo["anio"].unique())
    c1, c2 = st.columns(2)
    a1 = c1.select_slider("Año A", anios, value=2018)
    a2 = c2.select_slider("Año B", anios, value=2026)
    st.caption("Hasta 2026 es la proyección usada para entrenar; de 2027 a 2030 es la proyección oficial de la reserva. "
               "Esta pirámide es siempre la proyección oficial, no el pronóstico del modelo.")
    orden = completo[["edad_min", "grupo_edad"]].drop_duplicates().sort_values("edad_min")

    def piramide(anio):
        d = completo[completo["anio"] == anio].pivot_table(index="edad_min", columns="sexo", values="poblacion", aggfunc="sum")
        d = d.reindex(orden["edad_min"])
        f = go.Figure()
        f.add_trace(go.Bar(y=orden["grupo_edad"], x=-d["Hombre"], orientation="h", name="Hombres", marker_color="#2563eb",
                           customdata=d["Hombre"], hovertemplate="%{y}: %{customdata:,.0f}<extra>Hombres</extra>"))
        f.add_trace(go.Bar(y=orden["grupo_edad"], x=d["Mujer"], orientation="h", name="Mujeres", marker_color="#db2777",
                           hovertemplate="%{y}: %{x:,.0f}<extra>Mujeres</extra>"))
        f.add_hrect(y0=11.5, y1=20.5, fillcolor="rgba(0,0,0,0.05)", line_width=0)      # grupos de 60 y más
        lim = float(completo.pivot_table(index=["anio", "edad_min"], columns="sexo", values="poblacion").max().max()) * 1.05
        f.update_layout(barmode="overlay", height=560, margin=dict(l=10, r=10, t=40, b=10), title=f"{anio}",
                        xaxis=dict(range=[-lim, lim], tickvals=np.linspace(-lim, lim, 5),
                                   ticktext=[f"{abs(v):,.0f}".replace(",", ".") for v in np.linspace(-lim, lim, 5)]),
                        legend=dict(orientation="h", y=-0.08), bargap=0.08)
        return f

    def resumen(anio):
        d = completo[completo["anio"] == anio]
        return d[d["edad_min"] >= 60]["poblacion"].sum(), d["poblacion"].sum()

    for c, a in [(c1, a1), (c2, a2)]:
        p60, tot = resumen(a)
        c.metric(f"60+ en {a}", f"{p60:,.0f}".replace(",", "."), f"{p60 / tot:.1%} de la población")
        c.plotly_chart(piramide(a), width="stretch")
    st.caption("La banda gris marca los grupos de 60 años y más.")

# ------------------------------------------------------------------ 3. Grupos de edad
with t3:
    c1, c2 = st.columns([1, 3])
    anio = c1.select_slider("Año", [2027, 2028, 2029, 2030], value=2030)
    g = grupos[grupos["anio"] == anio].copy()
    if sexo != "total":
        g = g[g["sexo"] == ("Hombre" if sexo == "hombres" else "Mujer")]
    g = g.groupby(["edad_min", "grupo_edad"], as_index=False)[["oficial", "pred"]].sum()
    g["error"] = g["pred"] - g["oficial"]
    g["error %"] = g["error"] / g["oficial"] * 100

    f = go.Figure()
    f.add_trace(go.Bar(x=g["grupo_edad"], y=g["oficial"], name="Oficial", marker_color=COLOR_OFICIAL))
    f.add_trace(go.Bar(x=g["grupo_edad"], y=g["pred"], name="Pronóstico", marker_color=COLOR_PRON))
    f.update_layout(barmode="group", height=380, margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Personas",
                    legend=dict(orientation="h", y=-0.2))
    c2.plotly_chart(f, width="stretch")

    mostrar = g[["grupo_edad", "oficial", "pred", "error", "error %"]].rename(
        columns={"grupo_edad": "Grupo", "oficial": "Oficial", "pred": "Pronóstico", "error": "Error"})
    st.dataframe(mostrar.round(1).set_index("Grupo"), width="stretch")
    st.caption("El error se concentra en los 65–89 años (alrededor del 84 % del error total en 2030): "
               "las razones de cohorte de esos grupos crecieron más de lo que el modelo supone.")

# ------------------------------------------------------------------ 4. Modelo y límites
with t4:
    m = pd.read_csv(BASE / "tablas" / "eval_metricas_por_sexo.csv", index_col=0)
    comp = pd.read_csv(BASE / "tablas" / "comparacion_modelos_comun.csv", index_col=0)
    st.subheader("Error del modelo final contra la proyección oficial 2027–2030")
    st.dataframe(m.rename(index={"hombres": "Hombres", "mujeres": "Mujeres", "total": "Total"}).round(2), width="stretch")
    st.subheader("Comparación de modelos en la validación walk-forward (6 observaciones)")
    st.dataframe(comp.round(2), width="stretch")
    st.markdown("""
**Cómo funciona.** Cada grupo quinquenal de 60 años y más se proyecta a partir del grupo cinco años más joven de hace cinco años,
multiplicado por una *razón de cohorte* (supervivencia y migración) que se promedia con las últimas 3 observaciones. Se hace por
separado para hombres y mujeres y se suma.

**Limitaciones**
- Subestima de forma sistemática: las razones de cohorte reales de 2027–2030 son más altas que las usadas en los 18 grupos.
- Serie corta (9 años): la ventaja sobre otros modelos no es concluyente.
- Los hombres se subestiman más que las mujeres.
- Mortalidad y migración no se separan; no sirve para escenarios de choque.
- Los datos son proyecciones oficiales de una versión concreta (30-jul-2025); una revisión puede mover el nivel más que el error del modelo.

Detalle en `doc/informe_evaluacion.md` y `doc/ficha_tecnica_modelo.md`.
""")
