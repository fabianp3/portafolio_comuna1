# Documentación de las transformaciones · Comuna 1 Popular (población 60+)

**Etapa 3 del plan de trabajo (CRISP-DM)** · Código: `src/preparacion.py` · Notebook de referencia: `Notebook/02 Preparacion_datos.ipynb`

Este documento describe, en orden, cada transformación que convierte los datos extraídos en las tablas que usa el modelado. Todo se ejecuta con una sola función, `preparacion.ejecutar(base)`.

---

## 1. Flujo general

```
data/intermedios/comuna1_popular_largo_quinquenal_2018_2026.csv   (546 filas: 13 años × 2 sexos × 21 grupos)
        │  cargar_datos
        ├─► entrenamiento (2018–2026)
        └─► reserva 2027–2030  ◄── data/procesados/comuna1_popular_anual_2027_2030_validacion.csv
        │  tabla_anual        ──► tabla_anual_entrenamiento_2018_2026.csv   (9 filas)
        │  crear_variables    ──► tabla_variables_2018_2026.csv             (9 filas)
        │  crear_particiones  ──► particiones_walk_forward.csv              (4 filas)
        └─ validar            ──► (8 comprobaciones; si alguna falla, el pipeline se detiene)
```

> El archivo quinquenal se llama `…2018_2026.csv` pero **contiene los años 2018–2030**. El periodo se distingue con la columna `periodo` (`entrenamiento` hasta 2026, `validacion` desde 2027).

## 2. Reglas de cada paso

### 2.1 Selección de datos (`cargar_datos`)
| Regla | Detalle |
|---|---|
| Entrenamiento | Filas con `periodo == "entrenamiento"`: años 2018–2026 (9 años × 2 sexos × 21 grupos = 378 filas) |
| Reserva | Años 2027–2030, tomados del archivo anual de validación. **No se usa para ajustar ni para elegir el modelo** |
| Comprobaciones | El último año de entrenamiento es anterior al primero de la reserva; el entrenamiento contiene exactamente 2018–2026 y la reserva 2027–2030 |

### 2.2 Tabla analítica anual (`tabla_anual`)
Una fila por año.

| Columna | Cómo se calcula |
|---|---|
| `pob_0_14`, `pob_15_29`, `pob_30_59`, `pob_60_mas` | Suma de la población de los grupos quinquenales según `edad_min`: [0, 15), [15, 30), [30, 60) y 60 o más |
| `poblacion_total` | Suma de los cuatro grupos amplios |
| `pob_60_mas_hombres`, `pob_60_mas_mujeres` | Suma de los grupos con `edad_min ≥ 60`, por sexo |
| `pct_60_mas` | `pob_60_mas / poblacion_total × 100` |

La **variable objetivo** es `pob_60_mas`. Las columnas salen en el mismo orden y con los mismos nombres que el archivo de la reserva.

### 2.3 Ingeniería de variables (`crear_variables`)
Variables candidatas para los modelos con explicativas. **Todas las que miran la evolución del 60+ van rezagadas**, para que el año que se predice no entre en sus propias explicativas.

| Variable | Definición | Rezago |
|---|---|---|
| `pob_55_59` | Población del grupo 55–59 (el que pasa a 60–64 cinco años después) | Ninguno (se conoce en el año de origen) |
| `pob_55_59_lag1`, `pob_55_59_lag5` | `pob_55_59` de hace 1 y 5 años | 1 y 5 años |
| `tasa_pob_0_14`, `tasa_pob_15_29`, `tasa_pob_30_59`, `tasa_pob_60_mas` | Cambio porcentual anual del grupo, `pct_change() × 100` | 1 año (la tasa de *t* describe el cambio de *t−2* a *t−1*) |
| `pct_60_mas_lag1` | `pct_60_mas` del año anterior | 1 año |
| `delta_pct_60_lag1` | Cambio anual de `pct_60_mas`, con rezago | 1 año |
| `t` | Tendencia: año − 2018 | — |

Con los rezagos quedan filas con valores faltantes al inicio; por eso hay entre 4 y 8 filas útiles según la variable. El modelo Ridge final solo usa `pob_55_59` y `pct_60_mas` del año de origen, que se conocen en ese momento.

### 2.4 Partición temporal (`crear_particiones`)
Esquema **walk-forward con origen expansivo**: para cada origen se entrena con 2018 hasta el origen y se prueba en los años siguientes.

| Origen | Entrena | Prueba | Horizonte | Apto para cohortes |
|---|---|---|---|---|
| 2022 | 2018–2022 | 2023–2025 | 3 | No |
| 2023 | 2018–2023 | 2024–2026 | 3 | Sí |
| 2024 | 2018–2024 | 2025–2026 | 2 | Sí |
| 2025 | 2018–2025 | 2026 | 1 | Sí |

El horizonte se recorta para que nunca pase de 2026. El modelo de cohortes necesita 5 años de rezago para calcular razones, por lo que solo es evaluable desde el origen 2023. Por eso la comparación justa usa las **6 observaciones** de los orígenes ≥ 2023.

### 2.5 Validación (`validar`)
Se ejecutan al terminar y, si alguna falla, el pipeline se detiene:
1. La tabla anual tiene 9 filas y 9 columnas.
2. Los grupos amplios suman el total en cada año.
3. Hombres + mujeres 60+ = `pob_60_mas`.
4. El último año de la tabla es 2026.
5. La tasa del 60+ del año 2020 corresponde al cambio 2018→2019 (comprueba que el rezago se aplicó).
6. En todas las particiones, el entrenamiento termina antes de la prueba.
7. Ninguna prueba pasa de 2026.
8. El entrenamiento termina antes de que empiece la reserva.

El notebook 02 añade otras comprobaciones de la tabla analítica, guardadas en `doc/validacion_tabla_analitica.csv` (11 pruebas, todas aprobadas), por ejemplo que el objetivo no esté entre las explicativas.

## 3. Salidas

| Archivo (`data/procesados/`) | Contenido |
|---|---|
| `tabla_anual_entrenamiento_2018_2026.csv` | 9 filas (2018–2026): grupos amplios, total, 60+ por sexo y % de 60+ |
| `tabla_variables_2018_2026.csv` | La anterior más las variables candidatas |
| `particiones_walk_forward.csv` | 4 orígenes (2022–2025), con horizonte y aptitud para cohortes |

## 4. Reproducción
```
python src/preparacion.py          # desde la raíz del proyecto
```
o ejecutar `Notebook/02 Preparacion_datos.ipynb`. El proceso es determinista: no hay aleatoriedad.

## 5. Limitaciones
- Son 9 años de entrenamiento, con datos que son **proyecciones oficiales** y no observaciones.
- Con los rezagos hay pocas filas útiles, así que las variables candidatas se probaron solo en el modelo Ridge, que no fue el elegido.
