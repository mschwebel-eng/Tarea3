# Recortes en el código de los modelos (guía 3B.3, riesgo 4)

Búsqueda automática de `max(`, `min(` y `clip(` en `codigo/modelos.py` (`codigo/12_auditoria.py`, salida en `recortes_encontrados.csv`). Se encontraron 5 operaciones. Todas son ecuaciones del enunciado (guía 3.1 y 3.2); ninguna recorta un estado después de calcularlo para ocultar un error de masa.

| Línea | Operación | Ecuación de la guía | Por qué no es un recorte silencioso |
|---|---|---|---|
| 21 | `E = min(W, ETp·min(1, W/Sc))` | M1, 3.1 | La ET no puede superar el agua disponible ni la demanda. El agua no extraída queda en S: se conserva |
| 45 | `X = max(0, W − FC)` | M2, 3.2 | Es el flujo de exceso por saturación: el agua que no cabe pasa a U (se suma en U* = U + R + X) |
| 46 | `W = min(W, FC)` | M2, 3.2 | Va junto con la línea 45: lo que se quita de W es exactamente X, que entra a U |
| 47 | `E = min(W, ETp·min(1, W/(LP·FC)))` | M2, 3.2 | Igual que en M1: nunca se evapora más agua de la que hay |
| 51 | `D = min(PERC, U*)` | M2, 3.2 | La percolación está limitada por su máximo y por el agua de U; lo que no percola sigue en U |

No hay `clip` ni `max(0, estado)` aplicados a SM, U, L o S. El balance independiente por compartimento cierra con residual máximo de 1·10⁻¹³ mm (`auditoria_3B3.csv`, prueba 5), y las 11 pruebas físicas de 3A.4 pasan (`pruebas_fisicas.csv`).

En `codigo/08_unidades_m4.py` hay un `np.clip(fac, 0.1, None)` sobre el factor de temperatura de la ETp por banda. No es un estado del modelo: evita un factor negativo si la temperatura de una banda bajara de −17,8 °C, cosa que no ocurre en la serie. Después se renormaliza y se comprueba que la ETp media de la cuenca es exactamente la de la Tarea 2 (assert con tolerancia 1·10⁻⁹ mm).
