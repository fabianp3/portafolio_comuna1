"""Modelos de pronóstico de población 60+ (Comuna 1 Popular) y validación walk-forward.

Todos los modelos reciben una serie anual `y` (índice = año) con SOLO datos hasta el origen
y devuelven un DataFrame con columnas mean, lo, hi (lo/hi = NaN si el modelo no tiene intervalo).
"""
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.exponential_smoothing.ets import ETSModel

SEED = 42      # todos los modelos son deterministas; se fija igual por reproducibilidad
np.random.seed(SEED)
ALPHA = 0.05  # intervalos del 95 %


def _res(mean, lo=None, hi=None):
    n = len(mean)
    return pd.DataFrame({"mean": np.asarray(mean, float),
                         "lo": np.full(n, np.nan) if lo is None else np.asarray(lo, float),
                         "hi": np.full(n, np.nan) if hi is None else np.asarray(hi, float)})


# ---------- Carga y validación ----------
def cargar(data_dir):
    largo = pd.read_csv(f"{data_dir}/comuna1_popular_largo_2018_2026.csv")
    anual = pd.read_csv(f"{data_dir}/comuna1_popular_anual_2018_2026.csv").set_index("anio")
    valid = pd.read_csv(f"{data_dir}/comuna1_popular_anual_2027_2030_validacion.csv").set_index("anio")
    return largo, anual, valid


def validar_sumas(largo, anual):
    """Comprobaciones de coherencia antes de modelar. Devuelve Series booleana."""
    g = largo.groupby("anio")
    amplio = largo.pivot_table(index="anio", columns="grupo_amplio", values="poblacion", aggfunc="sum")
    p60_sexo = largo[largo["es_60_mas"] == 1].pivot_table(index="anio", columns="sexo", values="poblacion", aggfunc="sum")
    pruebas = {
        "9 años x 2 sexos x 21 grupos = 378 filas": len(largo) == 9 * 2 * 21,
        "sin duplicados (año, sexo, grupo)": not largo.duplicated(["anio", "sexo", "grupo_edad"]).any(),
        "sin nulos": not largo.isna().any().any(),
        "suma de grupos = poblacion_total_comuna": (g["poblacion"].sum() == g["poblacion_total_comuna"].first()).all(),
        "total largo = poblacion_total del anual": (g["poblacion"].sum() == anual["poblacion_total"]).all(),
        "0-14 largo = pob_0_14": (amplio["0-14"] == anual["pob_0_14"]).all(),
        "15-29 largo = pob_15_29": (amplio["15-29"] == anual["pob_15_29"]).all(),
        "30-59 largo = pob_30_59": (amplio["30-59"] == anual["pob_30_59"]).all(),
        "60+ largo = pob_60_mas (target)": (amplio["60+"] == anual["pob_60_mas"]).all(),
        "60+ hombres largo = pob_60_mas_hombres": (p60_sexo["Hombre"] == anual["pob_60_mas_hombres"]).all(),
        "60+ mujeres largo = pob_60_mas_mujeres": (p60_sexo["Mujer"] == anual["pob_60_mas_mujeres"]).all(),
        "hombres + mujeres 60+ = pob_60_mas": ((anual["pob_60_mas_hombres"] + anual["pob_60_mas_mujeres"]) == anual["pob_60_mas"]).all(),
        "pob_0_14+15_29+30_59+60_mas = total": ((anual[["pob_0_14", "pob_15_29", "pob_30_59", "pob_60_mas"]].sum(axis=1)) == anual["poblacion_total"]).all(),
    }
    return pd.Series(pruebas, name="aprobada")


# ---------- a) Baselines ----------
def m_ultimo(y, h):
    return _res(np.repeat(y.iloc[-1], h))


def m_deriva(y, h):
    pendiente = (y.iloc[-1] - y.iloc[0]) / (len(y) - 1)
    return _res(y.iloc[-1] + pendiente * np.arange(1, h + 1))


def m_ols(y, h):
    x = sm.add_constant(np.arange(len(y), dtype=float))
    ajuste = sm.OLS(y.values.astype(float), x).fit()
    xf = sm.add_constant(np.arange(len(y), len(y) + h, dtype=float), has_constant="add")
    sf = ajuste.get_prediction(xf).summary_frame(alpha=ALPHA)
    return _res(sf["mean"], sf["obs_ci_lower"], sf["obs_ci_upper"])


# ---------- b) Holt y ARIMA ----------
def m_holt(y, h):
    """Holt (tendencia aditiva, sin amortiguar) como modelo de espacio de estados ETS(A,A,N)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        # ETSModel exige un índice temporal de pandas para generar predicciones
        serie = pd.Series(y.values.astype(float), index=pd.date_range("2000-01-01", periods=len(y), freq="YS"))
        ajuste = ETSModel(serie, error="add", trend="add", initialization_method="estimated").fit(disp=False)
        sf = ajuste.get_prediction(start=len(y), end=len(y) + h - 1).summary_frame(alpha=ALPHA)
    return _res(sf["mean"], sf["pi_lower"], sf["pi_upper"])


def m_arima(y, h):
    """ARIMA(1,1,0) con deriva: orden fijo (no se busca por rejilla con tan pocos datos)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ajuste = ARIMA(y.values.astype(float), order=(1, 1, 0), trend="t").fit()
        fc = ajuste.get_forecast(h)
        ic = np.asarray(fc.conf_int(alpha=ALPHA))
    return _res(np.asarray(fc.predicted_mean), ic[:, 0], ic[:, 1])


# ---------- c) Modelo por cohortes ----------
EDADES_60 = list(range(60, 101, 5))  # 60-64, ..., 95-99, 100+


def matriz_cohorte(largo, sexo=None):
    """Población por año (filas) y edad mínima del grupo quinquenal (columnas)."""
    d = largo if sexo is None else largo[largo["sexo"] == sexo]
    return d.pivot_table(index="anio", columns="edad_min", values="poblacion", aggfunc="sum")


def razones_cohorte(M):
    """Razón de cambio de cohorte: pob(grupo g, t) / pob(grupo g-5, t-5).
    Resume supervivencia + migración. El grupo abierto 100+ usa (95-99 + 100+) en t-5.
    """
    out = {}
    for g in EDADES_60:
        den = M[g - 5] if g < 100 else (M[95] + M[100])
        out[g] = M[g] / den.shift(5)
    return pd.DataFrame(out).dropna()


def crear_m_cohorte(M_completa, k=3):
    """Crea un modelo f(y, h) por cohortes. El origen se toma del último año de `y` y la
    matriz se recorta hasta ese año, así no puede usarse información posterior (sin fuga).
    Punto: media de las últimas k razones. Rango: todas las razones en su mínimo / máximo histórico.
    """
    def f(y, h):
        origen = int(y.index[-1])
        M = M_completa.loc[:origen]
        R = razones_cohorte(M)
        if R.empty or h > 5:
            return _res(np.full(h, np.nan))
        escenarios = {"mean": R.tail(k).mean(), "lo": R.min(), "hi": R.max()}
        sal = {c: [] for c in escenarios}
        for i in range(1, h + 1):
            anio = origen + i
            base = pd.Series({g: (M.loc[anio - 5, g - 5] if g < 100 else M.loc[anio - 5, 95] + M.loc[anio - 5, 100])
                              for g in EDADES_60})
            for c, r in escenarios.items():
                sal[c].append(float((base * r).sum()))
        return _res(sal["mean"], sal["lo"], sal["hi"])
    return f


# ---------- Validación walk-forward y métricas ----------
def walk_forward(y, modelos, origenes=range(2022, 2026), hmax=3):
    """Origen expansivo: entrena con y[:origen] y predice hasta hmax años (truncado al último año observado)."""
    filas = []
    for o in origenes:
        ytr = y.loc[:o]
        H = int(min(hmax, y.index.max() - o))
        for nombre, f in modelos.items():
            media = f(ytr, H)["mean"].values
            for i in range(H):
                filas.append({"modelo": nombre, "origen": o, "h": i + 1, "anio": o + i + 1,
                              "real": float(y.loc[o + i + 1]), "pred": media[i]})
    return pd.DataFrame(filas)


def metricas(df):
    d = df.dropna(subset=["pred"]).copy()
    d["err"] = d["pred"] - d["real"]
    d["ape"] = d["err"].abs() / d["real"] * 100
    return d.groupby("modelo").agg(n=("err", "size"), MAE=("err", lambda e: e.abs().mean()),
                                   RMSE=("err", lambda e: np.sqrt((e ** 2).mean())),
                                   MAPE=("ape", "mean"), sesgo=("err", "mean"))


# ---------- Métricas puntuales ----------
def mae(real, pred):
    return float(np.mean(np.abs(np.asarray(pred, float) - np.asarray(real, float))))


def rmse(real, pred):
    return float(np.sqrt(np.mean((np.asarray(pred, float) - np.asarray(real, float)) ** 2)))


def mape(real, pred):
    real, pred = np.asarray(real, float), np.asarray(pred, float)
    return float(np.mean(np.abs(pred - real) / real) * 100)


def resumen_metricas(real, pred):
    """MAE, RMSE, MAPE (%) y sesgo (pronóstico − real) de un pronóstico."""
    return {"MAE": mae(real, pred), "RMSE": rmse(real, pred), "MAPE %": mape(real, pred),
            "sesgo": float(np.mean(np.asarray(pred, float) - np.asarray(real, float)))}


# ---------- Proyecciones del modelo por cohortes (evaluación) ----------
def proyectar_total(ent, desde=2018, origen=2026, k=3, h=4):
    """Cohortes por sexo con datos de `desde` a `origen`. Devuelve (pronóstico total 60+ para
    origen+1 ... origen+h, número de razones de cohorte realmente usadas)."""
    d = ent[(ent["anio"] >= desde) & (ent["anio"] <= origen)]
    total, n_raz = 0, None
    for sexo in ["Hombre", "Mujer"]:
        M = matriz_cohorte(d, sexo=sexo)
        y = M[EDADES_60].sum(axis=1)
        total = total + crear_m_cohorte(M, k=k)(y, h)["mean"].values
        n_raz = len(razones_cohorte(M))
    return pd.Series(total, index=range(origen + 1, origen + 1 + h)), min(k, n_raz)


def proyectar_grupos(ent, origen=2026, h=4, k=3):
    """Pronóstico por sexo y grupo quinquenal (columnas: sexo, edad_min, anio, pred)."""
    filas = []
    for sexo in ["Hombre", "Mujer"]:
        M = matriz_cohorte(ent[ent["anio"] <= origen], sexo=sexo)
        r = razones_cohorte(M).tail(k).mean()
        for i in range(1, h + 1):
            a = origen + i
            for g in EDADES_60:
                base = M.loc[a - 5, g - 5] if g < 100 else M.loc[a - 5, 95] + M.loc[a - 5, 100]
                filas.append({"sexo": sexo, "edad_min": g, "anio": a, "pred": base * r[g]})
    return pd.DataFrame(filas)


def pronostico_final(ent, k=3, h=4, origen=None):
    """Modelo final (cohortes por sexo). Devuelve, por año, el pronóstico y el rango de sensibilidad
    de hombres, mujeres y total (suma de ambos). Usa solo datos con año <= origen."""
    origen = int(ent["anio"].max()) if origen is None else origen
    d = ent[ent["anio"] <= origen]
    cols = {}
    for sexo, nombre in [("Hombre", "hombres"), ("Mujer", "mujeres")]:
        M = matriz_cohorte(d, sexo=sexo)
        y = M[EDADES_60].sum(axis=1)
        r = crear_m_cohorte(M, k=k)(y, h)
        cols[nombre] = r["mean"].values
        cols[f"{nombre}_bajo"] = r["lo"].values
        cols[f"{nombre}_alto"] = r["hi"].values
    res = pd.DataFrame(cols, index=pd.Index(range(origen + 1, origen + 1 + h), name="anio"))
    res["total"] = res["hombres"] + res["mujeres"]
    res["total_bajo"] = res["hombres_bajo"] + res["mujeres_bajo"]
    res["total_alto"] = res["hombres_alto"] + res["mujeres_alto"]
    return res
