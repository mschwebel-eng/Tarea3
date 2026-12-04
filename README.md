# T3_202602_GNN_Schwebel — Tarea 3: Modelación hidrológica

Hidrología 202602 · Universidad Nacional de Colombia, sede Medellín · Prof. Carlos David Hoyos
Entrega: domingo 13 de diciembre de 2026, 11:59 p. m. (Google Classroom)

**Integrante:** Marlin Julie Schwebel (equipo de una persona).
**Módulos de profundización:** ninguno. Según la guía, los equipos de una persona hacen solo el núcleo: M1, M2, M4a, M4b, Nash aplicado a M2, calibración y validación V1–V4, análisis profundo de los almacenamientos, física de suelos (actividades 1 y 4), firmas, sensibilidad, equifinalidad y comparación.

**Cuenca:** río Chicama hasta la estación El Tambo (Perú), 2 170 km², la misma de las Tareas 1 y 2 (CAMELS-PE, PE_47E0A2A8).

## Estructura

| Carpeta | Contenido |
| --- | --- |
| `codigo/` | Modelos, calibración, validación y sensibilidad |
| `datos/` | Datos de la cuenca (con su manifiesto de fuentes y sumas SHA-256) o instrucciones de descarga |
| `parametros/` | Rangos de parámetros, fijados en un commit **anterior** a la calibración, y soluciones |
| `hipotesis/` | Predicciones registradas **antes** de cada experimento |
| `auditoria/` | Pruebas de la sección 3B.3 y sus resultados |
| `ia/` | Declaración de uso de IA |
| `resultados/` | Series, métricas y balances |
| `figuras/` | Figuras del informe |
| `informe/` | `T3_202602_GNN_informe.pdf` y `T3_202602_GNN_presentacion.pdf` |

## Cómo correrlo

Se completa a medida que avanza el trabajo (comandos, dependencias en `requirements.txt`, semillas y fuentes de datos).
