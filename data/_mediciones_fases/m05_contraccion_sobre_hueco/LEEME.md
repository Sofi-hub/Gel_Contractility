# Medición 5: contracciones sobre un fotograma perdido (2026-12-15)

Pregunta (`docs/pendientes.md`, medición 5; documento técnico 3.5, 9 y 12.2): de las contracciones que
informa el programa en los 20 videos, ¿cuántas tienen el **pico**, la **subida** o la **bajada** sobre un
hueco de la grabación (fotogramas que la cámara **no grabó**)? Hoy el reporte marca solo los fotogramas
grabados pero **sin medida** (`junto_a_hueco`), no los perdidos. Si son varias, proponer marcarlas.

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió (`correr.py`, segundos)
- **Series:** las vigentes de `data/processed_data/` (los 11 por bordes y los 9 de Andrés por textura),
  con el eje de tiempo de las marcas del video. `contraction_report.analizar` con los argumentos de
  `tests/referencia.py`, igual que la regresión.
- **Hueco:** intervalo entre fotogramas > 1.5 × el típico (la misma regla de `huecos_grabacion/`). Es más
  amplia que la del documento técnico (1.8 ×): cuenta también los fotogramas que llegaron tarde, así que
  si algo, exagera los casos.
- **Por contracción**, con los instantes de la cinética (inicio al 10 %, pico, fin al 10 %):
  - **en el pico:** falta el fotograma de al lado del pico (el máximo real pudo estar en el hueco);
  - **en la subida:** algún hueco entre el inicio y el pico (afecta inicio y TTP);
  - **en la bajada:** algún hueco entre el pico y el fin (afecta RT50 y duración).
- **Azar:** cuántas se esperarían por casualidad, con la cantidad de huecos por segundo de cada video y
  la duración de cada contracción.
- Archivos: `eventos.csv` (una fila por contracción), `resumen.csv` (por video), `salida.txt`.

      python data/_mediciones_fases/m05_contraccion_sobre_hueco/correr.py

## Resultados

| video | conteo | contracciones | huecos | pico | subida | bajada | esperado por azar |
|---|---|---|---|---|---|---|---|
| Video_prueba | reportable | 29 | 7 | 0 | 0 | **1** | 0.6 |
| 063 | reportable | 6 | 24 | 0 | 0 | **1** | 0.4 |
| 268, 466, 583, 491, 476 | reportables | 25 | 4–23 | 0 | 0 | 0 | 0.2–1.0 |
| 613 | NO REPORTABLE | 24 | 19 | 1 | 0 | 1 | 0.7 |
| 341 | NO REPORTABLE | 22 | 17 | 1 | 0 | 1 | 1.1 |
| 068, 304 | NO REPORTABLE | 0 | 8, 16 | — | — | — | — |
| los 9 de Andrés | 4 reportables | 0–8 | **0** | 0 | 0 | 0 | 0 |

**En los 11 videos reportables (83 contracciones informadas): ninguna tiene un hueco en el pico ni en la
subida.** Dos lo tienen en la bajada, y en los dos falta **un solo fotograma** (0.05 s):

| video | contracción | pico | hueco | efecto |
|---|---|---|---|---|
| Video_prueba | espontánea 10 | 5.447 s | 1 fotograma, en la bajada | RT50 y duración de esa contracción; su RT50 (2 fotogramas) ya se informa solo como cota |
| 063 | estimulada 6 | 51.908 s | 1 fotograma, en la bajada | ídem (RT50 de 2 fotogramas, cota) |

Se esperaban unas 3 por azar en los reportables; aparecen 2. No hay nada raro: los huecos caen donde caen.
En los dos NO REPORTABLES aparece un caso con hueco junto al pico cada uno, pero ahí el programa no informa
un número.

## Conclusión (3 líneas)
1. **Hoy no pasa en la práctica:** 0 de 83 contracciones informadas con un hueco en el pico o la subida;
   2 con un fotograma faltante en la bajada, cuyo RT50 ya se informa solo como cota (2 fotogramas).
2. **No hace falta proponer una marca nueva por ahora.** Ningún número informado cambia y ninguna
   contracción quedaría marcada en el pico. La razón es que las contracciones duran pocos fotogramas (mediana 6, del inicio al fin) y los
   huecos son pocos (0.65–4.29 %).
3. **Sigue siendo posible** en videos con más pérdida: los de Zelie pierden 6–13 %. Si se empiezan a
   medir videos así, conviene volver a esto (la marca sería copiar `junto_a_hueco` con el eje de tiempo).

## Límites
- Solo los 20 videos de la regresión. Los de Zelie (con más pérdida) no se miraron: por bordes no se
  miden y por textura 4 de 13 son medibles.
- Un hueco de un fotograma "en la bajada" no se tradujo a un error en ms del RT50: en los dos casos el RT50
  abarca 2 fotogramas y ya se informa como cota, así que no cambia lo informado.
- Se miden los instantes que da el propio programa; si el hueco hizo que el programa **no** detectara una
  contracción entera, eso no se ve acá (lo cubren en parte la medición 1, sensibilidad, y la 4, conteo a mano).
