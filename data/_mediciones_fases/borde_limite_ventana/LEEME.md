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
