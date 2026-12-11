# Protocolo de calibración y validación (decisiones de la autora)

**Fecha:** 3 de diciembre de 2026 · **Autora:** Marlin Julie Schwebel · Fijado antes de cualquier calibración.

## Calentamiento

1981-01-01 a 1997-12-31 (17 años), con lluvia PISCOp y ETo FAO-56 de la Tarea 2; no se usa caudal observado. La simulación es continua desde 1981 y el calentamiento se excluye de las métricas. Su suficiencia se verifica con estados iniciales contrastantes (suelo vacío y lleno).

## Bloques A y B: dos versiones (decisión de la autora)

| Versión | Bloque A | Bloque B | Justificación |
| --- | --- | --- | --- |
| **Iguales** | 1998–2011 (14 años) | 2012–2025 (14 años) | Duración comparable, como pide la guía |
| **Quiebre 2005** | 1998–2004 (7 años) | 2005–2025 (21 años) | Quiebre de la tendencia de la radiación y la ETo en 2005 (antes suben, después bajan; F = 2.0–2.5, no significativo al 5 %). Prueba de transferencia entre condiciones contrastantes (Klemeš, 1986), con bloques de duración distinta |

Los días sin caudal observado (por ejemplo, parte de 2019 y 2020) quedan fuera de las métricas mediante una máscara común; no se rellenan.

## Rangos de parámetros: dos versiones (decisión de la autora)

`rangos.csv`: versión **guia** (rangos de la guía) y versión **chicama** (rangos con justificación física de la cuenca: suelos, recesiones observadas, Tarea 2). Se impone k2 < k1. Se calibra M2 en V1 con ambas versiones para compararlas.

## Optimizador

Evolución diferencial de SciPy, semilla 42 (se reportan todas las semillas corridas), presupuesto y criterio de convergencia documentados en cada resultado. Función objetivo común: NSE en el bloque de calibración; además M2 con KGE en A y evaluación en B.

## Distribuciones de probabilidad (decisión de la autora)

Además de las firmas de la sección 6.1, se ajustan distribuciones de probabilidad a los caudales máximos diarios anuales y a los mínimos anuales, observados y simulados, y se elige la mejor con criterios documentados.

## Lluvia por unidad para M4a y M4b (decisión de la autora, 4 de diciembre de 2026)

PISCOp en malla solo cubre 1981–2016, así que no alcanza para el bloque B. Se usa **CHIRPS v2.0 diario (0.05°)**, recortado a la cuenca y **ajustado mes a mes** para que el promedio de la cuenca coincida con la lluvia PISCOp de CAMELS-PE que usan M1 y M2. Así M2 y M4a reciben la misma lluvia total y la comparación aísla solo el efecto de su distribución espacial (guía 3.4: "IMERG u otro producto en malla, contrastado o corregido con la lluvia local"). Unidades: 4 bandas de altura (decisión de la autora).

## M4a y M4b (10 de diciembre de 2026, antes de calibrarlos)

* 4 bandas de altura: 678–1500, 1500–2500, 2500–3500 y 3500–4317 m (`parametros/unidades_m4.csv`).
* Lluvia por banda: CHIRPS solo da el reparto espacial mensual; P_b(día) = P_PISCOp(día) · r_b(mes). El promedio ponderado por área es exactamente la lluvia de M2, así la comparación M2–M4a aísla la distribución espacial.
* ETp por banda: ETo de la Tarea 2 repartida con el factor de temperatura de Hargreaves (T + 17,8) y un gradiente de 6,5 K/km, renormalizada para conservar la ETo de la cuenca.
* AWC: SoilGrids 2.0, θ(33 kPa) − θ(1500 kPa), 0–100 cm (profundidad radicular propuesta; también se reportan 0–60 y 0–200 cm).
* M4b: FC_i = λ·AWC_i; λ entre 0,39 y 3,10 (mismo rango de FC que M2). β, LP, PERC, k₁, k₂ comunes a las bandas.
