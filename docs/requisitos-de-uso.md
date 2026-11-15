# Requisitos mínimos de uso (BORRADOR, 2026-11-15)

Qué tiene que cumplir un video para que el programa lo pueda medir, y qué entrega si no lo cumple.
**Es un borrador para discutir**: nada de esto está programado como regla nueva; el programa se comporta
igual que antes. Cada requisito lleva de dónde sale el número y cuán firme es:

- **MEDIDO**: sale de varios videos, con un número.
- **POCOS CASOS**: sale de 1–3 videos; puede cambiar con videos nuevos.
- **PROTOCOLO**: no lo medimos nosotros; es lo que ya hace el equipo (Cami, 2026-10-14).
- **A DECIDIR**: el valor es una propuesta; lista al final.

Videos de donde salen los números: 11 de Tecnun (6 `OK` + 5 `RARITOS`), 9 de Andrés (por textura) y 17
de Zelie (ninguno medible hoy).

## A. Protocolo de grabación

| # | Requisito | Por qué | Evidencia | Firmeza |
|---|---|---|---|---|
| A1 | **Los primeros 10 s sin estimulación** (basal) | El programa necesita ver el gel quieto para saber cuánto tiembla la medición; además resume la basal en 0–10 s | Zelie 011 empieza en medio de una contracción y 017 tiene una a 2.7 s: los dos miden bien pero el conteo sale NO REPORTABLE (cambia con la ventana de la deriva). Zelie 005 y 014, con el inicio quieto: conteo confiable | PROTOCOLO + POCOS CASOS |
| A2 | **Que el video termine en reposo** (no cortar en medio de una contracción) | Un evento a menos de media ventana de la deriva del inicio o del fin tiene mal estimada su línea de base (`junto_al_borde`) | Regla ya programada; 063 (0.31 s) | MEDIDO |
| A3 | **Reposo entre contracciones**: el gel quieto la mayor parte del tiempo | El conteo compara cada pico con el temblor del gel quieto. Si late sin parar, los latidos cuentan como ruido | 068, 304 (actividad continua): NO REPORTABLE. Zelie 009: ruido 0.57 px contra 0.03–0.07 en los que descansan. Zelie 006 y 015: "1 contracción confiable" que no es un latido | MEDIDO |
| A4 | **Duración: al menos ~50 s a 0.1 Hz; recomendado 60–70 s** | Para confirmar que hay un tren de estímulos hacen falta ≥ 4 latidos estimulados (10 s basales + 4 pulsos cada 10 s) | Los `OK` duran 62–77 s y tienen 5–6 pulsos. Zelie 008, 010, 012, 016 duran 10–17 s: entra un evento como mucho | MEDIDO (la regla de 4) / A DECIDIR (el mínimo) |
| A5 | **Anotar la estimulación de cada video** (frecuencia, voltaje, cuándo arranca) | Con la frecuencia conocida la búsqueda del tren es más sensible, y la "respuesta forzada" solo funciona si se la conoce | Los 5 de Andrés que no se podían contar responden con la frecuencia dada (0.44–6.0 px) | MEDIDO |
| A6 | **No tocar el montaje durante la grabación**; si pasa, descartar el video | Una sacudida mueve la franja igual que una contracción | 583 (72–74 s), 613, Andrés 10V_3 (sacudida a ~15 s: NO REPORTABLE con respuestas de 6 px) | MEDIDO |
| A7 | **Algo fijo con textura dentro de la imagen** (recomendado) | Es la única forma de distinguir siempre una sacudida de una contracción | En 068, 304 y 341 los anillos del anclaje sirven; sin detector programado (C2) | POCOS CASOS |

## B. Imagen

| # | Requisito | Por qué | Evidencia | Firmeza |
|---|---|---|---|---|
| B1 | **Gel claro sobre fondo oscuro** | El programa busca una franja clara | Zelie (gel oscuro, fondo claro): 0 de 17 | MEDIDO |
| B2 | **Borde nítido: salto ≥ ~30 grises por px**; contraste de la franja ≥ ~1 | El borde se ubica por el salto de brillo | `OK`: contraste 1.1–3.8, 063 salta 51 grises/px. Zelie: 0.19–0.32 y 3–4 grises/px. El programa avisa si la nitidez en la zona es < 12 (validados: 18–51) | MEDIDO (dos grupos muy separados; entre 4 y 18 no hay ningún video) |
| B3 | **Gel horizontal o vertical, no en diagonal, y que cruce la imagen** | La orientación se decide sola | `OK`: cociente 3.0–5.5; Zelie 0.47–0.96 y los gira por error (se corrige a mano con `--rotar 0`) | MEDIDO; la regla falla con fondo claro |
| B4 | **Un tramo recto del gel de ≥ 120 px de ancho**, con grosor parejo (variación ≤ 6 %) | Ahí se mide; se usan 40–60 columnas separadas 3 px | Los 11 de Tecnun lo cumplen sin zona manual | MEDIDO (el piso de 40 columnas: POCOS CASOS) |
| B5 | **El borde no se mueve más de ±30 px** durante el video | Es la ventana máxima de búsqueda | 068 y 341 necesitan ±30; el resto ±15 | MEDIDO |
| B6 | **Mismo aumento, foco y encuadre durante todo el video** | La referencia es el gel en reposo del propio video | No se probó lo contrario | sin medir |
| B7 | **Resolución hasta 1920 px de lado** (4K se mide achicado a la mitad) | Tiempo: 4K completo tarda 16–23 min por video | Andrés: igual resultado con respuestas > 1.5 px | MEDIDO |

## C. Cámara y archivo

| # | Requisito | Por qué | Evidencia | Firmeza |
|---|---|---|---|---|
| C1 | **Video con los tiempos reales de cada fotograma** (`.mp4` tal como sale de la cámara, sin reexportar) | El eje de tiempo sale de ahí, no de "fotograma / fps" | 466: período 9.508 s con fps, 10.006 s con los tiempos. El programa avisa si ≥ 99 % de los intervalos son idénticos (tiempos inventados) | MEDIDO |
| C2 | **30 fps alcanza para contar y para la amplitud** | — | Los 11 de Tecnun | MEDIDO |
| C3 | **Para TTP y RT50: que la subida dure ≥ 5 fotogramas** (en muestras rápidas, 200–300 fps) | A 30 fps una contracción rápida dura 2 fotogramas: solo se puede dar una cota (TTP < 100 ms) | 3 de los 5 primeros videos | MEDIDO |
| C4 | **Fotogramas perdidos: hasta ~5 % no molesta** | Con los tiempos reales el eje no se corre | Tecnun pierde 1.4–4.9 % y la frecuencia da 0.1 Hz. Zelie pierde 6–13 %: **no sabemos** si molesta (no se pudo medir por otra causa) | MEDIDO hasta 5 %; arriba, sin medir |

## D. Tamaño de la respuesta

**La respuesta tiene que medir al menos ~10 veces el ruido de la medición para poder contarla.**
`data/_mediciones_fases/requisitos_uso/amplitud_sobre_ruido.csv` (20 videos ya procesados):

| respuesta / ruido | videos | ¿conteo reportable? |
|---|---|---|
| 9.0 | Andrés 40V_2 | no (sin meseta) |
| 9.5 | Andrés 40V_3 | sí, raspando (medido en 4K deja de pasar) |
| 9.7 | 341 | no (trenes de frecuencia, otro tipo de video) |
| 11 | 613 | no (vibración hacia los dos lados) |
| 15 | 476, 491 | sí |
| 15 | Andrés 10V_3 | no (sacudida) |
| 20–66 | 10V_1, 466, prueba, 20V_3, 40V_1, 268, 583, 063 | sí, los 8 |

Lectura: **por debajo de ~10 no se cuenta; de 15 para arriba se cuenta siempre que no haya sacudidas**. Entre 10
y 15 no hay ningún video limpio, así que la frontera exacta no se conoce. Superar 10 es necesario, no
suficiente (613 y 10V_3 fallan por vibración, no por tamaño).

Con respuestas de menos de ~1.5 px medidas por textura, la amplitud tiene un margen de 15–20 % (el programa ya
lo avisa).

## E. Qué entrega el programa según lo que se cumpla

| Situación | Qué se puede informar |
|---|---|
| Todo cumplido, respuesta ≥ ~15 × ruido | Conteo, amplitud (% del grosor), estimuladas/espontáneas, basal; TTP/RT50 si C3 |
| Respuesta chica o video con sacudidas, **con la frecuencia de estímulo conocida** | "Responde / no responde" y amplitud por pulso (respuesta forzada). Sin conteo ni espontáneas |
| Latido continuo sin reposo (falla A3) | Hoy nada confiable. Haría falta una medida de actividad (pendiente C1) |
| Gel oscuro sobre fondo claro (falla B1) | Hoy nada. Con la franja ubicada a mano, la textura mide (Zelie: 3 de 11 con conteo confiable) |
| Video de 10–20 s (falla A4) | Nada |

## A decidir (Franco)

1. **Umbral "no medible"**: ¿se fija en 10 × ruido, con "medible sin reservas" desde 15? Si además se quiere que
   el programa lo **diga** en el resultado, eso es un cambio de salida: se mide y se aprueba aparte.
2. **Duración mínima**: ¿50 s (mínimo para el tren) o 60 s (como graba Cami)?
3. **Fotogramas perdidos**: ¿se pone un tope (por ejemplo 5 %) o se deja como aviso, hasta tener un video
   medible que pierda más?
4. **A1 (10 s basales)**: ¿requisito o recomendación? Sin basal el conteo puede salir igual si el video
   empieza quieto; lo que se pierde seguro es el resumen de la basal.
5. **Gel oscuro (B1)**: ¿queda como requisito, o se adapta el programa? Depende de lo que conteste Zelie
   (`preguntas-reunion-equipo.md`, preguntas 4 y 5 del 2026-11-15).
