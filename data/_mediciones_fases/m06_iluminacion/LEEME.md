# Medición 6: iluminación simulada sobre fotogramas reales (2026-12-15)

Pregunta (`docs/pendientes.md`, medición 6; documento técnico 2.4 y 12.2): un cambio de luz, sin que el gel
se mueva, ¿mueve `center_px`? Se dice que medir bordes "no se engaña con la luz", pero no estaba medido.
Mientras no llegue el video de control real, se simula sobre fotogramas reales.

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió (`correr.py`, ~10 min)
- **Fotogramas:** reales, del gel en reposo (a más de 1.5 s de cualquier contracción detectada), de los 11
  videos por bordes. Se miden con `src.pipeline.process_frame` con la **misma** configuración que usó cada
  video (zona, rotación, ventana del borde, CLAHE), igual que la medición 3.
- Se cambia **solo la luz** del fotograma crudo (gris 0–255, recortado a ese rango) y se mide
  `center(cambiado) − center(original)`. Como el gel es el mismo fotograma, cualquier diferencia es error
  causado por la luz.
- **A. Por fotograma** (15 por video): ganancia 0.8, 0.9, 1.1, 1.2; suma −20 y +20 niveles de gris;
  gradiente vertical ±10 % y ±20 % (más luz arriba que abajo, o al revés); gradiente horizontal 20 %; y
  recompresión JPEG calidad 50 (aproxima el artefacto de compresión).
- **B. Secuencia** (el tramo quieto continuo más largo, hasta 300 fotogramas = 10 s): parpadeo +5 % y +10 %
  cada 5 fotogramas (como 476) y rampa de luz de 1.0 a 1.3 a lo largo del tramo.
- **Con qué se compara:** el **ruido** del video y el **umbral** que de verdad usó (`k × ruido`). Una
  contracción se cuenta solo si pasa el umbral.
- Archivos: `por_fotograma.csv`, `secuencia.csv`, `videos.csv`, `salida.txt`.

## Resultados

**A. Por fotograma** (11 videos × 15 fotogramas por cambio):

| cambio | corrimiento mediano | máximo | máximo / ruido | máximo / umbral |
|---|---|---|---|---|
| suma −20 / +20 | 0.004 px | 0.31–0.33 px | 2.6–2.7 | 0.28–0.29 |
| ganancia 0.8–1.2 | 0.008–0.018 px | 0.31–0.54 px | 1.7–2.8 | 0.20–0.29 |
| gradiente vertical ±10 % | 0.014–0.015 px | 0.25–0.45 px | 2.3–2.5 | 0.22–0.27 |
| gradiente vertical ±20 % | 0.024 px | 0.28–0.60 px | 2.6–3.0 | 0.26–0.29 |
| gradiente horizontal 20 % | 0.018 px | 0.63 px | 3.2 | 0.31 |
| JPEG calidad 50 | 0.042 px | 0.46 px | 2.6 | 0.24 |

**B. Secuencia** (en cada video, el peor fotograma del tramo):

| cambio | máximo / ruido (11 videos) | máximo / umbral (11 videos) | corrimiento mediano |
|---|---|---|---|
| parpadeo +5 % cada 5 | 0.1–2.7 | 0.01–0.26 | 0.000 px |
| parpadeo +10 % cada 5 | 0.3–2.4 | 0.04–0.25 | 0.000 px |
| rampa 1.0 → 1.3 | 0.3–2.8 | 0.03–0.32 | 0.002–0.050 px |

- **En el fotograma típico la luz casi no mueve la franja:** 0.004–0.04 px, menos que el ruido de todos los
  videos (0.02–3.7 px). Sumar o restar brillo parejo es lo que menos la mueve (CLAHE lo compensa). La
  recompresión JPEG y los gradientes, un poco más.
- **El peor fotograma** se corre hasta 2–3 veces el ruido, y **nunca más de un tercio del umbral**
  (máximo 0.32 × umbral, en 613 con la rampa). Ningún cambio de luz probado alcanzaría para que el programa
  cuente una contracción.
- **El parpadeo cada 5 fotogramas no aparece en la serie:** la mediana del corrimiento es 0.000 px; solo
  algunos fotogramas sueltos se corren, siempre por debajo del umbral.
- Los peores casos en px son 466 y 068, los videos con borde más difícil (466 es el de más ruido entre los
  reportables; 068 tiene ruido de 3.7 px y un corrimiento de 1.1 px es 0.04 × su umbral).

## Conclusión (3 líneas)
1. **Un cambio de luz sin movimiento no produce contracciones falsas** en la simulación: el peor caso, en
   los 11 videos y 15 cambios, queda en un tercio del umbral.
2. **Sí agrega un poco de ruido:** en fotogramas sueltos, hasta 2–3 veces el ruido del video. Una
   contracción real que esté **justo** en el umbral podría ganarse o perderse por un parpadeo; eso es la
   misma zona gris que ya describe la medición 1.
3. **No sugiere ningún cambio de método.** El video de control real (gel quieto con cambio de luz) sigue
   haciendo falta para confirmarlo.

## Límites
- **Es una simulación.** Un cambio de luz real puede no ser una ganancia, una suma o un gradiente lineal:
  puede haber sombras que se mueven, reflejos o cambios de foco. Eso lo prueba solo el video de control.
- La recompresión JPEG aproxima, pero no es, el artefacto de compresión de 476 (que es del códec del
  video, con fotograma clave cada 5).
- Se probaron hasta ±20 % de luz. Un cambio más grande (o que sature la imagen) no se probó.
- 15 fotogramas por video y un tramo de ≤ 10 s: el máximo podría ser algo mayor con más fotogramas.
