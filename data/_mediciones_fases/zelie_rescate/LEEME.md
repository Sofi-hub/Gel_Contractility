# Zelie: ¿cuántos videos se rescatan con el giro correcto y la imagen invertida? (2026-11-15, SOLO MEDICIÓN)

No se tocó el programa (`src/`, `scripts/`, `main.py`, `tests/`, referencias). Antecedentes:
`zelie_17/LEEME.md`, `avisos_revision/LEEME.md`, `docs/revision-general-2026-11.md` (paso 9).

## Conclusión (en simple)

1. **Solo girar bien no rescata nada** (0 de 13): sin girar, el programa sigue el fondo oscuro del pocillo, no el gel.
2. **Invertir la imagen y medir por bordes tampoco** (0 de 13 con la zona aceptada): encuentra el gel, pero el
   borde es demasiado suave (nitidez 0.5–2.5; validados 18–51) y hasta da un conteo "confiable" falso (004).
3. **Invertir + `--metodo textura` sí ubica el gel solo, en los 13**, y da lo mismo que la franja puesta a mano:
   **4 de 13 con conteo confiable y real** (002, 005, 007, 014). Los otros 9 no fallan por la imagen: laten sin
   parar (5), tienen una contracción pegada al inicio (2) o no se ve nada (2).
4. Programarlo sería chico y de poco riesgo para los 20 validados **si es una opción que se pide a mano**
   (como `--metodo textura`); una detección automática de "gel oscuro" sí toca el camino de todos. Aun así
   rescata 4 de 13, con amplitudes chicas (0.7–2.3 px) y dos avisos en cada uno.
5. **Rinde más pedir otro protocolo**: gel claro sobre fondo oscuro, ≥ 60 s y reposo al principio. Eso arregla
   también lo que ninguna variante arregla (videos cortos, evento al inicio). La opción invertida sirve solo
   para no perder los videos ya grabados.

## Qué se corrió

`rescate.py` corre el `main.py` y el reporte de siempre (`--base-tiempo pts`, **sin** `--frecuencia-estimulo`).
`correr_main.py` es el envoltorio de la variante invertida: invierte cada fotograma (255 − valor) al leerlo,
sin tocar el programa. Tabla completa: `tabla_rescate.csv` (65 corridas, ninguna falló).

| variante | qué es |
|---|---|
| A | como está (`--rotar auto`) |
| B | giro correcto: `--rotar 0` |
| C | `--rotar 0` + imagen invertida, por bordes |
| D | `--rotar 0` + `--metodo textura` |
| E (extra) | `--rotar 0` + imagen invertida + `--metodo textura` |

**Giro correcto = 0 en los 17**: el gel está horizontal en todos (`fotogramas/primer_fotograma_17.jpg`).
**Fuera de la cuenta, por durar menos de 20 s: 008 (12.6 s), 010 (9.6 s), 012 (17.0 s), 016 (15.9 s).** No se corrieron.

"¿La franja es el gel?" = solape entre las filas que midió el programa y las filas del gel de
`zelie_17/centroide.csv` (1 = iguales). "Coincide" = los eventos caen donde los da el centroide (`zelie_17` §4)
y la textura con la franja a mano (§7).

## Por variante (13 videos)

| variante | ¿la franja es el gel? (solape) | zona aceptada (bordes) | nitidez | contraste de la franja | ruido de `center_px` (px) | "conteo confiable" | de esos, reales |
|---|---|---|---|---|---|---|---|
| A | no: gira el video; 100 % de los fotogramas sin borde | 0 de 13 | 0–1 | — | — | 0 | **0** |
| B | no en los 13 (solape 0.00: mide el fondo del pocillo) | 0 de 13 | 0 | 0.09–0.13 | 0.14–38 (no es del gel) | 0 | **0** |
| C | sí en 10 (0.80–0.95); no en 005, 009, 011 | 0 de 13 | 0.5–2.5 | 0.16–0.21 | 0.28–0.97 | 2 (004, 014) | 1 (014), **con la zona NO aceptada**; 004 es falso |
| D | no en los 13 (0.02–0.05) | (no aplica) | — | 0.07–0.13 | 0.04–0.62 | 2 (002, 007) | por casualidad (ver abajo) |
| **E** | **sí en los 13 (0.90–0.99)** | (no aplica) | — | 0.18–0.23 | **0.023–0.51** (0.009–0.22 % del grosor) | 5 (002, 005, 006, 007, 014) | **4** (006 es el salto de 12 s, no un latido) |

Notas:
- **C.** Al invertir, la zona pasa a seguir al gel, pero la variación de grosor en la zona da 12–4071 % (se
  admite 6 %) y en 9 de 13 el 67–100 % de los fotogramas queda "sin borde o dudoso". El ruido (sin contar 005,
  donde no sigue al gel: 248 px) es ~10 veces el de la textura. En **004** sale "5 eventos, confiable" con tres eventos en 0.2 s (48.75, 48.92, 48.96 s) y 100 % de
  fotogramas dudosos: **falso**. En 014 los 2 eventos coinciden (12.5 y 23.1 s; 4.7 px).
- **D.** La textura sin invertir elige el fondo del pocillo (o, en 006 y 007, lo de arriba). En 002 y 007 da los
  mismos instantes que E porque el margen de la franja toca un borde del gel, pero con otra amplitud (002: 0.37
  contra 0.70 px; 007: 1.23 contra 0.86 px): no es una medida del gel.
- **E.** La inversión no cambia la medición por textura (es un corrimiento); lo único que cambia es que la
  función que ubica la franja, que busca una franja clara, ahora encuentra el gel. Resultados iguales a los de
  la franja a mano (§7 de `zelie_17`) en 005, 006, 007, 009, 011, 013, 017.
- El **aviso de gel oscuro sigue saltando** en C y E (contraste 0.16–0.23 < 0.30): la imagen invertida tiene el
  gel claro, pero con muy poco contraste.

## Tabla final (por video)

Cada celda: resultado del reporte. "NO REP." = conteo no reportable. Entre paréntesis, eventos (s).

| video | dur. (s) | A | B | C (invertida, bordes) | D (textura) | E (invertida + textura) | mejor | causa si ninguna sirve |
|---|---|---|---|---|---|---|---|---|
| 001 | 40.0 | NO REP. | NO REP. (90 falsos) | NO REP., 0 | NO REP., 0 | NO REP., 0 candidatos | — | sin contracción visible (coherente con el centroide) |
| 002 | 53.1 | NO REP. | NO REP. (126 falsos) | NO REP., 0 | "4" (franja ≠ gel) | **4 confiable** (25.6, 36.5, 47.7, 52.7); 0.70 px = 0.28 % | **E** | — (**nuevo**: se creía sin contracción; ver abajo) |
| 003 | 33.3 | NO REP. | NO REP. | NO REP., 0 | NO REP., 0 | NO REP., 0 candidatos | — | sin contracción visible |
| 004 | 65.0 | NO REP. | NO REP. | "5 confiable" **falso** | NO REP. | NO REP., 0 | — | latido continuo chico (~1 Hz, 0.2 px) |
| 005 | 38.8 | NO REP. | NO REP. | NO REP. (franja ≠ gel) | NO REP. (2; depende de la ventana) | **2 confiable** (20.9, 32.0); 1.69 px = 0.65 % | **E** | — |
| 006 | 41.8 | NO REP. | NO REP. | NO REP. (9) | NO REP. | "1 confiable" (12.2) **engañoso** | — | latido continuo (~1 Hz, 0.3 px); cuenta el salto de 12 s |
| 007 | 32.9 | NO REP. | NO REP. | NO REP. (17) | "3" (franja ≠ gel) | **3 confiable** (13.3, 24.3, 27.9); 0.86 px = 0.36 % | **E** | — (el 3.º, de 0.38 px, a revisar) |
| 009 | 49.6 | NO REP. | NO REP. (88 falsos) | NO REP. (sin borde) | NO REP. | NO REP. (ruido 0.51 px) | — | latido continuo (~1 Hz, 2.8 px): cuenta como ruido |
| 011 | 28.1 | NO REP. | NO REP. | NO REP. (sin borde) | NO REP. (3) | NO REP. (10.9, 22.0; 6.8 px; depende de la ventana) | E mide, no cuenta | el video empieza en medio de una contracción |
| 013 | 29.9 | NO REP. | NO REP. | NO REP., 0 | NO REP. (4) | NO REP., 0 | — | latido continuo (~1 Hz desde 12 s) |
| 014 | 33.0 | NO REP. | NO REP. | 2 "confiable" (12.5, 23.1; 4.7 px), zona NO aceptada | NO REP. (14) | **2 confiable** (12.6, 23.6); 2.33 px = 0.84 % (**amplitud recortada**) | **E** | — |
| 015 | 48.1 | NO REP. | NO REP. | NO REP. (1) | NO REP. (21) | NO REP. (5 picos sueltos) | — | latido continuo (~1 Hz desde 13 s) |
| 017 | 33.8 | NO REP. | NO REP. | NO REP. (2) | NO REP. (10) | NO REP. (2.7, 13.5, 24.6; 4.2 px; sin meseta) | E mide, no cuenta | contracción a 2.7 s del inicio |
| **rescatados** | | **0** | **0** | **0** (1 coincide, zona no aceptada; 1 falso) | **0** | **4 de 13** | | |

Fuera de la cuenta: 008, 010, 012, 016 (menos de 20 s).

Por qué fallan los 9 que no se rescatan con E: latido continuo 5 (004, 006, 009, 013, 015), contracción pegada
al inicio 2 (011, 017), sin contracción visible 2 (001, 003). **Ninguno por contraste**: con E el gel se
encuentra en los 13.

## Tres cosas a tener en cuenta sobre los 4 rescatados

1. **002 es nuevo.** Tres contracciones de 0.7 px (30 × ruido) cada ~11 s (25.6, 36.5, 47.7 s), igual que 005,
   007, 011, 014 y 017; no es un control sin contracción. El 4.º evento (52.7 s, 0.22 px, pegado al final) es
   dudoso. Figura: `corridas/E_rotar0_invertida_textura/Video_002/09_contracciones_Video_002.png`.
2. **La amplitud de 014 no se puede citar**: 2.3 px acá, 3.7 px con la franja a mano (§7), 4.7 px por bordes
   invertidos, ~4 px por centroide. En la figura 09 el evento se ve cortado: la ventana de la deriva quedó en 2 s
   para contracciones de ~1 s (es el E5 de la revisión general, pendiente). Los instantes sí coinciden.
3. **Todos llevan avisos**: 002 y 007 "respuesta chica para textura" (< 1.5 px: la amplitud puede variar
   15–20 %); 005 y 014 "muy pocos eventos" (2). Las amplitudes van de 0.28 a 0.84 % del grosor.

## Si se programara (IMPLEMENTADO el 2026-11-26 como `main.py --gel-oscuro`; Zelie 005 da lo mismo que E)

- **Qué:** una opción explícita (por ejemplo `--gel-oscuro`) que invierta la imagen, usable solo con
  `--metodo textura`. Por bordes no sirve (variante C).
- **Riesgo para los 20 validados:** ninguno si es una opción a mano y por defecto apagada (el camino de siempre
  no cambia; la regresión tiene que dar idéntico). **Sí hay riesgo** si se hace automática (decidir sola "gel
  oscuro" con el percentil 25 ≥ 110): los dos grupos están muy separados, pero no hay videos en el medio.
- **Lo que no arregla:** el "1 confiable" engañoso de 006, el latido continuo, los eventos al inicio, la ventana
  de 014, y el giro (habría que seguir pasando `--rotar 0`).

## Archivos

`rescate.py` (corre y arma la tabla), `correr_main.py` (envoltorio que invierte), `tabla_rescate.csv`,
`figuras/Video_0xx.png` (primer fotograma de cada video con la franja que midió cada variante, en naranja, y las
filas del gel, en celeste: rescatados y no rescatados), `fotogramas/primer_fotograma_17.jpg`,
`corridas/<variante>/Video_0xx/` (consolas de las 65 corridas; figuras 00 y 09 de C y E). Los Excel no se
guardaron: se regeneran con `rescate.py` (tarda: son 65 corridas).
