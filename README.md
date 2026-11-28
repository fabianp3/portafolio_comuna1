# Población de 60 años y más en la Comuna 1 Popular (Medellín): pronóstico 2027–2030

Caso de ciencia de datos con una serie temporal muy corta (9 años). Se pronostica cuántas personas de 60 años y más habrá en la Comuna 1 Popular entre 2027 y 2030, para anticipar la demanda de servicios (por ejemplo, la estación Popular del Metrocable) en una ciudad que envejece. Se siguió **CRISP-DM**.

## Resultado en una línea
El modelo elegido, **cohortes por sexo**, pronostica el 60+ con un error de alrededor del **1,2 %** (MAPE) frente a la proyección oficial. **Subestima los cuatro años** (−0,8 % en 2027, −1,5 % en 2030), así que el pronóstico debe leerse como una **cota inferior**.

| Año | Oficial | Pronóstico | Error % |
|---|---|---|---|
| 2027 | 19.315 | 19.165 | −0,8 |
| 2028 | 19.889 | 19.653 | −1,2 |
| 2029 | 20.425 | 20.157 | −1,3 |
| 2030 | 20.931 | 20.613 | −1,5 |

![Pronóstico frente a la proyección oficial](figuras/evaluacion_reserva.png)

## Fuente de datos
Proyecciones oficiales de población de Medellín por comuna, sexo y edad (DANE / Planeación Medellín, **actualización del 30-jul-2025**), hoja «Popular». **Son proyecciones, no censos ni datos observados**: lo que se mide es cuánto se parece cada modelo a la proyección oficial, no a la realidad demográfica.

| Periodo | Años | Uso |
|---|---|---|
| Entrenamiento | 2018–2026 | Ajuste y validación |
| Reserva | 2027–2030 | Evaluación final del modelo elegido. No se usó para ajustar ni para elegir |

Variable objetivo: `pob_60_mas`, la suma de los grupos quinquenales de 60–64 a 100 y más.

## Metodología
1. **Entendimiento y preparación de datos** (notebooks 01 y 02): conversión a formato largo, diccionario, 8 pruebas de integridad de los datos, 11 de la tabla analítica y tabla analítica anual.
2. **Modelos comparados** (notebook 03). Todos con parámetros fijos, porque con 5 a 9 puntos buscarlos por rejilla sobreajusta:
   - Líneas base: último valor, deriva lineal y regresión lineal sobre el año.
   - Series de tiempo: Holt (ETS A,A,N) y ARIMA(1,1,0) con deriva.
   - **Cohortes**: el grupo de 65–69 años de hoy sale del de 60–64 de hace cinco años, multiplicado por una razón de cohorte (supervivencia y migración). Se promedian las últimas k = 3 razones y se proyecta por separado a hombres y mujeres.
   - Ridge con variables de cohorte.
3. **Validación walk-forward** con origen expansivo (2022–2025), horizonte de 1 a 3 años. Todos los modelos se comparan sobre las mismas **6 observaciones**. Regla de selección fijada antes de ver resultados: **menor RMSE**.
4. **Evaluación final** (notebook 04): el modelo elegido se compara con la reserva 2027–2030, por sexo, con análisis de sensibilidad, revisión de riesgos y pruebas de que no hay fuga de información.

### Comparación de modelos en la validación (6 observaciones)

| Modelo | MAE | RMSE | MAPE % |
|---|---|---|---|
| **Cohortes (por sexo)** | 94 | **100** | 0,51 |
| Cohortes (total) | 96 | 102 | 0,52 |
| Ridge | 125 | 159 | 0,69 |
| Holt | 145 | 188 | 0,80 |
| Deriva lineal | 210 | 241 | 1,15 |
| ARIMA(1,1,0) + deriva | 207 | 250 | 1,13 |
| Regresión lineal | 291 | 305 | 1,59 |
| Último valor | 1.105 | 1.211 | 6,02 |

## Resultados de la evaluación
- **Error:** MAE 243, RMSE 251, MAPE 1,20 %, sesgo −243. Cumple el criterio de referencia de MAPE ≤ 2 % (umbral de trabajo; el plan no fija uno).
- **Crecimiento 2026→2030:** oficial +11,9 %, modelo +10,2 %. Capta la tendencia, pero se queda corto.
- **Por sexo:** los hombres se subestiman más (MAPE 1,61 %, error de −2,0 % en 2030) que las mujeres (MAPE 0,91 %, −1,2 %).
- **Causa del sesgo:** las razones de cohorte reales de 2027–2030 son más altas que las usadas por el modelo en los 18 grupos (sexo × edad). El modelo las supone constantes y en realidad crecen. El error se concentra en los 65–89 años.
- **Sensibilidad:** cambiar la ventana de entrenamiento o k mueve el pronóstico 2030 apenas 112 personas (0,5 %), y ninguna variante elimina el sesgo.
- **Sin fuga de información:** cuatro pruebas de perturbación aprobadas (ver `Notebook/04 Evaluacion.ipynb`, actividad 5).

Detalle completo en [`doc/informe_evaluacion.md`](doc/informe_evaluacion.md) y [`doc/ficha_tecnica_modelo.md`](doc/ficha_tecnica_modelo.md). Para una lectura rápida: [`doc/resumen_ejecutivo.md`](doc/resumen_ejecutivo.md).

## Tablero interactivo
```
streamlit run app/streamlit_app.py
```
Cuatro pestañas: **proyección** (histórico, oficial y pronóstico por sexo, con rango de sensibilidad), **pirámide poblacional** (compara dos años cualesquiera entre 2018 y 2030), **grupos de edad 60+** (pronóstico frente a oficial por grupo quinquenal) y **modelo y límites**. Muestra siempre el aviso de que el pronóstico es una cota inferior.

![Pirámide poblacional 2018 frente a 2026](figuras/piramide_2018_2026.png)

## Limitaciones
- **Sesgo sistemático a la baja.** Usar el pronóstico como cota inferior. No sirve para dar la cifra exacta de un año.
- **Serie corta.** Hay 4 razones de cohorte por grupo y la comparación se apoya en 6 observaciones que se solapan, así que la ventaja de las cohortes sobre Holt no es concluyente.
- **Los intervalos no son probabilísticos.** El valor oficial cae dentro del rango de sensibilidad en 0 de 4 años y dentro de ±1,96·RMSE en 1 de 4.
- **Mortalidad y migración no se separan.** No sirve para escenarios de choque.
- **Las proyecciones se revisan.** La población total de 2019 cambia +5,8 % entre la ficha de 2015 y la actualización de 2025. Los resultados valen para la versión del 30-jul-2025.
- **Una comparación anterior contradice la ventaja de las cohortes.** En una versión previa del análisis (archivada en `archivo/`) se evaluaron *todos* los modelos sobre la reserva. En ese ejercicio la deriva lineal (MAPE 0,19 %) y ARIMA (0,22 %) quedaron mucho más cerca del oficial que las cohortes (1,21 %). El modelo no se cambió por eso: la regla de selección se fijó antes y la reserva no debe usarse para escoger. Pero indica que la ventaja de las cohortes en validación no se confirmó fuera de muestra.

## Próximos pasos
- Modelar la tendencia de las razones de cohorte en lugar de promediarlas, y validarlo con walk-forward (por ejemplo, agrupando las razones de todas las comunas de Medellín).
- Repetir la evaluación cuando Planeación publique otra versión de las proyecciones o haya datos observados.

## Estructura del repositorio
```
app/             Tablero de Streamlit
data/            Datos de entrada (intermedios y procesados)
Notebook/        01 Entendimiento · 02 Preparación · 03 Modelado · 04 Evaluación · 05 Visualización
src/             pronostico.py (modelos, validación walk-forward y evaluación) y preparacion.py
tablas/          Resultados en CSV (comparación de modelos y evaluación: eval_*.csv)
figuras/         Gráficos (evaluación, histórico, proyección con intervalos y pirámide)
doc/             Entendimiento del negocio, informe de datos, documentación de transformaciones, ficha técnica,
                 informe de evaluación, resumen ejecutivo, diccionario y plan de trabajo
archivo/         Resultados de una versión anterior del análisis (ya no se usan)
```

## Cómo reproducir
```
pip install -r requirements.txt
jupyter notebook
```
Ejecutar en orden `Notebook/01` a `05` (Restart & Run All, con un kernel que tenga las dependencias; los notebooks traen guardado el kernel `longevidad_metro`, y si usa otro nombre cámbielo en VS Code). Python 3.11. Los modelos son deterministas y la semilla está fijada en `src/pronostico.py` (`SEED = 42`).
