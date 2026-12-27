# Medición automática de la contractilidad de geles 3D — documento técnico

Para el PA de Tecnun. Versión del 2026-12-27.

**Cómo leer este documento.** Cada sección empieza con un recuadro **En corto**, que dice qué hace ese
paso en pocas líneas. Leyendo solo los recuadros se recorre el método completo. El texto que sigue a cada
recuadro explica por qué se hace así, con la evidencia. No describe el código línea por línea: para eso
está el repositorio, y cada sección dice dónde mirar.

**Honestidad.** Cada afirmación de este documento se apoya en una medición guardada en el repositorio.
Donde algo no está probado, o se sabe que falla, se dice en el mismo lugar, no solo en la sección de
límites.

**Rutas citadas.** Las rutas `data/_mediciones_fases/`, `tests/` y `docs/` son del repositorio del proyecto, que no viene
en la carpeta de entrega. Las mediciones citadas se pueden pedir a quien mantiene el programa.

**Unidades.** Todo se mide en **píxeles (px)** o en valores **relativos** (por ejemplo, % del grosor del
gel). No se convierte a milímetros a propósito: los videos no se graban todos con el mismo aumento.

## Índice
1. Qué mide y qué no mide
2. Por qué confiar en los números
3. Lectura del video y eje de tiempo
4. Zona útil del gel y giro automático
5. Bordes con precisión subpíxel y ajuste robusto
6. La señal: posición del centro, deriva y ruido
7. Detección de contracciones y elección del umbral
8. Estimuladas, espontáneas y basal
9. Cinética: TTP y RT50
10. Métodos alternativos: textura, respuesta forzada y gel oscuro
11. Avisos y veredictos
12. Límites conocidos
13. Cómo revisar un resultado dudoso

---

## 1. Qué mide y qué no mide

> **En corto:** El programa toma el video crudo y dice cuántas contracciones hubo, cuándo, cuáles
> respondieron al estimulador, qué tan grandes fueron y, si la cámara alcanza, qué tan rápidas. Mide el
> **desplazamiento de la franja** (la posición de su centro), no su grosor, y lo informa en % del grosor
> en reposo y en px. No da milímetros ni fuerza, y cuando no puede dar un número, lo dice.

### 1.1 El montaje y la pregunta
El gel, con las células, forma una franja tendida entre dos anclajes. Cuando las células se contraen, la
franja se deforma. El programa toma el video crudo del microscopio (`.mp4` o `.avi`) y responde, sin
software externo:

- **cuántas contracciones hubo y cuándo**;
- **cuáles respondieron al estimulador** y cuáles fueron espontáneas;
- **qué tan grandes fueron** (amplitud);
- **qué tan rápidas fueron** (cinética: tiempo hasta el pico y relajación), cuando el video lo permite.

Cada respuesta viene con una indicación de si el número **se puede reportar** o no.

### 1.2 Qué se mide: el desplazamiento de la franja
En cada fotograma se localizan los dos bordes de la franja (superior e inferior) y con ellos se arman
cuatro series en el tiempo: posición de cada borde, grosor (la distancia entre ellos) y posición del
**centro** (el punto medio).

**La contracción se mide sobre la posición del centro (`center_px`), no sobre el grosor.** Fue el
hallazgo que más cambió el método. En este montaje, al contraerse, la franja entera **se desplaza**
hacia un lado mucho más de lo que se afina. El grosor es la resta de los dos bordes y, por construcción,
no ve un desplazamiento: si los dos bordes se mueven juntos, el grosor no cambia. Medido en el video más
débil: la relación señal/ruido por fotograma es **44 en el centro contra 3 en el grosor**. Con el grosor,
la detección daba 7 eventos con 11 falsos a un umbral bajo y 0 eventos a un umbral normal.

Un método independiente, que mide cambios de intensidad en la imagen en vez de bordes
(`scripts/motion_check.py`), confirma que lo que se mueve es la franja: contracción por contracción, en
los videos reportables, la relación entre las dos medidas va de **0.86 a 0.99** (1 sería igualdad).

### 1.3 Cómo se informa la amplitud
**Una sola métrica de contractilidad: la amplitud del desplazamiento**, en dos unidades:

- **% del grosor en reposo**: es la cifra principal y sirve para comparar videos entre sí;
- **px**, al lado: solo sirve para comparar videos grabados con el mismo aumento.

**Qué tan estable es.** En los 6 videos de referencia, la amplitud cambia ≤ 4 % con o sin la mejora de
contraste (CLAHE) y con o sin el ajuste robusto (RANSAC).

**Qué tan exacta es.** Se corrieron fotogramas reales en reposo de **los 11 videos de referencia** una
distancia conocida, de 0.1 a 3 px, y se midió con la configuración de cada video (medición 3, 2026-12-15;
antes solo se había hecho en 063 y 466, en septiembre):

- **desde 1 px, la mediana de 15 fotogramas está a ≤ 2 % en los 11** (3 px se miden como 2.99–3.01 px);
- **las amplitudes más chicas no se subestiman**: 491, 063 y 268 (1.0–1.6 px) miden 1 px como 0.99–1.00
  y 1.5 px como 1.50–1.52, con ±5 % entre fotogramas;
- **a 0.5 px**, la mediana da 0.45–0.52 px; los peores son 466 (−10 %) y 476 (−8 %);
- **466, el más ruidoso, varía mucho de un fotograma a otro**: a 1 px, entre 0.73 y 1.25 (percentiles
  10–90). Sus contracciones reales son de ~4.4 px, donde varía entre 0.93 y 1.04;
- en septiembre, 0.2 px en 466 se medían como ~0.08. **Hoy no se reproduce** (da 0.185 de mediana), y ese
  número ya no se usa;
- **con la imagen movida** (*motion blur*: la franja se desplaza durante la exposición del fotograma), lo
  que se mide es la posición media durante la exposición, no la final.

Las amplitudes reales de los videos de referencia van de ~1 a ~7 px. Las más chicas (491: 1.01 px; 063 y
268: ~1.6 px) quedan donde el método mide bien. La prueba corre fotogramas enteros, así que es una
contracción idealizada: no reproduce la deformación real del gel, y el efecto del *motion blur* no se volvió
a medir desde septiembre (`data/_mediciones_fases/m03_exactitud_subpixel/`).

### 1.4 Qué no se mide (o no se reporta)
- **El adelgazamiento de la franja no se reporta**, solo se guarda como diagnóstico. Depende demasiado
  del procesamiento de la imagen: en Video_prueba da 18 % con CLAHE y 9 % sin, y en 268 y 466 hasta cambia
  de signo. Tampoco es una proporción fija del desplazamiento (18 % en Video_prueba, 1–2 % y no
  significativo en 268 y 583).
- **No hay milímetros ni fuerza.** Pasar a mm requiere el aumento de cada video, que no está
  registrado. Pasar a fuerza requiere, además, las propiedades mecánicas del gel.
- **La cinética solo se informa cuando la resolución temporal alcanza.** A 30 fps, en las contracciones
  rápidas solo se puede dar una cota (`< 100 ms`), no un valor. Ver la sección 9.
- **No resuelve todos los videos.** Con actividad espontánea continua, vibración del montaje o
  estímulos más rápidos que la cámara, el programa lo dice en vez de dar un número. Ver la sección 12.

---

## 2. Por qué confiar en los números

> **En corto:** Cada análisis se controla solo: busca "contracciones" también en la señal dada vuelta
> (tienen que ser 0), exige que el conteo no cambie con el umbral ni con la limpieza de la señal, y deja
> figuras para revisar. Una regresión sobre 20 videos impide que el método cambie sin que se note, lo que
> **no** prueba que sea correcto. Frente a MuscleMotion da menos picos y avisa cuando no puede. Hay
> un solo conteo a mano a ciegas: coincide en 3 videos y no vio las contracciones de otros 2 (2.3).

La regla de fondo del proyecto: **ningún número se reporta sin una verificación que pueda fallar.** La
primera versión del código estaba ajustada a un único video y daba resultados equivocados en los demás.
Todo lo que sigue existe para que eso no vuelva a pasar.

### 2.1 Controles dentro de cada análisis
Cada vez que se analiza un video, el propio análisis se pone a prueba de tres maneras:

1. **Control con la señal invertida.** Una contracción mueve la franja hacia **un** lado. El ruido y las
   sacudidas la mueven hacia **los dos**. El programa busca "contracciones" también en la señal dada
   vuelta, con el mismo umbral: lo que aparezca ahí es, por definición, un falso positivo. Solo se
   aceptan umbrales con **0 falsos**.
2. **Meseta del umbral.** El conteo se repite con umbrales de 3 a ~24 veces el ruido. Si en un tramo
   amplio de umbrales sale siempre el mismo número (la "meseta"), el conteo es firme. Si cambia con cada
   umbral, no hay un número verdadero que dar, y el video sale **NO REPORTABLE**. Una meseta necesita al
   menos 2 eventos: con 1 solo evento la prueba casi no discrimina.
3. **Independencia de la limpieza de la señal.** Antes de contar se quita la deriva lenta (foco,
   temperatura). El conteo se repite con tres tamaños de ventana (0.75, 1 y 1.5 veces la elegida) y tiene
   que dar lo mismo.

Además, todo análisis deja **figuras de diagnóstico**: la zona elegida, los bordes aceptados y
descartados, la señal con cada contracción marcada y la estabilidad del umbral. Cualquier número se puede
revisar a ojo.

### 2.2 Regresión: el método no cambia sin que se note
Hay una **referencia congelada** con los resultados de **20 videos**: 11 medidos por bordes (los 5 de
`OK`, Video_prueba y 5 de `RARITOS`) y 9 de Andrés medidos por textura. Para cada video se guarda una
"huella": la zona elegida, la serie completa del centro (con un código que cambia si cambia un solo
valor), el número de eventos, sus instantes y amplitudes, el umbral, la meseta, el tren de estímulo y la
cinética.

Antes de aceptar cualquier cambio en el código se corren **todos los tests y la regresión**
(`verificar.bat`, 23 pasos). Si un solo número de los 20 videos cambia, la verificación falla. **Ojo: la regresión garantiza que el
método no cambia sin que se note, no que sea correcto.** Si un número de la referencia estuviera mal,
la regresión lo conservaría igual de mal. Lo que respalda que sea correcto son los controles (2.1), los
tests sintéticos y las mediciones de cada decisión. Un cambio
que mueve un número informado solo entra si se **midió**, se dejó la tabla antes/después y se aprobó.
Todas esas mediciones quedan guardadas en `data/_mediciones_fases/`, cada una con su LEEME.

Los tests incluyen señales **sintéticas** con respuesta conocida: número exacto de contracciones,
cinética conocida, bordes conocidos, fotogramas faltantes y desplazamientos conocidos. Así el método se
prueba también donde la respuesta correcta se sabe de antemano, no solo contra sí mismo.

### 2.3 Comparación con MuscleMotion
Se comparó con las salidas de MuscleMotion en los 5 videos de la carpeta `OK`, que son los que, según el
equipo, MuscleMotion maneja bien, y en Video_476. La comparación pico a pico se rehizo con la versión vigente
(medición 8, 2026-12-26), corrigiendo el tiempo de MuscleMotion.

| video | picos de MuscleMotion | con aviso de sus propios chequeos | este método | coinciden |
|---|---|---|---|---|
| Video_063 | 35 | 17 | 6 | 6 |
| Video_268 | 19 | 6 | 6 | 6 |
| Video_466 | 6 | 1 | 5 | 5 |
| Video_491 | 47 | 17 | 2 | 2 |
| Video_583 | 7 | 1 | 6 | 6 |
| Video_476 | 90 | 41 | 6 | 6 |

Lo que muestra la comparación:

- **Las 31 contracciones de este método están entre los picos de MuscleMotion, y son los más grandes.** Ninguna
  es solo nuestra; MuscleMotion marca otros 173 picos, más chicos. En 491 y 476 marca tantos que coincidir en el
  tiempo no prueba nada; ahí lo que cuenta es el tamaño (en 491, las 2 nuestras son sus 2 mayores de 47; en 476 la
  diferencia es chica). La comparación por tamaño se pensó después de ver los datos.
- **En 063, la mayoría de los picos de más de MuscleMotion no pueden ser contracciones.** Bajando el
  umbral al mínimo se llega a 10 eventos, y 3 de ellos los reproduce el control con la señal invertida.
  No hay forma de llegar a 35 eventos reales. Esto se midió en 063; en los otros videos no se hizo la
  misma prueba.
- **MuscleMotion no tiene cómo saber cuándo se equivoca.** Su salida no trae un control de falsos
  positivos: sus 35 picos y sus 6 picos se leen igual. Este método, en cambio, dice cuándo no puede dar
  un número.
- **MuscleMotion mide intensidad, y la intensidad engaña.** En Video_476 el brillo da un salto cada 5
  fotogramas exactos, también en el fondo vacío (probablemente por la compresión del video), y
  MuscleMotion lo cuenta como ~90 picos. La medida por bordes no lo ve.
- **El eje de tiempo de MuscleMotion está comprimido.** ImageJ importa entre 0.65 % y 4.05 % menos
  fotogramas que los que tiene el archivo, y MuscleMotion calcula el tiempo como `fotograma / 30`. En
  Video_466 el desfase con los instantes reales crece de 0.7 s en la primera contracción a 4.4 s en la
  quinta. Corregido, coincide con el nuestro a ≤ 0.17 s (0.33 s en las contracciones largas de 491). Este método toma el tiempo de las marcas que guarda el propio video (sección 3).

**Conteo a mano a ciegas (medición 4, 2026-12-26).** Una persona contó 6 videos con nombres neutros, sin ver los
resultados. En 268, 476 y 583 anotó 18 contracciones, y son las mismas 18 que informa el programa. En 613
(NO REPORTABLE) tampoco vio contracciones. **En 063 y 491 no vio movimiento, y el programa informa 8** (6 y 2).
En esas 8, una medida por intensidad que no usa los bordes confirma que el gel se corre (1.1–1.7 px; la primera
de 063, solo 0.25 px). Lo más probable es que sean reales y difíciles de ver a ojo, pero el conteo a mano no las
valida.

**Respaldo contracción por contracción (medición 16, 2026-12-26).** Para no depender del ojo, a cada una de las 60
contracciones de los 7 videos reportables por bordes se le hicieron tres pruebas, con criterios fijados antes: se
confirma por intensidad; el fondo de la imagen no se mueve en ese instante (descarta una sacudida de todo); y cae en el
reloj del estimulador, ajustado **sin** esa contracción. **33 tienen las tres a favor, 25 tienen dos, 2 tienen una y
ninguna tiene cero.** Las espontáneas y las de 491 no tienen reloj con que compararse: su máximo es dos. Las dos con un
solo respaldo son la de 0.31 s de 063 y la de 16.30 s de Video_prueba: son chicas y el fondo no se puede medir a ese
tamaño. La prueba por intensidad usa los mismos píxeles que los bordes. La del fondo solo está validada con corrimientos
simulados, no con una sacudida real. Ninguna de las tres prueba el origen biológico.

**Lo que la comparación con MuscleMotion no prueba.** Que este método dé menos picos y avise cuando no puede no demuestra
que sus números sean los verdaderos. Demuestra que son **verificables** y que los de MuscleMotion, en
estos videos, no lo son.

### 2.4 Lo que todavía no está probado
- **Inmunidad a cambios de iluminación.** Falta un video real del gel quieto con un cambio de luz o un
  parpadeo. Lo que hay es una **simulación** (medición 6, 2026-12-15): sobre fotogramas reales en reposo
  de los 11 videos, cambiar solo la luz (±20 %, gradientes, parpadeo cada 5 fotogramas, recompresión)
  corre la franja 0.004–0.04 px en el fotograma típico. El peor fotograma llega a 2–3 veces el ruido y
  nunca pasa de un tercio del umbral: no alcanza para contar una contracción. Sombras, reflejos o cambios
  de foco reales no están en la simulación.
- **Un video sin contracciones.** El programa nunca se probó con un gel real que no late; el equipo
  confirmó que lo puede grabar. Lo que hay es una **aproximación** (medición 2, 2026-12-15): cuatro tramos
  reales donde el gel no se contrae (341 de 14 a 32 s, y 491 antes, entre y después de sus dos trenes; 73 s
  en total). **En ninguno informa contracciones.** Corriendo el análisis sobre cada tramo como si fuera un
  video, los 4 dan NO REPORTABLE. Contra el umbral que de verdad se usó en cada video, no pasa ningún
  candidato, ni derecho ni invertido: el ruido llega a 1.5–4.9 veces su nivel, contra k = 8.6–10.4. Ojo con
  dos cosas. Son tramos de geles vivos, no un gel sin células, y sin luz cambiante ni sacudidas. Y para un
  gel quieto el programa dice "no se puede contar", no "0 contracciones"
  (`data/_mediciones_fases/m02_gel_quieto/`).
- **Un conteo a mano de más de una persona.** Hay uno solo (medición 4, ver 2.3), y no vio las contracciones
  de 063 y 491. Falta una segunda persona para saber cuánto difieren dos humanos entre sí.
- **Amplitudes reales con deformación y *motion blur*.** La exactitud se midió con una traslación rígida
  de la imagen (1.3, medición 3): bien desde 1 px en los 11; la deformación real del gel no está probada.
- **Reglas que salieron de pocos videos.** Algunas decisiones (por ejemplo, el mínimo de 40 columnas o el
  piso de 2 eventos) están medidas, pero sobre los videos disponibles. Si llegan videos muy distintos,
  hay que volver a medirlas.

**Dónde mirar:** controles y meseta en `scripts/contraction_report.py`; regresión en `tests/referencia.py`
y `tests/test_regresion.py`; comparación en `docs/comparacion-musclemotion.md` y `docs/raritos.md`.

---

## 3. Lectura del video y eje de tiempo

> **En corto:** El tiempo de cada fotograma sale de las marcas que guarda el propio video, no de
> "fotograma / fps", porque los videos pierden entre 0.65 y 4.29 % de los fotogramas. Así la frecuencia
> del estimulador da 10 s exactos en los videos de Tecnun. Un fotograma perdido no se inventa. En los
> videos de Andrés el período sale ~1 % largo, probablemente por la cámara.

### 3.1 Qué se lee
El programa lee el video crudo fotograma a fotograma con OpenCV. No lo convierte ni lo recorta antes, y
no hace falta ImageJ. De cada fotograma guarda también su **marca de tiempo**: el instante en que fue
grabado, que el archivo de video trae guardado (en inglés, *PTS*, *presentation timestamp*).

### 3.2 El tiempo sale de las marcas del video, no de "fotograma / fps"
La forma habitual de calcular el tiempo es dividir el número de fotograma por los fotogramas por segundo
(fps) que declara el archivo. **Eso da un eje equivocado cuando la grabación pierde fotogramas**, y los
videos de Tecnun los pierden:

- El fps que declara un `.mp4` es un **promedio** (fotogramas / duración). Si se perdieron fotogramas, el
  promedio baja: en videos de la misma cámara va de 28.97 a 29.87.
- Con `fotograma / fps`, el eje "se come" los huecos y las contracciones aparecen más juntas de lo que
  ocurrieron.

**El fps real de la cámara es 30.** El intervalo típico entre marcas es 33.333 ms en los 5 videos
medidos, y eso no lo cambia un hueco ocasional.

**La prueba de que importa: la frecuencia del estimulador.** En los 5 videos estimulados a 0.1 Hz, con el
eje por marcas la frecuencia medida es indistinguible de la configurada (diferencias de −0.07 % a
+0.06 %). Con `fotograma / fps`, Video_466, que perdió más fotogramas, daba un período de 9.51 s en vez
de 10 s (**+5.15 % de error** en la frecuencia). Con las marcas da 10.006 s.

### 3.3 Cuántos fotogramas se pierden
Se cuenta como hueco un intervalo de más de 1.8 veces el típico. Los intervalos un poco largos seguidos
de uno corto son fotogramas que llegaron **tarde**, no perdidos, y no se cuentan.

| video | fotogramas perdidos |
|---|---|
| Video_063 | 0.65 % |
| Video_prueba | 1.18 % |
| Video_341 | 1.24 % |
| Video_491 | 1.44 % |
| Video_583 | 1.45 % |
| Video_268 | 1.51 % |
| Video_476 | 1.68 % |
| Video_304 | 1.85 % |
| Video_613 | 1.89 % |
| Video_068 | 2.28 % |
| **Video_466** | **4.29 %** |

En los videos de otra persona del equipo (Zelie) se pierden entre 6 y 13 %.

**Qué pasa con un fotograma perdido:** no existe en la serie, y no se inventa. El eje de tiempo salta en
ese lugar, y los cálculos que dependen del tiempo (frecuencia, cinética) usan los instantes reales.

**Ojo, no confundir con los fotogramas "sin medida".** Un fotograma que sí se grabó pero en el que no se
pudo medir el borde queda como **sin medida**: tampoco se inventa, y si cae en el pico de una contracción
o al lado, el reporte marca esa contracción (`junto_a_hueco`). Un fotograma que la cámara **no grabó** no
se marca así (ver 3.5).

### 3.4 Avisos del eje de tiempo
El programa avisa en la consola, y deja constancia en el Excel, cuando el eje no se puede armar con las
marcas:

- **El video no trae marcas usables:** el eje se arma con `fotograma / fps`, con aviso.
- **Hay menos marcas que fotogramas:** toda la serie pasa a `fotograma / fps`, con aviso. No se mezclan
  las dos formas ni se inventan las marcas que faltan. No ocurre en ninguno de los 20 videos de
  referencia; se agregó para archivos cortados o de otro equipo.
- **Marcas inventadas por el archivo:** si ≥ 99 % de los intervalos son idénticos, las marcas no
  vienen de la cámara sino del programa que armó el archivo. En los videos reales, entre 35 y 50 % de los
  intervalos son idénticos; ninguno de los 11 de referencia dispara el aviso.

La hoja `resumen` del Excel guarda la base de tiempo usada, el fps según las marcas, los huecos y el %
de fotogramas perdidos.

### 3.5 Límites de este paso
- **Si la cámara pone mal las marcas, el eje queda mal.** El programa confía en las marcas del archivo.
  En los 9 videos de Andrés, el período del estimulador sale **10.10 s en vez de 10.00 (−1 % en la
  frecuencia)**. Lo más probable es que la cámara grabe a ~29.7 fps reales aunque el archivo diga 30, pero
  no está confirmado: haría falta el archivo original de la cámara. Ese ~1 % de error en las frecuencias
  y los tiempos de esos videos no se corrige.
- **Una contracción que cae sobre un fotograma perdido no se marca.** Su pico o su subida pudieron caer
  en el hueco, y entonces el instante, la amplitud o la cinética de esa contracción son menos seguros,
  pero el reporte no lo avisa. **Medido (2026-12-15, medición 5):** en los 11 videos reportables, ninguna
  de las 83 contracciones informadas tiene un hueco en el pico ni en la subida; 2 tienen un fotograma
  faltante en la bajada, con un RT50 que ya se informa solo como cota. Por eso no se agregó una marca. En
  videos con más pérdida (los de Zelie, 6–13 %) puede pasar más seguido.
- **El aviso de marcas inventadas solo detecta el caso extremo** (marcas todas iguales). Un error sutil
  de la cámara, como el de los videos de Andrés, no lo detecta.
- **El caso "menos marcas que fotogramas" solo se probó con datos sintéticos**: no apareció en ningún
  video real.

**Dónde mirar:** `src/io_utils.py` (`read_pts_seconds`), `src/pipeline.py` (armado del eje y avisos),
`tests/test_tiempos.py`; detalle en `docs/base-de-tiempo-y-frames-perdidos.md` y
`data/_mediciones_fases/e8_marcas_faltantes/`, `d6_avisos/`.

---

## 4. Zona útil del gel y giro automático

> **En corto:** Se mide solo en el tramo central y parejo del gel (la zona útil), elegido solo a partir
> de un mapa de todo lo que se movió en el video, con 40 a 60 columnas. Ninguna regla depende del tamaño
> del gel. Si el gel está vertical, se gira. Con 5 % u 8 % de límite de variación de grosor en vez de
> 6 %, ningún conteo cambia. Con gel oscuro sobre fondo claro la zona no se encuentra.

### 4.1 Por qué no se mide en todo el gel
El gel tiene forma de reloj de arena: angosto y de grosor parejo en el centro, ancho cerca de los
anclajes. Cerca de un anclaje la deformación depende de cómo está sujeto el gel, no de las células. Por
eso se mide solo en la **zona útil** (*gauge region*): el tramo central, de grosor parejo, que incluye la
parte más angosta (la **cintura**).

### 4.2 Cómo se elige, sin intervención
1. Se arma el **mapa de máxima intensidad**: una imagen donde cada píxel guarda el valor más alto que
   tuvo en todo el video. Todo lo que se movió en algún momento queda marcado, así que el mapa muestra
   dónde puede estar el gel en cualquier instante.
2. Sobre ese mapa se sigue la franja columna a columna y se mide su grosor y la nitidez de sus bordes.
3. Se estima la **cintura**: el grosor típico de la parte angosta, usando solo columnas con los dos
   bordes nítidos.
4. Se busca el tramo más largo que cumple, de más a menos exigente:

| nivel | qué exige |
|---|---|
| `gauge_plana` | bordes nítidos, grosor cerca de la cintura y perfil plano |
| `gauge_cintura` | bordes nítidos y grosor cerca de la cintura |
| `gauge_relajada` | bordes nítidos, con el doble de tolerancia en el grosor |
| `solo_nitidez` | solo bordes nítidos |
| `franja_completa` | todo lo que se pudo seguir |
| `gauge_rescate_plana` | si nada anterior cumple el criterio: la ventana más ancha que sí lo cumple y contiene la cintura |

5. **Criterio de aceptación:** dentro de la zona elegida, el grosor no puede variar más de **6 %**
   ((máximo − mínimo) / mínimo) y la zona tiene que contener la cintura. Si no cumple, la consola avisa.
   Con `--exigir-roi`, el análisis se detiene en vez de seguir.

**Cuántas columnas se miden.** Entre 40 y 60 columnas, separadas al menos 3 px; por eso la zona mínima es
de 120 px. Los dos números están medidos, no elegidos a ojo:
- con columnas a menos de 2–3 px, el error de una se parece al de la vecina, así que medir más columnas no
  agrega información;
- con menos de 40 columnas, Video_063 da contracciones falsas.

**Ninguna regla depende del tamaño del gel.** Una versión anterior exigía que la zona ocupara el 35 % del
gel. Se había fijado mirando un solo video y fallaba en los demás. Hoy el mínimo sale solo del número de
columnas y de su separación.

### 4.3 Qué pasa en los videos de referencia

| videos | zona elegida | variación de grosor |
|---|---|---|
| 063, 068 | `gauge_plana` | 0.28–0.35 % |
| Video_prueba, 268, 304, 341, 466, 476, 491, 583, 613 | `gauge_cintura` | 2.64–5.93 % |
| 9 de Andrés (textura) | mitad central fija (ver sección 10) | no aplica |

Los 11 videos por bordes cumplen el criterio sin elegir la zona a mano.

### 4.4 Giro automático
Todo el método supone el gel **horizontal**, con un borde arriba y otro abajo. Los videos de Andrés lo
tienen **vertical**. El programa compara cuánto varía la imagen promedio de arriba abajo contra cuánto
varía de izquierda a derecha (el **cociente de orientación**):

| caso | cociente medido |
|---|---|
| los 11 de referencia, horizontales | 3.0–13.8 |
| los mismos, girados 90° a propósito | 0.07–0.33 |
| los 9 de Andrés, verticales | 0.04–0.09 |
| los 17 de Zelie (horizontales, fondo claro) | 0.47–0.96 |

**Regla:** si el cociente es < 0.4, cada fotograma se gira 90° al leerlo. Entre 0.4 y 2 **no se gira** y
se avisa que la orientación es dudosa, con la indicación para girarlo a mano (`--rotar`). Probado con un
mismo gel sintético horizontal y vertical: da el mismo pulso (3.03 px) y la misma forma.

### 4.5 Límites de este paso
- **El 6 % viene del protocolo inicial, pero ya se midió qué pasa con otro valor** (medición 13,
  2026-12-16): con 8 % los 11 videos dan exactamente lo mismo; con 5 %, los 7 que quedan entre 5.05 y
  5.93 % pasan al rescate y encuentran casi la misma zona, recortada unas columnas. Ningún conteo cambia;
  las amplitudes cambian ≤ 2.4 % y el TTP de 491 baja 160 ms. Límites más exigentes (3–4 %) no se probaron.
- **La regla del giro salió de un solo tipo de fondo.** Antes giraba si el cociente era < 1, y con fondo
  claro giraba por error los geles horizontales de Zelie. Se corrigió con una zona de duda (0.4–2), pero
  el umbral de 0.4 sale de los 37 videos que tenemos.
- **Con gel oscuro sobre fondo claro, la zona no se encuentra.** En los 17 videos de Zelie, la detección
  por bordes cae a `franja_completa` y no cumple el criterio en ninguno. Esos videos solo se pueden medir,
  y no todos, por textura con `--gel-oscuro` (sección 10).
- **La zona se elige una vez para todo el video.** Si el gel se corre mucho a lo largo de la grabación, la
  zona elegida sobre el mapa de máximos puede dejar de ser la mejor en algún tramo. No se midió.

**Dónde mirar:** `src/preprocessing.py` (`auto_detect_roi`), `src/io_utils.py` (giro),
`tests/test_roi.py`, `tests/test_orientacion*.py`; figura `00_roi_profile_<video>.png` y hojas `resumen` y
`roi_alternativas` del Excel; `data/_mediciones_fases/fase3_columnas/`, `orientacion/`,
`orientacion_regla/`.

---

## 5. Bordes con precisión subpíxel y ajuste robusto

> **En corto:** En cada columna se ubica el borde superior e inferior con decimales de píxel (error
> < 0.1 px en sintéticos). Con todas las columnas se ajusta una curva suave que descarta columnas raras
> sueltas con un umbral que se adapta a cada fotograma; no descarta una burbuja ancha (5.4). Si el borde se sale de la
> ventana de búsqueda, el programa lo detecta y la agranda.

### 5.1 El borde en una columna
Dentro de la zona útil se eligen entre 40 y 60 columnas (sección 4). En cada fotograma y en cada columna
se recorre la imagen de arriba abajo y se busca dónde cambia más rápido el brillo: ahí está el borde
(oscuro → claro en el borde superior, claro → oscuro en el inferior).

- **No se busca en toda la columna**, sino en una **ventana** alrededor de donde el mapa de máximos dice
  que está el borde: ±15 px, o ±30 px cuando hace falta (5.3). Así el programa no se "engancha" con otra
  estructura lejos del borde.
- **Precisión subpíxel.** El cambio de brillo más fuerte cae en un píxel entero, pero el borde real
  puede estar entre dos píxeles. Se ajusta una parábola al valor de ese píxel y sus dos vecinos, y se
  toma el vértice. Así la posición sale con decimales.
- **Si el borde no se ve, no se inventa.** Si el cambio de brillo más fuerte es demasiado débil
  (gradiente < 5), o cae justo en el extremo de la ventana, esa columna queda **sin borde** en ese
  fotograma.

**Qué tan preciso es.** Sobre bordes sintéticos de posición conocida (un escalón suave, en 21 posiciones
entre dos píxeles), el error es **< 0.1 px**, también cerca del extremo de la ventana (< 0.02 px de
diferencia). Esto es en sintéticos; en fotogramas reales, la exactitud es la de la sección 1.3 (en los 11
videos, mediana a ≤ 2 % desde 1 px; a 0.5 px, de −10 % a +4 %).

**Una corrección reciente (2026-12-14).** Hasta esa fecha, un borde a menos de ~2.5 px del extremo de la
ventana salía corrido hasta 0.42 px, porque el gradiente se calculaba solo con los píxeles de adentro.
En Video_466 eso daba un error típico de 0.34 px en esos bordes, tiraba 376 bordes buenos y aceptaba 42
malos. Se corrigió usando también el píxel de afuera. Los conteos de los 11 videos no cambiaron; las
amplitudes cambiaron ≤ 2 %, el TTP y el RT50 de 466 unos 40 ms, y el veredicto de 491 y 476 pasó de "con
reserva" a "sin reservas" (sección 11). Fue un cambio medido y aprobado; la referencia de la regresión se
volvió a congelar.

### 5.2 Ajuste robusto a lo largo del borde (RANSAC)
Con un borde por columna se tienen 40–60 puntos por borde y por fotograma. No se promedian sin más: una
burbuja, una mancha o un reflejo pueden correr el borde en unas pocas columnas. Se ajusta una **curva de
grado 2** (una parábola suave, porque el borde no es del todo recto ni dentro de la zona útil) con
**RANSAC**: se prueban curvas que pasan por 4 columnas al azar, gana la que deja más columnas cerca, y las
que quedan lejos se descartan como **outliers** en ese fotograma.

**Qué es "lejos": un umbral que se adapta.** Se mide la dispersión típica de las columnas alrededor de la
curva en ese mismo fotograma (la MAD, una medida de dispersión que no se deja arrastrar por los valores
raros) y se descarta lo que se aparta más de **3 veces** esa dispersión (con un piso de 0.4 px). No hay un
número fijo calibrado sobre un video.

Por qué así, con evidencia:

- **Grado 2 y umbral adaptativo**, en vez de recta y umbral fijo de 1.5 px (que era la versión inicial).
  Medido en septiembre de 2026, **solo en Video_063**, con el gel quieto simulado y solo ruido de medición:
  el ajuste viejo metía por sí solo una oscilación de 0.249 px de desvío; el nuevo, 0.090 px. En ese
  video la recta confundía la curvatura natural del borde con burbujas, y el conjunto de columnas
  descartadas cambiaba de un fotograma al siguiente: eso metía saltos falsos en la serie.
- **3 × la dispersión, no 2 ni 4** (2026-10-10, los 11 videos por bordes): con 2 se descartan el doble de
  columnas, el ruido sube en 10 de 11 y Video_063 pierde una contracción (6 → 5). Con 4 los conteos de los
  videos reportables no cambian, pero el ruido sube en 466 y cambian instantes en 466 y 476. Ninguno gana
  en todos; se quedó 3.
- **RANSAC contra no descartar nada** (mínimos cuadrados con todas las columnas, 2026-10-10, 8 videos):
  sin RANSAC, el ruido que fija el umbral de detección sube en 063 (×5, y pierde la contracción
  espontánea de 0.31 s), 476, 268 y 583, y baja algo en 466 y Video_prueba. Ninguno gana en todos; RANSAC
  se quedó.
- **Cantidad de intentos:** 1000 en vez de 200 da resultados idénticos en los 11; el algoritmo se detiene
  solo antes de llegar a 200.
- **Grado 1, 2 y 3 en los 11** (medición 12, 2026-12-16, reprocesados desde el video): solo el grado 2
  da los 7 conteos reportables "sin reservas". El grado 3 casi no baja el error de modelo (−0.03 puntos
  del grosor en promedio), sube el ruido en 063, 268 y 491, y 063 y 491 salen NO REPORTABLE. La recta da
  los mismos conteos, pero su error de modelo es mayor en los 11 y la amplitud cambia de −5 % a +10 % (583).
- **Se probaron otras formas de ubicar el borde** (ajustar una curva en S en vez de la parábola, y
  quitar ruido a la imagen antes): mismos conteos, 2 a 35 veces más lentas, y la curva en S cambiaba la
  amplitud de 063 en +4 %. Se descartaron.

El RANSAC es un código propio que hace exactamente los mismos pasos que el de la biblioteca scikit-learn
(se usa solo su sorteo de columnas), pero unas 5 veces más rápido. Un test comprueba que los dos dan lo
mismo.

### 5.3 De los bordes a las cuatro series
Con las dos curvas ajustadas (superior e inferior) se arman, en cada fotograma:

- **posición del borde superior y del inferior**: la mediana de cada curva a lo largo de la zona;
- **grosor**: la mediana de la distancia entre las dos curvas;
- **centro (`center_px`)**: el punto medio entre los dos bordes. Es la serie sobre la que se detecta
  (sección 6).

**Calidad de cada fotograma**, que queda en el Excel:

- **sin medida** (`REJECTED`): alguno de los dos bordes tiene menos de 10 columnas con borde. El
  fotograma no tiene valor y no se interpola (sección 3.3).
- **dudoso** (`LOW_QUALITY`): se descartó el 30 % o más de las columnas (sumando los dos bordes). Tiene
  valor, pero queda marcado.
- También se guardan, como **diagnóstico sin umbral**, la fracción de columnas descartadas y el **error de
  modelo** (cuánto se aparta la parábola de la forma estable del borde). En los 5 videos de `RARITOS`
  el error de modelo va de 0.06 a 1.04 % del grosor; en los otros no se resumió. La fracción de columnas descartadas **no** se usa para
  aceptar o rechazar la zona: medido en 063 y 466, ordenaba las zonas al revés de su ruido.

**Ventana ±15 o ±30, automática.** Si en más del 20 % de los fotogramas hay bordes pegados (≤ 2 px) al
extremo de la ventana, o más del 1 % de los fotogramas queda sin medida, el programa vuelve a medir con
±30 px y se queda con ±30 **solo si mejora**. Hoy pasa en 068 y 341; los otros 9 quedan en ±15. No se usa
±30 para todos porque en Video_466 hay un **segundo escalón de brillo** ~15–20 px adentro del gel, casi
tan fuerte como el borde verdadero: con ±30 a veces gana el falso, y 466 pasa de 5 contracciones a 2.

**Un caso que muestra por qué se cuentan los bordes en el límite:** en 341, con ±15, el borde se salía de
la ventana sin dejar ninguna columna sin borde (0 %): el error no se veía, y daba 16 candidatos en vez de
22. En 068, con ±15, daba "1 contracción, conteo reportable", que era falso. Contar los bordes en el
límite es lo que detecta esos casos.

### 5.4 Límites de este paso
- **El grado 2 y el umbral de 3 × dispersión salieron de un solo video.** La comparación con la recta se
  midió en septiembre de 2026 solo en Video_063. Después se confirmaron en los 11 contra otras opciones
  de umbral (2 y 4) y contra no usar RANSAC, y el grado contra 1 y 3 (medición 12, 5.2). El umbral de
  3 × dispersión no se varió junto con el grado.
- **RANSAC no descarta una burbuja ancha** (medición 14, 2026-12-26, simulada sobre fotogramas reales de los 11
  videos). Si corre el borde 1–3 px en un cuarto de la zona o más, se descarta el 2–4 % de sus columnas y el
  centro se mueve lo mismo que sin RANSAC (por ejemplo, 0.4 px con un borde corrido 3 px en un cuarto de la zona). Si
  ocupa el 10 %, se descarta a medias (hasta el 38 %), pero mueve poco el centro (mediana ≤ 0.16 px) y en los
  reportables casi nunca llega al umbral (1 de 1008 fotogramas). Qué pasa con el conteo: 7.6. No hay un caso real medido.
- **El gradiente mínimo de 5 no está medido**: se mide sobre la imagen ya mejorada con CLAHE y solo actúa
  en 068 (2.5 % de los bordes). En los otros 10 videos el gradiente más bajo es 9. Funciona como
  protección, no como un valor ajustado.
- **Junto al borde de la imagen, el aviso no funciona.** Si el gel está a menos de 15 px del borde de la
  imagen, la ventana se recorta, y un borde pegado a ese recorte no cuenta como "en el límite" (E11,
  comprobado en un test, sin arreglar). En ese caso el cambio automático a ±30 no se dispara. No pasa en
  ningún video de referencia.
- **La posición de cada borde incluye las columnas descartadas.** La mediana se toma sobre la curva
  ajustada (no sobre los bordes medidos) en todas las columnas, también en las que RANSAC descartó. Como
  es la curva y no el borde medido, una burbuja chica no entra directamente, pero tomarla solo sobre las
  columnas aceptadas es una alternativa que no se midió.
- **±30 se decide para todo el video**, no por tramo. Si el borde se sale solo en un tramo, el resto del
  video también se mide con ±30.

**Dónde mirar:** `src/edge_detection.py`, `src/robust_fitting.py`, `src/pipeline.py` (`process_frame`) y
`main.py` (cambio a ±30); `tests/test_bordes.py`, `tests/test_ransac.py`, `tests/test_ventana_borde.py`;
figura de inliers/outliers de `src/qc_visualization.py`; `data/_mediciones_fases/borde_limite_ventana/`,
`h30_ransac/`, `b3_h29/`, `b4_sigmoid_denoise/`, `b1_ventana/`, `b1_gradiente_466/`,
`e4_ventana_borde/`, `fase4_chequeo2/` y `docs/historia/diagnostico-video063-roi-y-ransac.md`.

---

## 6. La señal: posición del centro, deriva y ruido

> **En corto:** La serie que se analiza es la posición del centro de la franja. La deriva lenta se
> quita restando una mediana móvil, con una ventana de al menos 3 veces la contracción más larga (mínimo
> 2 s); nunca un filtro de frecuencias, que deforma las contracciones. El ruido se mide con la MAD, que
> no se deja inflar por las contracciones. Un fotograma sin medida no se interpola.

### 6.1 La serie que se analiza
De las cuatro series de la sección 5, la detección usa **la posición del centro de la franja**
(`center_px`), por lo explicado en 1.2: la contracción es sobre todo un desplazamiento, y el grosor no lo
ve. Las otras tres series se guardan y sirven de diagnóstico.

**Hacia qué lado.** En unos montajes la franja baja en la pantalla al contraerse y en otros sube (491 sube;
los otros cinco de referencia bajan). El programa no lo supone: cuenta cuántos fotogramas se apartan más
de 4 veces el ruido hacia cada lado y toma como sentido de la contracción el lado con más. A partir de ahí
la señal se da vuelta si hace falta, para que las contracciones siempre "suban" en las figuras. El sentido
queda en el Excel (`signo`).

### 6.2 Quitar la deriva con una mediana móvil
Además de las contracciones, la franja se corre despacio a lo largo del video (foco, temperatura,
asentamiento del gel). Esa **deriva** se quita antes de contar: a cada fotograma se le resta la
**mediana** de la señal en una ventana de tiempo centrada en él.

**Por qué mediana y no un filtro de frecuencias.** La mediana de una ventana no se deja arrastrar por un
evento corto: si la contracción ocupa menos de la mitad de la ventana, la mediana queda en el nivel de
reposo y la contracción sobrevive entera. Un filtro pasabanda, en cambio, convierte cada contracción en
un valle con dos picos falsos a los costados y deforma justo la forma que se quiere medir. Por eso está
prohibido en el proyecto.

**Qué tan larga es la ventana.** Si es corta, la mediana "sube con la contracción" y al restarla se la
come. Si es larga, deja pasar deriva. La regla:

1. Se miden las contracciones **claras** (≥ 10 veces el ruido) con una ventana provisoria larga (10 s), y
   se toma la duración de la más larga.
2. La ventana es **al menos 3 veces esa duración, y nunca menos de 2 s**. En los videos de referencia
   con contracciones de ≤ 0.6 s da 2 s. En Video_491, con contracciones de ~1 s, la ventana fija de 2 s se
   comía la mitad de cada una y el video salía sin conteo; con la regla da su ventana y sus 2 eventos.
3. **Si ninguna contracción es clara** y no se puede medir la duración, se prueban ventanas de 2, 3, 4 y
   6 s y se usa la primera con un conteo estable (la "escalera", agregada el 2026-12-11). Si ninguna da un
   conteo estable, queda en 2 s y el programa lo avisa.
4. **Control:** el conteo se repite con 0.75, 1 y 1.5 veces la ventana elegida y tiene que dar lo mismo
   (sección 2.1). Si no, no es reportable.

**Evidencia de la escalera** (2026-12-11): en señales sintéticas con 5 contracciones lentas y débiles
(0.3 a 2 s, de 6 a 15 veces el ruido, 3 repeticiones de cada caso), la regla anterior fallaba sobre todo
con las lentas: con contracciones de 2 s a 10 veces el ruido, 0 de 3 bien contadas. Con la escalera,
todos los casos quedan en 2 o 3 de 3. En 10 señales de
solo ruido no apareció ningún conteo confiable. En los 25 videos reales probados (los 20 de referencia y
5 de Zelie) no cambió nada.
Con contracciones de 3 a 6 s (medición 9, 2026-12-16) la regla no da conteos equivocados, pero no
alcanza para las débiles ni para las de 6 s sostenidos, que salen NO REPORTABLE (6.5).

**La ventana cuenta fotogramas, no segundos.** Con fotogramas perdidos, una ventana cubre algo más de
tiempo que el nominal. Se probó medirla en segundos (2026-10-10, 11 videos): mismos eventos, instantes y
cinética en todos los reportables; el ruido cambia ≤ 2.3 %. Se dejó como estaba.

### 6.3 El ruido, medido con la MAD
El umbral de detección se expresa en **veces el ruido** (sección 7), así que el ruido tiene que medirse
de una forma que no se deje inflar por las propias contracciones. Se usa la **MAD** (desviación absoluta
mediana, escalada para que con ruido normal coincida con el desvío estándar) de la señal ya sin deriva.
Como es una mediana, unas pocas contracciones casi no la mueven.

Hay **una sola** función de MAD y **una sola** mediana móvil en todo el programa, y las dos ignoran los
fotogramas sin medida. Hubo una época con nueve copias que no los toleraban: **un solo fotograma sin
medida dejaba a Video_prueba en 0 eventos**. Un fotograma sin medida no cuenta para el ruido ni puede ser
una contracción, y no se interpola.

**Cuánto ruido hay.** Medido el 2026-11-15 (antes de la corrección del borde de 5.1, que lo cambió 1–8 %):
de 0.024 px (063) a 0.182 px (466) en los videos reportables por bordes, y de 0.053 a 0.081 px en los de
Andrés reportables. En los no reportables va de 0.029 px (613) a 3.7 px (068, actividad continua). Con eso,
las contracciones reportables quedan entre **9.4 y 66 veces el ruido**.

### 6.4 Grosor en reposo
La amplitud se informa en % del **grosor en reposo** (1.3). El grosor en reposo de cada contracción es
la mediana móvil del grosor en ese instante: la misma ventana que quita la deriva, aplicada a la serie del
grosor. Así un gel que se afina despacio a lo largo del video no cambia la escala de las contracciones.

### 6.5 Límites de este paso
- **El ruido se mide con todo el video, contracciones incluidas.** Con muchas contracciones grandes la MAD
  sube algo y el umbral también. Se probó medirlo solo en los tramos quietos (B2, 2026-10-10): el ruido
  baja hasta 27 %, pero ningún conteo ni instante cambia hoy. Queda en espera de un video donde sí importe.
- **El sentido se decide por mayoría de fotogramas (medido el 2026-12-16, medición 7).** Se sumaron
  sacudidas hacia el lado contrario, más frecuentes que las contracciones, a señales sintéticas (312
  corridas) y a la señal real de los 7 reportables (168). El sentido se da vuelta con facilidad (en la mitad
  o más de las corridas), pero **mientras las sacudidas no sean más grandes que las contracciones** el
  control con la señal invertida lo frena: el resultado sale bien o NO REPORTABLE, nunca un conteo
  equivocado. **Con sacudidas más grandes que las contracciones** (40 contra 15 veces el ruido), el programa
  toma las sacudidas como contracciones y las cuenta, **sin aviso**: 35 de 312 sintéticos, y 11 de 168
  corridas en 491 y 476, cuyas contracciones más chicas miden ~14 veces el ruido. Un aviso por "meseta
  hacia los dos lados" no atrapa ninguno de esos casos. Detalle en
  `data/_mediciones_fases/m07_sentido_sacudidas/`.
- **Contracciones largas (medido el 2026-12-16, medición 9).** En 288 series sintéticas con 6
  contracciones de 0.5 a 6 s (dos formas, 10 a 40 veces el ruido, con y sin deriva lenta), **ningún conteo
  reportable salió equivocado**. Las de 3 y 4 s se cuentan bien desde 25 veces el ruido. Se pierden, con
  aviso (NO REPORTABLE), las débiles (10–15 veces el ruido) de 3 a 6 s y **todas** las de 6 s que se quedan
  contraídas (forma de meseta): la ventana provisoria de 10 s se las come y la escalera termina en 6 s. En
  las lentas y débiles de 4–6 s la amplitud sale hasta ~40 % baja. Alargar la escalera hasta 18 s
  recuperaría la mayoría de las débiles sin cambiar ningún video de referencia (propuesta, no aplicada). Los
  videos actuales tienen contracciones de ≤ ~1.2 s. Detalle en `data/_mediciones_fases/m09_contracciones_largas/`.
- **La deriva rápida no se quita.** Lo que cambia en menos tiempo que la ventana (una sacudida, un golpe
  de foco) queda en la señal y llega a la detección. Ahí lo tienen que frenar el control con la señal
  invertida y la meseta del umbral (secciones 7 y 11).
- **El ruido de la sección 6.3 es de una medición anterior** al último cambio del borde. Los valores
  vigentes de cada video están en la hoja `resumen` de su Excel.

**Dónde mirar:** `src/estadistica.py` (MAD, mediana móvil, búsqueda de picos),
`scripts/contraction_report.py` (`_signo_evento`, `duracion_eventos`, `ventana_deriva`);
`tests/test_deriva.py`, `tests/test_nan.py`; `data/_mediciones_fases/deriva_e5/`, `h16_ventana_tiempo/`,
`b2_ruido_quieto/`, `requisitos_uso/` y `docs/historia/propuesta-fase-2-2.md`.

---

## 7. Detección de contracciones y elección del umbral

> **En corto:** Una contracción es un pico que sube y sobresale al menos `k` veces el ruido. `k` no se
> elige a mano: se cuenta con 23 umbrales y se busca un tramo amplio donde el conteo no cambia y el
> control invertido da 0 (la "meseta"); si no hay, el video es NO REPORTABLE. Hacen falta al menos 2
> contracciones. Desde unas 10–24 veces el ruido se detectan todas (medición 1, sección 7.6).

### 7.1 Qué es una contracción
Sobre la señal sin deriva (sección 6), una **contracción** es un pico que cumple dos cosas, con el mismo
umbral para las dos:

- **altura**: sube al menos `k` veces el ruido sobre el reposo;
- **prominencia**: sobresale al menos `k` veces el ruido sobre el valle que lo separa del pico vecino más
  alto.

**No hay una separación mínima en tiempo.** Antes se exigía que dos contracciones estuvieran a más de
0.3 s. Eso fallaba de dos maneras: en Video_prueba fundía dos contracciones reales a 0.27 s una de otra
(daba 28 en vez de 29), aunque la señal volvía al reposo entre las dos; y en contracciones lentas contaba
un repunte de ruido en la cola como otra contracción. La prominencia resuelve los dos casos y la opción se
borró.

### 7.2 El umbral `k` no se elige a mano: la meseta
Un umbral fijo da conteos distintos según el video. Con `k = 8`, Video_583 daba 9 contracciones (1 falsa
según el control) y, peor, sin avisar, impedía encontrar el tren del estimulador. Por eso `k` se elige solo:

1. **Se cuenta con muchos umbrales**: 23 valores de `k` de 3 a 24.4, cada uno 1.1 veces el anterior.
2. **En cada uno se corre el control con la señal invertida** (sección 2.1). Los umbrales con algún falso
   se descartan **primero**. El orden importa: en una versión anterior (2026-10), en Video_466 el tramo de
   5 contracciones empezaba en `k` = 6, donde todavía había 1 falso; descartar primero los falsos dejaba
   una meseta válida en vez de ninguna.
3. Entre los que quedan, una **meseta** es un tramo de umbrales seguidos con el mismo conteo, que abarca
   **al menos un factor 1.25 en `k`** (de 8 a 10, por ejemplo) y tiene **al menos 2 contracciones**.
   Con el paso de 1.1, eso quiere decir **4 umbrales seguidos** (×1.33): 3 umbrales abarcan solo ×1.21.
4. Si hay varias mesetas, **gana la de `k` más bajo**: al subir el umbral se pierden contracciones reales,
   así que la primera meseta sin falsos es la que ya dejó afuera el ruido y todavía no empezó a perder
   señal. Dentro de ella se usa el `k` del centro. El reporte lista **todas** las mesetas, para que un
   video con dos lo diga.
5. **Sin meseta, no hay conteo**: el video sale **NO REPORTABLE**. El programa igual muestra lo que
   encuentra con un `k` intermedio (8.56), solo para revisar, marcado así en la figura.

**Por qué "la de `k` más bajo" y no "la más larga".** En Video_063 hay dos mesetas: hoy, 6 contracciones con
`k` de 10.4 a 15.2, y 5 con `k` de 16.7 a 24.4 (los rangos se movieron con las correcciones del borde; las
dos mesetas están desde 2026-10). La más larga daría 5. La sexta es una contracción espontánea de
0.31 s, chica, y es real en el sentido de que **no es ruido del borde**: medida en tramos a lo largo de
todo el gel, no existe en el tercio izquierdo y crece hacia la derecha hasta 0.52 px. Es una contracción
**local**. Pero está a 0.31 s del inicio del video, así que su reposo se estima con muy pocos fotogramas.
Que el conteo correcto de 063 sea 6 y no 5 depende de aceptar ese evento. La persona que contó a
ciegas no vio ninguna contracción en 063 (medición 4, sección 2.3). En la medición 16 esta contracción tiene un solo
respaldo, la intensidad; las otras 5 tienen los tres.

**Evidencia de la regla en conjunto:** en 300 señales sintéticas de conteo conocido (2026-10, con
contracciones rápidas, lentas, en ráfaga, largas y de dos tamaños mezclados), "la meseta de `k` más bajo"
nunca eligió mal. Esos escenarios siguen como test: el conteo tiene que salir exacto y reportable.

### 7.3 Piso de 2 contracciones (2026-12-13)
Una meseta de **una sola contracción no es un conteo**. Con un solo evento, la meseta casi no prueba nada:
basta que un pico sobresalga un 25 % sobre los demás para que el conteo de 1 sea "estable". En 2880
señales sintéticas con ruido de picos sueltos (como un borde que se pierde por momentos), el ruido **solo**
daba un conteo "reportable" en el 15 % de los casos con piso 1, en el 5 % con piso 2 y en 0 % con piso 3.
**El piso 3 no se puede usar**: pierde todo conteo real de 2 contracciones, entre ellos Video_491. El 2 es
el piso más alto que no rompe un caso real. Es un compromiso, no un valor que salga solo de la medición:
con ese tipo de ruido, el 5 % de falsos reportables sigue ahí.

En los 20 videos de referencia el piso no cambió nada. Frenó tres casos falsos: dos videos de Zelie y
068 medido con la ventana del borde equivocada, que daba "1 contracción, conteo reportable".

### 7.4 Umbral a mano
Se puede fijar `k` a mano (`--k`). Si cae dentro de una meseta, el conteo es reportable. Si cae afuera, el
programa cuenta con ese `k` pero el video sale **NO REPORTABLE**, con el motivo: el conteo a ese umbral no
está verificado.

### 7.5 Qué pasa en los videos de referencia

| video | contracciones | meseta |
|---|---|---|
| Video_prueba | 29 | `k` = 5.3–15.2 |
| Video_063 | 6 | `k` = 10.4–15.2 (otra de 5, de 16.7 a 24.4) |
| Video_268 | 6 | `k` = 5.8–24.4 (tope de la grilla) |
| Video_466 | 5 | `k` = 5.8–18.3 |
| Video_583 | 6 | `k` = 12.5–24.4 (tope de la grilla) |
| Video_491 | 2 | `k` = 8.6–13.8 |
| Video_476 | 6 | `k` = 7.1–12.5 |
| 613, 068, 304, 341 | — | sin meseta: NO REPORTABLE |

Valores de la referencia de regresión vigente (2026-12-14). Cada Excel los trae en la hoja `resumen`
(`mesetas`).

### 7.6 Límites de este paso
- **Desde qué tamaño se detecta una contracción (medido el 2026-12-15, medición 1).** Se sumaron
  contracciones sintéticas de tamaño conocido a la señal real de los 11 videos de referencia, en tramos sin
  contracciones, y se corrió la detección entera (1430 corridas, dos formas de contracción).
  - En los 7 reportables se detectan todas desde **10 a 24 veces el ruido**, según el video (0.4–2.4 px):
    Video_prueba 10, 268 y 466 12, 491 14–16, 476 14, 063 18–20, 583 20–24. Por debajo de ~8 veces el ruido,
    casi ninguna. El umbral es alto a propósito: el método prefiere perder una contracción chica antes que
    inventar una.
  - Las contracciones reales de esos 7 videos miden de 13.7 a 41.7 veces el ruido: todas quedan por encima
    de esa zona.
  - **Entre ~10 y ~20 veces el ruido hay una zona gris.** Ahí el resultado casi siempre pasa a NO
    REPORTABLE, pero no siempre. En **063**, sintéticas de 10–16 veces el ruido suben el `k` elegido y se
    pierde **sin aviso** la contracción real más chica (15.8 veces el ruido): pasó en 19 de 106 corridas que
    siguieron reportables. En **583**, cuando `k` baja, la ráfaga de vibración del final se cuenta como
    contracciones (9 corridas reportables). En los otros 5 reportables no se vio una pérdida real sin aviso.
  - Vale solo para sintéticas de estas dos formas (subida de 0.07 y 0.3 s). Mide cuánto se detecta, no si
    la amplitud es exacta. Detalle en `data/_mediciones_fases/m01_sensibilidad/`.
- **El control con la señal invertida supone que el ruido es igual hacia los dos lados.** Con ruido que
  tiene una cola larga **hacia el mismo lado que las contracciones**, en sintéticos llegó a dar 18
  contracciones reportables donde había 6. En todos los otros casos probados se equivoca hacia el lado
  seguro (dice NO REPORTABLE). Las inventadas tienen una marca: duran 1 fotograma, contra 2.5–3 de las
  reales. La asimetría del ruido se guarda en el Excel como diagnóstico, sin umbral.
- **La meseta no distingue una sacudida de una contracción.** Dos sacudidas iguales hacia el mismo lado
  pasan igual que dos contracciones. Lo tiene que ver el control invertido (si la sacudida va a los dos
  lados) o la revisión de la imagen (sección 13). Con sacudidas hacia el lado contrario y más grandes que las
  contracciones, el sentido sale al revés y se cuentan las sacudidas (medición 7, 6.5). Muchas sacudidas
  medianas hacia el lado contrario también pueden subir el `k` y hacer perder contracciones reales sin
  aviso: en Video_prueba, con 48 sacudidas de 20 veces el ruido, quedaron 6 de 29 (2 corridas).
- **Una burbuja que aparece y desaparece puede contarse como contracción** (medición 14, 2026-12-26).
  Se simularon en los 7 reportables burbujas de 0.33 s, tres iguales y hacia el lado de la contracción (el peor caso),
  que corren el borde 2–3 px en el 25 o 50 % de la zona. En 19 de 35 casos el programa las contó y el conteo salió
  reportable; en otro, 063 perdió una contracción real. Los más expuestos son 063 y 268, los de menos ruido.
  Las 60 contracciones informadas de esos videos no se parecen a eso: en todas se mueven los tres tercios de la zona. Desde
  el 2026-12-26 hay un **aviso**, que no cambia el conteo: marca la contracción en que un tercio de la zona se mueve
  menos del 20 % que el que más se mueve. En los mismos videos marcó 92 de 103 burbujas simuladas y ninguna de las 60
  reales. El 20 % se eligió mirando esos videos y no se probó en otros; no ve una burbuja que tape toda la zona, y
  marcaría una contracción local de verdad (`data/_mediciones_fases/m14_burbuja/`).
- **El factor 1.25 y el paso 1.1 de la grilla (medido el 2026-12-16, medición 10).** En los 20 videos de
  referencia, con factor 1.15 a 1.5 y paso 1.05 a 1.2:
  - **La regla vigente está en una zona estable.** Factor 1.3, o paso 1.15, dan los 20 idénticos: ningún
    conteo informado depende de haber elegido justo 1.25 y 1.1.
  - **Bajar la exigencia es lo peligroso.** Con factor 1.15–1.2 gana, debajo de la meseta, un tramo de 3
    umbrales (×1.21) que hoy se descarta: en Video_583 (7 en vez de 6), 10V_1 (7 en vez de 6) y 40V_1 (6
    en vez de 5). Con paso 1.1 el control de la ventana los marca NO REPORTABLE, pero con otros pasos
    algunos salen como conteo reportable, y 10V_2 (hoy NO REPORTABLE) pasa a "2, reportable".
  - **Subirla solo pierde conteos.** Con factor 1.4–1.5 o paso 1.2, 063, 40V_3 y a veces 491 salen NO
    REPORTABLE. 40V_3 está justo en el mínimo: su meseta es de 4 umbrales.
  - La grilla extendida hasta 40 no cambia ningún conteo. Detalle en
    `data/_mediciones_fases/m10_factor_meseta/`.
- **La grilla termina en 24.4.** Ninguna meseta de los 20 videos cambia de conteo por eso, pero un video
  con contracciones de más de ~25 veces el ruido sin otra meseta más abajo podría quedar cortado.
- **El conteo de 063 (6) depende de un evento local al inicio del video** (7.2).

**Dónde mirar:** `scripts/contraction_report.py` (`detectar`, `escaneo_estabilidad`, `elegir_k_meseta`,
`PISO_EVENTOS`); `tests/test_deteccion.py`, `tests/test_seleccion_k.py`, `tests/test_revision.py`;
figura de estabilidad del umbral; `data/_mediciones_fases/e6_piso_grilla/`, `h13_ruido_asimetrico/`,
`d3_amplitud_tramos/`, `requisitos_uso/` y `docs/historia/propuesta-fase-2-2.md`.

---

## 8. Estimuladas, espontáneas y basal

> **En corto:** Estimuladas son las que caen en el ritmo del estimulador; se buscan por el ritmo, no por
> el tamaño, y un sorteo de 1000 repeticiones descarta que el tren sea casualidad. Las espontáneas se
> describen por la mediana e IQR de sus intervalos, nunca con un solo número. La basal (primeros 10 s) da
> cuántas contracciones hubo y una medida de actividad que no depende de ningún umbral.

### 8.1 El criterio: el ritmo del estimulador
Una contracción **estimulada** es la que responde a un pulso del estimulador. Para separarlas no se usa
la amplitud (con estímulo débil, estimuladas y espontáneas tienen tamaños parecidos) ni una ventana de
tiempo (las espontáneas siguen apareciendo durante el tren). Se usa lo único que define a una
estimulada: **cae en el ritmo del estimulador** ("enganche de fase"). El estimulador dispara cada `T`
segundos; las espontáneas no saben nada de ese reloj.

El programa busca el reloj (período y desfase) que mejor explica un grupo de las contracciones, llama
**estimuladas** a las que caen en él y **espontáneas** a las demás.

- **El instante de cada contracción es su inicio** (cuando cruza el 10 % de su amplitud), no su pico. En
  las contracciones lentas el pico es una meseta de varios fotogramas casi iguales, y cuál queda como
  máximo lo decide el ruido. Con el pico, el desvío de los latidos respecto del reloj era de ±40 ms en
  Video_466 y 583; con el inicio, 17 y 10 ms.
- **Con `--frecuencia-estimulo`** (lo recomendado, si el equipo la informa), el período se busca solo
  entre 0.9 y 1.1 veces el configurado. **Sin ella**, se busca cualquier período entre 0.3 s y un
  tercio del video.
- **Hacen falta al menos 4 estimuladas**, y que el 75 % de los pulsos esperados entre la primera y la
  última tenga una contracción. Un pulso del medio que falla (por fatiga, por ejemplo) se tolera y queda
  marcado; dos de seis, no.

### 8.2 ¿El tren es real o lo armó el azar?
Entre muchos instantes cualesquiera siempre se encuentra algún ritmo en el que varios caen alineados. Por
eso cada análisis hace una prueba: sortea **1000 veces** la misma cantidad de contracciones al azar en el
mismo tramo, les aplica **la misma búsqueda**, y mira cuántas veces el azar arma un tren tan bueno como el
del video. Se exige que eso pase en **≤ 1 %** de los sorteos (p ≤ 0.01). El sorteo usa una semilla fija:
dos corridas dan lo mismo.

**Por qué conviene informar la frecuencia.** Con la búsqueda dirigida, el azar tiene muchos menos
intentos y la prueba es más exigente con él. Medido en sintéticos (2026-10, 6 estimuladas entre
espontáneas a ~0.3 por segundo): sin frecuencia el tren real no se confirmaba en 6 de 20 series; con
ella, en 0 de 20. En 25 series de solo espontáneas (los intervalos reales de Video_prueba, mezclados),
la búsqueda dirigida no inventó ningún tren.

**La amplitud nunca decide sola.** Interviene solo junto con el tiempo, en dos reglas:

- **sacar un latido del tren** si se corre más de 1 fotograma de su lugar **y** su amplitud está fuera
  de 0.5–2 veces la de las demás estimuladas. En los videos de referencia solo pasa con un evento de
  Video_prueba (4.82 s: 2.1 px contra 6.8 px del tren);
- **rescatar como "estimulada dudosa"** un latido que se corrió más de lo tolerado (hasta ±10 % del
  período), solo si cae dentro del tren y su amplitud es compatible. Se informa aparte.

### 8.3 Qué pasa en los videos de referencia

| video | estimuladas | período medido | error |
|---|---|---|---|
| Video_prueba | 6 | 10.00043 s | ± 0.0023 s |
| Video_063 | 5 | 9.99836 s | ± 0.0030 s |
| Video_268 | 6 | 10.00132 s | ± 0.0023 s |
| Video_466 | 5 | 10.00305 s | ± 0.0030 s |
| Video_583 | 6 | 10.00036 s | ± 0.0023 s |
| Video_476 | 6 | 10.00050 s | ± 0.0027 s |
| 4 de Andrés reportables | 5–6 | 10.098–10.102 s | ± 0.0023–0.0030 s |

Valores de la referencia de regresión vigente (2026-12-14), todos con `--frecuencia-estimulo 0.1`. La
frecuencia de 0.1 Hz la confirmó el equipo. Los seis de Tecnun dan un período indistinguible de 10 s.
**Los de Andrés dan ~1 % más largo** (sección 3.5): probablemente es la cámara, no el método, pero no
está confirmado.

Video_491 tiene 2 contracciones: no alcanza para buscar un tren. Los videos no reportables no tienen
estimuladas, aunque la búsqueda libre encuentre algún ritmo (613 y 341): sin conteo, no se informa.

### 8.4 Las espontáneas: nunca un solo número
Las espontáneas no siguen un reloj (en Video_prueba sus intervalos varían un 91 %), así que no se
describen con "una frecuencia". Se informa la **mediana y el rango intercuartil** de sus intervalos y la
frecuencia evento a evento, en una hoja aparte del Excel.

**Una espontánea puede ser local.** La de 0.31 s de Video_063 mueve solo una parte del gel (sección 7.2):
su amplitud depende de dónde quedó la zona útil. Para las estimuladas, que mueven todo el gel parecido,
no pasa.

### 8.5 La basal
La **basal** es lo que pasa antes del estímulo: por protocolo, de 0 s hasta el menor entre **10 s** y el
inicio de la primera estimulada. Se informa:

- si el conteo es reportable: **cuántas contracciones**, su **frecuencia** (mediana e IQR, con al menos
  4) y su **amplitud mediana**;
- siempre: la **actividad basal**, el percentil 95 del desplazamiento (en % del grosor). No depende de
  ningún umbral, así que también se da en los videos no reportables.

**Por qué el percentil 95 y no "fracción del tiempo activa".** Se probó medir qué parte del tiempo la
señal supera el ruido, y no sirve: en 068 la actividad continua infla el ruido y da 0 % activo; con
otra medida del ruido, en los videos quietos la deriva lenta da 30–70 % "activo". El percentil 95
ordena bien: videos quietos 0.01–0.21 %, con actividad 0.39–2.09 %.

| video | contracciones en la basal | actividad basal |
|---|---|---|
| Video_prueba | 17 en 10 s (1.76 Hz, IQR 1.67–1.77; 0.71 %) | 0.67 % |
| Video_063 | 1 (la de 0.31 s, junto al inicio) | 0.02 % |
| 268, 466, 583, 476, 491 | 0 | 0.04–0.21 % |
| 068, 304, 341 (no reportables) | no contable | 0.39–2.09 % |

Valores de la referencia vigente (2026-12-14).

### 8.6 Límites de este paso
- **Sin `--frecuencia-estimulo`, espontáneas regulares pueden salir como "estimuladas".** Con las
  espontáneas de Video_prueba mezcladas al azar, la búsqueda libre armó un tren en el 28 % de los casos.
  Por eso el veredicto aclara si se configuró una frecuencia, y se recomienda informarla siempre.
- **Con actividad espontánea muy densa** (~1 por segundo) y solo 6 estimuladas, ni la búsqueda dirigida
  alcanza a probar el tren: en sintéticos, 17 de 20 series sin tren. Es un límite de la evidencia, no de
  la regla.
- **Una espontánea que cae justo en el lugar de un pulso**, con amplitud parecida, se cuenta como
  estimulada. Nada la distingue.
- **Los valores de las reglas se fijaron por criterio, y después se variaron** (medición 11, 2026-12-16):
  con captura 0.6–0.9, amplitud de 0.33–3 a 0.8–1.25 y ±5 o ±20 % de búsqueda y de rescate, uno por vez,
  los 20 videos de referencia dan exactamente la misma separación. En sintéticos cada cambio arregla un caso
  y empeora otro: con 0.9 de captura un pulso que falla ya no se tolera; con amplitud estrecha se pierden
  estimuladas con fatiga; con ±5 % de búsqueda los trenes falsos entre solo espontáneas pasan de 1 a 2 de
  12 (y el tren se pierde si el estimulador está corrido más de 5 %). En los videos, ninguna regla se
  acerca a actuar: todos los trenes tienen respuesta a cada pulso.
- **El reloj se ajusta con las mismas contracciones que clasifica.** Se comprobó prediciendo cada estimulada con el
  reloj ajustado sin ella (medición 16): las 34 caen a ≤ 39 ms de lo predicho. En una (14.94 s de Video_prueba) hay
  tantas espontáneas cerca que un reloj al azar también acertaría el 10 % de las veces.
- **Los 10 s de basal vienen del protocolo**, no de una medición. Una contracción de la basal a menos
  de media ventana del inicio queda marcada (`junto_al_borde`), porque su reposo se estima con pocos
  fotogramas.
- **Los trenes rápidos** (5, 10 o 36 Hz, en 341 y 491) no se separan con este método: a 30 fps, un tren
  de 36 Hz da una sola contracción sostenida. Ver la sección 12.

**Dónde mirar:** `src/rhythm_split.py`, `scripts/contraction_report.py` (`resumen_basal`);
`tests/test_ritmo.py`, `tests/test_basal.py`; figura `10_ritmo_*.png`; hojas `trenes_*`, `ritmo_*`,
`grilla_*`, `sacados_*`, `dudosos_*`, `espont_*` y `basal` del Excel;
`docs/separacion-estimuladas-espontaneas.md`, `data/_mediciones_fases/c8_basal/`, `basal_definicion/`,
`trenes_respuesta/` y `docs/historia/propuesta-fase-3-ritmo-cinetica.md`.

---

## 9. Cinética: TTP y RT50

> **En corto:** TTP (inicio a pico) y RT50 (pico a la mitad de la relajación) se miden en cada
> contracción. A 30 fps, la mayoría de las contracciones sube en 1–2 fotogramas: ahí solo se da una cota
> (`< 100 ms`). Se da un valor solo si la subida abarca 5 fotogramas o más (466, 583, 491), y aun así con
> ±1 fotograma (~33 ms). Para medirlo bien harían falta 200–300 fps.

### 9.1 Qué se mide
Para cada contracción ya detectada (sección 7), sobre la señal sin deriva:

- **inicio** (*onset*): cuando la señal cruza el 10 % de la amplitud, yendo hacia atrás desde el pico;
- **pico**: el **primer** fotograma que llega al 95 % del máximo. Es la definición que dio el equipo ("el
  primer instante en que se llega al máximo"). Antes se usaba el fotograma más alto, pero en una
  contracción con meseta ese lo decide el ruido;
- **TTP** (*time to peak*): del inicio al pico;
- **RT50**: del pico hasta que la señal cae a la **mitad de la amplitud**;
- **fin** (*offset*): cuando vuelve a cruzar el 10 %.

Los cruces se interpolan entre fotogramas y el tiempo sale de las marcas del video (sección 3).

**Diferencias con el script de MATLAB que usaba el equipo** (`Contraction_Analysis.mlx`, revisado en
septiembre de 2026). Ese script calculaba otra cosa bajo el nombre de RT50 (la mitad de la duración de la
relajación); dividía la amplitud relativa por una señal que oscila alrededor de cero; corría todos los
inicios 5 fotogramas hacia atrás (167 ms sumados a cada TTP), y fundía contracciones a menos de 17 s.
Además corría sobre la salida de MuscleMotion, con el eje de tiempo comprimido (sección 2.3). Este
método no hereda ninguno de esos errores.

### 9.2 A 30 fps, en las contracciones rápidas no hay TTP que medir
En la mayoría de los videos la contracción es muy rápida para la cámara. En el promedio de las
contracciones de Video_prueba, la señal pasa de nivel de ruido a 147 veces el ruido **en un solo
fotograma**, y la contracción entera dura cuatro. Ahí, "TTP = 67 ms" no mide la biología: mide el
intervalo entre fotogramas (33 ms). En cambio, en Video_583 la señal sube durante ocho fotogramas, hace
meseta y baja: ahí el TTP sí significa algo.

Por eso la regla es:

- **Una contracción es medible** para TTP (o RT50) si esa parte abarca **al menos 5 fotogramas**. Con 5
  fotogramas, el error por el muestreo es de ~20 %.
- **El video da un valor** solo si son medibles al menos la mitad de sus contracciones y el conteo es
  reportable. El valor es la mediana de las medibles (de las estimuladas, si hay tren).
- **Si no, solo se da una cota**: `TTP < 100 ms` (tres intervalos entre fotogramas), nunca un número.
- Cada contracción trae además un **intervalo** [mínimo, máximo] donde puede estar su valor verdadero,
  teniendo en cuenta que cada cruce ocurrió en algún momento entre dos fotogramas y que en una meseta el
  pico puede estar en cualquiera de sus fotogramas.

Para medir el TTP de una contracción rápida harían falta ~10 fotogramas en la subida: **200–300 fps**. Es
una decisión de cómo se graba, no del programa.

### 9.3 Qué pasa en los videos de referencia

| video | TTP | RT50 |
|---|---|---|
| Video_466 | 221 ms | 183 ms |
| Video_583 | 190 ms | 249 ms |
| Video_491 | 556 ms | 481 ms |
| 20V_3 (Andrés) | solo cota | 153 ms |
| Video_prueba, 063, 268, 476 y los otros reportables | solo cota | solo cota |

Valores de la referencia vigente (2026-12-14). En los de Andrés que salen NO REPORTABLES la cinética se
puede sacar de la respuesta forzada (sección 10).

**Qué tan exactos son, con evidencia:**

- **En sintéticos de cinética conocida** (TTP de 300 ms, muestreado a 30 fps con ruido), la mediana cae a
  menos de un fotograma del valor verdadero. Con TTP de 40 ms (como una contracción rápida), el programa
  lo declara no medible y el valor verdadero queda dentro del intervalo de cada contracción. Esto está
  en los tests.
- **En videos reales, la precisión es de un fotograma (~33 ms), no mejor.** La prueba: la corrección del
  borde del 2026-12-14 (sección 5.1) cambió el TTP de 466 de 183 a 221 ms y el RT50 de 226 a 183 ms, sin
  cambiar ninguna contracción. Y dos formas independientes de medir 466 (el reporte y la respuesta
  forzada) dan valores a 13–18 ms entre sí. Los valores de la tabla hay que leerlos con ±1 fotograma.

### 9.4 La amplitud relativa
La amplitud de cada contracción se informa también en % del grosor en reposo (sección 6.4). Se divide por
el grosor y no por la posición de la franja, que es una fila de la imagen y no significa nada físico. El
grosor es una escala propia del gel, así que el cociente no depende del aumento.

### 9.5 Límites de este paso
- **No hay una referencia real.** Los TTP y RT50 de videos reales nunca se compararon con un video del
  mismo gel grabado a alta velocidad. La exactitud está probada en sintéticos; en videos reales solo se
  sabe que dos formas de medir coinciden dentro de un fotograma.
- **El umbral de 5 fotogramas y el 95 % del pico son definiciones**, no valores medidos: el primero da un
  error de cuantización de ~20 %; el segundo viene del equipo.
- **La imagen movida** (*motion blur*, sección 1.3) suaviza la subida y puede alargar el TTP medido en
  las contracciones más rápidas. No se midió cuánto.
- **Un fotograma perdido en la subida** alarga el TTP medido de esa contracción, y no se marca (sección
  3.5). En los videos actuales no ocurre en ninguna contracción informada (medición 5).
- **Video_491 no es comparable con los otros:** su contracción es sostenida (~1 s, probablemente un
  tétanos fusionado por el tren de 36 Hz), así que su TTP no es el de una contracción aislada.

**Dónde mirar:** `src/cinetica.py`; `tests/test_cinetica.py`, `tests/test_forzada.py`; hojas de cinética
del Excel; `docs/metricas-cinetica-TTP-RT50.md` (ojo: sus valores son anteriores a 2026-10-15),
`data/_mediciones_fases/b6_pico_primer_instante/`, `cinetica_forzada/`, `borde_limite_ventana/`.

---

## 10. Métodos alternativos: textura, respuesta forzada y gel oscuro

> **En corto:** Tres opciones que se eligen a mano. **Textura**: mide el corrimiento de toda la franja
> sin bordes (videos de Andrés); da 0.87–0.98 de lo que dan los bordes. **Respuesta forzada**: si el
> conteo no es reportable pero se sabe cuándo dispara el estimulador, mide si la franja responde a esos
> pulsos (no cuenta contracciones). **Gel oscuro**: invierte la imagen, con textura (videos de Zelie).

El método por bordes de las secciones 4–9 es el de siempre. Hay tres opciones para los videos donde no
alcanza. **Ninguna se activa sola**: se eligen a mano (en la ventana o con una opción de consola), y el
resultado dice con qué se midió.

### 10.1 Medición por textura (`--metodo textura`)
**Para qué.** En los videos de Andrés (4K, gel vertical) el borde no es un escalón nítido sino una rampa
granulada, y por bordes dan 0 contracciones. La textura mide lo mismo, el **corrimiento de la franja**,
pero siguiendo el dibujo interno de toda la franja en vez de sus dos bordes. Sigue siendo geometría
(cuánto se corre la imagen), no intensidad.

**Cómo.** Se toma como referencia el promedio de los primeros 30 fotogramas. Se ubica la franja por su
brillo en la **mitad central** de las columnas (no se busca la zona útil de la sección 4). En cada
fotograma se mide cuánto se corrió la franja respecto de la referencia: primero el corrimiento entero (por
correlación) y después la fracción de píxel (por el gradiente). De ahí en adelante, deriva, ruido,
detección, ritmo y cinética son los mismos de las secciones 6–9.

**Qué tan bien mide, con evidencia (2026-10-16 a 19):**

- **Sintéticos de corrimiento conocido:** desde 2 px acierta a ±5 %. Entre 0.5 y 1 px se equivoca hasta
  10–20 %, y no siempre para el mismo lado. Por debajo de 0.5 px subestima.
- **Contra los bordes, en los 7 videos reportables por bordes:** todas las contracciones aparecen en el
  mismo instante (±0.3 s) y el período del tren da 10.000 ± 0.002 s. La amplitud por textura es **0.87 a
  0.98** de la de bordes. No se sabe cuál de las dos está más cerca de la verdad: en 268 y 466 la
  diferencia coincide con la del método por intensidad de la sección 1.2.
- **Videos 4K, achicados a la mitad** (para que tarden ~15 min y no ~1 h): en las respuestas claras (≥ 1.5
  px) da lo mismo que en 4K completo (0–2 %). En las de ~1 px o menos cambia la amplitud hasta ~16 % (10V_1)
  o el veredicto (40V_1, 40V_3). En esos videos la incertidumbre del método es mayor que el intervalo de
  confianza que se informa.

**Por qué no es el método por defecto.** Con menos ruido que los bordes, ve más: en 583 ve la vibración
y el video queda NO REPORTABLE, y en 466 una contracción se parte en dos. En los videos donde los bordes
funcionan, los bordes ya están validados.

### 10.2 Respuesta forzada (con `--frecuencia-estimulo`, cuando el conteo es NO REPORTABLE)
**Para qué.** En varios videos se ve a ojo una respuesta cada 10 s, pero el conteo sale NO REPORTABLE por
ruido o sacudidas. Si se sabe cuándo dispara el estimulador, se puede preguntar otra cosa: **¿la franja se
mueve en esos instantes más que en cualquier otro momento?** No cuenta contracciones, no ve espontáneas y
no cambia el veredicto del conteo. Es un número aparte, marcado como "respuesta al estímulo, no conteo".

**Cómo.**

1. **¿Hay respuesta?** Se "pliega" la señal al período del estimulador (se promedian todos los ciclos) y
   se mide cuánto sobresale el pico. Se hace lo mismo con 40 períodos que no son el del estimulador. Hay
   respuesta si el período real gana a casi todos (p ≤ 0.05; con 40 controles, el mínimo posible es 0.024).
2. **¿Cuánto?** En cada pulso se mide el pico menos el reposo de justo antes. Se compara con lo mismo
   medido en momentos sin pulso; un pulso "responde" si supera el 95 % de esos controles. La amplitud es la
   mediana de los pulsos, con su intervalo de confianza del 95 %.
3. **Cinética**, pulso a pulso, con las reglas de la sección 9. Se mide en cada pulso y no sobre la forma
   promedio: promediar alarga el TTP de 466 un 42 %, porque los pulsos que no responden y el pequeño
   desfase del reloj del estimulador ensanchan la forma.

**Validación (2026-10-19 y 2026-10-27):**

- **En 5 videos reportables**, la amplitud forzada coincide con la del conteo normal (≤ 1.5 % de
  diferencia), y la cinética pulso a pulso también (466 y 583: dentro de un fotograma; ver 9.3).
- **Controles negativos:** dos videos estimulados sin respuesta visible (613 y 068) **no** pasan (p =
  0.63 y 0.22).
- **Sintéticos:** pulsos de 5 veces el ruido se ven siempre, con la amplitud a ±20 %; de 3 veces, se ven
  pero la amplitud sale 10–30 % alta; de 2 veces, 2 de 5. En 20 señales de solo ruido o con sacudidas, 0
  respuestas falsas.

**Resultado:** los 5 videos de Andrés que quedan NO REPORTABLES responden al estímulo, con 6 de 6 pulsos
por encima de los controles en todos. Sus amplitudes van de 0.44 a 6.0 px. El intervalo de confianza de
la amplitud forzada es ancho: 18–38 % (en los estimulados del conteo normal, 5–18 %).

### 10.3 Gel oscuro sobre fondo claro (`--gel-oscuro`)
**Para qué.** Todo el método supone un gel **claro** sobre fondo oscuro. En los 17 videos de Zelie es al
revés: gel oscuro sobre fondo claro, con un borde ~13 veces más suave. Por bordes no se encuentra la zona
en ninguno (sección 4.5).

**Cómo.** `--gel-oscuro` invierte el brillo de cada fotograma al leerlo, y después se mide **por textura**.
Con el método de bordes no funciona, y el programa lo avisa.

**Evidencia:** en un sintético (gel oscuro con textura que se corre una distancia conocida, sobre un fondo
claro quieto), sin la opción no se mide el corrimiento, y con ella se mide a ±5 %. En los videos de Zelie,
de 13 probados (los otros 4 duran menos de 20 s), **4 dan un conteo confiable** (002, 005, 007 y 014). Los
demás fallan por actividad continua o por una contracción pegada al inicio, no por la imagen. Esa
medición es de 2026-11-15, anterior a la opción; con la opción ya implementada se comprobó que 005 da lo
mismo.

**Aviso automático:** si la imagen tiene el aspecto de un gel oscuro (fondo muy claro o poco contraste),
la consola lo avisa y sugiere la opción. Salta en los 17 de Zelie y en ninguno de los 20 de referencia.

### 10.4 Límites de este paso
- **La textura no usa la zona útil**, sino la mitad central fija de las columnas. Si el gel no está
  centrado en la imagen, puede medir sobre un hombro del anclaje. En 3 de los 11 videos de Zelie medidos
  así hubo que ubicar la franja a mano.
- **La textura puede recortar un corrimiento grande sin avisar.** El corrimiento entero tiene un tope
  (±50 px, o ±10 px si la franja es angosta) y si se pasa se recorta en silencio (E7, anotado en
  pendientes, sin arreglar). No pasa en los videos de referencia.
- **Con una franja de menos de ~100 filas, la textura pierde el corrimiento entero** y la serie se va. La
  franja más chica de los videos reales tiene 287 filas.
- **En respuestas de ~1 px o menos, la textura tiene ±10–20 % de error** de método (10.1), mayor que el
  intervalo de confianza informado.
- **La respuesta forzada supone que el estimulador estaba encendido** y que su período es el que se
  informó (se busca a ±2 %). Si el estimulador falló, dice "sin respuesta", que es correcto, pero no
  distingue entre "las células no respondieron" y "no hubo estímulo".
- **La respuesta forzada solo se validó a 0.1 Hz.** A frecuencias más altas avisa "no validada".
- **`--gel-oscuro` solo se probó con un sintético y con los videos de Zelie**, que no cumplen los
  requisitos de grabación. No hay un video de gel oscuro bien grabado.

**Dónde mirar:** `src/textura.py`, `src/forzada.py`, `main.py` (`--metodo`, `--gel-oscuro`);
`tests/test_textura.py`, `tests/test_forzada.py`, `tests/test_gel_oscuro.py`; hojas `forzada_*` del Excel;
`data/_mediciones_fases/textura/`, `textura_resolucion/`, `textura_falla_bordes/`, `respuesta_forzada/`,
`cinetica_forzada/`, `ic_forzada/`, `zelie_17/`, `zelie_rescate/`, `avisos_revision/`.

---

## 11. Avisos y veredictos

> **En corto:** Cada análisis da un resultado: conteo confiable, NO REPORTABLE (con el motivo) o sin
> contracciones. Con conteo confiable se agrega un veredicto según cuántas veces el ruido mide la
> contracción: sin reservas (≥ 15), con reserva (10–15) o amplitud no medible (< 10). Esos cortes salen de
> observar los videos, no de una medición de exactitud. Los avisos dicen qué mirar; no cambian números.

Cada análisis termina con un **resultado** y, si hace falta, con **avisos**. Todo queda en la consola, en
`consola_<video>.txt` y en la hoja `resumen` del Excel (columnas `avisos` y `motivo_no_reportable`). Los
avisos **no cambian ningún número**: dicen qué mirar antes de creerlo.

### 11.1 El resultado del conteo
Hay tres resultados posibles:

1. **`N contracciones (conteo confiable)`**: hay meseta con 0 falsos de control, al menos 2 contracciones,
   y el conteo no cambia con la ventana de la deriva (secciones 6 y 7). El número se puede informar.
2. **`NO REPORTABLE`**, con el motivo: no hay meseta; ningún umbral da 0 falsos; el conteo cambia con la
   ventana de la deriva; o el umbral se fijó a mano fuera de la zona estable. El número **no** se informa.
   El programa igual muestra los candidatos, en gris y marcados "para auditar".
3. **`no se detectaron contracciones`**: el control salió bien y no hay nada.

**NO REPORTABLE no quiere decir "no hay contracciones".** Quiere decir que el programa no puede dar un
número que se sostenga. En los videos de Andrés que salen así, la respuesta forzada (10.2) muestra que hay
respuesta al estímulo.

### 11.2 Veredicto de calidad (desde 2026-12-13)
Cuando el conteo es confiable, se agrega cuántas veces el ruido mide la contracción típica (amplitud
mediana informada ÷ ruido):

| veredicto | respuesta / ruido | qué se puede informar |
|---|---|---|
| **sin reservas** | ≥ 15 | conteo y amplitud |
| **con reserva** | 10–15 | conteo y amplitud, aclarando "con reserva" |
| **no medible** | < 10 | el conteo; la amplitud no conviene informarla |

**De dónde salen 10 y 15.** De una **observación** sobre los 20 videos (2026-11-15): por debajo de ~10 veces
el ruido no se logra un conteo y desde ~15 sí, salvo con sacudidas. **No de una prueba de exactitud de la
amplitud en función del ruido**, que no existe (medición 3 de pendientes). La medición 1 (2026-12-15) midió
otra cosa, desde qué tamaño se **detecta** una contracción: todas desde 10–24 veces el ruido, según el video
(7.6). "Con reserva" significa
eso: no hay videos de prueba en esa franja que confirmen la amplitud.

**En los videos de referencia:**

- **sin reservas:** Video_prueba, 063, 268, 466, 583, 10V_1, 20V_3, 40V_1 (de 20 a 66 veces el ruido; en
  Video_prueba, con la amplitud de las estimuladas, ~80);
- **476 y 491: justo en el corte.** Dieron 14.7 y 14.9 ("con reserva") hasta el 2026-12-14; la corrección
  del borde (5.1) los llevó a 15.1 y 15.2 ("sin reservas"). El veredicto de estos dos depende de décimas:
  conviene leerlos como "en el límite";
- **no medible:** 40V_3 (9.4): el conteo es confiable, pero raspando (en 4K completo deja de serlo, 10.1).

### 11.3 Avisos
Agrupados por paso. Cada uno se agregó por un caso real o un riesgo concreto; entre paréntesis, en qué
videos salta.

**Lectura del video y zona (secciones 3 y 4)**

- el video no trae marcas de tiempo usables, o trae menos que fotogramas: el eje se arma con `fotograma /
  fps` (ninguno de los 20);
- los intervalos entre fotogramas son todos iguales: las marcas no son de la cámara y el período puede
  salir corrido (pensado para los de Andrés);
- la zona útil no cumple el criterio (variación > 6 % o sin la cintura): mirar `00_roi_profile` antes de
  creer los números (ninguno de los 11 por bordes);
- orientación dudosa: no se gira, se sugiere `--rotar` (los 17 de Zelie, ninguno de los 20);
- el gel parece más oscuro que el fondo: se sugiere `--gel-oscuro` (los 17 de Zelie, ninguno de los 20).

**Bordes y señal (secciones 5 y 6)**

- la consola dice si la ventana del borde pasó a ±30 o volvió a ±15 porque ±30 no mejoraba (068 y 341
  pasan a ±30). Es una línea informativa, no un aviso;
- fotogramas sin medida, y contracciones con un fotograma sin medida en el pico (`junto_a_hueco`);
- contracción a menos de media ventana del inicio o del fin del video (`junto_al_borde`): su reposo se
  estima con menos contexto (063: la de 0.31 s);
- la ventana de la deriva no se pudo elegir por la duración ni por la escalera: queda en 2 s y puede
  comerse contracciones lentas.

**Conteo, ritmo y método (secciones 7–10)**

- muy pocas contracciones (2): mirar la figura, puede ser un salto o un pico suelto (491);
- se dio la frecuencia del estímulo pero hay menos de 4 contracciones: no se busca tren;
- video muy corto (< 20 s) o corto para confirmar el tren (a 0.1 Hz, < 50 s);
- respuesta chica para el método de textura (< 1.5 px): la amplitud tiene ±15–20 % de error de método;
- respuesta forzada no validada a esta frecuencia (fuera de 0.1 Hz ± 10 %).

La lista completa, con el texto exacto de cada aviso y qué hacer, está en `docs/guia-salida-consola.md`.

### 11.4 Límites de este paso
- **Los cortes 10 y 15 son observaciones, no mediciones de exactitud** (11.2). Dos videos (476, 491)
  cambian de veredicto por décimas.
- **Los umbrales de los avisos salieron de los videos que hay.** Se fijaron (2026-11-15) para que salten
  en los 17 de Zelie y en ninguno de los 20 de referencia. Un video distinto puede quedar entre los dos.
- **Hay casos que no tienen aviso:** una contracción sobre un fotograma que la cámara no grabó (3.5), un
  borde pegado al límite recortado por el borde de la imagen (5.4), un recorte del corrimiento por textura
  (10.4) y una sacudida que va hacia un solo lado (7.6).
- **Un aviso no reemplaza mirar el video.** Los avisos marcan los riesgos conocidos; la revisión de la
  sección 13 es para lo que no se conoce.

**Dónde mirar:** `scripts/contraction_report.py` (`veredicto_calidad`, avisos del final), `main.py`
(avisos de lectura, zona, orientación y gel oscuro); `tests/test_revision.py`, `tests/test_veredicto.py`;
`docs/guia-salida-consola.md`; `data/_mediciones_fases/veredicto_calidad/`, `requisitos_uso/`,
`avisos_revision/`, `d6_avisos/`.

---

## 12. Límites conocidos

> **En corto:** El método no resuelve la actividad continua, la vibración que va hacia un solo lado,
> los trenes rápidos ni la cinética de contracciones rápidas a 30 fps, y lo dice. Una burbuja ancha que
> aparece y desaparece puede contarse; un aviso marca la mayoría, no todas. De las 16 mediciones anotadas falta una, que necesita una
> grabación nueva; otras tres solo tienen una simulación o una aproximación. Reproducible no es lo mismo que correcto.

Cada sección termina con sus límites. Esta los junta en un solo lugar, separados en tres grupos: lo que
el método **no resuelve**, lo que **no está probado** y los números que tienen un **error conocido**.

### 12.1 Lo que el método no resuelve (y casi siempre lo dice)

| situación | qué hace el programa | videos | sección |
|---|---|---|---|
| **actividad continua** (el gel nunca está quieto) | la oscilación cuenta como ruido: NO REPORTABLE | 068, 304 | 7, 11 |
| **vibración del montaje** | si va hacia los dos lados, el control la delata (NO REPORTABLE); si va hacia uno, no siempre | 613; 583 (ráfaga final, queda afuera por poco) | 7 |
| **burbuja ancha que aparece y desaparece** (simulada) | puede contarla como contracción; un aviso marca la mayoría (92 de 103 simuladas), **no todas** | ninguno real conocido | 5.4, 7.6 |
| **trenes rápidos** (5, 10, 36 Hz) | a 30 fps no se separan las contracciones del tren; 36 Hz da una sola contracción sostenida | 491, 341 | 8 |
| **contracciones rápidas** | TTP y RT50 solo como cota (`< 100 ms`) | Video_prueba, 063, 268, 476 | 9 |
| **gel con borde no nítido** | por bordes no se mide; hay que elegir `--metodo textura` | los 9 de Andrés | 10 |
| **gel oscuro sobre fondo claro** | aviso; hay que elegir `--gel-oscuro` con textura | los 17 de Zelie (4 de 13 medibles) | 4, 10 |
| **videos muy cortos** | aviso; un NO REPORTABLE ahí no quiere decir que no haya contracciones | 4 de Zelie | 11 |

**Video_491** merece una nota aparte. Da 2 contracciones de ~1 s, el doble de largas que las de los otros
videos y en sentido contrario. Con estimulación a 36 Hz, eso es compatible con un **tétanos fusionado**
(una contracción sostenida, sin ondulación a la frecuencia del estímulo): sus dos contracciones caen en los
dos trenes de 1 s del protocolo, con controles limpios (2026-12-14). Pero no está confirmado: es la
interpretación más probable, no una medición de la biología.

Los requisitos de grabación que evitan la mayoría de estos casos (gel derecho que cruce la imagen,
cámara fija, 60 s con los primeros 10 s sin estimular) están en `docs/requisitos-de-uso.md`.

### 12.2 Lo que no está probado

**Ya medido** (antes estaba en esta lista): **sensibilidad** (medición 1, 2026-12-15, sección 7.6). En los 7
reportables se detectan todas las contracciones desde 10–24 veces el ruido. Entre ~10 y ~20 veces el ruido
hay una zona gris donde, en 063, se perdió sin aviso una contracción real en 19 de 106 corridas.
**Gel quieto, aproximado** (medición 2, 2026-12-15, sección 2.4): en 4 tramos reales sin contracciones (341
y 491, 73 s), ninguna contracción informada; los 4 dan NO REPORTABLE.
**Exactitud por debajo de 1 px** (medición 3, 2026-12-15, sección 1.3): en los 11, con una traslación
conocida, la mediana está a ≤ 2 % desde 1 px; 491, 063 y 268 (1.0–1.6 px) no se subestiman.
**Contracciones sobre un fotograma perdido** (medición 5, 2026-12-15, sección 3.5): ninguna de las 83
informadas tiene un hueco en el pico o la subida; no se marcan porque hoy no pasa.
**Conteo a mano a ciegas** (medición 4, 2026-12-26, sección 2.3): las 18 contracciones que vio la persona son las
que informa el programa; no vio 8 que el programa sí informa (063 y 491), donde otro método confirma movimiento.
**MuscleMotion pico a pico** (medición 8, 2026-12-26, sección 2.3): las 31 contracciones de 6 videos están entre sus
picos y son los más grandes; MuscleMotion marca 173 más.
**Burbuja simulada** (medición 14, 2026-12-26, secciones 5.4 y 7.6): RANSAC no descarta una de un cuarto de la zona o
más; si aparece y desaparece, en el peor caso se contó como contracción sin aviso en 19 de 35 secuencias.
**Respaldo de cada contracción** (medición 16, 2026-12-26, sección 2.3): 58 de 60 tienen al menos dos pruebas a favor
(intensidad, fondo quieto, reloj) y ninguna tiene cero; 0.31 s de 063 y 16.30 s de Video_prueba tienen una sola.
**Iluminación simulada** (medición 6, 2026-12-15, sección 2.4): un cambio de luz sin movimiento corre la
franja como mucho un tercio del umbral en los 11 videos; no genera contracciones.
**Sentido con sacudidas** (medición 7, 2026-12-16, secciones 6.5 y 7.6): con sacudidas hacia el lado
contrario el sentido se da vuelta fácil, pero el resultado sale NO REPORTABLE; solo si las sacudidas son más
grandes que las contracciones se cuentan las sacudidas, sin aviso.
**Contracciones largas** (medición 9, 2026-12-16, sección 6.5): de 0.5 a 6 s, ningún conteo equivocado; las de
3–4 s se cuentan desde 25 veces el ruido y las débiles o de 6 s sostenidos salen NO REPORTABLE.
**Factor de la meseta y paso de la grilla** (medición 10, 2026-12-16, sección 7.6): la regla vigente está en
una zona estable de los 20 videos; con un factor menor cambian conteos y con uno mayor se pierden.
**Grado del polinomio** (medición 12, 2026-12-16, sección 5.2): grado 2 confirmado en los 11; grado 3 pierde
063 y 491 y la recta cambia amplitudes hasta 10 %.
**Límite del 6 % de la zona** (medición 13, 2026-12-16, sección 4.5): con 5 % u 8 % ningún conteo cambia; con
5 % las amplitudes cambian ≤ 2.4 %.
**Reglas de la separación** (medición 11, 2026-12-16, sección 8.6): con otros valores de captura, amplitud,
búsqueda y rescate los 20 videos dan la misma separación; en sintéticos la vigente es un punto medio.

Cada punto es una medición anotada en `docs/pendientes.md` ("¿El método es mejor o peor de lo que
creemos?"), con su número:

- **Un video sin contracciones real** (2) y **cambios de iluminación** (6): medidas solo las
  aproximaciones (tramos quietos y luz simulada); no hay un video de control real.
- **Un segundo conteo a mano a ciegas** (4): hay uno, de una sola persona.
- **Una burbuja real** (14): medida solo la simulación; y **TTP/RT50 contra una grabación rápida** (15).

La lista está ordenada por importancia y costo: primero lo que dice si el método pierde o inventa
contracciones, al final los parámetros finos y lo que depende de una grabación nueva.

Además, desde antes: **el ruido medido solo en tramos quietos** (B2, en espera), **la detección de
vibraciones con una referencia fija** (C2) y **reglas que salieron de pocos videos** (D4: piso de 40
columnas, meseta de `k` más bajo, piso de 2 contracciones, cambio a ±30).

**La 1, la 2 y la 3 se midieron antes de enviar este documento** (2026-12-15). El resto
queda como próximas validaciones.

### 12.3 Números con un error conocido
- **Período y tiempos de los videos de Andrés: ~1 % más largos** (10.10 s en vez de 10.00). Lo más probable
  es que la cámara grabe a ~29.7 fps aunque el archivo diga 30. No se corrige (3.5).
- **Amplitudes de ~0.5 px: −10 % a +4 %** (mediana de 15 fotogramas; 466 −10 %, 476 −8 %); en 466, ±25 %
  de un fotograma a otro a 1 px (1.3, medición 3).
- **TTP y RT50, cuando se informan: ±1 fotograma (~33 ms)** (9.3).
- **Amplitud por textura en respuestas de ~1 px: ±10–20 %**, mayor que su intervalo de confianza (10.1).
- **Amplitud por textura contra bordes: 0.87–0.98**; no se sabe cuál está más cerca de la verdad (10.1).
- **Espontáneas locales:** su amplitud depende de dónde quedó la zona útil (063, 8.4).

### 12.4 Reproducible no es lo mismo que correcto
La regresión (2.2) garantiza que los números de los 20 videos **no cambian sin que se note**. No
garantiza que sean **correctos**. Lo que respalda que lo sean: los controles de cada análisis (2.1), los
tests con respuesta conocida y las mediciones de cada decisión, todos citados en su sección. Donde ninguna
de esas tres cosas existe, el documento lo dice.

**Dónde mirar:** `docs/limites-conocidos.md`, `docs/pendientes.md`, `docs/requisitos-de-uso.md`;
`data/_mediciones_fases/trenes_respuesta/`, `trenes_frecuencia/`, `fase4_rafaga583/`.

---

## 13. Cómo revisar un resultado dudoso

> **En corto:** Ante un resultado dudoso: leer el resultado y los avisos, mirar las figuras (zona,
> contracciones, estabilidad del umbral, ritmo, cinética), revisarlo en la ventana, usar los dos
> diagnósticos independientes del método (`motion_check`, `signal_check`) y, al final, mirar el video. No
> mover el umbral a mano hasta que dé lo esperado.

Un resultado es **dudoso** si sale NO REPORTABLE, si trae avisos, si el veredicto es "con reserva" o "no
medible", o simplemente si no coincide con lo que se ve en el microscopio. El programa no tiene la última
palabra: deja todo lo necesario para revisarlo a ojo. Este es el orden recomendado, de lo más rápido a lo
más lento.

### 13.1 Leer el resultado y los avisos
En la consola (o en `consola_<video>.txt`): el renglón `RESULTADO`, el motivo si es NO REPORTABLE, el
veredicto de calidad y los avisos. Cada aviso dice qué mirar (sección 11; texto exacto en
`docs/guia-salida-consola.md`).

### 13.2 Mirar las figuras, en este orden

| figura | qué pregunta responde | qué es mala señal |
|---|---|---|
| `00_roi_profile` | ¿la zona elegida es la parte angosta y pareja del gel? | la zona cae en un hombro del anclaje, o el aviso "no cumple" |
| `09_contracciones` | ¿lo contado son contracciones? | picos de 1 fotograma; triángulos rojos (falsos del control) al lado de los candidatos; eventos pegados al inicio |
| `05_estabilidad_umbral` | ¿el conteo depende del umbral? | el conteo baja sin parar, sin tramo plano; o hay dos tramos planos con conteos distintos |
| `10_ritmo` | ¿las estimuladas caen en el ritmo del estimulador? | latidos corridos varios fotogramas; pulsos sin respuesta |
| `11_cinetica` | ¿la forma de las contracciones es parecida? | formas muy distintas entre sí, o subidas de 1–2 fotogramas con un TTP informado |

**Cómo leer los NO REPORTABLES.** Los candidatos van en gris y los falsos de control como triángulos
rojos. Si los rojos acompañan a los grises (mismo tamaño, mismos momentos), lo que hay es ruido o
vibración. Si los grises son claramente más grandes y regulares, probablemente hay contracciones que el
método no pudo separar del ruido: mirar el video y, si estaba estimulado, la respuesta forzada (10.2).

### 13.3 Revisar en la ventana
En la pestaña **Resultados** de la ventana (`Analizar.bat`) se ven los mismos números con un gráfico
interactivo. Para cada contracción se puede ver **el fotograma del pico**, marcar el resultado como
**dudoso** (queda guardado aparte, en `marcas_<carpeta>.json`, sin tocar los Excel) y elegir qué pulsos se
promedian. La pestaña **Comparar** pone dos o más resultados lado a lado.

### 13.4 Mirar el Excel
- `serie_temporal_<video>.xlsx`: la serie de cada fotograma, con la calidad (`OK`, `LOW_QUALITY`,
  `REJECTED`), los bordes en el límite de la ventana y las columnas descartadas.
- `contracciones_<video>.xlsx`: una fila por contracción con sus marcas (`junto_al_borde`,
  `junto_a_hueco`), las mesetas, los trenes, la basal, la cinética y la hoja `resumen` con los avisos.

### 13.5 Diagnósticos independientes
Dos scripts que no usan la detección del reporte, para cuando hay que saber si el problema es del video o
del método:

- **`scripts/motion_check.py`: ¿qué se mueve?** Mide el movimiento por intensidad (sin bordes) dentro del
  gel y en el fondo. Si el fondo se mueve tanto como el gel, es ruido, parpadeo o compresión del video, no
  tejido. Y compara el desplazamiento por intensidad con el de los bordes: en los videos reportables
  coinciden de 0.86 a 0.99 por contracción (1.2). El fondo de `motion_check` es solo una diferencia de brillo; si se
  **corrió** en cada contracción se midió aparte en la medición 16 (2.3).
- **`scripts/signal_check.py`: ¿hay una población de contracciones?** Sin ningún umbral, mira si la señal
  tiene una cola larga hacia un lado (las contracciones van hacia un lado; el ruido es simétrico). Ojo:
  nunca se probó con un gel real sin contracciones (pendiente D5). La detección sí se probó sobre tramos
  quietos de geles vivos (medición 2, 2.4); `signal_check`, no.

### 13.6 Mirar el video
Si después de todo sigue la duda, la referencia es el video. Con el instante de cada contracción (en
segundos, del Excel) se va a ese momento y se mira si la franja se corre. Es lento, pero es el único
control que no depende del programa. Conviene mirar si se corre toda la franja o solo una parte: una burbuja
mueve una parte (7.6). El conteo a mano a ciegas (medición 4, sección 2.3) coincidió en
18 de 18 contracciones vistas, pero no vio 8 que el programa informa.

### 13.7 Qué no hacer
- **No bajar o subir `--k` a mano hasta que dé el número esperado.** Si el umbral cae fuera de la zona
  estable, el programa lo marca NO REPORTABLE, con razón.
- **No usar `--win-s` a mano** para la ventana de la deriva: la automática ya se controla con 0.75, 1 y 1.5
  veces.
- **No informar la amplitud de un "no medible"**, ni el TTP de un video que solo da la cota.
- **No mezclar videos medidos por bordes y por textura** en una misma comparación de amplitud sin
  aclararlo: la textura da 0.87–0.98 de lo que dan los bordes (10.1).

### 13.8 Límites de este paso
- **La revisión a ojo no está estandarizada.** No hay un protocolo escrito de cuándo un resultado
  revisado pasa a "aceptado"; las marcas de "dudoso" de la ventana son del usuario.
- **`signal_check` no está validado con un video sin contracciones** (13.5).

**Dónde mirar:** `visor.py`, `comparar.py`, `scripts/motion_check.py`, `scripts/signal_check.py`;
`tests/test_visor.py`, `tests/test_diagnosticos.py`; `docs/guia-salida-consola.md` (ejemplos de 613 y 068).
