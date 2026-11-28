# Resumen ejecutivo · Pronóstico de la población de 60+ en la Comuna 1 Popular (Medellín)

## El caso en un párrafo
La Comuna 1 Popular envejece: el 60+ pasa de 14.088 personas en 2018 a 18.699 en 2026 (+32,7 %), y la proyección oficial lo lleva a 20.931 en 2030, aunque la población total de la comuna baje. Construí un modelo que pronostica cuántas personas de 60 años y más habrá cada año de 2027 a 2030, con solo 9 años de datos, y lo evalué contra la proyección oficial de esos años, que mantuve guardada sin tocar hasta el final.

## Resultado

| Año | Oficial | Pronóstico | Error |
|---|---|---|---|
| 2027 | 19.315 | 19.165 | −0,8 % |
| 2028 | 19.889 | 19.653 | −1,2 % |
| 2029 | 20.425 | 20.157 | −1,3 % |
| 2030 | 20.931 | 20.613 | −1,5 % |

- **Error medio de 1,2 %** (MAPE), frente a 7,1 % del pronóstico ingenuo de «repetir el último valor».
- **Modelo:** cohortes por sexo. Cada grupo de edad de hoy sale del grupo cinco años más joven de hace cinco años, ajustado por una razón que resume supervivencia y migración.
- **Subestima los cuatro años**, y más a los hombres (error de −2,0 % en 2030) que a las mujeres (−1,2 %). El pronóstico debe leerse como una **cota inferior**.

## Cómo se hizo
1. Entendí y validé los datos (8 pruebas de integridad y 11 de la tabla analítica, todas aprobadas).
2. Comparé 8 modelos con validación *walk-forward* sobre las mismas 6 observaciones, con una regla de selección (menor RMSE) fijada antes de ver resultados.
3. Evalué el modelo elegido contra 2027–2030 una sola vez. Comprobé con pruebas de perturbación que no hay fuga de información.
4. Diagnostiqué el sesgo: las razones de cohorte reales superan a las del modelo en los 18 grupos (sexo × edad); el modelo las supone constantes y en realidad crecen.

## Lo que haría con más tiempo
- Modelar la tendencia de las razones de cohorte, agrupando las demás comunas de Medellín para tener más datos, y validarlo con walk-forward (no con la reserva).
- Repetir la evaluación cuando haya una nueva versión de las proyecciones o datos observados.

## Qué decir con honestidad (preguntas probables)

**«¿Por qué eligió un modelo que subestima?»**
La regla de selección se fijó antes de abrir la reserva y las cohortes ganaron en la validación (RMSE 100 frente a 188 de Holt). El sesgo apareció al evaluar contra 2027–2030, lo expliqué con datos y lo declaro. No cambié el modelo después de ver la reserva porque eso invalidaría la evaluación.

**«¿Otro modelo lo habría hecho mejor?»**
Posiblemente. En una versión anterior del análisis (archivada en el repositorio) evalué todos los modelos sobre la reserva: la deriva lineal (MAPE 0,19 %) y ARIMA (0,22 %) quedaron más cerca del oficial que las cohortes. Con una serie casi lineal de 9 puntos, los modelos simples funcionan muy bien. Lo cuento como limitación: la ventaja de las cohortes en validación no se confirmó fuera de muestra.

**«¿Qué tan confiable es el resultado?»**
Sirve para estimar orden de magnitud y tendencia a cuatro años (error ≈ 1 %). No sirve para dar la cifra exacta de un año ni para escenarios de choque. Los intervalos que calculé no son probabilísticos (cubren 0 de 4 y 1 de 4 años), y no los presento como tales.

**«¿Son datos reales?»**
No: son proyecciones oficiales (DANE / Planeación Medellín, 30-jul-2025). Mido cuánto se parece el modelo a la proyección, no a la población real.

## Dónde mirar
| Qué | Dónde |
|---|---|
| Resumen y resultados | `README.md` |
| Tablero interactivo | `streamlit run app/streamlit_app.py` |
| Evaluación completa | `doc/informe_evaluacion.md` |
| Ficha del modelo | `doc/ficha_tecnica_modelo.md` |
| Código y notebooks | `src/`, `Notebook/` |
