# H10 · Comparación entre modelos (M1, M2, M4a y M4b)

**Fecha:** 10 de diciembre de 2026 · **Autora:** Marlin Julie Schwebel
**Experimento:** V1 (calibrar en A, validar en B, NSE, rangos del Chicama, bloques iguales) para M1, M2, M4a y M4b; además los parámetros de M2 transferidos a M4a sin recalibrar, y M4b con FCᵢ = λ·AWCᵢ frente a una versión homogénea con la FC media ponderada (guía 6.4). M4: 4 bandas de altura.
**Registrada antes de simular M4a y M4b:** sí (M1 y M2 en V1 ya se habían corrido; la parte M1 vs. M2 se registra después de esas calibraciones, pero antes de calcular NSE log por modelo en la comparación y las curvas de duración).

## Hipótesis (texto de la autora, sin cambios)

> M1 vs. M2: M2 le va a ganar por mucho a M1 en caudales bajos ($\text{NSE}_{\log}$) y recesiones, porque M1 mete toda la cuenca en un solo balde y no puede separar las crecientes rápidas del drenaje lento subterráneo ($L$). Lo mediré comparando el $\text{NSE}_{\log}$ y la curva de duración de caudales en validación. M2 vs. M4a: Repartir la lluvia en 4 bandas de altura (M4a) debería mejorar el ajuste frente a M2 agrupado. Por la inversión térmica en la costa del Chicama, casi toda la lluvia cae arriba; como la escorrentía $R = P \cdot (SM/FC)^\beta$ no es lineal, concentrar la lluvia donde realmente cae satura mejor las zonas altas que promediar toda la cuenca. Lo comprobaré comparando el $NSE$, $KGE$ y $PBIAS$ en validación.   M4a vs. M4b: Calcular la capacidad de campo de cada banda con los mapas reales de suelos ($FC_i = \lambda \cdot AWC_i$ en M4b) debería dar mejores resultados que M4a y reducir la compensación entre parámetros, porque amarra el tamaño de cada esponja a la realidad física del terreno en vez de asumir que toda la montaña tiene el mismo suelo. Lo evaluaré mirando las métricas en validación y cómo se reparte el agua guardada ($SM$) entre las bandas.

## Predicciones que se van a contrastar

1. M2 supera a M1 en NSE log y en la curva de duración (caudales bajos) en validación.
2. M4a supera a M2 en NSE, KGE y PBIAS en validación.
3. M4b supera a M4a en validación y reduce la compensación entre parámetros.
