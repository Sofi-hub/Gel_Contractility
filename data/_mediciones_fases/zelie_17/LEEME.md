# Zelie: 17 videos nuevos, corridos y diagnóstico de calidad (2026-11-11)

Videos: `data/raw_videos/Zelie-20261111T184700Z-1-001/Zelie/Video_001..017.mp4` (fuera de git, como todo
`data/raw_videos/`). Corridos **sin `--frecuencia-estimulo`** (no se sabe si hubo estimulación). No se tocó
código ni resultados existentes. Resultados en `data/processed_data/Zelie_Video_0xx/` (prefijo `Zelie_`) y la
tabla `data/processed_data/resumen_carpeta_20261111_1732.xlsx`.

## Conclusión (en simple)

1. **Ninguno de los 17 se puede medir hoy con el programa**: 0 conteos reportables, la ROI no cumple en ninguno.
2. **No es que no haya contracciones**: con una medida aparte, la franja se mueve claramente en ~10 de los 17
   (en 009, 013 y 015 hay latidos regulares de ~1 Hz y 2–3 px; en 011, 014 y 017, contracciones largas cada ~11 s).
3. La causa es una sola y es de la imagen: **el gel es más oscuro que el fondo** (en los videos de Tecnun es al
   revés) y el borde es ~13 veces más suave. El programa busca un gel claro con borde nítido y no lo encuentra.
4. Además la regla automática de orientación **los gira por error** (el gel está horizontal); hay que correrlos
   con `--rotar 0`. Aun así fallan, por el punto 3.
5. Para usarlos hace falta o grabar como Tecnun (gel claro sobre fondo oscuro, borde nítido) o un cambio en el
   programa (sección Ideas, sin implementar).

## 1. Antes de correr (`previo.py` → `previo.csv`, `previo.txt`)

Todos 1920×1080, gel **horizontal** (mirado a ojo, `ejemplos/`). fps real: captura a ~30 fps pero con
timestamps **irregulares** (dt de 26 a 36 ms, desvío 9–43 ms; los de OK 11–23 ms). "Perdidos" = huecos > 50 ms
convertidos a fotogramas de 33.3 ms (con dt tan irregular es una cota gruesa). Contraste = (p95 − p5)/p50 del
perfil vertical; nitidez = salto máximo en 1 px / salto total.

| video | fotogramas | fps decl. | dur. (s) | perdidos % | hueco máx (s) | cociente orient. (regla) | contraste | nitidez | ruido imagen (gris) |
|---|---|---|---|---|---|---|---|---|---|
| 001 | 1166 | 29.17 | 40.0 | 8.7 | 0.51 | 0.96 → gira (dudosa) | 0.20 | 0.029 | 0.09 |
| 002 | 1573 | 29.61 | 53.1 | 7.3 | 0.54 | 0.92 → gira (dudosa) | 0.20 | 0.026 | 0.05 |
| 003 | 986 | 29.55 | 33.3 | 7.9 | 0.48 | 0.91 → gira (dudosa) | 0.19 | 0.027 | 0.06 |
| 004 | 1923 | 29.56 | 65.0 | 7.5 | 0.52 | 0.62 → gira (dudosa) | 0.28 | 0.016 | 0.08 |
| 005 | 1161 | 29.87 | 38.8 | 6.9 | 0.09 | 0.63 → gira (dudosa) | 0.28 | 0.015 | 0.09 |
| 006 | 1177 | 28.17 | 41.8 | 9.5 | 0.56 | 0.93 → gira (dudosa) | 0.22 | 0.008 | 0.14 |
| 007 | 932 | 28.30 | 32.9 | 7.0 | 0.08 | 0.91 → gira (dudosa) | 0.22 | 0.009 | 0.09 |
| 008 | 361 | 28.59 | 12.6 | 10.4 | 0.43 | 0.51 → gira (dudosa) | 0.32 | 0.017 | 0.04 |
| 009 | 1449 | 29.19 | 49.6 | 9.1 | 0.54 | 0.50 → gira | 0.32 | 0.017 | 0.10 |
| 010 | 260 | 27.10 | 9.6 | 11.0 | 0.55 | 0.49 → gira | 0.32 | 0.018 | 0.07 |
| 011 | 842 | 29.99 | 28.1 | 6.1 | 0.09 | 0.47 → gira | 0.32 | 0.018 | 0.05 |
| 012 | 477 | 27.94 | 17.0 | 11.5 | 0.45 | 0.73 → gira (dudosa) | 0.23 | 0.010 | 0.13 |
| 013 | 835 | 27.92 | 29.9 | 11.6 | 0.47 | 0.72 → gira (dudosa) | 0.23 | 0.009 | 0.49 |
| 014 | 907 | 27.47 | 33.0 | 12.7 | 0.55 | 0.69 → gira (dudosa) | 0.23 | 0.010 | 0.13 |
| 015 | 1389 | 28.88 | 48.1 | 8.9 | 0.52 | 0.56 → gira (dudosa) | 0.23 | 0.010 | 0.06 |
| 016 | 427 | 26.89 | 15.9 | 11.2 | 0.90 | 0.56 → gira (dudosa) | 0.23 | 0.011 | 0.09 |
| 017 | 943 | 27.90 | 33.8 | 9.6 | 0.53 | 0.54 → gira (dudosa) | 0.23 | 0.010 | 0.14 |
| **OK (6)** | 1846–2283 | 28.97–29.87 | 62–77 | 1.4–4.6 | 0.38–0.46 | 3.0–5.5, horizontal | **1.1–3.8** | **0.03–0.12** | 0.09–1.37 |

Lo que sale de acá: (a) el ruido de imagen **no** es peor que en OK; (b) el contraste es **5–20 veces menor** y
el borde más suave; (c) la orientación cae en la zona "dudosa" o por debajo de 0.5 y la regla gira mal los 17;
(d) pierden 6–13 % de fotogramas (OK: 1.4–4.6 %) y son más cortos (10–65 s).

Perfil vertical (columnas 800–1100, fotograma 300): **Zelie: fondo ≈ 160, gel ≈ 140, halo claro ≈ 172 en el
borde; gradiente máximo 3.4–3.8 grises/px. OK 063: fondo ≈ 40, gel ≈ 150, gradiente 51.** El gel de Zelie es
oscuro sobre fondo claro (contraste invertido) y ~13× menos nítido. Ejemplos en `ejemplos/` (fotograma entero y
zoom del borde, 009, 001 y 063 de referencia).

## 2. Corrida con los defaults (`procesar_carpeta.py`, `--base-tiempo pts`)

Guardada en `corrida_defaults/` (solo consola, perfil de ROI y la tabla). **17/17: gira el video 90° por error,
ROI NO CUMPLE (variación 111–1795 %), 16 con 0 eventos y "sin meseta"; 016: 2 eventos, depende de la ventana.**
Ningún error de ejecución.

## 3. Corrida con `--rotar 0` (la vigente, en `processed_data/Zelie_*`)

`correr_rotar0.py` (paso 1, el mismo comando que la ventana + `--rotar 0`) y después
`procesar_carpeta.py --pasos "2 4"`. Tabla: `resumen_carpeta_20261111_1732.xlsx`.

En los 17: **ROI NO CUMPLE**, la zona elegida es casi todo el ancho (0–1920; variación del grosor 24–26875 %),
**nitidez del borde 0** (validados: 18–51), ventana pasa sola a ±30. Lo que el programa sigue no es el borde del
gel sino otros gradientes (el fondo oscuro del pocillo abajo, el halo), así que el "ruido" y los "eventos" de esta
corrida **no miden el gel** y no se deben citar.

## 4. Tabla de los 17

"Señal" sale de `centroide.py` (aparte del programa: centroide de la franja oscura por fotograma, columnas
700–1200; gráficos en `centroide/`, montaje en `centroide/montaje_0.png` y `_1.png`). Es una medida gruesa por
intensidad: dice **si** hay movimiento, no lo mide con la calidad del programa. `signal_check` sobre las series del
programa (`signal_check/`) no sirve acá porque la serie no sigue al gel.

| video | calidad de imagen | ROI | ruido programa (px) | conteo | eventos (programa) | señal por centroide | amplitud aprox. (centroide) | causa si falla |
|---|---|---|---|---|---|---|---|---|
| 001 | gel oscuro, contraste 0.20 | no cumple | 0.61 | NO REP. (sin meseta) | 90 | sin patrón claro, ±0.5 px | — | borde poco nítido + sin contracción visible |
| 002 | igual | no cumple | 0.65 | NO REP. (sin meseta) | 126 | sin patrón claro, ±0.5 px | — | ídem |
| 003 | igual | no cumple | 0.56 | NO REP. (depende de la ventana) | 59 | irregular, ±0.7 px, dudoso | — | ídem |
| 004 | contraste 0.28 | no cumple | 0.17 | NO REP. (sin meseta) | 0 | 1 evento a 12.6 s + oscilación chica ~1 Hz | 0.9 px; ~0.2 px | borde poco nítido |
| 005 | contraste 0.28 | no cumple | 0.15 | NO REP. (sin meseta) | 0 | 2 eventos largos hacia arriba (21, 32 s) | ~1.5 px | borde poco nítido |
| 006 | contraste 0.22 | no cumple | — (sin borde en todos) | NO REP. (sin meseta) | 0 | latidos ~1 Hz desde 12 s (salto en 12 s) | ~0.6 px | borde poco nítido |
| 007 | contraste 0.22 | no cumple | — (sin borde en todos) | NO REP. (sin meseta) | 0 | 2 eventos largos hacia arriba (13, 24 s) | ~0.9 px | borde poco nítido |
| 008 | contraste 0.32, 12.6 s | no cumple | 2.14 | NO REP. (sin meseta) | 2 | 1–2 eventos al final (12 s) | ~2 px | borde poco nítido + muy corto |
| 009 | contraste 0.32 | no cumple | 10.4 | NO REP. (sin meseta) | 88 | **latidos regulares ~1 Hz todo el video** | **~3–4 px** | borde poco nítido |
| 010 | contraste 0.32, 9.6 s | no cumple | 6.02 | NO REP. (sin meseta) | 13 | nada claro | — | muy corto + sin contracción visible |
| 011 | contraste 0.32 | no cumple | 38.5 | NO REP. (sin meseta) | 14 | 2 eventos largos (~1 s) a 10.5 y 21.5 s | ~6 px | borde poco nítido |
| 012 | contraste 0.23, 17 s | no cumple | 1.71 | NO REP. (sin meseta) | 18 | nada hasta 15 s, deriva al final | — | borde poco nítido + sin contracción visible |
| 013 | contraste 0.23 | no cumple | 2.61 | NO REP. (sin meseta) | 0 | **latidos ~1 Hz desde ~12 s** | ~2 px | borde poco nítido |
| 014 | contraste 0.23 | no cumple | 2.44 | NO REP. (sin meseta) | 0 | 2 eventos largos a 12 y 23 s | ~4 px | borde poco nítido |
| 015 | contraste 0.23 | no cumple | — (sin borde en todos) | NO REP. (sin meseta) | 0 | **latidos ~1 Hz desde ~13 s** | ~3 px | borde poco nítido |
| 016 | contraste 0.23, 15.9 s | no cumple | 0.61 | NO REP. (sin meseta) | 27 | 1 evento largo a 12.5 s | ~4 px | borde poco nítido + corto |
| 017 | contraste 0.23 | no cumple | 0.29 | NO REP. (sin meseta) | 0 | 3 eventos largos a 2.5, 13.5, 24.5 s (cada ~11 s) | ~4 px | borde poco nítido |

No hay sacudidas, franja fuera de cuadro ni problemas de iluminación pareja: **la causa es la misma en los 17**
(contraste invertido y bajo). Grosor del gel ~225–270 px, así que 3 px ≈ 1.2 % del grosor.

**¿Tren?** El programa no encuentra ninguno (la serie no sigue al gel). A ojo en el centroide: 009, 013, 015 (y
006) laten a ~1 Hz, en 013/015/006 desde ~12 s (¿se encendió el estimulador?); 011, 014, 017 (y 005, 007 hacia el
otro lado) tienen eventos separados ~11 s (~0.09 Hz). **Sin confirmar**: preguntar a Zelie qué estimulación usó.

**Posibles controles (sin contracción visible): 001, 002, 010, 012** (003 dudoso). Con la salvedad de que la
medida es gruesa (resolución ~0.2–0.5 px): podrían tener contracciones chicas que no se ven así. 010 y 012 además
son muy cortos.

## 5. Requisitos mínimos de uso (de estos datos)

1. **Gel claro sobre fondo oscuro**, como en los videos de Tecnun (contraste invertido = el programa no encuentra la franja).
2. **Contraste de la franja (p95−p5)/p50 del perfil vertical ≥ ~1** (OK: 1.1–3.8; Zelie: 0.19–0.32, todos fallan).
   Equivalente: **salto del borde ≥ ~30 grises por px** (OK 063: 51; Zelie: 3–4).
3. **Gel horizontal en la imagen, con cociente de orientación > 2** (OK: 3.0–5.5); si no, correr con `--rotar 0` o `90`.
4. **Al menos ~30 s de video** y con reposo entre contracciones (008, 010, 012, 016 duran 10–17 s).
5. **Fotogramas perdidos < ~5 %** (OK: 1.4–4.6 %; Zelie 6–13 %). No es lo que los hace fallar hoy, pero
   con la base de tiempo por PTS se tolera; conviene revisarlo con la cámara.
6. El ruido de imagen de Zelie (0.04–0.49 grises) es tan bajo como el de OK: **no hace falta mejor cámara, hace
   falta otra iluminación** (o el cambio de la Idea A).

## 6. Ideas (NO implementadas, sin proponer cambios todavía)

- **A. Aceptar gel oscuro sobre fondo claro** (ROI y borde que busquen la franja por contraste en cualquier
  sentido, y que ignoren el fondo oscuro del pocillo abajo). Rescataría potencialmente los ~10–13 con señal
  (004–009, 011, 013–017), **sin medir**. Prueba rápida: invertir la imagen (`255 − gris`) y correr igual **no
  alcanza** (0 de 3: 001, 004, 009; ROI sigue sin cumplir, nitidez 0–2): el halo claro y el fondo oscuro de abajo
  confunden al seguidor. Hace falta un cambio de verdad, no solo invertir.
- **B. `--metodo textura`**: probado en 001, 004, 009 con `--rotar 0`: **0 de 3**; ubica la franja en las filas
  583–1080 (el fondo oscuro del pocillo), no en el gel (~350–650).
- **C. Regla de orientación**: los 17 caen < 1 por el viñeteo del fondo claro; con `--rotar 0` se arregla a mano.
  Rescataría 0 por sí sola (todos fallan igual por A), pero evita el error en todos.
- La medida por centroide (`centroide.py`) muestra que la señal existe; es candidata a "segundo método" para este
  tipo de video, a discutir.

## Archivos

`previo.py/.csv/.txt` (paso 1), `corrida_defaults/` (paso 2, con defaults), `correr_rotar0.py` (paso 3),
`signal_check/` (paso 4; no aplica, ver arriba), `centroide.py/.csv/.txt` + `centroide/` (señal aparte),
`ejemplos/` (fotogramas). motion_check no se corrió: usa la misma ROI automática, que no encuentra el gel.
Las pruebas de las Ideas A y B se hicieron en el scratchpad y no se guardaron (los números están arriba).

## 7. Medición: `--metodo textura` con la franja fijada a mano (2026-11-15, sin implementar)

Pregunta: ¿la textura falla en Zelie solo porque ubica mal la franja (Idea B)? `textura_franja_fija.py`
reemplaza, **solo dentro del script**, la función que ubica la franja por las filas del gel de `centroide.csv`, y
corre el `main.py` y el reporte de siempre (`--rotar 0`, sin `--frecuencia-estimulo`). No se tocó el programa.
Salidas (consola y figuras; los Excel no se guardaron, se regeneran con el script) en `textura_franja_fija/`.

| video | ruido (px) | resultado del reporte | eventos (s) | amplitud (px) | centroide (sección 4) | lectura |
|---|---|---|---|---|---|---|
| 001 | 0.049 | NO REP. (sin meseta), 0 candidatos | — | — | sin patrón | coherente: sin contracción visible |
| 004 | 0.069 | NO REP. (sin meseta) | — | — | 1 evento + ~1 Hz de 0.2 px | latido continuo chico |
| 005 | 0.039 | **2, conteo confiable** | 20.9, 32.0 | 1.66 | 2 eventos (21, 32 s), ~1.5 | **coincide** |
| 006 | 0.068 | 1, "confiable" | 12.2 | 1.08 | salto en 12 s + ~1 Hz de 0.6 px | **engañoso**: cuenta el salto, no los latidos |
| 007 | 0.027 | **3, conteo confiable** | 13.3, 24.3, 27.9 | 0.81 | 2 eventos (13, 24 s) + pico en 28 s | coincide; el 3.º a revisar |
| 009 | 0.573 | NO REP. (sin meseta) | — | (~3 en la figura) | ~1 Hz, 3–4 px | la serie es limpia; el latido continuo cuenta como ruido |
| 011 | 0.053 | NO REP. (depende de la ventana: 3/2/2) | 10.9, 21.8 | 6.50 | 2 eventos (10.5, 21.5 s), ~6 | mide igual; el video **empieza en medio de una contracción** |
| 013 | 0.176 | NO REP. (sin meseta) | — | — | ~1 Hz desde 12 s, ~2 | latido continuo |
| 014 | 0.041 | **2, conteo confiable** | 12.6, 23.5 | 3.69 | 2 eventos (12, 23 s), ~4 | **coincide** |
| 015 | 0.225 | 1, "confiable" | 33.8 | 3.46 | ~1 Hz desde 13 s, ~3 | **falso**: un pico de 1 fotograma; latidos de ~1 px (centroide: ~3) |
| 017 | 0.070 | NO REP. (depende de la ventana: –/3/3) | 2.7, 13.5, 24.6 | 4.19 | 3 eventos (2.5, 13.5, 24.5 s), ~4 | mide igual; primer evento a 2.7 s del inicio |

Variante `bordes_dentro` (margen 70 px, los bordes dentro de la zona comparada; solo 001, 009, 011): **peor**. 009
da un recorrido de 116 px (la correlación salta); 011 queda igual. No conviene agrandar el margen.

Qué sale:
1. **La medición funciona** con la franja bien ubicada: en los 5 videos de eventos largos (005, 007, 011, 014,
   017) tiempos y amplitudes coinciden con el centroide, con ruido 0.03–0.07 px. 001 sale sin nada, como debe.
2. **Conteo reportable: 3 de 11** (005, 014, 007). 011 y 017 no, porque tienen un evento pegado al inicio y el
   conteo cambia con la ventana del detrend: es de la grabación (dejar reposo al principio), no de la medición.
3. **Los de latido continuo ~1 Hz (004, 006, 009, 013, 015) no se rescatan así**: es el límite ya conocido
   ("contracciones separadas por reposo"; 068, 304). Peor: 006 y 015 salen "conteo confiable" con 1 evento que
   no es un latido. En 015 además la textura da ~1 px donde el centroide da ~3 (sin explicar).
4. Sin medir: 008 y 016 (cortos), 002, 003, 010, 012 (sin contracción visible).

## 8. Medición: respuesta forzada a 1 Hz en los que laten sin parar (2026-11-15, sin implementar)

Pregunta: ¿la respuesta forzada que ya existe (`src/forzada.py`) rescata 004, 006, 009, 013 y 015? Script:
`forzada_1hz.py` (serie por textura con la franja fijada, §7; tabla `forzada_1hz.csv`; series en
`forzada_1hz_series.npz`). Controles: 001 (sin contracción visible) y 005, 014 (contracciones cada ~11 s).
**No se sabe si Zelie estimuló a 1 Hz**: la frecuencia se midió (pico del espectro), no se supuso.

| video | tramo (s) | frecuencia medida (Hz) | forzada tal cual: p | pulsos que "responden" | amplitud por ciclo (px), mediana e IQR | % del grosor |
|---|---|---|---|---|---|---|
| 009 | 0–50 | 1.000 | 0.34 | 3/41 | 2.79 (2.66–2.87) | 1.19 |
| 015 | 14–48 | 1.005 | 1.0 | 1/26 | 1.00 (0.75–1.16) | 0.44 |
| 013 | 12–30 | 1.003 | 1.0 | 1/9 | 0.80 (0.75–0.83) | 0.30 |
| 006 | 13–42 | 1.003 | 1.0 | 2/20 | 0.33 (0.30–0.39) | 0.14 |
| 004 | 14–65 | 1.001 | 1.0 | 3/42 | 0.17 (0.09–0.32) | 0.07 |
| 001 (control) | 0–40 | 1.002 | 1.0 | 2/31 | 0.12 (0.05–0.18) | 0.05 |
| 005 (control) | 0–39 | sin componente de 1 Hz (0.02 px) | 0.76 | 2/30 | — | — |
| 014 (control) | 0–33 | sin componente de 1 Hz (0.02 px) | 0.66 | 1/24 | — | — |

"Amplitud por ciclo" = máximo − mediana de cada segundo de la serie sin deriva (medida simple, aparte del programa).

Qué sale:
1. **La respuesta forzada, como está, NO sirve a 1 Hz**: dice "no hay respuesta" hasta en 009, donde los latidos
   miden 73 veces el ruido. Está hecha para 0.1 Hz: sus controles son instantes 2–8 s después de cada pulso (a
   1 Hz caen sobre otros pulsos), quita la deriva con 2 s y empieza a los 8 s. Haría falta una versión para
   frecuencias altas, con otros controles: es un desarrollo nuevo, no un ajuste.
2. **Los cinco laten a 1.000–1.005 Hz.** Tanta exactitud, en cinco videos, apunta a un estimulador a 1 Hz y no a
   latidos espontáneos. Sin confirmar (pregunta 1 a Zelie). El período sigue al reloj, no al número de fotograma
   (004, 006, 013), y 005 y 014 no tienen nada a 1 Hz: no es un artefacto de la cámara ni de la compresión.
3. **Con la frecuencia conocida, una medida simple por ciclo da la amplitud**: 009 2.79 px con IQR 2.66–2.87 (muy
   pareja). Es candidata si Zelie confirma 1 Hz; sin validar (no hay sintético ni control de falsos).
4. **001 no es un control limpio**: tiene un componente de 1.002 Hz de ~0.12 px que 005 y 014 no tienen. Puede
   ser una respuesta muy chica a un estímulo de 1 Hz. Lo mismo puede valer para 002 y 003 (sin medir).
5. **Amplitud dudosa en 013 y 015**: la textura da ~1.2–1.3 px pico a pico y el centroide ~2–3 px. En 009 coinciden
   (3.1 px). Sin explicar; hasta entenderlo, la amplitud de esos dos no se puede citar.

## 9. Protocolo informado por Zelie y decisión (2026-12-13)

Lo que llegó (dos mensajes, sin más detalle): **"40 V, 10 ms"** y **"10 Hz y 15 Hz fueron las
estimulaciones"**. Se anota tal cual, sin interpretarlo.

- **No coincide con lo medido:** cinco videos (004, 006, 009, 013, 015) laten a **1.000–1.005 Hz** (§8), con
  una serie limpia (009: 3–4 px, ~73 × ruido). La medida no está en duda; lo que no se sabe es cómo se
  relaciona con el mensaje (¿10/15 Hz dentro de trenes que se repiten a 1 Hz? ¿otros videos? ¿confusión con
  los 10 ms del pulso?).
- **Aunque fuera 10–15 Hz continuo, la cámara no lo resuelve:** a ~30 fps hay 3 fotogramas por período a
  10 Hz y 2 a 15 Hz (15 Hz es el límite de Nyquist). No se pueden separar pulsos ni medir la respuesta por pulso.
- **Decisión de Franco:** los videos de Zelie quedan como **ejemplo real de lo que no cumple los requisitos de
  uso** (`docs/requisitos-de-uso.md`): gel oscuro con borde poco nítido, latido continuo sin reposo, videos
  cortos o que empiezan en una contracción, fotogramas perdidos 6–13 %, estímulo por encima de lo que resuelve
  la cámara. **No se adapta el método a ellos.** La respuesta forzada a 1 Hz (§8) y la ubicación de la franja
  en textura (§7) pasan a "en espera" en `docs/pendientes.md`. `--gel-oscuro` se mantiene como está.
