# Medición 11: sensibilidad de las reglas de la separación estimuladas/espontáneas (2026-12-16)

Pregunta (`docs/pendientes.md`, medición 11; documento técnico 8.1, 8.2 y 8.6): el 75 % de pulsos con
respuesta, la amplitud compatible 0.5–2× y el ±10 % (de la búsqueda dirigida y del rescate de
"dudosas") se fijaron por criterio y nunca se variaron. ¿Qué cambia con otros valores?

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió (`correr.py`, ~42 min)
Se varió **una regla por vez**, con las otras en su valor vigente:

| regla | vigente | probados |
|---|---|---|
| captura mínima (`min_captura`) | 0.75 | 0.6, 0.67, 0.8, 0.9 |
| amplitud compatible (`AMP_COMPATIBLE`, R5 y R6) | 0.5–2 | 0.33–3, 0.67–1.5, 0.8–1.25 |
| búsqueda dirigida (`ventana_frac`) | ±10 % | ±5 %, ±20 % |
| rescate de dudosas (`rescate_frac`) | ±10 % | ±5 %, ±20 % |

Para no tocar `src/`, el script cambia `rs.AMP_COMPATIBLE` y envuelve `rs.separar` **en memoria, solo en
su proceso**.

- **Sintéticos** (`rs.separar` directo): 70 s a 30 fps, 0.1 Hz configurado, período real al azar entre
  9.95 y 10.12 s, 6 pulsos con 15 ms de desvío y amplitud 6.8 ± 15 %; espontáneas al azar (0.15 por s,
  amplitud 0.2–1.5× la del tren, a > 0.4 s de los pulsos). 7 escenarios × 12 semillas, con búsqueda
  dirigida; "6 de 6" y "solo espontáneas" también con búsqueda libre. Se sabe cuál es estimulada.
- **Videos:** los 20 de `tests/referencia.py` con su serie vigente y su frecuencia de referencia,
  `contraction_report.analizar` entero. De ellos, **10 reportables tienen tren** (6 de Tecnun y 10V_1,
  20V_3, 40V_1, 40V_3; el pedido decía "7").
- Archivos: `sinteticos.csv` (una fila por corrida), `sinteticos_resumen.csv`, `videos.csv`, `salida.txt`.

## Resultados

**Videos: con las 12 variantes, los 20 dan exactamente la misma separación** (mismo tren, mismas
estimuladas, dudosas y sacadas). Ningún resultado informado depende de estos valores.

**Sintéticos** (12 series por escenario; "perdidas" = estimuladas verdaderas no contadas como tales;
"esp. → est." = espontáneas contadas como estimuladas):

| escenario (verdaderas) | vigente | lo que cambia con otros valores |
|---|---|---|
| 6 de 6 (72) | 12 trenes, 0 perdidas, 1 esp. → est. | amplitud 0.8–1.25: 7 perdidas |
| falla 1 del medio (60) | 11 trenes, 5 perdidas | **captura 0.9: 1 tren, 57 perdidas**; búsqueda ±5 %: 12 trenes, 0 perdidas; ±20 %: 8 trenes, 20 perdidas; rescate ±20 %: 4 espontáneas como dudosas (1 con ±10 %) |
| fallan 2 del medio (48) | 0 trenes (como se busca) | captura 0.6–0.67: 1–2 trenes, 1 esp. → est. |
| fatiga (72, la última al 35 %) | 4 perdidas, 2 esp. → est. | amplitud 0.33–3: 1 perdida; 0.67–1.5 y 0.8–1.25: 9 perdidas |
| intrusa en el pulso que falla (60) | 10 trenes, 2 intrusas como dudosas | captura 0.9: 2 trenes; amplitud 0.33–3: 6 dudosas falsas; búsqueda ±5 %: 12 trenes, 0 perdidas |
| espontáneas densas, 0.5 por s (72) | 9 trenes, 18 perdidas, 3 esp. → est. | búsqueda ±5 %: 11 trenes, 6 perdidas; ±20 %: 7 trenes, 30 perdidas |
| solo espontáneas, 0.3 por s (0) | **1 tren falso** de 4 | búsqueda ±5 %: 2 trenes falsos; ±20 %: 0 |

- **Captura:** entre 0.67 y 0.8 casi nada cambia; 0.9 deja de tolerar un pulso que falla (el caso que la
  regla quiere aceptar); 0.6–0.67 deja pasar algún tren con 2 de 6 fallados.
- **Amplitud:** estrecharla (0.67–1.5 o menos) pierde estimuladas reales cuando hay fatiga; ensancharla
  (0.33–3) recupera la fatiga pero rescata más espontáneas como dudosas.
- **Búsqueda:** ±5 % encuentra mejor el tren **porque en estos sintéticos el período real está a ≤ 1.2 %
  del configurado**; a cambio duplica los trenes falsos en solo espontáneas (1 → 2 de 12). ±20 % es peor
  en todo salvo en trenes falsos.
- **Rescate:** ±5 % o ±20 % solo cambia cuántas espontáneas quedan como "dudosas" (que se informan aparte).
- **Búsqueda libre** ("6 de 6" y "solo espontáneas"): igual que la dirigida en todas las variantes.

## Conclusión (3 líneas)
1. **En los 20 videos ningún valor probado cambia la separación:** los resultados informados no dependen
   de las reglas elegidas por criterio.
2. En sintéticos los valores vigentes están en un punto medio razonable: cada cambio arregla un
   escenario y empeora otro (captura 0.9 y amplitud estrecha pierden reales; amplitud ancha y rescate ±20 %
   suman dudosas falsas; búsqueda ±5 % duplica trenes falsos).
3. **No sugiere cambiar el método.** Hay un tren falso en 12 series de solo espontáneas con la vigente
   (8 %): coincide con el límite ya escrito (8.6) sobre actividad espontánea densa.

## Límites
- 12 semillas por escenario: diferencias de 1–2 series no son significativas.
- Una regla por vez; no se probaron combinaciones.
- El período real de los sintéticos estuvo siempre a ≤ 1.2 % del configurado; con un estimulador más
  corrido, ±5 % perdería el tren (no se midió).
- La captura en videos no se puso a prueba: en los 10 con tren, todos los pulsos del tren tienen respuesta
  (captura 100 %), así que ninguna regla de captura se acerca a actuar.
- La amplitud de las espontáneas sintéticas (0.2–1.5× del tren) es un supuesto.
