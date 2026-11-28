# Informe de entendimiento de los datos · Comuna 1 Popular (Medellín)

**Etapa 2 del plan de trabajo (CRISP-DM) · Objetivo del proyecto:** pronosticar la población de 60 años y más (`pob_60_mas`) para 2027–2030.
**Notebook de referencia:** `Notebook/01 Entendimiento_datos.ipynb`

---

## 1. Resumen

- Los datos son **proyecciones oficiales** (DANE / Planeación Medellín, actualización del 30-jul-2025) por sexo y edad simple, 2018–2030. No son censos ni observaciones.
- La extracción del Excel a formato largo es correcta: 202 filas por año (2 sexos × 101 edades) y 546 filas en el formato quinquenal (13 años × 2 sexos × 21 grupos). Coincide con el archivo de la investigación previa en los 378 registros de 2018–2026 (0 diferencias).
- La comuna está en **transición hacia el envejecimiento**: la base de la pirámide se estrecha, las cohortes grandes pasan de 20–24 a 25–29 años, y el grupo de 60 años y más crece.
- El 60+ pasa de 18.699 personas en 2026 a 20.931 en 2030 en la proyección oficial (+11,9 %), pese a que la población total de la comuna baja (141.514 en 2026 frente a 138.747 en 2030).
- La principal limitación es la **serie corta**: 9 años de entrenamiento (2018–2026), suavizados.

## 2. Fuente y alcance

| Elemento | Detalle |
|---|---|
| Fuente | Proyecciones de población de Medellín por sexo y edad simple, 2018–2030. Alcaldía de Medellín, Departamento Administrativo de Planeación, "Actualización Año 2025" (datos DANE del 30-jul-2025) |
| Archivo | `data/comunas.xlsx`, hoja `Popular` |
| Unidad | Personas proyectadas por año, sexo y edad |
| Periodo | 2018–2030 |
| Uso en el modelado | Entrenamiento: 2018–2026 (9 años). Reserva de validación: 2027–2030 (4 años), que no se usa para ajustar |

## 3. Estructura de los datos

Se extrajo la hoja `Popular` (`header=16`, `usecols="A:O"`), se retiraron las filas de totales y se limpió el grupo "100 y más" (codificado como 100). Después se pasó de formato ancho a largo con `melt`, y se agruparon las edades en quinquenios.

| Archivo (`data/intermedios/`) | Granularidad | Filas |
|---|---|---|
| `comuna1_popular_largo_edad_simple_2018_2026.csv` | año × sexo × edad simple | 2.626 |
| `comuna1_popular_largo_quinquenal_2018_2026.csv` | año × sexo × grupo quinquenal | 546 |

> Los dos archivos tienen `2018_2026` en el nombre, pero **contienen los años 2018–2030**. El periodo se distingue con la columna `periodo` (`entrenamiento` hasta 2026, `validacion` desde 2027).

El diccionario completo está en `doc/diccionario_datos.csv`. Variables principales: `anio`, `sexo` (Hombre, Mujer), `grupo_edad` (21 grupos, de "0 a 4" a "100 y más"), `edad_min`, `poblacion` (medida) y `periodo`. El archivo de edad simple añade `edad_simple` y `edad_100_mas`.

## 4. Calidad e integridad

**Comprobaciones realizadas**

- Sumas por sexo, por grupo y total frente a los totales oficiales del Excel (`Total Hombres`, `Total Mujeres`, `Total`). El detalle de cada prueba está en `doc/validacion_integridad.csv`.
- El archivo quinquenal suma lo mismo que el de edad simple en cada año y sexo.
- Sin nulos ni duplicados en (año, sexo, grupo).
- Contraste con la investigación previa (`data/comuna1_popular_largo_2018_2026.csv`): 378 registros cruzados, 0 diferencias.

**Calidad entre versiones**

| Versión | Población 2019 |
|---|---|
| Ficha informativa de Planeación (proyección de 2015) | 132.482 |
| Actualización 2025 (este análisis) | 140.110 |
| Diferencia | +7.628 (+5,8 %) |

El nivel de la población cambia al revisar la fuente. Este análisis es válido para la actualización de 2025 y no para versiones anteriores.

## 5. Hallazgos del análisis exploratorio

### 5.1 Univariado
- `poblacion` es casi simétrica (asimetría de −0,07), con una cola mínima hacia los grupos de edad muy avanzada, que son pequeños.
- La serie de 60+ por año crece de forma sostenida.

### 5.2 Bivariado
- Los grupos de 0–25 años disminuyen entre 2018 y 2026; los de 30–45 años y los de 60 años y más aumentan.
- Correlación de cada grupo con el 60+:
  - 0–25 años, cercana a −1: disminuyen mientras el 60+ crece.
  - 30–45 años, entre +0,7 y +1: crecen junto con él.
  - 50–59 años, cercana a −0,5.
  - 60–80 años, cercana a +1. Es en parte mecánica, porque estos grupos forman parte del 60+.
  - 85 años y más: irregular (grupos pequeños).

### 5.3 Multivariado
- **Pirámide (2018, 2022, 2026).** La base se estrecha (0–4 años: de unos 5.500 a unos 4.700 por sexo). El grupo más numeroso pasa de 20–24 a 25–29 años. Desde los 50–60 años hay más mujeres que hombres, y la diferencia crece con la edad. Las cifras son aproximadas, leídas del gráfico.
- **Razón de cohorte** (población del grupo *g* en *t* entre la del grupo *g−5* en *t−5*), con solo cuatro valores por grupo (2023–2026):

| Grupo | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|
| 60–64 | 0,933 | 0,933 | 0,933 | 0,933 |
| 65–69 | 0,909 | 0,910 | 0,911 | 0,912 |
| 70–74 | 0,867 | 0,871 | 0,872 | 0,875 |
| 75–79 | 0,802 | 0,806 | 0,807 | 0,811 |
| 80–84 | 0,720 | 0,731 | 0,741 | 0,750 |

  Todas son menores que 1 y descienden con la edad, por mortalidad y migración. Las de los grupos de 75 años y más aumentan cada año, coherente con una mayor esperanza de vida proyectada.
- **Mapa de calor de correlaciones.** Los grupos se separan en dos bloques opuestos: los que decrecen (0–20, 50 y, de forma irregular, 90 y 100+) y los que crecen (30–45 y 60–80). Con 9 años y tendencias casi lineales, las correlaciones están cerca de ±1 y reflejan una tendencia común, no causalidad.

## 6. Riesgo de fuga de datos

- Los años 2027–2030 son la reserva de validación y no deben usarse para ajustar modelos ni elegir variables.
- El EDA univariado y bivariado se calculó sobre el archivo completo (2018–2030) y solo describe. Ninguna decisión de modelado depende de él.
- La razón de cohorte, que sí servirá para modelar, usa únicamente 2018–2026.
- En la etapa de preparación se filtra por `periodo == "entrenamiento"` y se comprueba que el entrenamiento y la reserva no se solapan.

## 7. Riesgos y limitaciones

| Riesgo | Efecto | Mitigación |
|---|---|---|
| Serie corta (9 años de entrenamiento) y suavizada | Los modelos simples (deriva, Holt) pueden parecer buenos sin serlo; poca capacidad de comparar | Modelos de orden fijo, validación walk-forward y comparar contra líneas base |
| Datos de proyección, no observados | Se mide el parecido con la proyección oficial, no con la realidad | Declararlo en todos los resultados |
| Proyecciones sujetas a revisión | El nivel cambia entre versiones (+5,8 % en 2019) | Documentar la versión (30-jul-2025) |
| Solo 4 razones de cohorte por grupo | Estabilidad difícil de juzgar | Anotarlo como limitación y no sobreajustar |
| Nombres de archivo con `2018_2026` que incluyen hasta 2030 | Confusión y riesgo de fuga | Filtrar siempre por `periodo` |

## 8. Implicaciones para la etapa de preparación

1. Separar entrenamiento (2018–2026) y reserva (2027–2030), y comprobar que no se solapan.
2. Construir una tabla anual con el total, los grupos amplios (0–14, 15–29, 30–59, 60+) y la variable objetivo `pob_60_mas`.
3. Crear variables con el efecto cohorte (por ejemplo, la población de 55–59 rezagada), las tasas de cambio por grupo y el porcentaje de 60+. Con tan pocos puntos, pocas variables.
4. Definir la validación walk-forward sobre 2018–2026.
5. Documentar las transformaciones en un pipeline reproducible.

---

*Archivos relacionados:* `doc/diccionario_datos.csv`, `doc/validacion_integridad.csv`, `doc/Plan_de_Trabajo_Prediccion_Poblacion_Comuna1.xlsx`.
