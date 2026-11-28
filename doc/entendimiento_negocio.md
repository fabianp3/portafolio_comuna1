# Entendimiento del negocio · Población de 60 años y más, Comuna 1 Popular (Medellín)

**Etapa 1 del plan de trabajo (CRISP-DM)**

> **Estado: borrador para validar.** Las cifras salen de los datos del proyecto. Los criterios de éxito (sección 4) y las historias de usuario (sección 6) son una propuesta y deben ser confirmadas por el autor del proyecto.

---

## 1. Contexto

La Comuna 1 Popular de Medellín está en **transición hacia el envejecimiento**. Según la proyección oficial usada en este proyecto (DANE / Planeación Medellín, actualización del 30-jul-2025):

| | 2018 | 2026 | 2030 |
|---|---|---|---|
| Población de 60 años y más | 14.088 | 18.699 | 20.931 |
| Participación en la población total | 10,1 % | 13,2 % | 15,1 % |
| Población total de la comuna | 138.824 | 141.514 | 138.747 |

El 60+ crece un 32,7 % entre 2018 y 2026 y un 11,9 % entre 2026 y 2030, aunque la población total **baje** desde 2027. Es decir, la comuna envejece por cambio de composición y no por crecimiento general.

Para quien planea servicios (transporte, salud, espacio público), esto cambia quién usa los servicios y qué necesita, incluso si el número total de habitantes no sube. Este proyecto resuelve la parte cuantitativa: **cuántas personas de 60 años y más habrá en la comuna en los próximos años**.

*No se incluyen aquí cifras externas sobre envejecimiento en Medellín ni sobre uso de proyecciones en planeación: el proyecto no las investigó con fuentes citables. Si se agregan, deben citarse.*

## 2. Problema

**Pregunta analítica:** ¿cuántas personas de 60 años y más habrá en la Comuna 1 Popular cada año entre 2027 y 2030?

**Variable objetivo:** `pob_60_mas`, la población de 60 años y más por año (suma de los grupos quinquenales de 60–64 a 100 y más).

**Alcance**
- Territorio: Comuna 1 Popular.
- Horizonte: 2027–2030 (cuatro años después del último dato de entrenamiento).
- Desagregación: total y por sexo.
- Fuera de alcance: otras comunas, otros grupos de edad como objetivo, y la demanda de servicios en sí (cuántos usuarios usarían un servicio).

## 3. Datos disponibles

Proyecciones oficiales de población por sexo y edad, 2018–2030. Se entrena con 2018–2026 (9 años) y se reservan 2027–2030 para evaluar, sin usarlos para ajustar. Detalle en `doc/informe.md`.

## 4. Criterios de éxito (propuesta)

| Criterio | Umbral | Resultado | Estado |
|---|---|---|---|
| Error relativo medio frente a la proyección oficial 2027–2030 (MAPE) | ≤ 2 % | 1,20 % | Cumple |
| Superar un pronóstico ingenuo («último valor») | Menor error | MAPE 1,20 % frente a 7,07 % | Cumple |
| Sin fuga de información | 4 pruebas aprobadas | 4 de 4 | Cumple |
| Limitaciones y sesgo declarados | Documentados | `doc/informe_evaluacion.md` | Cumple |

**El umbral de MAPE ≤ 2 % es una suposición.** El plan de trabajo pide «error aceptable» (MAE/MAPE) pero no fija el valor; debe confirmarse o cambiarse.

## 5. Supuestos y limitaciones

- **Son proyecciones oficiales, no datos observados.** Se mide el parecido con la proyección, no con la población real.
- **Serie corta:** 9 años de entrenamiento, suavizados. La comparación entre modelos se apoya en 6 observaciones que se solapan.
- **Las proyecciones se revisan.** La población total de 2019 cambia +5,8 % entre la ficha de 2015 y la actualización de 2025. Los resultados valen para la versión del 30-jul-2025.
- **Mortalidad y migración** se asumen estables en el patrón reciente. El modelo no las separa.
- Resultados completos de la evaluación: `doc/informe_evaluacion.md`.

## 6. Historias de usuario (propuesta)

| Quién | Qué necesita | Para decidir | Qué le sirve del proyecto |
|---|---|---|---|
| Analista de planeación de un servicio público (por ejemplo, transporte masivo) | Saber cuántas personas de 60+ habrá en la comuna en 2030 | Dimensionar la oferta de servicio y priorizar adecuaciones de accesibilidad | Pronóstico anual 2027–2030 y su crecimiento frente a 2026 |
| Responsable de salud o centros de atención | Ver qué edades dentro del 60+ crecen más | Planear la atención según la edad | Proyección por grupo quinquenal y por sexo |
| Directivo que lee un resultado | Saber qué tan confiable es la cifra | Decidir cuánto margen incluir en un plan | Error esperado (≈ 1 %), advertencia de **cota inferior** e intervalos solo como orientación |
| Otro analista que retoma el proyecto | Reproducir y extender el análisis | Probar otra comuna o una nueva versión de los datos | Código en `src/`, notebooks numerados, `requirements.txt` y tablas de resultados |

**Refinamiento a la luz de los resultados.** Lo que la historia 3 pide (confianza) condiciona cómo se presenta el resultado: el pronóstico se entrega como **cota inferior**, con el sesgo declarado (−0,8 % a −1,5 %), y no como una cifra exacta.

---

*Archivos relacionados:* `doc/informe.md` (datos), `doc/ficha_tecnica_modelo.md` (modelo), `doc/informe_evaluacion.md` (evaluación).
