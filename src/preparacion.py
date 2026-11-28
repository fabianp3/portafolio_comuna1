
"""
Preparación de datos · Comuna 1 Popular (población 60+).

Pipeline: selección -> tabla anual -> variables -> particiones walk-forward -> validación.
Entrenamiento 2018-2026; la reserva 2027-2030 solo se lee para comprobar que no hay solape.
"""

from pathlib import Path

import numpy as np
import pandas as pd

GRUPOS = ["pob_0_14", "pob_15_29", "pob_30_59", "pob_60_mas"]

ANIO_INICIO = 2018
ULTIMO_ENTRENAMIENTO = 2026


def cargar_datos(base):
    """Devuelve entrenamiento quinquenal 2018-2026 y reserva 2027-2030."""

    base = Path(base)

    completo = pd.read_csv(
        base / "data" / "intermedios" /
        "comuna1_popular_largo_quinquenal_2018_2026.csv"
    )

    entrenamiento = completo[
        completo["periodo"] == "entrenamiento"
    ].copy()

    reserva = pd.read_csv(
        base / "data" / "procesados" /
        "comuna1_popular_anual_2027_2030_validacion.csv"
    )

    assert entrenamiento["anio"].max() < reserva["anio"].min(), (
        "La reserva se solapa con el entrenamiento"
    )
    assert set(entrenamiento["anio"]) == set(range(ANIO_INICIO, ULTIMO_ENTRENAMIENTO + 1))
    assert set(reserva["anio"]) == {2027, 2028, 2029, 2030}
    return entrenamiento, reserva


def tabla_anual(entrenamiento, columnas):
    """Una fila por año: grupos amplios, total, 60+ por sexo y % de 60+."""
    grupo = pd.cut(entrenamiento["edad_min"], bins=[0, 15, 30, 60, 200], labels=GRUPOS, right=False)
    anual = (entrenamiento.assign(grupo_amplio=grupo)
             .pivot_table(index="anio", columns="grupo_amplio", values="poblacion", aggfunc="sum", observed=True))
    anual.columns.name = None
    anual["poblacion_total"] = anual[GRUPOS].sum(axis=1)

    p60_sexo = (entrenamiento[entrenamiento["edad_min"] >= 60]
                .pivot_table(index="anio", columns="sexo", values="poblacion", aggfunc="sum")
                .rename(columns={"Hombre": "pob_60_mas_hombres", "Mujer": "pob_60_mas_mujeres"}))
    p60_sexo.columns.name = None
    anual = anual.join(p60_sexo)

    anual["pct_60_mas"] = anual["pob_60_mas"] / anual["poblacion_total"] * 100
    return anual.reset_index()[list(columnas)]


def crear_variables(anual, entrenamiento):
    """Variables candidatas. Todas las explicativas están rezagadas (sin usar el año objetivo)."""
    feature = anual.set_index("anio").copy()
    p5559 = (entrenamiento[entrenamiento["edad_min"] == 55]
             .groupby("anio")["poblacion"].sum().rename("pob_55_59"))
    feature = feature.join(p5559)
    feature["pob_55_59_lag1"] = feature["pob_55_59"].shift(1)
    feature["pob_55_59_lag5"] = feature["pob_55_59"].shift(5)
    for g in GRUPOS:
        feature[f"tasa_{g}"] = feature[g].pct_change().shift(1) * 100
    feature["pct_60_mas_lag1"] = feature["pct_60_mas"].shift(1)
    feature["delta_pct_60_lag1"] = feature["pct_60_mas"].diff().shift(1)
    feature["t"] = feature.index - ANIO_INICIO
    return feature


def crear_particiones(ultimo=ULTIMO_ENTRENAMIENTO, origenes=range(2022, 2026), hmax=3):
    """Walk-forward con origen expansivo; el horizonte se recorta al último año de entrenamiento."""
    filas = []
    for o in origenes:
        h = min(hmax, ultimo - o)
        filas.append({"origen": o, "entrena_desde": ANIO_INICIO, "entrena_hasta": o,
                      "n_entrena": o - ANIO_INICIO + 1, "prueba_desde": o + 1,
                      "prueba_hasta": o + h, "horizonte_max": h, "apto_cohortes": o >= 2023})
    return pd.DataFrame(filas)


def validar(anual, feature, particiones, reserva):
    assert anual.shape == (9, 9)
    assert (anual[GRUPOS].sum(axis=1) == anual["poblacion_total"]).all()
    assert (anual["pob_60_mas_hombres"] + anual["pob_60_mas_mujeres"] == anual["pob_60_mas"]).all()
    assert anual["anio"].max() == ULTIMO_ENTRENAMIENTO
    esperado = (feature.loc[2019, "pob_60_mas"] / feature.loc[2018, "pob_60_mas"] - 1) * 100
    assert np.isclose(feature.loc[2020, "tasa_pob_60_mas"], esperado), "La tasa usa información del mismo año"
    assert (particiones["entrena_hasta"] < particiones["prueba_desde"]).all()
    assert (particiones["prueba_hasta"] <= ULTIMO_ENTRENAMIENTO).all()
    assert ULTIMO_ENTRENAMIENTO < reserva["anio"].min()


def ejecutar(base):
    """Corre todo el pipeline y guarda los resultados en data/procesados/."""
    base = Path(base)
    salida = base / "data" / "procesados"
    salida.mkdir(parents=True, exist_ok=True)

    entrenamiento, reserva = cargar_datos(base)
    anual = tabla_anual(entrenamiento, reserva.columns)
    feature = crear_variables(anual, entrenamiento)
    particiones = crear_particiones()
    validar(anual, feature, particiones, reserva)

    anual.to_csv(salida / "tabla_anual_entrenamiento_2018_2026.csv", index=False)
    feature.reset_index().to_csv(salida / "tabla_variables_2018_2026.csv", index=False)
    particiones.to_csv(salida / "particiones_walk_forward.csv", index=False)
    return {"anual": anual, "feature": feature, "particiones": particiones}


if __name__ == "__main__":
    ejecutar(Path(__file__).resolve().parent.parent)
    print("Pipeline completado")
