# H09 · Equifinalidad (muestreo independiente de M2)

**Fecha:** 10 de diciembre de 2026 · **Autora:** Marlin Julie Schwebel
**Experimento:** 2 000 conjuntos de parámetros de M2 por hipercubo latino dentro de los rangos del Chicama (fijados antes de calibrar), respetando k₂ < k₁, semilla 42. Aceptables: NSE en el bloque A ≥ 0,557 (0,05 por debajo del óptimo 0,607; umbral elegido por la autora). Envolventes 5–95 % en el bloque B.
**Registrada antes de simular:** sí.

## Hipótesis (texto de la autora, sin cambios)

> Creo que van a salir varias combinaciones de parámetros distintas que pasen el corte de $\text{NSE} \ge 0,557$, que se va a ver una relación positiva clara entre $FC$ y $\beta$, que $LP$ va a quedar pegado en $1,0$, y que en validación la incertidumbre va a ser mucho más ancha para la humedad del suelo ($SM$) y la evaporación ($ET$) que para el caudal ($q$). Esto ocurre porque los parámetros se compensan en la ecuación $R = P \cdot (SM/FC)^\beta$: una esponja grande ($FC$ alto) que deja pasar agua fácil ($\beta$ bajo) termina dando un caudal muy parecido al de una esponja chiquita ($FC$ bajo) que retiene hasta llenarse ($\beta$ alto). Como solo calificamos el modelo mirando el caudal en la salida (enfoque GLUE), por dentro $SM$ y $ET$ tienen margen para variar sin dañar la nota. Lo voy a ver en las gráficas de puntos (dotty plots) y mirando qué tan anchas quedan las bandas del $5\%$–$95\%$ de $q$, $ET$ y $SM$ en validación.

## Predicciones que se van a contrastar

1. Varios conjuntos distintos pasan NSE ≥ 0,557.
2. Correlación positiva clara entre FC y β entre los aceptables.
3. LP de los aceptables concentrado cerca de 1,0.
4. En validación, la envolvente relativa de SM y ET es más ancha que la de q.
