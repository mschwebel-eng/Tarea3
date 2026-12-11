# Declaración de uso de IA (guía 3B.4)

**Autora:** Marlin Julie Schwebel (trabajo individual, grupo G02) · **Fecha:** diciembre de 2026

## Herramientas y versiones

- Claude Code (extensión de VS Code) con el modelo Claude Opus 5.5 (Anthropic), como agente de programación, ejecución y redacción de borradores.
- Python 3.12 (NumPy, pandas, SciPy, Matplotlib, rasterio, shapely, netCDF4), Git y GitHub.

## Instrucciones principales dadas al agente

- Hacer la Tarea 3 con la cuenca del río Chicama hasta El Tambo y publicarla en el repositorio Tarea3.
- Explicar los conceptos «desde cero» antes de cada experimento para poder escribir las hipótesis.
- Guardar cada hipótesis de la autora textualmente y subirla a Git antes de correr el experimento.
- Comparar dos versiones de bloques (iguales y quiebre en 2005) y dos versiones de rangos (guía y Chicama).
- Unidades de M4 por bandas de altura; lluvia CHIRPS ajustada a PISCOp.
- Listar los cambios respecto a la guía; explicar los resultados de las hipótesis; preparar la guía de la traza manual de HBV.

## Qué se delegó al agente

Descarga y recorte de datos con verificación SHA-256; código de los modelos, del balance, de las pruebas físicas, de la calibración, de la sensibilidad, de la equifinalidad, de las firmas y de la auditoría; figuras y tablas; borradores del informe y de la presentación.

## Qué hizo la autora

- **Hipótesis H01–H10**, escritas por ella antes de cada experimento (carpeta `hipotesis/`; el historial de Git muestra el orden).
- **Decisiones de método:** bloques en dos versiones, incluido el quiebre de 2005 a partir de su pregunta sobre la radiación; comparar los rangos de la guía y los del Chicama; bandas de altura para M4; CHIRPS ajustado a PISCOp; umbral de equifinalidad NSE ≥ 0,557; aceptación de las propuestas del agente sobre profundidad radicular (100 cm), rango de λ y reparto de la ETp por temperatura.
- **Traza manual de dos días de HBV** (17 y 18 de marzo de 2003), hecha a mano por la autora y comparada con `codigo/09_traza_manual.py --verificar`.
- **Revisión de la auditoría** e interpretación de los resultados.

## Qué se verificó y cómo

- Balance de masa independiente por compartimento: residual máximo de 1·10⁻¹³ mm.
- 11 pruebas físicas de 3A.4.
- 10 pruebas de auditoría de 3B.3: simulación idéntica sin caudal observado, misma métrica en calibración y validación, máscaras disjuntas, recortes justificados, laboratorio 4 reproducido, sumas SHA-256, orden de rangos y soluciones en Git, unidades y calentamiento suficiente.
- Conversión q = 86,4·Q/A hecha a mano.

Resultados en `auditoria/`.

## Propuestas del agente rechazadas, corregidas o revisadas

Ver `auditoria/errores_agente.md`:
- caudales interpolados heredados de la Tarea 1;
- conversión de fin de línea que cambiaba las sumas SHA-256;
- k₁ −50 % no admisible;
- fallas de descarga y de lectura de CHIRPS.

Además, la autora corrigió el planteamiento del agente en dos puntos:
- **H03:** preguntó si los años de El Niño después de 2005 confundían el quiebre de la radiación. Se comprobó que los años con Niño 1+2 > 1 °C están repartidos en ambos períodos.
- **H04:** pidió ampliar las distribuciones. Por tiempo y porque no suma nota, decidió dejar el análisis regional por L-momentos como trabajo futuro.

## Contribución de cada integrante

Trabajo individual: todas las decisiones, hipótesis, interpretaciones y la sustentación son de Marlin Julie Schwebel.

## Dos ejemplos de razonamiento (guía 3A.6)

1. **Quiebre de 2005 y El Niño.** La autora planteó que la radiación y la ETo cambian de tendencia en 2005 y propuso usar ese año para partir los bloques. Luego cuestionó su propia idea: después de 2005 también hubo años de El Niño, que podían explicar la caída en lugar de la radiación. Se contrastó con datos: los años con Niño 1+2 de enero a abril > 1 °C (1983, 1998, 2017, 2023) están repartidos en ambos períodos; sin ellos, las pendientes siguen siendo +0,30 y −0,24 MJ/m²/d por década; la correlación entre Rs y Niño 1+2 es r = −0,08. Conclusión: el quiebre no se explica por El Niño, pero no es significativo (F = 2,0–2,5).
2. **H05, transferencia entre años húmedos y secos.** La autora predijo que calibrar en años húmedos sobreestimaría el caudal de los secos, con β y FC más bajos. El resultado fue el contrario: β = 2,12 y FC = 219 mm en años húmedos, contra 1,78 y 132 mm en secos, y PBIAS de −10 % en los secos. Al analizarlo vio que FC y β se compensan y que los años húmedos mezclan 2017 (C = 0,87) con 2023 (C = 0,35). Eso la llevó a predecir la compensación entre parámetros en la equifinalidad (H09).
