# H07 · Tránsito por el cauce (Nash sobre M2)

**Fecha:** 10 de diciembre de 2026 · **Autora:** Marlin Julie Schwebel
**Experimento:** M2 calibrado con NSE (V1, rangos del Chicama, bloques iguales), sin recalibrar HBV; se agrega una cascada de Nash (n, k) solo al flujo rápido qr. n y k se estiman calibrando solo esos dos parámetros en el bloque A con HBV fijo (guía 4.1).
**Registrada antes de simular:** sí.

## Hipótesis (texto de la autora, sin cambios)

> Si le agregamos la cascada de Nash al flujo rápido ($q_r$) sin volver a calibrar M2, creo que el $NSE$ va a bajar y los picos de creciente van a llegar más tarde y más aplastados, aunque el volumen total anual ($PBIAS$) va a quedar exactamente igual. Esto pasa porque el balde rápido $U$ ya retarda el agua unos 11 días ($1/k_1$), y en una cuenca de $2\,172\text{ km}^2$ el agua viaja por el río en menos de un día. Meterle encima varios baldecitos de Nash ($k < 1\text{ día}$) sería frenar el agua dos veces por lo mismo. El volumen no cambia porque los pesos de Nash suman $1$ y no se pierde agua. Lo voy a comprobar viendo si cae el $NSE$, si se corren y bajan los picos ($Q_5$) en el hidrograma diario y verificando que el $PBIAS$ no se mueva.

## Predicciones que se van a contrastar

1. Con Nash y sin recalibrar HBV, el NSE baja.
2. Los picos llegan más tarde y más bajos (Q5 menor).
3. El PBIAS no cambia (los pesos suman 1).
4. k de Nash < 1 día; tránsito redundante con el balde U.
