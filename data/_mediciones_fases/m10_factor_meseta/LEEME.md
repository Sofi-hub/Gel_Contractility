# Medición 10: factor 1.25 de la meseta y paso 1.1 de la grilla de `k` (2026-12-16)

Pregunta (`docs/pendientes.md`, medición 10; documento técnico 7.6): el factor mínimo de una meseta (1.25)
y el paso de la grilla de `k` (cada umbral 1.1 veces el anterior) se fijaron en la Fase 2.2 y nunca se
variaron. ¿Cambian los conteos con otros valores? Había dos casos cerca: el 7.º candidato de 583 (×1.21) y
la meseta de 40V_3 (×1.32).

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió (`correr.py`, ~1 min)
- **Videos:** los 20 de `tests/referencia.py` (11 por bordes + 9 de Andrés por textura), con su serie
  `center_px` vigente en `data/processed_data/`.
- **Valores:** factor 1.15, 1.2, 1.25, 1.3, 1.4 y 1.5; paso 1.05, 1.1, 1.15 y 1.2 (grilla de 3 hasta
  ≤ 24.4, como la vigente: 43, 23, 16 y 12 umbrales). Además, la grilla vigente extendida hasta 40.
- **Detección:** `contraction_report.analizar` entera y automática (ventana de la deriva, escaneo, meseta,
  control de la ventana), sin la separación por ritmo. Para cambiar factor y paso sin tocar `scripts/`, el
  script reemplaza **en memoria, solo en su proceso**, `elegir_k_meseta` (otro `factor_min`) y
  `escaneo_estabilidad` (otra grilla).
- **Control:** con 1.25 / 1.1 da exactamente los conteos, mesetas y `k` de la referencia de regresión.
- Archivos: `corridas.csv` (una fila por video y combinación), `resumen.csv` (cambios contra la vigente),
  `tramos_vigente.csv` (con la regla vigente, todos los tramos de conteo constante y 0 falsos, con su
  factor), `salida.txt`.

## Resultados

**Lo que hace de verdad el factor.** Con paso 1.1, 3 umbrales seguidos abarcan ×1.21 y 4 abarcan ×1.331.
Por eso un factor de 1.25 **exige 4 umbrales seguidos**, igual que 1.3: los dos dan resultados idénticos.
Los "casos cerca" no estaban cerca de 1.25 sino justo en el escalón: el tramo de 7 de 583 es de 3 umbrales
(×1.21) y la meseta de 40V_3 es de 4 (×1.331, el mínimo que hoy pasa).

Tramos de ×1.21 (3 umbrales) **debajo** de la meseta elegida, hoy descartados: 583 (7 eventos),
10V_1 (7) y 40V_1 (6).

**Cambios contra la vigente** (11 reportables entre los 20; `resumen.csv`):

| factor | paso 1.05 | paso 1.1 | paso 1.15 | paso 1.2 |
|---|---|---|---|---|
| 1.15 | 583 6→7, 40V_1 5→6; 476 y 10V_1 → NR; 10V_2 → 2 reportable | 583, 10V_1, 40V_1 → NR | 40V_1 5→6 | 10V_1, 40V_1 → NR; 10V_2 → 2 reportable |
| 1.2 | 10V_1 6→7, 40V_1 5→6; 583 → NR; 10V_2 → 2 reportable | 583, 10V_1, 40V_1 → NR | **igual** | 063, 491, 10V_1, 40V_1 → NR; 10V_2 → 2 reportable |
| **1.25** | 40V_1 5→6; 10V_1 → NR | **vigente** | **igual** | 063, 491, 40V_3 → NR |
| 1.3 | **igual** | **igual** | **igual** | 063, 491, 40V_3 → NR |
| 1.4 | **igual** | 063, 40V_3 → NR | 063, 40V_3 → NR | 063, 491, 40V_3 → NR |
| 1.5 | 063, 40V_3 → NR | 063, 491, 40V_3 → NR | 063, 40V_3 → NR | 063, 491, 40V_3 → NR |

(NR = pasa a NO REPORTABLE. "Igual" = los 20 con el mismo conteo y la misma condición de reportable.)

- **Con factor 1.15–1.2 y paso 1.1** gana el tramo de 3 umbrales de 583, 10V_1 y 40V_1 (un evento más), y
  el control de la ventana lo marca NO REPORTABLE: el método avisa.
- **Con paso 1.05 o 1.15 y factor bajo** ese tramo sí puede pasar el control: 583 da 7, 40V_1 da 6 y
  10V_1 da 7, **como conteo reportable**. Y 10V_2 (hoy NO REPORTABLE) pasa a "2 contracciones,
  reportable". Esos son los únicos conteos reportables distintos que aparecieron.
- **Con factor 1.4–1.5 o paso 1.2**, 063, 40V_3 y a veces 491 pierden su meseta (o no pasan el control de
  la ventana) y salen NO REPORTABLE: se pierde el conteo, no se cambia.
- **La grilla hasta 40** no cambia ningún conteo ni ninguna condición de reportable (solo alarga las
  mesetas que llegaban al tope: 268, 583, 20V_3, 40V_1).
- En los 9 NO REPORTABLES de la referencia, el número que se muestra "solo para revisar" cambia con la
  grilla (es el conteo con el `k` del medio); no se informa.

## Conclusión (3 líneas)
1. **La vigente está en una zona estable:** factor 1.3, paso 1.15 (con factor 1.2–1.3) y paso 1.05 con factor 1.3–1.4 dan los
   20 idénticos. Ningún conteo informado depende de haber elegido 1.25 y 1.1 dentro de esa zona.
2. **Bajar la exigencia (factor ≤ 1.2) es lo peligroso:** según el paso, aparecen conteos reportables
   distintos (583 7, 40V_1 6, 10V_1 7, 10V_2 2). Subirla (≥ 1.4 o paso 1.2) solo hace perder conteos.
3. **No sugiere cambiar el método.** Sí conviene decir en el documento que la regla vigente equivale a
   "4 umbrales seguidos" y que 40V_3 está justo en ese mínimo.

## Límites
- 20 videos; los casos sensibles son 7 (583, 10V_1, 40V_1, 10V_2, 063, 40V_3, 491). Con videos nuevos
  puede haber otros en el escalón.
- No dice cuál conteo es el correcto en 583, 10V_1 y 40V_1 (el de la meseta vigente o el del tramo de
  ×1.21): eso lo diría el conteo a mano (medición 4).
- La grilla siempre empieza en 3; no se varió el comienzo.
