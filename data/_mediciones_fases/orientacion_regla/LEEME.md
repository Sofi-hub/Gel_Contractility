# Paso 5 de la revisión 2026-11: regla de orientación (2026-12-13) — (a) IMPLEMENTADA el mismo día, aprobada por Franco

Pedido de Franco: medir alternativas a la regla actual (`io_utils.elegir_rotacion`: gira 90° si el
cociente < 1; "dudosa" entre 0.4 y 2, solo aviso). En los 20 validados (11 por bordes + 9 de Andrés)
tiene que dar idéntico. Zelie se mira aparte, solo como información (no manda desde 2026-12-13).
**No se implementó nada.**

Script: `medir.py` (`--zelie` para los de Zelie). Salidas: `validados.csv`, `zelie.csv`.

## Alternativas
- **actual:** gira si cociente < 1.
- **(a) no girar en la duda:** gira solo si cociente < 0.4.
- **(b) por dónde se sigue la franja:** `auto_detect_roi` sobre el mapa de máximos en 0° y 90°; gana
  la mayor fracción de columnas con la franja seguida (`n_franja_seguida / ancho`), empate → 0°.
  `b_siempre` en todos; `b_duda` solo dentro de 0.4–2 (fuera, la regla actual).

Por qué alcanza con comparar el giro: el giro es la única entrada que cambia entre reglas. Si el
giro elegido es el actual, eventos, conteo reportable y veredicto son idénticos bit a bit; no hace
falta reprocesar.

## Validados (20): ninguna alternativa cambia nada
| video | cociente | actual | (a) | seguida 0° / 90° | (b) |
|---|---|---|---|---|---|
| Video_prueba | 3.03 | 0 | 0 | 0.97 / 0.34 | 0 |
| 063 | 5.44 | 0 | 0 | 1.00 / 0.26 | 0 |
| 268 | 5.50 | 0 | 0 | 0.91 / 0.42 | 0 |
| 466 | 5.54 | 0 | 0 | 0.99 / 0.60 | 0 |
| 583 | 3.58 | 0 | 0 | 0.98 / 0.68 | 0 |
| 491 | 4.43 | 0 | 0 | 1.00 / 0.36 | 0 |
| 476 | 13.78 | 0 | 0 | 0.96 / 0.40 | 0 |
| 613 | 3.70 | 0 | 0 | 1.00 / 0.20 | 0 |
| 068 | 9.61 | 0 | 0 | 1.00 / 0.56 | 0 |
| 304 | 4.35 | 0 | 0 | 0.97 / 0.34 | 0 |
| 341 | 3.10 | 0 | 0 | 1.00 / 0.53 | 0 |
| 10V_1 | 0.065 | 90 | 90 | 0.52 / 1.00 | 90 |
| 10V_2 | 0.086 | 90 | 90 | 0.54 / 1.00 | 90 |
| 10V_3 | 0.059 | 90 | 90 | 0.60 / 1.00 | 90 |
| 20V_1 | 0.063 | 90 | 90 | 0.59 / 1.00 | 90 |
| 20V_2 | 0.042 | 90 | 90 | 0.59 / 1.00 | 90 |
| 20V_3 | 0.057 | 90 | 90 | 0.51 / 1.00 | 90 |
| 40V_1 | 0.054 | 90 | 90 | 0.50 / 1.00 | 90 |
| 40V_2 | 0.090 | 90 | 90 | 0.54 / 1.00 | 90 |
| 40V_3 | 0.067 | 90 | 90 | 0.62 / 1.00 | 90 |

Ninguno cae en la duda (horizontales 3.0–13.8; verticales 0.04–0.09), así que (a) y `b_duda` son
idénticas por construcción. `b_siempre` también: margen mínimo 0.23 (583) a favor del giro actual.

## Zelie (17, solo información; gel horizontal sobre fondo claro)
Todos dudosos (0.47–0.96); la regla actual gira los 17 (mal).
- **(a)** no gira ninguno: los 17 quedan horizontales (bien).
- **(b)** no gira 15; **gira 008 y 009** (seguida 0.974 contra 1.000: decide por un 3 %). 010 y 011
  quedan bien por un margen igual de chico (0.975/0.960, 1.000/0.969). Con fondo claro la franja se
  "sigue" casi igual en las dos orientaciones: la medida no separa.
- En ningún Zelie la ROI cumple el criterio de aceptación en ninguna orientación (gel oscuro: va
  con `--gel-oscuro` o queda como ejemplo de lo que no cumple).

## Conclusión (para decidir)
Las tres alternativas dejan idénticos los 20. **(a) es la más simple y acierta los 17 de Zelie**;
(b) cuesta dos ROI más por video y falla en 008/009 con márgenes de 3 %. Si se aprueba (a):
reescribir los checks "ACTUAL" de `tests/test_orientacion_fondo.py` y el aviso de
`texto_orientacion` (en la duda no gira; sugiere `--rotar 90`), y regenerar resultados una vez.
