# Errores por tramo de caudal observado (validación V1, bloque B 2012–2025)

Script: `codigo/17_errores_por_tramo.py`. Salidas: `resultados/errores_por_tramo.csv`, `errores_extremos.csv`,
`errores_cuantiles.csv`, `errores_calendario_minimos.csv` y `figuras/fig_17_errores_por_tramo.png`.
Se usan solo los 4 923 días con caudal observado del bloque B. Error = q_sim − q_obs (positivo = sobreestima);
PBIAS = 100·Σ(q_sim − q_obs)/Σq_obs.

**Notación.** Los tramos usan percentiles de *no excedencia* del caudal observado: P5 = 0,056, P25 = 0,156,
P50 = 0,392, P75 = 1,150 y P95 = 3,091 mm/d. En la curva de duración de la guía, Q95 es el caudal *excedido* el 95 %
del tiempo (estiaje) = P5, y Q5 es el excedido el 5 % (crecientes) = P95.

## 1. Error medio, PBIAS y MAE por tramo

**M2 (NSE), configuración de referencia**

| Tramo | q_obs (mm/d) | Días | q_obs medio | q_sim medio | Error medio | PBIAS | MAE | % del error absoluto total |
|---|---|---|---|---|---|---|---|---|
| < P5 | 0–0,056 | 245 | 0,039 | 0,100 | +0,061 | +156 % | 0,088 | 0,8 % |
| P5–P25 | 0,056–0,156 | 980 | 0,103 | 0,099 | −0,004 | −4 % | 0,110 | 4,2 % |
| P25–P50 | 0,156–0,392 | 1 236 | 0,246 | 0,250 | +0,005 | +2 % | 0,203 | 9,8 % |
| P50–P75 | 0,392–1,150 | 1 231 | 0,716 | 0,815 | +0,099 | +14 % | 0,422 | 20,4 % |
| P75–P95 | 1,150–3,091 | 984 | 1,939 | 2,186 | +0,247 | +13 % | 0,849 | 32,8 % |
| > P95 | 3,091–25,78 | 247 | 6,113 | 4,414 | −1,699 | −28 % | 3,276 | 31,8 % |

**PBIAS por tramo, todos los modelos**

| Tramo | M1 | M2 | M2 KGE | M2 + Nash | M4a | M4b |
|---|---|---|---|---|---|---|
| < P5 | +1 334 % | +156 % | +828 % | +156 % | +162 % | +157 % |
| P5–P25 | +263 % | −4 % | +143 % | −4 % | −2 % | −3 % |
| P25–P50 | +97 % | +2 % | +80 % | +1 % | +4 % | +3 % |
| P50–P75 | +25 % | +14 % | +44 % | +13 % | +14 % | +14 % |
| P75–P95 | +1 % | +13 % | +22 % | +13 % | +12 % | +12 % |
| > P95 | −32 % | −28 % | −20 % | −27 % | −28 % | −28 % |

**MAE por tramo (mm/d)**

| Tramo | M1 | M2 | M2 KGE | M2 + Nash | M4a | M4b |
|---|---|---|---|---|---|---|
| < P5 | 0,523 | 0,088 | 0,338 | 0,088 | 0,087 | 0,086 |
| P5–P25 | 0,330 | 0,110 | 0,253 | 0,110 | 0,108 | 0,107 |
| P25–P50 | 0,433 | 0,203 | 0,436 | 0,201 | 0,197 | 0,196 |
| P50–P75 | 0,642 | 0,422 | 0,847 | 0,417 | 0,414 | 0,414 |
| P75–P95 | 1,040 | 0,849 | 1,411 | 0,851 | 0,845 | 0,847 |
| > P95 | 3,205 | 3,276 | 3,848 | 3,242 | 3,284 | 3,288 |

**Cuantiles de la curva de duración (Q5, Q50, Q95)**

| | Observado | M1 | M2 | M2 KGE | M2 + Nash | M4a | M4b |
|---|---|---|---|---|---|---|---|
| Q5 (mm/d) | 3,091 | 4,084 (+32 %) | 3,891 (+26 %) | 4,932 (+60 %) | 4,000 (+29 %) | 3,959 (+28 %) | 3,960 (+28 %) |
| Q50 | 0,392 | 0,581 (+48 %) | 0,370 (−6 %) | 0,423 (+8 %) | 0,370 (−6 %) | 0,376 (−4 %) | 0,373 (−5 %) |
| Q95 | 0,056 | 0,013 (−77 %) | 0,012 (−79 %) | 0,002 (−96 %) | 0,012 (−79 %) | 0,014 (−75 %) | 0,013 (−76 %) |

**Una aparente contradicción que hay que saber explicar.** En los días de menor caudal observado (< P5), M2
*sobreestima* (+156 %), pero su Q95 de la curva de duración *subestima* (−79 %). No es un error: el análisis por
tramo compara el mismo día, mientras que la curva de duración ordena cada serie por separado. Los mínimos
observados y los simulados ocurren en meses distintos (`errores_calendario_minimos.csv`):

| Mes | Días con q_obs < P5 | Días con q_sim(M2) < su propio P5 | q_obs medio | q_sim M2 medio | L medio de M2 (mm) |
|---|---|---|---|---|---|
| jul | 0 | 0 | 0,328 | 0,118 | 2,38 |
| ago | 0 | 31 | 0,170 | 0,030 | 0,61 |
| sep | 49 | 164 | 0,119 | 0,016 | 0,32 |
| oct | 80 | 40 | 0,137 | 0,089 | 1,81 |
| nov | 53 | 10 | 0,220 | 0,186 | 3,76 |
| dic | 50 | 2 | 0,316 | 0,386 | 7,74 |
| ene | 13 | 0 | 0,687 | 0,787 | 15,86 |

El mínimo simulado ocurre en agosto–septiembre; el observado, en septiembre–diciembre (113 de los 245 días < P5 son
de 2016 y 55 de 2020). En los días del mínimo simulado, q_obs = 0,085 y q_sim = 0,0085 mm/d (diez veces menos).

## 2. Percentil exacto de los mayores errores

| | M1 | M2, M2 + Nash, M4a, M4b | M2 KGE |
|---|---|---|---|
| Día de mayor error absoluto | 2017-04-08, percentil 99,98 (q_obs 25,78; q_sim 5,84; −19,9 mm/d) | 2017-04-16, percentil 99,89 (q_obs 24,20; q_sim 3,87–4,85; −19,3 a −20,3 mm/d) | 2017-04-16, percentil 99,89 (q_sim 3,48) |
| Tramo de 1 % con mayor MAE | P99–P100 (9,57 mm/d) | P99–P100 (9,29–9,76 mm/d) | P99–P100 (10,30 mm/d) |
| Día de mayor sobreestimación relativa (q_obs > 0) | 2020-12-12, percentil 1,66 (q_obs 0,034; q_sim 3,11; +9 037 %) | 2020-12-12/13, percentil 1,66 (q_sim ≈ 1,0; +2 755 a +2 855 %) | 2020-12-12, percentil 1,66 (q_sim 3,87; +11 290 %) |
| Día de mayor subestimación relativa | 2017-08-08, percentil 53,6 (q_obs 0,463; q_sim 0,003; −99 %) | 2024-09-25, percentil 10,43 (q_obs 0,083; q_sim 0,003; −96 %) | 2024-09-25, percentil 10,43 (−99,7 %) |
| Tramo de 1 % con mayor sesgo | P0–P1 (+2 794 %) | P0–P1 (+329 a +339 %) | P2–P3 (+1 433 %) |

Tres días de enero de 2019 tienen q_obs = 0 (error relativo infinito); se excluyen del error relativo y se reportan
aparte. 2019 ya estaba excluido del balance anual por huecos.

**Resumen.** En todos los modelos, el mayor error absoluto está en el extremo superior (Niño costero de abril de
2017, percentil ≈ 99,9) y el mayor error relativo en el extremo inferior (percentil ≈ 1,7, primeras lluvias de
diciembre de 2020). En M2, el 5 % de días por encima de P95 concentra el 32 % del error absoluto total, y el 25 %
por encima de P75 concentra el 65 %.

## 3. Explicación física

Para cada fallo se separa lo que **muestran los resultados** (series guardadas de estados y flujos, medias por
tramo en `errores_por_tramo.csv`) de la **interpretación**, que es una hipótesis física no verificada con datos
independientes.

### Crecientes (> P95): todos subestiman, alrededor de −28 %

- **Resultados (M2).** En este tramo, SM = 163 mm (SM/FC = 0,77), U = 12,8 mm, L = 63,5 mm y qr/q = 0,29.
  - Lluvia del día: 6,0 mm; de los 5 días previos: 33,5 mm.
  - El 16 de abril de 2017 se observaron 24,2 mm/d y se simularon 3,9.
  - Con Nash, la simulación sube a 4,85 mm/d y el PBIAS del tramo pasa de −27,8 a −27,0 %.
  - M2 sobreestima el caudal medio de marzo (3,34 frente a 2,15 mm/d) y lo subestima en abril (2,88 frente a 3,77).
- **Interpretación.** La descarga rápida es lineal: qr = k₁(U* − D), con k₁ = 0,091 d⁻¹.
  - Aun con U ≈ 50 mm (máximo de la creciente de 2017) y L ≈ 80 mm, el caudal no pasa de unos 0,091·50 + 0,047·80 ≈ 8 mm/d.
  - Por eso la estructura no puede producir 24 mm/d con el k₁ calibrado. El NSE sobre toda la serie favorece un k₁ que ajusta las recesiones de marzo a mayo, no los picos de pocos días.
  - El adelanto del máximo mensual (marzo en el modelo, abril en el río) sugiere un retardo que el modelo no representa. Ese retardo podría venir de la lluvia de las bandas altas o de un almacenamiento intermedio. Nash corrige solo una parte, porque actúa sobre qr, que es el 14–17 % del caudal.
  - Además, PISCOp es lluvia en malla y puede suavizar los núcleos convectivos del Niño costero (hipótesis, no verificada).

### Caudales medios y altos (P50–P95): sobreestimación de +13 a +14 %

- **Resultados.** U pasa de 0,35 a 2,7 mm y qr/q de 0,04 a 0,13. El exceso es de 0,10–0,25 mm/d y coincide con los meses de febrero y marzo, en que el modelo responde antes que el río.
- **Interpretación.** Es la otra cara del adelanto anterior. El modelo entrega en febrero y marzo parte del agua que el río entrega en abril y mayo.

### Mediana y estiaje temprano (P5–P50): M2 casi sin sesgo

- **Resultados.** PBIAS de −4 a +2 %, qb/q = 0,97–1,00 y U ≈ 0. En este tramo el caudal simulado es casi solo descarga lenta qb = k₂L.
- **Interpretación.** Esta es la parte del hidrograma que el almacenamiento lento L representa bien: la recesión de mayo a julio.

### Estiaje profundo: Q95 subestimado (−79 %) y mínimos fuera de fase

- **Resultados.** En agosto–septiembre L baja a 0,3–0,6 mm y q_sim a 0,016 mm/d, mientras el río mantiene 0,12.
  - Con k₂ = 0,047 d⁻¹, la vida media de L es ln 2 / 0,047 ≈ 15 días.
  - La recesión observada de la época seca es más lenta: k_rec = 0,038 d⁻¹ en `firmas.csv`.
- **Interpretación.** Un único reservorio lineal lento se vacía en dos o tres meses de estiaje. El río parece sostenerse con un almacenamiento más profundo y lento, como un acuífero o depósitos aluviales, que M2 no tiene. Sacramento (M3, no incluido) sí tiene dos flujos base.
  - Calibrar k₂ más bajo mejoraría septiembre, pero empeoraría la recesión de mayo a julio, que tiene más peso en el NSE.

### Mínimos observados (< P5): M2 sobreestima (+156 %)

- **Resultados.**
  - Los días < P5 ocurren en septiembre–diciembre, sobre todo en 2016 y 2020.
  - Esos días llovió en promedio 1,9 mm el mismo día y 8,9 mm en los 5 días previos, más que en el tramo P5–P25 (1,1 y 5,7 mm).
  - El modelo ya responde con qr y con la recarga de L, mientras el río sigue en su mínimo. Ejemplo: 12–13 de diciembre de 2020, con 0,034 mm/d observados frente a 1,0 simulados.
- **Interpretación.**
  - Al comienzo de las lluvias, el suelo real, seco tras el estiaje, parece retener más lluvia que el SM del modelo. Con SM/FC ≈ 0,2–0,3 y β = 1,76, la recarga R = P(SM/FC)^β sigue siendo del 6–12 % de la lluvia.
  - También podrían intervenir captaciones para riego aguas arriba de El Tambo en la época seca, o errores de la estación en caudales muy bajos. Los tres ceros de enero de 2019 apuntan a esto último.
  - Ninguna de estas causas está verificada con datos de la Tarea 3.

### M1: sobreestima todo el estiaje (+97 a +1 334 %)

- **Resultados.** En los tramos bajos, S = 8,6–12,8 mm y q = k·(W − E) con k = 0,042 d⁻¹, que da 0,37–0,56 mm/d. Ese es el caudal simulado en los días de estiaje, frente a 0,04–0,25 observados.
  - El 8 de agosto de 2017, después del Niño costero, el río llevaba 0,46 mm/d y M1 solo 0,003.
- **Interpretación.** M1 no separa el agua del suelo, que solo sale por evapotranspiración, del agua que drena al río. Cada lluvia pequeña de la época seca recarga el único almacenamiento y sale como caudal.
  - Al no tener almacenamiento lento, no puede sostener el flujo base después de una creciente grande.

### M2 KGE: pierde el flujo base

- **Resultados.** En todos los tramos bajos U ≈ 1,3–2,6 mm y L ≈ 1 mm. qr/q = 0,71–0,78 en estiaje.
  - PBIAS +828 % (< P5) y +143 % (P5–P25); Q95 = 0,002 mm/d (−96 %).
- **Interpretación.** Con PERC = 0,21 mm/d casi no hay percolación hacia L. El estiaje simulado depende de la descarga rápida de cada lluvia pequeña, y cae a casi cero cuando no llueve.
  - Es físicamente inconsistente con un BFI observado de 0,53 (Lyne–Hollick).

### M4a y M4b

- **Resultados.** Los errores por tramo difieren de M2 en menos de 0,01 mm/d de MAE.
  - En crecientes, qr/q es algo mayor (0,36 y 0,34 frente a 0,29), porque las bandas altas, más lluviosas, tienen SM/FC más alto.
  - Q95 mejora poco: −75 % frente a −79 %.
- **Interpretación.** La heterogeneidad de lluvia y de AWC entre bandas no cambia el mecanismo de los fallos. Los picos los limita k₁ y el estiaje lo limita k₂, y ambos se comparten entre bandas.
