# Errores y propuestas del agente detectados y corregidos (guía 3B.3)

## 1. Caudales interpolados heredados de la Tarea 1

**Qué pasó.** La serie de caudal preparada con ayuda del agente en la Tarea 1 tenía días faltantes rellenados por interpolación. Si se hubiera reutilizado, la Tarea 3 habría violado la regla «no se permite rellenar caudales».
**Cómo se detectó.** Al rehacer el balance de largo plazo con la serie original de CAMELS-PE, el caudal medio salió 349 mm/año, contra 391 mm/año de la Tarea 1. La diferencia llevó a revisar el procesamiento anterior.
**Corrección.** Se usa la serie de CAMELS-PE sin rellenar; los 6 523 días sin caudal quedan fuera de las métricas mediante una máscara común (`codigo/01_datos_balance.py`; auditoría, prueba 7).

## 2. Conversión de fin de línea que cambiaba las sumas SHA-256

**Qué pasó.** Al agregar los datos a Git en Windows, Git convertía los finales de línea (LF a CRLF) de los CSV. Las sumas SHA-256 del manifiesto ya no coincidirían con los archivos al descomprimir el ZIP, y la verificación de los datos fallaría.
**Cómo se detectó.** Por la advertencia de Git «LF will be replaced by CRLF» al hacer el primer commit de `datos/`.
**Corrección.** `.gitattributes` con `datos/** -text`. La auditoría recalcula las 55 sumas y no encuentra discrepancias (prueba 7).

## 3. Propuesta del agente revisada: k₁ −50 % en la sensibilidad

**Qué pasó.** El plan de sensibilidad de la guía pide k₁ ±50 %. Con k₁ = 0,091 y k₂ = 0,047, reducir k₁ a la mitad (0,046) viola la restricción k₂ < k₁.
**Cómo se detectó.** El script comprueba la restricción antes de simular cada caso (`codigo/06_sensibilidad.py`).
**Corrección.** El caso se reporta como «no admisible», en vez de forzar o recortar los parámetros.

## 4. Fallas de procesamiento durante el desarrollo

- La descarga de CHIRPS se interrumpió en 1985: Windows (Control de aplicaciones) bloqueó el intérprete del entorno virtual. Se reanudó con el intérprete base; el script omite los años ya bajados y registra cada intento con su suma SHA-256. No se rellenó ningún año.
- La lectura de fechas de los archivos CHIRPS de IRI falló (unidades en días julianos). Se corrigió construyendo las fechas desde el año de cada archivo y comprobando que el último día sea el 31 de diciembre (assert).
- PISCOp en malla solo llega a 2016; no se extrapoló. Se usó CHIRPS solo para el reparto espacial mensual, conservando la lluvia diaria de PISCOp (protocolo, 4 y 10 de diciembre).
