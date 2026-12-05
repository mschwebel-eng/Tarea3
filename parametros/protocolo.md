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
