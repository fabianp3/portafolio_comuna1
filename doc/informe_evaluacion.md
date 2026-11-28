# Informe de evaluación · Población de 60 años y más, Comuna 1 Popular (Medellín)

**Etapa 5 del plan de trabajo (CRISP-DM)** · Notebook de referencia: `Notebook/04 Evaluacion.ipynb`

---

## 1. Resumen

- **Qué se evaluó:** el modelo final, **cohortes por sexo con k = 3**, ajustado con datos 2018–2026, contra la proyección oficial 2027–2030 (DANE / Planeación Medellín, actualización del 30-jul-2025).
- **Resultado:** error medio absoluto de 243 personas (**MAPE 1,20 %**). El modelo **subestima los cuatro años** y el error crece con el horizonte (−0,8 % en 2027, −1,5 % en 2030).
- **Criterio de éxito:** MAPE ≤ 2 %. Cumple. El plan no fija un umbral numérico; este valor es una referencia de trabajo y debe ser confirmado.
- **Causa del sesgo:** las razones de cohorte reales de 2027–2030 son más altas que las usadas por el modelo en los 18 grupos (sexo × grupo de edad). El modelo supone razones constantes y la tendencia es creciente.
- **No se encontró fuga de información.**
- **Decisión:** el modelo se mantiene como final y su pronóstico se presenta como **cota inferior**.

Todo se mide contra proyecciones oficiales, no contra población observada.

## 2. Evaluación contra los valores oficiales 2027–2030

| Año | Oficial | Pronóstico | Error | Error % |
|---|---|---|---|---|
| 2027 | 19.315 | 19.165 | −150 | −0,8 |
| 2028 | 19.889 | 19.653 | −236 | −1,2 |
| 2029 | 20.425 | 20.157 | −268 | −1,3 |
| 2030 | 20.931 | 20.613 | −318 | −1,5 |

| Métrica | Cohortes por sexo (k = 3) | Último valor (referencia) |
|---|---|---|
| MAE | 243 | 1.441 |
| RMSE | 251 | 1.562 |
| MAPE | 1,20 % | 7,07 % |
| Sesgo | −243 | −1.441 |

- Entre 2026 y 2030 el 60+ oficial crece un **11,9 %** y el modelo proyecta un **10,2 %**: capta la tendencia, pero se queda corto.
- **Intervalos:** el valor oficial cae dentro del rango de sensibilidad en 0 de 4 años y dentro de ±1,96·RMSE de la validación en 1 de 4. No deben presentarse como intervalos de probabilidad.
- «Último valor» se incluye solo como piso de referencia. No interviene en ninguna selección.

## 3. Análisis por sexo

| Sexo | MAE | RMSE | MAPE | Error 2030 | Crecimiento 2026→2030 (oficial / modelo) |
|---|---|---|---|---|---|
| Hombres | 135 | 139 | 1,61 % | −2,0 % | 12,2 % / 9,9 % |
| Mujeres | 108 | 112 | 0,91 % | −1,2 % | 11,8 % / 10,5 % |
| Total | 243 | 251 | 1,20 % | −1,5 % | 11,9 % / 10,2 % |

- Ambos sexos se subestiman, pero los **hombres más**: aportan cerca del 55–57 % del error total siendo alrededor del 41 % del 60+.
- En los hombres el error de 2030 llega al 2,0 %, justo en el umbral de referencia.

## 4. Análisis de sensibilidad (exploratorio)

La reserva ya estaba abierta, así que este análisis mide la dependencia del resultado y **no se usó para elegir otra configuración**.

| Caso | MAPE % | Pronóstico 2030 | Error 2030 % |
|---|---|---|---|
| **Base: desde 2018, k = 3** | 1,20 | 20.613 | −1,52 |
| Ventana desde 2019, k = 3 | 1,20 | 20.613 | −1,52 |
| Ventana desde 2020, k = 3 (2 razones) | 1,09 | 20.637 | −1,40 |
| Desde 2018, k = 1 | 0,94 | 20.669 | −1,25 |
| Desde 2018, k = 2 | 1,09 | 20.637 | −1,40 |
| Desde 2018, k = 4 | 1,33 | 20.585 | −1,65 |
| Origen 2025 (sin 2026) | 1,46 | 20.557 | −1,79 |

- El pronóstico 2030 queda entre 20.557 y 20.669 (amplitud de 112 personas, 0,5 %). **El resultado depende poco de la ventana y de k.**
- Los 7 casos subestiman y los 7 cumplen MAPE ≤ 2 %.
- Empezar en 2019 es idéntico a empezar en 2018: con k = 3 se usan las mismas tres razones (2024–2026).
- A más peso de las razones recientes, menos error. Es coherente con razones crecientes, pero no cambia la conclusión: aun con k = 1 el sesgo sigue siendo negativo.

## 5. Diagnóstico del sesgo

La ficha técnica planteaba como explicación probable las razones de cohorte crecientes, sin contrastarla. Con la reserva por grupo quinquenal se calcularon las razones reales de 2027–2030:

- En **17 de 18** grupos la razón crece en el entrenamiento.
- En **18 de 18** grupos la razón real de 2027–2030 supera a la usada por el modelo.
- El error de 2030 se concentra en los **65–89 años (84 %)**; el grupo 80–84 aporta el 23 %.

Queda sin resolver *por qué* crecen las razones. Pueden reflejar menor mortalidad o mayor llegada neta de población, y el modelo no distingue entre ambas. También podrían ser un artefacto de cómo se construyó la proyección oficial (hipótesis no verificada).

## 6. Riesgos y limitaciones

| Riesgo | Efecto | Qué hacer |
|---|---|---|
| Serie corta (9 años, 4 razones por grupo) | Poca capacidad de distinguir modelos y de estimar tendencias | Parámetros fijos; reevaluar con más años |
| Razones de cohorte no constantes | Sesgo negativo sistemático | Usar el pronóstico como cota inferior |
| Mortalidad y migración no separadas | No sirve para escenarios de choque | Declarar el supuesto «las razones recientes se mantienen» |
| Cambio de versión de las proyecciones (+5,8 % en la población total de 2019 entre la ficha de 2015 y la actualización de 2025) | La revisión de la fuente puede mover el nivel más que el error del modelo | Citar la versión; repetir la evaluación si se publica otra |
| Datos proyectados, no observados | Se mide el parecido con la proyección, no con la realidad | Declararlo en todo resultado |
| Intervalos mal calibrados (0/4 y 1/4) | No son intervalos de probabilidad | Mostrarlos solo como orientación |
| Mayor error en hombres | La fiabilidad no es igual por sexo | Reportar el total con esa advertencia |

## 7. Revisión del proceso: fuga de información

Cuatro pruebas ejecutables, todas aprobadas:

1. **A.** Los archivos de entrenamiento y las particiones terminan en 2026.
2. **B.** El pronóstico final no cambia si se multiplica la reserva por 3.
3. **C.** En cada origen del walk-forward, el pronóstico no cambia si se alteran los datos posteriores (cohortes, último valor, deriva, regresión, Holt y ARIMA).
4. **D.** La regla de selección, aplicada solo a la validación, da el modelo elegido (6 observaciones comunes para todos).

**No probado con código:** el modelo Ridge (su código está en el notebook 03; por lectura solo usa años ≤ origen, y no es el modelo final) y que la reserva no se miró antes de elegir el modelo, que se sostiene por procedimiento (regla y k = 3 fijados antes de abrirla).

## 8. Conclusiones y siguientes pasos

**Conclusiones**
1. El modelo cumple el criterio de éxito de referencia (MAPE 1,20 % frente a un umbral de 2 %) y capta la tendencia del 60+, pero **subestima de forma sistemática** y el error crece con el horizonte.
2. El sesgo tiene una causa identificada y respaldada con datos: razones de cohorte crecientes que el modelo supone constantes.
3. El resultado es robusto a la ventana y a k (variación de 0,5 % en 2030); ninguna configuración elimina el sesgo.
4. No hay fuga de información.

**Decisiones**
- **Mantener** cohortes por sexo con k = 3 como modelo final. No se cambia k con base en la reserva, porque ya fue observada.
- **Presentar el pronóstico como cota inferior**, con la versión de los datos (30-jul-2025) y la advertencia de que son proyecciones oficiales.
- **No presentar los intervalos como probabilísticos.**

**Mejoras futuras (fuera del alcance del portafolio actual)**
- Modelar la tendencia de las razones de cohorte. Con 4 razones por grupo no se puede validar bien; podría hacerse agrupando las razones de todas las comunas de Medellín (`data/comunas.xlsx`) *(idea no probada)*.
- Repetir la evaluación cuando Planeación publique otra versión de las proyecciones o haya datos observados.

**Pendiente del plan**
- Etapa 6 (despliegue): reescribir el `README.md` (aún describe una versión anterior del modelo), limpiar los archivos viejos de `tablas/` y `figuras/`, notebook final limpio, publicación en GitHub y resumen ejecutivo.
- Etapa 7 (visualización): gráficos finales y tablero en Streamlit.

## 9. Reproducción

1. Ejecutar `Notebook/04 Evaluacion.ipynb` completo (kernel `longevidad_metro`, Restart & Run All).
2. Salidas en `tablas/` (`eval_*.csv`) y `figuras/` (`evaluacion_reserva.png`, `evaluacion_por_sexo.png`, `evaluacion_sensibilidad.png`).
3. Funciones en `src/pronostico.py` (`proyectar_total`, `proyectar_grupos`, `resumen_metricas`).

---

*Archivos relacionados:* `doc/ficha_tecnica_modelo.md`, `doc/informe.md`, `doc/Plan_de_Trabajo_Prediccion_Poblacion_Comuna1.xlsx`.
