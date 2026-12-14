# Medición automática de la contractilidad de geles 3D — documento técnico

Para el PA de Tecnun. Borrador en construcción (2026-12-14).

**Cómo leer este documento.** Cada sección empieza con un recuadro **En corto**, que dice qué hace ese
paso en pocas líneas. Leyendo solo los recuadros se recorre el método completo. El texto que sigue a cada
recuadro explica por qué se hace así, con la evidencia. No describe el código línea por línea: para eso
está el repositorio, y cada sección dice dónde mirar.

**Honestidad.** Cada afirmación de este documento se apoya en una medición guardada en el repositorio.
Donde algo no está probado, o se sabe que falla, se dice en el mismo lugar, no solo en la sección de
límites.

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

> **En corto:** *(se escribe al final)*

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

**Qué tan exacta es.** Se probó corriendo fotogramas reales de 063 y 466, y uno sintético, una distancia
conocida (de 0.1 a 3 px):

- **desde ~1 px, el error es de pocos %** (por ejemplo, 3 px se miden como 2.91–3.02 px);
- **por debajo de ~1 px, en un video ruidoso como 466, el método subestima**: con la configuración que se
  usa (con CLAHE), 0.5 px se miden como ~0.47 y 0.2 px como ~0.08. En 063, más limpio, sigue midiendo
  bien hasta 0.1 px;
- **con la imagen movida** (*motion blur*: la franja se desplaza durante la exposición del fotograma), lo
  que se mide es la posición media durante la exposición, no la final.

Las amplitudes reales de los videos de referencia van de ~1 a ~7 px. Las más chicas (491: 1.01 px; 063 y
268: ~1.6 px) están cerca del límite de 1 px. La prueba corre fotogramas enteros, así que es una
contracción idealizada: no reproduce la deformación real del gel.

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

> **En corto:** *(se escribe al final)*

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
equipo, MuscleMotion maneja bien. La comparación detallada se hizo en septiembre de 2026, con una versión
anterior de este método. Los conteos de la tabla son los vigentes, pero las coincidencias pico a pico que
se citan abajo son de esa medición y no se rehicieron.

| video | picos de MuscleMotion | con aviso de sus propios chequeos | este método |
|---|---|---|---|
| Video_063 | 35 | 19 | 6 |
| Video_268 | 19 | 6 | 6 |
| Video_466 | 6 | 1 | 5 |
| Video_491 | 47 | 20 | 2 |
| Video_583 | 7 | 1 | 6 |

Lo que muestra la comparación:

- **Las contracciones de este método están entre los picos de MuscleMotion.** En 063 y 268, 5 de 6
  aparecen en los dos. La diferencia son los picos de más.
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
  Video_466 el desfase con los instantes reales crece de 0.57 s en la primera contracción a 2.20 s en la
  quinta. Este método toma el tiempo de las marcas que guarda el propio video (sección 3).

**Lo que la comparación no prueba.** No hay un "patrón oro": nadie contó a mano las contracciones de
estos videos de forma independiente. Que este método dé menos picos y avise cuando no puede no demuestra
que sus números sean los verdaderos. Demuestra que son **verificables** y que los de MuscleMotion, en
estos videos, no lo son.

### 2.4 Lo que todavía no está probado
- **Inmunidad a cambios de iluminación.** Que medir bordes no se engaña con un cambio de luz es un
  argumento razonable, pero no está medido: falta un video del gel quieto con un cambio de luz o un
  parpadeo.
- **Un video sin contracciones.** El programa nunca se probó con un gel real que no late. El equipo
  confirmó que lo puede grabar.
- **Un conteo independiente a mano.** Ver el párrafo anterior. Sería la validación más directa y
  todavía no existe.
- **Amplitudes menores a ~1 px en videos ruidosos.** Se subestiman (1.3).
- **Reglas que salieron de pocos videos.** Algunas decisiones (por ejemplo, el mínimo de 40 columnas o el
  piso de 2 eventos) están medidas, pero sobre los videos disponibles. Si llegan videos muy distintos,
  hay que volver a medirlas.

**Dónde mirar:** controles y meseta en `scripts/contraction_report.py`; regresión en `tests/referencia.py`
y `tests/test_regresion.py`; comparación en `docs/comparacion-musclemotion.md` y `docs/raritos.md`.

---

## 3. Lectura del video y eje de tiempo

> **En corto:** *(se escribe al final)*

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
  pero el reporte no lo avisa. Con 0.65–4.29 % de fotogramas perdidos, puede pasar.
- **El aviso de marcas inventadas solo detecta el caso extremo** (marcas todas iguales). Un error sutil
  de la cámara, como el de los videos de Andrés, no lo detecta.
- **El caso "menos marcas que fotogramas" solo se probó con datos sintéticos**: no apareció en ningún
  video real.

**Dónde mirar:** `src/io_utils.py` (`read_pts_seconds`), `src/pipeline.py` (armado del eje y avisos),
`tests/test_tiempos.py`; detalle en `docs/base-de-tiempo-y-frames-perdidos.md` y
`data/_mediciones_fases/e8_marcas_faltantes/`, `d6_avisos/`.
