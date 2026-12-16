# Medición 13: límite del 6 % de variación de grosor de la zona útil, con 5 % y 8 % (2026-12-16)

Pregunta (`docs/pendientes.md`, medición 13; documento técnico 4.2 y 4.5): el límite del 6 % se fijó en
el protocolo inicial, sin medición, y 8 de los 11 videos quedan entre 4.85 y 5.93 %. ¿Cambian la zona,
los conteos o las amplitudes con 5 % u 8 %?

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió (`correr.py`, ~30 min)
- Los 11 videos por bordes de `tests/referencia.py` se volvieron a procesar **desde el video** con
  `main.py --roi-max-variacion 5` y `8` (opción de consola que ya existía), con los mismos argumentos
  que la referencia. Las series nuevas quedaron fuera del repositorio.
- 6 % = la serie vigente de `data/processed_data/`.
- Sobre cada serie, la "huella" de la regresión (reporte entero, con la frecuencia de referencia) y los
  datos de la zona del Excel.
- Archivos: `corridas.csv` (una fila por video y límite), `salida.txt`.

## Resultados

**Con 8 %:** los 11 dan **exactamente lo mismo** que con 6 % (misma zona, mismos números). Es lo esperado:
el límite solo actúa cuando la zona elegida lo supera, y con 6 % ninguna lo supera.

**Con 5 %:** en los 7 videos con zona entre 5.05 y 5.93 % la elección pasa al **rescate**
(`gauge_rescate_plana`: la ventana más ancha que cumple 5 % y contiene la cintura). 063, 466 (4.85 %),
476 y 068 no cambian.

| video | zona con 6 % (variación) | con 5 % | conteo | amplitud | otros |
|---|---|---|---|---|---|
| Video_prueba | 454–1516 (5.32 %) | 456–1504 (4.98 %) | 29 = 29 | +0.9 % | ruido −11 %; instantes ≤ 33 ms |
| 268 | 918–1328 (5.24 %) | 918–1324 (4.87 %) | 6 = 6 | +0.1 % | período 10.00132 → 10.00015 s |
| 583 | 718–1187 (5.83 %) | 724–1167 (5.00 %) | 6 = 6 | +2.3 % | TTP 190 → 175 ms |
| 491 | 459–1206 (5.08 %) | 467–1206 (4.69 %) | 2 = 2 | +2.4 % | TTP 556 → 397 ms; instante 0.23 s |
| 613 (NR) | 896–1200 (5.05 %) | 899–1200 (4.55 %) | NR = NR | — | candidatos 24 → 7 |
| 304 (NR) | 407–1199 (5.79 %) | 407–1061 (4.25 %) | NR = NR | — | — |
| 341 (NR) | 427–946 (5.93 %) | **766–1264** (4.92 %) | NR = NR | — | otra parte del gel; candidatos 22 → 3 |

En casi todos, la zona nueva es la misma recortada unas columnas; solo 341 (no reportable) se va a otra
parte del gel. Los 7 reportables siguen reportables, con el mismo conteo, las mismas estimuladas y el
veredicto "sin reservas".

## Conclusión (3 líneas)
1. **Ningún conteo cambia con 5 % u 8 %;** 8 % no cambia nada. Con 5 % cambian amplitudes ≤ 2.4 % y el
   TTP de 583 (−15 ms) y de 491 (−160 ms; 491 tiene solo 2 contracciones, largas).
2. Que 8 de 11 estén cerca del 6 % no es frágil: el rescate encuentra casi la misma zona, recortada.
3. **No sugiere cambiar el método.**

## Límites
- Solo dos valores (5 y 8 %); no se probaron límites más exigentes (3–4 %), donde el rescate podría no
  encontrar 120 px.
- 11 videos de un mismo laboratorio; con geles de otra forma la variación puede ser mayor.
- No dice cuál zona da la amplitud "correcta" (la diferencia, ≤ 2.4 %, es del orden del error de la
  medición 3 a 1 px).
