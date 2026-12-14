# Requisitos de uso

Decidido por Franco el 2026-11-26 (antes era un borrador del 2026-11-15 con 5 puntos abiertos). Dos partes:

- **Parte 1, guía para quien graba:** una página, para tener al lado del microscopio.
- **Parte 2, requisitos técnicos:** cada requisito con su número, por qué, de dónde sale y cuán firme es.

Los requisitos se aplican al grabar; el programa no rechaza un video que no los cumpla, pero avisa y,
cuando no se puede medir, lo dice en el resultado.

---

# Parte 1. Guía para quien graba

## Imprescindible

1. **Que el gel cruce la imagen de lado a lado, derecho (horizontal o vertical) y sin quedar cortado.**
   El programa mide en un tramo recto del gel; si está en diagonal o cortado, no encuentra dónde medir. (B3, B4)
2. **Foco, zoom y encuadre fijos durante todo el video.** Cada video se compara consigo mismo: si cambia la
   imagen a mitad de camino, la comparación se pierde. (B6)
3. **Buena luz y contraste: el borde del gel tiene que verse nítido, no borroso.** El programa ubica el gel
   por su borde. (B2)
4. **No tocar el montaje ni la mesa mientras se graba, y que nada cerca vibre.** Una sacudida mueve el gel
   igual que una contracción y se confunde con ella. Si pasa, repetir el video. (A6)
5. **Grabar 60 s, con los primeros 10 s sin estimular.** Los primeros segundos con el gel quieto le dicen
   al programa cuánto "tiembla" la imagen sola; después hacen falta varios latidos estimulados para
   confirmar que el estímulo funcionó. (A1, A4)
6. **Terminar el video con el gel en reposo, no en medio de una contracción.** Una contracción cortada
   no se puede medir bien. (A2)
7. **Grabar el gel en reposo entre contracciones.** Si late sin parar, el programa no puede separar un
   latido de otro. (A3)
8. **Anotar la estimulación de cada video: frecuencia, voltaje y cuándo arranca.** Con ese dato el
   programa busca la respuesta al estímulo con mucha más sensibilidad. (A5)
9. **Pasar el archivo .mp4 tal como sale de la cámara, sin editarlo, recortarlo ni reexportarlo.** El
   archivo original guarda el momento exacto de cada imagen; al reexportarlo se pierde. (C1)

## Recomendado

10. **Gel claro sobre fondo oscuro.** Es como el programa lo mide mejor. Si el gel se ve oscuro sobre fondo
    claro, se puede medir con una opción especial, pero con menos precisión. (B1)
11. **Que se vea en la imagen algo fijo y con textura (por ejemplo el anclaje).** Sirve para distinguir una
    sacudida de una contracción. (A7)
12. **Si se quiere medir la velocidad de la contracción (tiempo al pico, relajación): 200–300 imágenes por
    segundo.** A la velocidad normal (30) se cuentan los latidos y se mide su tamaño, pero una contracción
    rápida dura apenas 2 imágenes. (C3)

---

# Parte 2. Requisitos técnicos (para el análisis)

Firmeza:
- **MEDIDO**: sale de varios videos, con un número.
- **POCOS CASOS**: sale de 1–3 videos; puede cambiar con videos nuevos.
- **PROTOCOLO**: no lo medimos nosotros; es lo que ya hace el equipo (Cami, 2026-10-14).

Videos de donde salen los números: 11 de Tecnun (6 `OK` + 5 `RARITOS`), 9 de Andrés (por textura) y 17
de Zelie.

## Requisitos

### A. Protocolo de grabación

| # | Requisito | Por qué | Evidencia | Firmeza |
|---|---|---|---|---|
| A1 | **Los primeros 10 s sin estimulación** (basal). **Requisito** (decidido 2026-11-26) | El programa necesita ver el gel quieto para saber cuánto tiembla la medición; además resume la basal en 0–10 s | Zelie 011 empieza en medio de una contracción y 017 tiene una a 2.7 s: los dos miden bien pero el conteo sale NO REPORTABLE (cambia con la ventana de la deriva). Zelie 005 y 014, con el inicio quieto: conteo confiable | PROTOCOLO + POCOS CASOS |
| A2 | **Que el video termine en reposo** | Un evento a menos de media ventana de la deriva del inicio o del fin tiene mal estimada su línea de base (`junto_al_borde`) | Regla ya programada; 063 (0.31 s) | MEDIDO |
| A3 | **Reposo entre contracciones**: el gel quieto la mayor parte del tiempo | El conteo compara cada pico con el temblor del gel quieto. Si late sin parar, los latidos cuentan como ruido | 068, 304 (actividad continua): NO REPORTABLE. Zelie 009: ruido 0.57 px contra 0.03–0.07 en los que descansan. Zelie 006 y 015: "1 contracción confiable" que no es un latido | MEDIDO |
| A4 | **Duración: mínimo 50 s; recomendado 60 s** (decidido 2026-11-26) | Para confirmar un tren de estímulos hacen falta ≥ 4 latidos estimulados: 10 s basales + 4 pulsos cada 10 s a 0.1 Hz = 50 s. 60 s es como graba Cami y deja margen | Los `OK` duran 62–77 s y tienen 5–6 pulsos. Zelie 008, 010, 012, 016 duran 10–17 s: entra un evento como mucho | MEDIDO (la regla de 4) |
| A5 | **Anotar la estimulación de cada video** (frecuencia, voltaje, cuándo arranca) | Con la frecuencia conocida la búsqueda del tren es más sensible, y la "respuesta forzada" solo funciona si se la conoce | Los 5 de Andrés que no se podían contar responden con la frecuencia dada (0.44–6.0 px) | MEDIDO |
| A6 | **No tocar el montaje durante la grabación**; si pasa, descartar el video | Una sacudida mueve la franja igual que una contracción | 583 (72–74 s), 613, Andrés 10V_3 (sacudida a ~15 s: NO REPORTABLE con respuestas de 6 px) | MEDIDO |

### B. Imagen

| # | Requisito | Por qué | Evidencia | Firmeza |
|---|---|---|---|---|
| B2 | **Borde nítido: salto ≥ ~30 grises por px**; contraste de la franja ≥ ~1 | El borde se ubica por el salto de brillo | `OK`: contraste 1.1–3.8, 063 salta 51 grises/px. Zelie: 0.19–0.32 y 3–4 grises/px. El programa avisa si la nitidez en la zona es < 12 (validados: 18–51) | MEDIDO (dos grupos muy separados; entre 4 y 18 no hay ningún video) |
| B3 | **Gel horizontal o vertical, no en diagonal, y que cruce la imagen** | La orientación se decide sola | `OK`: cociente 3.0–5.5; Zelie 0.47–0.96 y los gira por error (se corrige a mano con `--rotar 0`). El programa avisa si la orientación es dudosa (cociente 0.4–2) | MEDIDO; la regla falla con fondo claro |
| B4 | **Un tramo recto del gel de ≥ 120 px de ancho**, con grosor parejo (variación ≤ 6 %). **Lo controla el programa; se avisa si falla** | Ahí se mide; se usan 40–60 columnas separadas 3 px | Los 11 de Tecnun lo cumplen sin zona manual | MEDIDO (el piso de 40 columnas: POCOS CASOS) |
| B5 | **El borde no se mueve más de ±30 px** durante el video. **Lo controla el programa; se avisa si falla** | Es la ventana máxima de búsqueda (±15, y ±30 automática) | 068 y 341 necesitan ±30; el resto ±15 | MEDIDO |
| B6 | **Mismo aumento, foco y encuadre durante todo el video** | La referencia es el gel en reposo del propio video | No se probó lo contrario | sin medir |
| B7 | **Resolución hasta 1920 px de lado** (4K se mide achicado a la mitad) | Tiempo: 4K completo tarda 16–23 min por video | Andrés: igual resultado con respuestas > 1.5 px | MEDIDO |

### C. Cámara y archivo

| # | Requisito | Por qué | Evidencia | Firmeza |
|---|---|---|---|---|
| C1 | **Video con los tiempos reales de cada fotograma** (`.mp4` tal como sale de la cámara, sin reexportar) | El eje de tiempo sale de ahí, no de "fotograma / fps" | 466: período 9.508 s con fps, 10.006 s con los tiempos. El programa avisa si ≥ 99 % de los intervalos son idénticos (tiempos inventados) | MEDIDO |
| C2 | **30 fps alcanza para contar y para la amplitud** | — | Los 11 de Tecnun | MEDIDO |
| C4 | **Fotogramas perdidos: aviso, no tope** (decidido 2026-11-26). Hasta 5 % está validado; **más de 5 % = no validado**. **Lo controla el programa; se avisa si falla** | Con los tiempos reales el eje no se corre | Tecnun pierde 1.4–4.9 % y la frecuencia da 0.1 Hz. Zelie pierde 6–13 %: no se sabe si molesta (no se pudo medir por otra causa). No se pone tope hasta tener un video medible que pierda más | MEDIDO hasta 5 %; arriba, sin medir |

### D. Tamaño de la respuesta (lo controla el programa; se informa en el resultado)

**Decidido 2026-11-26:** respuesta / ruido **< 10 = no medible**; **10–15 = medible con reserva**;
**≥ 15 = medible sin reservas**. **Desde el 2026-12-13 el programa lo dice** (consola, Excel, informe,
ventana y tabla de carpeta), solo con conteo reportable; con NO REPORTABLE manda eso. "Con reserva" **no
quiere decir que la medición esté mal**: quiere decir que en esa franja todavía no hay videos de prueba que
confirmen la amplitud (ver la tabla de abajo). Medido en `data/_mediciones_fases/veredicto_calidad/`.

`data/_mediciones_fases/requisitos_uso/amplitud_sobre_ruido.csv` (20 videos ya procesados):

| respuesta / ruido | videos | ¿conteo reportable? |
|---|---|---|
| 9.0 | Andrés 40V_2 | no (sin meseta) |
| 9.5 | Andrés 40V_3 | sí, raspando (medido en 4K deja de pasar) |
| 9.7 | 341 | no (trenes de frecuencia, otro tipo de video) |
| 11 | 613 | no (vibración hacia los dos lados) |
| 15.1, 15.2 | 476, 491 | sí (eran 14.7 y 14.9, "con reserva", hasta el arreglo del borde del 2026-12-14: están en el corte) |
| 15 | Andrés 10V_3 | no (sacudida) |
| 20–66 | 10V_1, 466, prueba, 20V_3, 40V_1, 268, 583, 063 | sí, los 8 |

Entre 10 y 15 no hay ningún video limpio, así que la frontera exacta no se conoce (de ahí "con reserva").
Superar 10 es necesario, no suficiente (613 y 10V_3 fallan por vibración, no por tamaño). Con respuestas
de menos de ~1.5 px medidas por textura, la amplitud tiene un margen de 15–20 % (el programa ya lo avisa).

## Ejemplo real de lo que no cumple: los videos de Zelie (2026-12-13)

Los 17 videos de Zelie se usan como ejemplo de lo que hay que evitar (decisión de Franco; detalle en
`data/_mediciones_fases/zelie_17/LEEME.md`, §9). Figuras lado a lado en `data/_mediciones_fases/zelie_17/ejemplos/`
(`ok_063_referencia_gel_claro*` contra `zelie_009_*` y `zelie_001_*`).

| Qué no cumple | Requisito | Cómo se ve en Zelie |
|---|---|---|
| Borde poco nítido, gel oscuro sobre fondo claro | B2, B1 | contraste 0.19–0.32 y 3–4 grises/px (validados: 1.1–3.8 y 18–51) |
| Orientación | B3 | la regla automática los gira por error (hay que pasar `--rotar 0`) |
| Latido continuo, sin reposo | A3 | 004, 006, 009, 013, 015 laten a ~1 Hz sin parar: no hay conteo posible |
| Duración e inicio | A1, A2, A4 | 4 videos de 10–17 s; 011 y 017 empiezan en una contracción |
| Fotogramas perdidos | C4 | 6–13 % (validado hasta 5 %) |
| Estímulo por encima de lo que ve la cámara | C2 | informaron 10 y 15 Hz: a 30 fps son 2–3 fotogramas por pulso |

Resultado: por bordes, 0 de 17 medibles; con `--gel-oscuro --metodo textura`, 4 de 13 con conteo confiable
y amplitudes chicas. Ningún número de Zelie entra en los resultados validados.

## Recomendaciones

| # | Recomendación | Por qué | Evidencia | Firmeza |
|---|---|---|---|---|
| B1 | **Gel claro sobre fondo oscuro.** Recomendación, no requisito (decidido 2026-11-26) | El programa busca una franja clara. Con gel oscuro, la opción `--gel-oscuro` (solo con `--metodo textura`) invierte la imagen y ubica el gel; por bordes no sirve | Zelie (gel oscuro, fondo claro): sin invertir, 0 de 17. Invertida + textura (`zelie_rescate/LEEME.md`): el gel se ubica en **13 de 13** y se rescatan **4 de 13** con conteo confiable (002, 005, 007, 014); los otros 9 fallan por otras causas (latido continuo 5, contracción al inicio 2, sin contracción visible 2). Las amplitudes rescatadas son chicas (0.7–2.3 px) | MEDIDO |
| A7 | **Algo fijo con textura dentro de la imagen** | Es la única forma de distinguir siempre una sacudida de una contracción | En 068, 304 y 341 los anillos del anclaje sirven; sin detector programado (C2 de pendientes) | POCOS CASOS |
| C3 | **Para TTP y RT50: 200–300 fps** (que la subida dure ≥ 5 fotogramas) | A 30 fps una contracción rápida dura 2 fotogramas: solo se puede dar una cota (TTP < 100 ms) | 3 de los 5 primeros videos | MEDIDO |

## Qué entrega el programa según lo que se cumpla

| Situación | Qué se puede informar |
|---|---|
| Todo cumplido, respuesta ≥ 15 × ruido | Conteo, amplitud (% del grosor), estimuladas/espontáneas, basal; TTP/RT50 si C3 |
| Respuesta 10–15 × ruido | Lo mismo, con reserva |
| Respuesta chica o video con sacudidas, **con la frecuencia de estímulo conocida** | "Responde / no responde" y amplitud por pulso (respuesta forzada). Sin conteo ni espontáneas |
| Latido continuo sin reposo (falla A3) | Hoy nada confiable. Haría falta una medida de actividad (pendiente C1) |
| Gel oscuro sobre fondo claro (no sigue B1) | Con `--gel-oscuro --metodo textura`: conteo y amplitud si se cumple lo demás (Zelie: 4 de 13), con los avisos de respuesta chica |
| Video de menos de 50 s (falla A4) | Si dura 10–20 s, nada |
