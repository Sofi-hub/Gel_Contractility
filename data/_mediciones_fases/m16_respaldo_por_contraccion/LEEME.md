# Medición 16: respaldo de cada contracción sin depender de una persona (2026-12-26)

Pregunta (`docs/pendientes.md`, medición 16; surge de la 4): la persona que contó a ciegas no vio 8 contracciones
que el programa informa. ¿Qué respaldo tiene **cada** contracción informada, sin usar el ojo?

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Criterios (escritos ANTES de correr la medición)
Ya se conocía, de la medición 4, el resultado de `motion_check` en 063, 268 y 491; el resto no.

Videos: los 7 por bordes con conteo reportable. Una fila por contracción informada (60 en total).
Instantes de control: cada 0.5 s, a más de 2 s del pico de toda contracción y a más de 1.5 s de los extremos.

**(a) Intensidad.** `desp_vert_px` de `scripts/motion_check.py`, sin deriva. Tamaño = máximo en ±3 fotogramas
del pico, hacia el lado de la contracción, menos la mediana de [−1.0, −0.3] s. Si no hay reposo antes (al
inicio del video), se usa el de después, [+0.3, +1.0] s, también en los controles.
**A favor** si supera a **todos** los controles y mide entre 0.5 y 1.5 veces lo que dan los bordes.

**(b) Fondo quieto.** Seis zonas fuera del gel (arriba/abajo × izquierda/centro/derecha), a ≥ 130 px del borde
mediano. En cada una se ajusta por mínimos cuadrados corrimiento vertical, horizontal, ganancia y suma de luz
contra una imagen de referencia. Valor = media en ±1 fotograma del pico menos el mismo reposo de (a).
- **Zona medible** en un video: corrimientos agregados de 0.5, 1 y 2 px a fotogramas reales se recuperan
  entre 0.8 y 1.2 veces, y el percentil 95 de los controles es < 1/3 del tamaño de la contracción.
- **A favor** si la mediana (en valor absoluto) de las zonas medibles es < 1/3 del tamaño de la contracción
  por bordes. **En contra** si es ≥ 1/3. **No medible** si no queda ninguna zona: no se dice "quieto".
- Comprobaciones aparte: la misma cuenta sobre el gel tiene que ver las contracciones, y sobre 613 (vibración
  del montaje) y la ráfaga final de 583, ver si el fondo se mueve de verdad.

**(c) Reloj.** Solo estimuladas. El programa ajusta el reloj con las mismas contracciones, así que:
- por contracción: el reloj (período y fase) se ajusta **sin ella** y se predice su inicio. **A favor** si el
  error es ≤ 2 fotogramas (67 ms) y un reloj corrido al azar (10 000 veces) cae a ≤ 67 ms de **alguna**
  contracción del video en ≤ 5 % de los casos;
- por video: se corre cada contracción al azar (±5 s), se vuelve a buscar el mejor reloj (±10 % del período,
  cualquier fase) y se cuenta cuántas alinea. p ≤ 0.01, si no, ninguna del video cuenta a favor.
- Espontáneas: **no aplica**. 491: **no aplica**; los inicios de sus trenes se ubicaron con esta misma señal
  (`trenes_frecuencia/`) y el equipo no sabe cuándo empezaron: usarlos sería circular.

**Floja** = alguna prueba en contra, o menos de 2 a favor.

## Cómo se midió (`correr.py`, ~90 s por video, de a uno)
`motion_check` se corrió con `--output-dir motion_check/<video>/`. El fondo se midió leyendo el video entero en orden.
Archivos: `contracciones.csv` (una fila por contracción, con todas las cifras), `zonas_fondo.csv` (validación de cada
zona), `videos.csv`, `sacudidas.csv`, `por_fotograma/`, `motion_check/`, `salida.txt`.

## Resultados

| video | contracciones | 3 a favor | 2 a favor | 1 a favor | 0 |
|---|---|---|---|---|---|
| Video_prueba | 29 | 5 | 23 | 1 | 0 |
| 063 | 6 | 5 | 0 | 1 | 0 |
| 268 | 6 | 6 | 0 | 0 | 0 |
| 466 | 5 | 5 | 0 | 0 | 0 |
| 583 | 6 | 6 | 0 | 0 | 0 |
| 476 | 6 | 6 | 0 | 0 | 0 |
| 491 | 2 | 0 | 2 | 0 | 0 |
| **total** | **60** | **33** | **25** | **2** | **0** |

Las que no tienen reloj (23 espontáneas de Video_prueba, la de 0.31 s de 063 y las 2 de 491) pueden tener 2 como máximo.

**(a) Intensidad: las 60 a favor.** Todas superan a todos los controles (57 a 103 por video), entre 2.0 y 16.0 veces.
El tamaño es 0.75–1.04 veces el de los bordes.

**(b) Fondo: 58 a favor, 0 en contra, 2 no medibles.** De 1 a 6 zonas medibles. La mediana del fondo se mueve como
máximo 0.21 veces la contracción. El fondo se promedia en 3 fotogramas y la contracción se toma en su máximo; comparando
los dos promediados (`bordes_media3_px`), el máximo es 0.30 y ninguna cambia de lado.
- Las zonas sin textura (centro de 063 y 268) **no** se usan: no recuperan un corrimiento conocido.
- La misma cuenta sobre el gel sí ve las contracciones en los 7, también en 268 y 476, donde la correlación de fase
  había fallado.
- **Control real:** en 613 (65–72 s) y en la ráfaga de 583 (70–74 s) el fondo se mueve más que en reposo en varias zonas
  (613: 0.23 px contra 0.03 abajo a la derecha; 583: 1.0 contra 0.08 arriba a la izquierda), pero **no** al compás del
  gel (correlación ≤ 0.27). En 583 estaba anotado "tiembla toda la imagen" (`docs/limites-conocidos.md`): o no es una
  sacudida rígida, o esta medida no la sigue bien. No se sabe cuál. **Que el fondo delataría una sacudida real solo
  está probado con corrimientos simulados**, y esa es la parte más débil de (b).

**(c) Reloj: 33 de 34 estimuladas a favor.** Predichas sin usarlas, caen a ≤ 39 ms (466) y a ≤ 22 ms en los demás. Un
reloj al azar acierta el 1–2 % de las veces. Por video, p ≤ 0.002 en los 6.

**Flojas (3 de 60):**

| contracción | por qué | qué más se sabe |
|---|---|---|
| **063, 0.31 s** (0.37 px) | solo intensidad (2.0 × el mayor control). Fondo no medible a ese tamaño, sin reloj, y su reposo se estima con lo de **después** | MuscleMotion la ve, sexto pico de 35 (medición 8); mueve los tres tercios de la zona parecido (medición 14) |
| **Video_prueba, 16.30 s** (1.05 px) | solo intensidad (2.2 × el mayor control). Fondo no medible, sin reloj | mueve los tres tercios de la zona (medición 14) |
| **Video_prueba, 14.94 s** (7.0 px) | reloj en contra: hay tantas espontáneas cerca que un reloj al azar acierta el 10 % (límite: 5 %) | el error es de 0.7 ms y mide como las otras estimuladas (6.7–7.0 px). Es floja por el criterio, no por la medida |

**Las 8 que la persona no vio (medición 4):** las 5 estimuladas de 063 tienen 3 a favor; las 2 de 491, las 2 posibles; la
de 0.31 s de 063, una.

**491 y sus trenes.** Sus contracciones empiezan donde se ubicaron los trenes, pero se ubicaron con esta misma señal: no
suma como prueba. En esta tabla miden ~0.6 px y no ~1.0 porque la subida es lenta y el reposo [−1.0, −0.3] s ya la incluye.

## Conclusión (3 líneas)
1. **58 de 60 contracciones tienen al menos dos pruebas a favor y ninguna tiene cero.** Se mueve el gel y no toda la imagen.
2. **Con poco respaldo quedan dos:** la de 0.31 s de 063 y la de 16.30 s de Video_prueba. No hay prueba en contra, falta
   evidencia. De 063, lo firme son 5; el 6 depende de una contracción con un solo respaldo.
3. **No sugiere cambiar el método.** Ningún número informado cambia.

## Límites
- **(a) no es del todo independiente:** usa los mismos píxeles que los bordes. Dice que la imagen se movió, no por qué.
- **(b)** descarta una sacudida de **toda** la imagen, no un movimiento del gel empujado desde afuera. El corrimiento
  simulado mueve también el ruido y las motas de la cámara, que en una sacudida real quedarían quietos: la recuperación
  real puede ser menor.
- **(c)** prueba que siguen el ritmo del estimulador, no que sean del músculo: un artefacto eléctrico o mecánico del
  propio estimulador tendría el mismo ritmo.
- **Nada de esto prueba el origen biológico**, ni dice si el programa se **pierde** contracciones.
- Las cruzadas con las mediciones 8 y 14 no estaban en los criterios y no cuentan para la tabla.
