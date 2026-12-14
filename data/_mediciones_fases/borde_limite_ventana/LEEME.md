# Sesgo del borde junto al límite de la ventana (2026-12-14)

**Problema** (`tests/test_bordes.py` 3b): `subpixel_edge_parabolic` calcula `np.gradient` solo con
los píxeles de la ventana. En los extremos usa la diferencia de un solo lado, y un borde a menos de
~2.5 px del límite sale corrido hacia afuera hasta ~0.42 px.

**Arreglo probado** (solo para medir; no está en el código): gradiente central también en los
extremos, con el píxel de afuera de la ventana cuando existe (`profile[s-1:e+1]`). Lejos del límite
da exactamente lo mismo.

## Cuánto pasa (series vigentes, columna `n_bordes_en_limite`, ≤ 2 px del límite)
Fotogramas con algún borde en el límite: 466 12.2 %, 063 3.2 %, 583 0.4 %, 476 0.2 %, el resto ≤ 0.1 %.

## Resultado en los 11 (por bordes; `medir.py` corre main.py en una carpeta aparte y compara la
huella contra `tests/referencia_regresion.json`; detalle en `diferencias.json`)

| video | conteo | qué cambia |
|---|---|---|
| Video_prueba, 341 | igual | nada (idénticos) |
| 268, 613, 068, 304 | igual | solo la serie (hash); 304 además la basal en el 6.º decimal |
| 063 | igual (6) | amplitud 0.564 → 0.571 %; k 11.39 → 12.53 |
| 466 | igual (5) | amplitud 2.16 → 2.21 %; **TTP 0.183 → 0.221 s, RT50 0.226 → 0.183 s** |
| 583 | igual (6) | amplitud 1.31 → 1.29 %; TTP/RT50 < 4 ms |
| 491 | igual (2) | amplitud 0.397 → 0.395 %; **veredicto "con reserva" → "sin reservas"** |
| 476 | igual (6) | amplitud 0.644 → 0.649 %; **veredicto "con reserva" → "sin reservas"** |

Ningún conteo, ROI, signo ni separación estimuladas/espontáneas cambia. Los períodos cambian < 0.2 ms.

**Por qué cambia más de lo que "pasa":** el gradiente del extremo también es vecino de la parábola
cuando el pico cae en el 2.º píxel, y el ruido del gradiente cambia en todos los fotogramas; por eso
el ruido del canal se mueve 1–8 % y el veredicto de 491/476 (que estaban a 14.7–14.9 × ruido, justo
bajo 15) cruza el corte.

## Propuesta para aprobar
Aplicar el arreglo (más correcto: el sesgo desaparece y lejos del límite no cambia nada), regenerar
los 11 y congelar la referencia nueva. Cambian números informados: amplitudes ≤ 2 %, TTP/RT50 de 466
y el veredicto de 491 y 476. Alternativa: dejarlo como está y documentarlo en `limites-conocidos.md`.

## Prueba con ±30 como juez (2026-12-14, pedida por Franco)
`juez30.py` corre `process_video` (466 y 063, en serie). Envuelve `extract_edges_for_frame` en memoria
(no toca `src/`), y en cada borde que cae a < 3 px del extremo de la ventana ±15 mide tres veces: hoy ±15,
arreglo ±15 y **juez** (el código de hoy con ±30, donde ese borde queda lejos del extremo).
`analizar.py` resume. Se excluyen 50 bordes de 466 donde el juez agarra otro borde (> 1.5 px de ambos).

| | 466 | 063 |
|---|---|---|
| bordes a < 3 px del extremo | 1064 | 979 |
| hoy vs juez, a < 1 px del extremo: error mediano / P95 | **0.34 / 0.55 px** | 0.005 / 0.012 px |
| hoy vs juez, a 1–2 px: P95 | 0.23 px | 0.02 px |
| arreglo vs juez (todas las distancias) | 0.000 px | 0.000 px |
| columnas que hoy se descartan y el arreglo mide | **376**, todas iguales al juez | 0 |
| columnas que hoy se miden y el arreglo descarta | 42: hoy erraban 0.15–2.4 px (13 > 1 px) | 0 |

**Lectura honesta:** que el arreglo dé *exactamente* lo mismo que el juez es en parte por construcción:
lejos del extremo, el juez hace la misma cuenta (diferencia central) que el arreglo. Lo que la prueba sí
muestra con datos reales, y no solo con el sintético:
1. El error de hoy en el extremo existe en un video real (466: 0.34 px típico, 0.55 px P95).
2. Hoy se tiran 376 bordes buenos en 466 (el gradiente de un lado pone el máximo en el último píxel).
3. Hoy se aceptan 42 bordes malos: el borde verdadero estaba fuera de la ventana; el arreglo los descarta.
Con el arreglo, la medida **no depende de dónde corta la ventana**: la ventana solo dice dónde buscar.
En 063 casi no hay diferencia; los cambios de veredicto (491, 476) salen del punto 2/3 en pocos fotogramas.
