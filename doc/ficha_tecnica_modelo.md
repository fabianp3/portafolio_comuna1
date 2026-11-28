# Ficha técnica del modelo · Población de 60 años y más, Comuna 1 Popular (Medellín)

**Etapa 4 del plan de trabajo (CRISP-DM)** · Notebook de referencia: `Notebook/03 Modelado.ipynb`

---

## 1. Resumen

- **Objetivo:** pronosticar la población de 60 años y más (`pob_60_mas`) de la Comuna 1 Popular para 2027–2030.
- **Modelo elegido:** **Cohortes por sexo**, es decir, proyección de cada grupo quinquenal de 60 años y más, por separado para hombres y mujeres, y suma de los resultados.
- **Resultado en la reserva 2027–2030:** error medio absoluto de unas 243 personas (MAPE ≈ 1,2 %). El modelo **subestima los cuatro años** y el error crece con el horizonte (−0,8 % en 2027, −1,5 % en 2030).
- **Limitación principal:** los intervalos de predicción no cubren el valor real en la mayoría de los años. Debe leerse el pronóstico como una cota inferior.
- **Datos:** proyecciones oficiales (DANE / Planeación Medellín, actualización del 30-jul-2025), no observaciones.

## 2. Datos

| Elemento | Detalle |
|---|---|
| Fuente | Proyecciones de población de Medellín por sexo y edad simple, 2018–2030 |
| Entrenamiento | 2018–2026 (9 años) |
| Reserva | 2027–2030 (4 años). No se usó para ajustar ni para elegir el modelo |
| Variable objetivo | `pob_60_mas` (suma de los grupos de 60–64 a 100 y más) |
| Entrada del modelo elegido | Población por año, sexo y grupo quinquenal (`edad_min`) |
| Tabla de apoyo | `data/procesados/tabla_anual_entrenamiento_2018_2026.csv` |

## 3. Descripción del modelo elegido

**Idea.** Un grupo de edad de hoy proviene del grupo cinco años más joven de hace cinco años, afectado por supervivencia y migración. Por ejemplo, el 65–69 de 2026 sale del 60–64 de 2021.

**Razón de cohorte.** Para cada grupo *g* de 60 años y más:

razón(g, t) = población del grupo *g* en *t* ÷ población del grupo *g−5* en *t−5*

El grupo abierto 100+ usa la suma de 95–99 y 100+ en *t−5*.

**Pronóstico.**
1. Se calculan las razones con los años disponibles hasta el origen.
2. Se promedian las últimas **k = 3** razones de cada grupo.
3. Se multiplica la población del grupo *g−5* de hace cinco años por esa razón.
4. Se suman los grupos. Se hace por separado para hombres y mujeres y luego se suman ambos.

**Parámetros fijos (no se buscaron por rejilla):** k = 3. Implementación en `src/pronostico.py` (`matriz_cohorte`, `razones_cohorte`, `crear_m_cohorte`).

**Horizonte máximo:** 5 años (el modelo necesita datos de hace cinco años). Con origen 2026 se proyecta 2027–2030 con datos ya observados hasta 2025.

## 4. Diseño de la validación

- **Walk-forward con origen expansivo:** orígenes 2022, 2023, 2024 y 2025. En cada uno se entrena con 2018 hasta el origen.
- **Horizonte:** 1 a 3 años, recortado a 2026.
- **Subconjunto común:** las cohortes solo pueden evaluarse desde el origen 2023 (con 5 años no hay razones suficientes). Todos los modelos se comparan sobre las mismas **6 observaciones** (origen ≥ 2023).
- **Métricas:** MAE, RMSE, MAPE y sesgo (pronóstico − real). La decisión se toma con el **RMSE**.
- **Regla de selección (fijada antes de ver resultados):** menor RMSE en el subconjunto común.
- **Sin fuga:** cada modelo recibe solo datos hasta su origen. La reserva se abrió una sola vez, con el modelo ya elegido.

## 5. Comparación de modelos (6 observaciones, origen ≥ 2023)

| Modelo | MAE | RMSE | MAPE % | Sesgo |
|---|---|---|---|---|
| **Cohortes (por sexo)** | 94,4 | **99,7** | 0,51 | −94,4 |
| Cohortes (total) | 96,1 | 101,6 | 0,52 | −96,1 |
| Ridge (pob_55_59, pct_60_mas; α = 1) | 125,3 | 158,6 | 0,69 | −81,7 |
| Holt (ETS A,A,N) | 145,2 | 187,7 | 0,80 | −104,9 |
| Deriva lineal | 210,4 | 240,8 | 1,15 | −210,4 |
| ARIMA(1,1,0) con deriva | 206,6 | 249,9 | 1,13 | −206,6 |
| Regresión lineal sobre el año | 291,0 | 305,0 | 1,59 | −291,0 |
| Último valor | 1.105,2 | 1.210,8 | 6,02 | −1.105,2 |

**Lectura**
- Cohortes por sexo y cohortes del total difieren en unas 2 personas de RMSE. Esa diferencia no es real con 6 observaciones; el ganador por regla es el modelo por sexo, que además es el que describe el plan de trabajo.
- Todos los modelos subestiman (sesgo negativo).
- Separar Holt por sexo no lo mejora (RMSE ≈ 214 frente a ≈ 188 del Holt agregado).

**Cautela sobre la ventaja de las cohortes.** Viene sobre todo del origen 2023, donde Holt falla mucho (errores de −153 a −338). En 2024 y 2025 Holt queda más cerca del real (errores de +23 a +72), mientras que las cohortes subestiman en los 6 casos. Además, los 6 puntos se solapan (son los mismos años vistos desde distintos orígenes), así que no son seis pruebas independientes y la diferencia no es concluyente.

## 6. Pronóstico y evaluación sobre la reserva 2027–2030

Modelo ajustado con datos hasta 2026 y evaluado una sola vez:

| Año | Real | Pronóstico | Error | Error % |
|---|---|---|---|---|
| 2027 | 19.315 | 19.165 | −150 | −0,8 |
| 2028 | 19.889 | 19.653 | −236 | −1,2 |
| 2029 | 20.425 | 20.157 | −268 | −1,3 |
| 2030 | 20.931 | 20.613 | −318 | −1,5 |

Métricas sobre la reserva (calculadas a partir de la tabla): MAE ≈ 243, RMSE ≈ 251, MAPE ≈ 1,2 %, sesgo ≈ −243.

- Entre 2026 y 2030 el 60+ real crece un 11,9 % y el modelo proyecta un 10,2 %: capta la tendencia, pero se queda corto.
- El RMSE de la reserva es unas 2,5 veces el de validación (251 frente a 99,7). Es esperable: aquí hay un horizonte de 4 años y el error se acumula.

## 7. Intervalos de predicción

| Intervalo | Cómo se calcula | Cobertura del real en 2027–2030 |
|---|---|---|
| Rango de sensibilidad | Mínimo y máximo de las razones de cohorte históricas, por sexo, sumados | 0 de 4 años |
| Empírico ±1,96·RMSE | RMSE de la validación (99,7), simétrico | 1 de 4 años (solo 2027) |

**No deben presentarse como intervalos con probabilidad.**
- El rango de sensibilidad solo mezcla razones ya vistas, y las razones reales siguieron subiendo por encima del máximo histórico.
- El empírico es simétrico y no recoge el sesgo, y se calculó con horizontes de 1 a 3 años, por lo que en 2030 (h = 4) extrapola.

## 8. Limitaciones y riesgos

| Limitación | Efecto | Qué hacer |
|---|---|---|
| **Sesgo negativo sistemático** | El real queda entre un 0,8 y un 1,5 % por encima del pronóstico y la diferencia crece con el horizonte | Usar el pronóstico como cota inferior |
| Razones de cohorte crecientes | El modelo supone razones constantes (promedio de 3) y los grupos de 65 años y más mejoran cada año. Por ejemplo, la razón del 80–84 pasa de 0,720 (2023) a 0,750 (2026). *Contrastado en la Etapa 5: en 18 de 18 grupos la razón real de 2027–2030 supera a la usada (`doc/informe_evaluacion.md`)* | Futuro: modelar la tendencia de las razones o corregir el sesgo con una validación nueva |
| Serie corta (9 años) y suavizada | Poca capacidad de comparar modelos; diferencias pequeñas no concluyentes | Modelos de parámetros fijos, comparación sobre las mismas observaciones |
| Solo 4 razones de cohorte por grupo | Estabilidad difícil de juzgar | No se sobreajustó |
| Datos de proyección, no observados | Se mide el parecido con la proyección oficial, no con la realidad | Declararlo en todo resultado |
| Proyecciones sujetas a revisión | El nivel cambia entre versiones (+5,8 % en 2019 respecto a la ficha de 2015) | Citar la versión: actualización 2025 (30-jul-2025) |
| Intervalos mal calibrados | Cobertura de 0/4 y 1/4 | No usarlos como intervalos probabilísticos |

## 9. Uso recomendado

- **Sirve para:** estimar el orden de magnitud y la tendencia del 60+ de la comuna en los próximos 4 años, con un error relativo de alrededor del 1 %.
- **No sirve para:** afirmar la cifra exacta de un año concreto, tomar intervalos como probabilidades, ni extrapolar más allá de 5 años desde el último dato.

## 10. Reproducción

1. Ejecutar `Notebook/02 Preparacion_datos.ipynb` (o `src/preparacion.py`): genera `tabla_anual_entrenamiento_2018_2026.csv`, `tabla_variables_2018_2026.csv` y `particiones_walk_forward.csv`.
2. Ejecutar `Notebook/03 Modelado.ipynb` completo (Restart & Run All).
3. Salidas en `tablas/`: `wf_base.csv`, `metricas_base_comun.csv`, `comparacion_modelos_comun.csv`, `pronostico_2027_2030.csv` y `evaluacion_reserva_2027_2030.csv`. Técnicas en `doc/tecnicas_seleccionadas.csv`.
4. Dependencias: pandas, numpy, scikit-learn, statsmodels. Módulo propio: `src/pronostico.py`.

---

*Archivos relacionados:* `doc/informe.md` (entendimiento de los datos), `doc/diccionario_datos.csv`, `doc/Plan_de_Trabajo_Prediccion_Poblacion_Comuna1.xlsx`.
