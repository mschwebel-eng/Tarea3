# H06 · M2 calibrado con KGE en vez de NSE

**Fecha:** 10 de diciembre de 2026 · **Autora:** Marlin Julie Schwebel
**Experimento:** M2, rangos del Chicama, bloques iguales. Calibrar con KGE en el bloque A (1998–2011) y evaluar en el bloque B (2012–2025). Se compara con M2 calibrado con NSE en las mismas condiciones (V1_M2_chicama_iguales).
**Registrada antes de simular:** sí.

## Hipótesis (texto de la autora, sin cambios)

> Creo que si calibro M2 con KGE en vez de NSE, el modelo logrará un volumen total de agua y una variabilidad más equilibrados, mientras que NSE cargará más el peso en los errores grandes de las crecidas; esto pasará porque NSE eleva al cuadrado las diferencias $(q_{\text{obs}} - q_{\text{sim}})^2$ y castiga mucho los picos altos, mientras que KGE separa la correlación ($r$), la variabilidad ($\alpha = \sigma_{\text{sim}}/\sigma_{\text{obs}}$) y el volumen ($\beta_{\text{KGE}} = \overline{q_{\text{sim}}}/\overline{q_{\text{obs}}}$) buscando acercarse a $1$ en los tres. Al cambiar esa meta, el ajuste elegirá otros parámetros (como $FC$, $\beta$, $\text{PERC}$, $k_1$ y $k_2$) y cambiará cómo se reparte el agua entre el suelo ($SM$), el balde rápido ($U$) y el balde lento ($L$). Lo voy a ver en los valores de NSE, KGE ($r$, $\alpha$, $\beta_{\text{KGE}}$), PBIAS y NSE logarítmico, en los parámetros calibrados y en las gráficas de los almacenamientos ($SM$, $U$, $L$) y del caudal.

## Predicciones que se van a contrastar

1. Con KGE, α y β_KGE quedan más cerca de 1 que con NSE (variabilidad y volumen más equilibrados); |PBIAS| es menor.
2. El NSE, que castiga los errores grandes de las crecidas, es más alto en el modelo calibrado con NSE.
3. Los parámetros calibrados (FC, β, PERC, k₁, k₂) cambian.
4. Cambia el reparto del agua entre SM, U y L.

## Cómo se verifica

NSE, KGE (r, α, β_KGE), PBIAS y NSE logarítmico en A y B; parámetros de las dos calibraciones; almacenamientos medios y series de SM, U, L y caudal de las dos versiones.
