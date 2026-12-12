# T3_202602_G02_Schwebel — Tarea 3: Modelación hidrológica

Hidrología 202602 · Universidad Nacional de Colombia, sede Medellín · Prof. Carlos David Hoyos
Entrega: domingo 13 de diciembre de 2026, 11:59 p. m. (Google Classroom)

**Integrante:** Marlin Julie Schwebel (equipo de una persona, grupo G02).
**Módulos de profundización:** ninguno. Según la guía, los equipos de una persona hacen solo el núcleo: M1, M2, M4a, M4b, Nash aplicado a M2, calibración y validación V1–V4, análisis profundo de los almacenamientos, física de suelos (actividades 1 y 4), firmas, sensibilidad, equifinalidad y comparación.

**Cuenca:** río Chicama hasta la estación El Tambo (Perú), 2 171,6 km², la misma de las Tareas 1 y 2 (CAMELS-PE, PE_47E0A2A8).

## Estructura

| Carpeta | Contenido |
| --- | --- |
| `codigo/` | Modelos, calibración, validación, sensibilidad, equifinalidad, firmas, auditoría |
| `datos/` | Datos de la cuenca con manifiesto de fuentes y sumas SHA-256 (`MANIFIESTO.csv`, `forzamientos/chirps/MANIFIESTO_chirps.csv`) |
| `parametros/` | Rangos (`rangos.csv`, fijados antes de calibrar), protocolo, unidades de M4 y soluciones |
| `hipotesis/` | Hipótesis H01–H10 de la autora, registradas antes de cada experimento |
| `auditoria/` | Pruebas físicas (3A.4), auditoría del agente (3B.3), recortes y errores del agente |
| `ia/` | Declaración de uso de IA |
| `resultados/` | Series, métricas, balances, sensibilidad, equifinalidad, firmas |
| `figuras/` | Figuras del informe |
| `docs/` | Cambios respecto a la guía; guía de la traza manual de HBV |
| `informe/` | `T3_202602_G02_informe.pdf` y `T3_202602_G02_presentacion.pdf` |

## Dependencias

Python 3.12 y los paquetes de `requirements.txt` (`pip install -r requirements.txt`).

## Cómo correrlo desde cero

Desde la carpeta raíz, en este orden:

```
python codigo/00_recuperar_datos.py        # solo si se rehacen los datos desde la Tarea 2 (ya vienen en datos/)
python codigo/pruebas_fisicas.py           # 11 pruebas físicas de 3A.4
python codigo/01_datos_balance.py          # serie diaria, control de unidades, balance de largo plazo
python codigo/02_calibrar.py M1 chicama iguales A
python codigo/02_calibrar.py M2 chicama iguales A          # V1 (también con rangos guia y bloques quiebre2005)
python codigo/02_calibrar.py M2 chicama iguales B          # V2
python codigo/02_calibrar.py M2 chicama terciles A         # V3 (calibra en años húmedos)
python codigo/02_calibrar.py M2 chicama terciles B         # V4 (calibra en años secos)
python codigo/02_calibrar.py M2 chicama iguales A KGE      # M2 con KGE
python codigo/03_descargar_chirps.py       # solo si se vuelve a descargar CHIRPS (ya viene en datos/)
python codigo/08_unidades_m4.py            # bandas, P y ETp por banda, AWC
python codigo/02_calibrar.py M4a chicama iguales A
python codigo/02_calibrar.py M4b chicama iguales A
python codigo/04_comparar_nse_kge.py
python codigo/05_nash.py
python codigo/06_sensibilidad.py
python codigo/07_equifinalidad.py
python codigo/10_firmas.py
python codigo/11_almacenamientos.py
python codigo/13_suelos.py
python codigo/14_comparacion_modelos.py
python codigo/12_auditoria.py              # auditoría 3B.3 (al final, revisa todas las soluciones)
python codigo/09_traza_manual.py --verificar
python codigo/17_errores_por_tramo.py      # errores por tramo de percentil del caudal observado (antes del informe)
python codigo/15_informe.py                # informe HTML -> DOCX y PDF (Word; --sin-word para solo HTML)
python codigo/16_presentacion.py           # presentación PPTX -> PDF (PowerPoint; --sin-pdf para solo PPTX)
```

Todas las calibraciones usan evolución diferencial de SciPy con **semilla 42** (popsize 15, maxiter 100, tol 1e-4, sin pulido); la equifinalidad usa un hipercubo latino con semilla 42. Cada calibración tarda de 3 a 6 minutos (M2) y unos 30 minutos (M4a, M4b).

## Fuentes de datos

- CAMELS-PE (cuenca PE_47E0A2A8): lluvia PISCOp v2.1, caudal observado en El Tambo, temperatura, atributos.
- ETo FAO-56 Penman–Monteith de la Tarea 2 (ERA5-Land).
- CHIRPS v2.0 diario, 0,05° (Funk et al., 2015), IRI Data Library.
- DEM Copernicus GLO-30.
- SoilGrids 2.0 (Poggio et al., 2021): contenido de agua a 33 y 1500 kPa, arena y arcilla, ISRIC WCS.

No se incluyen contraseñas, claves ni credenciales.
