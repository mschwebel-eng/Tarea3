# Cambios y adaptaciones respecto a la guía

Tarea 3 · Cuenca del río Chicama hasta El Tambo (CAMELS-PE PE_47E0A2A8) · Autora: Marlin Julie Schwebel · 6 de diciembre de 2026

| # | Qué dice la guía | Qué se hizo | ¿Lo permite la guía? |
|---|---|---|---|
| 1 | Lluvia por unidad para M4 con IMERG «u otro producto en malla, contrastado o corregido con la lluvia local» (3.4) | CHIRPS v2.0 diario (0,05°) ajustado mes a mes a PISCOp, porque PISCOp en malla solo llega a 2016 | Sí: otro producto corregido con la lluvia local |
| 2 | Bloques A y B de duración comparable (5.1) | Dos versiones: iguales (1998–2011 / 2012–2025) y quiebre en 2005 (1998–2004 / 2005–2025) | En parte: la de bloques iguales es la principal; la del quiebre es un experimento adicional justificado (H03) |
| 3 | Rangos orientativos de parámetros (3.1, 3.2) | Dos versiones: rangos de la guía y rangos del Chicama (recesiones, suelos, Tarea 2) | Sí: la guía pide justificarlos físicamente (H02) |
| 4 | No sustituir caudales faltantes (2) | No se rellenó ningún día. En la Tarea 1 sí se interpolaron días; por eso el caudal medio baja de 391 a 349 mm/año | Sí |
| 5 | Calentamiento de al menos 365 días (5.1) | 17 años (1981–1997) con lluvia y ETo, sin usar caudal | Sí |
| 6 | Firmas: caudales máximos diarios (6.1) | Además, distribuciones de probabilidad de máximos y mínimos anuales y análisis regional por L-momentos (H04) | Extra decidido por la autora |
| 7 | q = 86,4·Q/A (2) | Área de CAMELS-PE: 2 171,6 km², no los 2 170 km² de la Tarea 1 | Sí; comprobado en `auditoria/conversion_unidades.csv` |
| 8 | Período común para comparar (2) | Años con ≥ 90 % de días válidos; 2019 y 2020 quedan fuera por huecos | Sí |
| 9 | Multiplicador de ETp opcional (2) | No se usa | Sí |
| 10 | Nieve: modelarla o declarar la limitación | No se modela: la cuenca llega a 4 317 m y la nieve es despreciable | Sí, declarándolo |
| 11 | Documentar embalses y derivaciones (2) | CAMELS-PE registra 1 embalse de uso minero, sin volumen. Se declara como intervención no modelada | Sí, declarándolo |
| 12 | NSE logarítmico con desplazamiento explícito (5.2) | ε = 0,01 mm/día, común a todos los modelos | Sí |
| 13 | k₂ < k₁ (3.2) | Restricción lineal del optimizador, sin recortes de estados | Sí |
| 14 | Módulos según el tamaño del equipo (1) | Solo el núcleo (trabajo individual) | Sí |
