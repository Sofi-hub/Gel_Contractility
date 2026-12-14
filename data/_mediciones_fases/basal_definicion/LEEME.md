# Basal: lo que quedaba (2026-12-14)

Tres puntos de `docs/pendientes.md` §0, en `resumen_basal` / `imprimir_basal` (`scripts/contraction_report.py`).
`medir.py` aplica las tres variantes en memoria al reporte y compara la huella de los 20 contra
`tests/referencia_regresion.json`. No hace falta procesar los videos: lee las series guardadas y tarda segundos.

| variante | qué hace | efecto en los 20 |
|---|---|---|
| (a) texto "sin basal" | `"sin basal (el video empieza con el estimulo)"` → `"sin basal (menos de 10 fotogramas medidos antes del fin de la basal)"` | ninguno (ninguno cae ahí; sí Zelie 006, 007, 015) |
| (b) tercer valor | con tren que empieza después de 10 s: `basal_definicion = "0-10 s (antes de la primera estimulada)"`; la consola deja de decir "no sabe cuando empezo el estimulo" | **cambia la etiqueta en 10 de 20** (Video_prueba, 063, 268, 466, 583, 476, 10V_1, 10V_3, 40V_1, 40V_3); **ningún número** |
| (c) video < 10 s | `basal_fin_s` no pasa del último instante del video, y el texto dice "en 6.0 s" y no "en 10.0 s" | ninguno (todos duran > 60 s) |

Los 10 que quedan con "0-10 s" son los que no tienen tren (491, 613, 068, 304, 341 y 5 de Andrés).

## Propuesta para aprobar
Aplicar las tres. (b) obliga a: `informe.texto_basal` reconoce el valor nuevo (sin usar `tren`),
`imprimir_basal` dice "primeros 10 s, antes de la primera estimulada", y se congela la referencia
(cambia solo la etiqueta). Los Excel viejos siguen leyéndose: `texto_basal` conserva la regla de hoy para `"0-10 s"`.
