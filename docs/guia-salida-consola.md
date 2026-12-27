# Guía de la salida de consola (para analizar videos en vivo)

Escrita el 2026-10-07 y actualizada por partes hasta el 2026-10-19 (cada sección dice su fecha). Explica **todo lo que puede aparecer en pantalla** al analizar un video, qué es normal, cuándo preocuparse y qué contestar si alguien pregunta. Los ejemplos son salidas reales de Video_476 (caso limpio), Video_613 (no reportable por vibración) y Video_068 (actividad continua).

**Regla general:** lo que no aparece en pantalla igual queda guardado en los Excel (`serie_temporal_<video>.xlsx`, `contracciones_<video>.xlsx`, `movimiento_<video>.xlsx`). Para ver todo el detalle técnico también en pantalla, agregá `--verbose` al final de cualquier comando: esas líneas extra empiezan con `[detalle]`.

---

## 0. La forma fácil: la ventana

Doble clic en **`Analizar.bat`** (en la carpeta del proyecto). Se abre una ventana:
1. **Video:** botón "Elegir..." o arrastrar el archivo a la ventana. Para arrastrar hay que instalar una vez `pip install tkinterdnd2` con el entorno activado.
2. **Guardar resultados en:** se completa sola con `data\processed_data\<nombre del video>`; se puede cambiar. El nombre de esa carpeta es el que aparece en los títulos de los gráficos y de las hojas del Excel.
3. **Qué correr:** los tres pasos de la sección 1, por separado o juntos. Los pasos 2 y 3 usan el `serie_temporal_<video>.xlsx` que ya esté en la carpeta, así que se pueden repetir (por ejemplo, con otra frecuencia) sin volver a medir el gel.
4. **Opciones:** frecuencia del estimulador y detalle técnico (`--verbose`). La ventana de búsqueda del borde se agranda sola si el gel se mueve mucho (ver 2.4).
5. **Paso 4, informe (2026-10-10):** una página `informe_<carpeta>.html` en la carpeta de resultados, con el resultado en una frase, los números, los avisos y las figuras. Es un solo archivo (las figuras van adentro): se manda por mail tal cual, se abre con doble clic y se puede imprimir a PDF desde el navegador. No calcula nada: resume los Excel. Se puede marcar solo el paso 4 para armar el informe de resultados viejos.
6. **Valores con que arranca la ventana:** `configuracion.ini`, en la carpeta del proyecto (se edita con el Bloc de notas): frecuencia, pasos marcados, detalle y carpeta de resultados. A propósito no tiene parámetros del análisis.
7. **Analizar.** Abajo aparece en vivo lo mismo que en la consola: los avisos en rojo y los títulos en azul. "Detener" corta el paso en curso y "Abrir carpeta de resultados" abre la carpeta en el explorador de archivos.

La ventana no calcula nada propio: corre los mismos comandos de la sección 1, así que los números son idénticos. Si un paso falla, muestra el error y no corre los siguientes.

**Pestaña "Resultados" (2026-10-10).** La ventana tiene dos pestañas. En **Resultados** está la lista de todo lo que hay en `data\processed_data` (punto verde = reportable, rojo = no; buscador arriba; "Otra carpeta..." para mirar otra). Al elegir uno se ven el resultado en una frase, los números y los avisos (lo mismo que el informe) y el **gráfico de contracciones interactivo**: con la lupa o la rueda se hace zoom, con la cruz se desplaza, y abajo a la derecha se lee el valor bajo el mouse. **Clic en una contracción:** se marca con un círculo y aparece su ficha (instante, tipo, desvío del estimulador, amplitud en px y %, TTP, RT50, duración y si tiene alguna advertencia) y, a la derecha, su forma ampliada con inicio, pico y fin. El menú "Vista" cambia a grosor (diagnóstico) o a las figuras guardadas (ritmo, forma promedio, zona del gel, control del umbral, segundo método). Botones: guardar el gráfico como imagen, abrir la carpeta, abrir el informe (si no existe lo arma). Al terminar un análisis, "Ver resultados" lleva directo al video recién corrido. Nada de esto calcula números: todo sale de los Excel; la curva es `center_px` sin deriva con la misma ventana que usó el reporte, como en la figura 09. El botón "Claro / oscuro" cambia el tema (necesita `pip install sv-ttk`, que ya está en `requirements.txt`; sin él, la ventana se ve como antes).

**Sub-pestañas (2026-10-11, tarde).** A la derecha de Resultados hay dos sub-pestañas: **Gráfico** (el gráfico grande; debajo, una línea con el resumen de la contracción elegida) y **Números y ficha** (los números, los avisos y la ficha completa con sus botones). En Comparar, lo mismo: **Tabla** y **Gráfico**. La ventana lee los Excel ~8 veces más rápido si está instalado `python-calamine` (en `requirements.txt`; mismas tablas, comprobado en los 23 Excel), y recuerda las últimas 30 carpetas abiertas: volver a una es instantáneo.

**Detalles de la pestaña Resultados (2026-10-11).** Los números de la izquierda parten los textos largos en varias líneas (antes los avisos largos se cortaban). Debajo de la ficha hay cuatro botones: **Marcar dudosa** (o la tecla D) anota a mano que esa contracción es dudosa; se guarda aparte, en `marcas_<carpeta>.json` dentro de la carpeta del resultado, y **no cambia ningún número ni ningún Excel** (en el gráfico queda un círculo naranja y la ficha lo dice; otro clic la quita). **Fotograma** (o F) abre el fotograma del pico leído del video original, con los dos bordes medidos y la zona dibujados encima (necesita el video: lo busca donde se analizó y, si se movió, por nombre en `data\raw_videos`). **Copiar** pone la ficha en el portapapeles (se pega en Excel, Word o un mail). **Guardar...** guarda la ficha como imagen (forma de la contracción + ficha) o como texto. En "Vista" hay una nueva: **amplitud de cada contracción contra el tiempo** (de la hoja `cinetica`; sirve para ver si el gel se cansa; no ajusta ninguna tendencia).

**Pestaña "Comparar" (2026-10-11).** Se eligen 2 o más resultados (Ctrl o Shift + clic, nuevos o viejos) y "Comparar": arriba una **tabla lado a lado** (contracciones, reportable, tren, amplitud en % con su IC 95 % y en px, grupo, TTP, RT50, grosor, zona, duración, fotogramas perdidos, segundo método, avisos y marcadas dudosas); abajo la **contracción promedio de cada uno superpuesta en % del grosor en reposo** (alineada en el pico, con el mismo grupo que la amplitud informada; línea de puntos = NO reportable) y la **amplitud informada de cada uno con su IC 95 %**. Los números salen de los Excel; la curva promedio es solo un dibujo. Los resultados anteriores al 2026-10-10 no tienen IC (punto hueco y "sin IC"): se agrega corriendo de nuevo solo el paso 2, que no cambia ningún número. "Guardar tabla..." la guarda en Excel o CSV; "Guardar gráfico..." como imagen. El divisor entre la tabla y el gráfico se puede arrastrar.

**Pulsos individuales y selección (2026-10-15, pedido del equipo).** En Resultados hay una sub-pestaña nueva, **«Pulsos»**: una fila por contracción (n.º, instante, tipo, amplitud en % y px, TTP, RT50, duración y si está marcada dudosa), de la hoja `cinetica`. Clic en la fila = la misma ficha que el clic en el gráfico. En la columna «elegir» se suma o se saca cada pulso (clic en `[x]` o Espacio), y hay atajos: **los N primeros estimulados** (N elegible, 3 por defecto), **todos los estimulados**, **todos**, **ninguno**. Abajo se ven los pulsos elegidos superpuestos (en % del grosor, alineados en el pico) y su **media**, rotulada "Media de la selección: 3 de 6 pulsos": amplitud (% y px), TTP y RT50 (media de los medibles; si ninguno es medible, la cota). Es la única cuenta que hace la ventana, y es solo la media de valores por pulso que ya están en el Excel: **ningún número informado cambia** (la cifra informada sigue siendo la mediana del grupo). Al abrir un resultado arrancan elegidas las del grupo informado, o la selección guardada si hay. **Guardar selección** la deja en `seleccion_<carpeta>.json` (aparte, como las marcas dudosas); **Exportar...** guarda los pulsos elegidos y su media en Excel o CSV.

**Comparar selecciones (2026-10-15).** Arriba de Comparar, el menú **«Pulsos que se comparan»** (vale para la tabla, los pulsos y el gráfico) elige qué se compara: *los del promedio informado* (como antes), *los N primeros estimulados* de cada video, o *la selección guardada de cada uno* (si un video no tiene, usa los N primeros). Con las dos últimas se dibujan los pulsos de cada video (finos) y su media (gruesa), en el panel de amplitud aparece la media como un rombo al lado de la amplitud informada, y la tabla suma cinco filas (qué pulsos entraron y su media de amplitud %, px, TTP y RT50). "Guardar tabla..." las incluye. La sub-pestaña **«Pulsos elegidos»** lista cada pulso elegido de cada video (instante, tipo, amplitud, TTP, RT50, duración) y se guarda con "Guardar pulsos...". En el gráfico, el menú **«Vista»** tiene, además de *Forma y amplitud*: **Forma normalizada** (la media de cada video dividida por su máximo: compara la subida y la relajación sin importar el tamaño), **TTP y RT50 de cada pulso** (punto lleno = medible; triángulo hueco = no medible a 30 fps, el valor real está por debajo; raya = media de los medibles) y **Amplitud pulso a pulso** (en orden de tiempo: ¿se mantiene o cae?).

**Atajos de teclado (2026-10-11).** Ctrl+Enter analiza; Ctrl+1 / 2 / 3 cambian de pestaña. En Resultados: ← y → pasan a la contracción anterior o siguiente, D marca o desmarca dudosa, F abre el fotograma, Ctrl+C copia la ficha, Ctrl+F va al buscador, F5 actualiza la lista y Ctrl+S guarda el gráfico. Las letras y flechas no actúan mientras se escribe en un campo de texto.

**Una carpeta entera de videos (2026-10-10).** En "o una carpeta entera" se elige una carpeta en vez de un video: se corren los pasos marcados sobre **todos** sus videos (`.mp4`, `.avi`, `.mov`), uno detrás del otro, con los mismos comandos de siempre. "Guardar resultados en" pasa a ser la carpeta madre (por defecto `data\processed_data`): adentro queda una subcarpeta por video, como siempre, más una tabla `resumen_carpeta_<fecha>.xlsx` (y `.csv`). Si un video falla, queda anotado en la tabla y se sigue con el siguiente. Ver 1b.

## 1. Comandos (copiar y pegar)

Abrir PowerShell en la carpeta del proyecto y activar el entorno:

```
cd "C:\Users\Franco Rita\Facultad\Espana\Análisis_de_Datos\gel_contractility_git\Gel_Contractility"
.venv\Scripts\Activate.ps1
```

Para cada video, **cambiar solo la primera línea** (el nombre del archivo, sin `.mp4`). Se supone que el video está en `data\raw_videos\`, al lado de `Video_prueba.mp4`.

```
$v = "Video_XXX"
```

**Paso 1: medir el gel en cada fotograma** (tarda unos minutos):

```
python main.py --video "data\raw_videos\$v.mp4" --output-dir "data\processed_data\$v" --base-tiempo pts
```

**Paso 2: buscar las contracciones.** Si saben a qué frecuencia estaba el estimulador (por ejemplo 0.1 Hz):

```
python scripts\contraction_report.py --input "data\processed_data\$v\serie_temporal_$v.xlsx" --frecuencia-estimulo 0.1
```

Si no lo saben, el mismo comando sin `--frecuencia-estimulo 0.1`. Si hubo dos frecuencias en el mismo video: `--frecuencia-estimulo 0.1 0.2`.

**Paso 3 (opcional): confirmar el movimiento por otro método.** Mide la imagen entera sin usar los bordes y tarda unos minutos más:

```
python scripts\motion_check.py --video "data\raw_videos\$v.mp4" --serie "data\processed_data\$v\serie_temporal_$v.xlsx"
```

Si el gel se mueve mucho, el paso 1 lo detecta y se agranda la ventana solo (ver 2.4): no hay que repetir nada.

Todos los resultados quedan en `data\processed_data\<video>\`.

## 1b. Una carpeta entera (tabla resumen)

```
python scripts\procesar_carpeta.py --carpeta "data\raw_videos\RARITOS-20260904T171415Z-1-001\RARITOS"
```

Opciones: `--frecuencia-estimulo 0.1` (se pasa a todos los videos: solo si vale para todos), `--pasos "1 2 3 4"` (también el paso 3), `--pasos "2 4"` (solo el reporte y el informe, sobre series ya hechas), `--pasos 4` (solo los informes). Por defecto, los de `configuracion.ini` (`1 2 4`), `--salida <carpeta>` (por defecto `data\processed_data`), `--recursivo` (busca también en subcarpetas), `--verbose`.

No calcula nada propio: para cada video corre los pasos de arriba y después **lee** los Excel que quedaron. Además de lo de siempre, en cada carpeta de video queda `consola_<video>.txt` con todo lo que se imprimió. Al final imprime la tabla y la guarda en `resumen_carpeta_<fecha>.xlsx`, una fila por video:

| columna | qué es |
|---|---|
| `estado` | OK, o ERROR y por qué (si falló un paso, se sigue con el próximo video) |
| `eventos`, `reportable`, `motivo_no_reportable` | lo del renglón `RESULTADO` |
| `tren`, `periodo_s`, `periodo_err_s`, `frecuencia_Hz`, `n_estimulados`, `captura_pct` | el tren de estímulo, si hay (hoja `trenes`) |
| `amplitud_pct`, `amplitud_px`, `amplitud_grupo` | la cifra de `CONTRACTILIDAD` y de qué grupo es (estimulados o todos) |
| `roi_cumple`, `half_window` | si la zona cumple el criterio y qué ventana de búsqueda se usó (±15 o ±30) |
| `n_avisos`, `avisos` | los renglones AVISO y NO REPORTABLE que se imprimieron (completos en `consola_<video>.txt`) |
| `informe` | dónde quedó el informe HTML del video (si se corrió el paso 4) |

---

## 1c. Videos con el borde poco nítido: `--metodo textura` (2026-10-16)

Para videos donde el método de bordes da 0 eventos porque el borde no es un escalón nítido (los 4K de Andrés). Mide el corrimiento de la textura de la franja, sin bordes. El paso 2 es el mismo. En la ventana: "Método de medición: textura". El paso 3 no se usa con textura.

```
python main.py --video "data\raw_videos\Videos_Andres\40V\1.mp4" --metodo textura --output-dir "data\processed_data\40V_1"
python scripts\procesar_carpeta.py --carpeta "data\raw_videos\Videos_Andres" --recursivo --metodo textura --frecuencia-estimulo 0.1
```

Lo que imprime el paso 1 con textura:

| renglón | qué significa |
|---|---|
| `Procesando ... (metodo: TEXTURA, sin bordes)` | se usa textura, no bordes |
| `El gel está VERTICAL ... se gira 90°` | igual que con bordes |
| `AVISO: orientación dudosa ...` / `AVISO: el gel parece MAS OSCURO que el fondo ...` | igual que con bordes (ver "Avisos posibles de `main.py`") |
| `video grande: se mide achicado x0.50` | video de más de 1920 px (4K): se mide a la mitad, mucho más rápido; todo se informa en píxeles del original. `--resolucion-completa` lo evita (~16–23 min por video en la notebook, medido 2026-10-17) |
| `AVISO: los intervalos entre fotogramas son todos iguales` | el archivo no trae los tiempos reales de la cámara (pasa en los de Andrés): el período puede salir corrido (~10.10 s en vez de 10.00) |
| `franja del gel: filas ..., columnas ... (grosor aprox. N px)` | dónde se midió y el grosor aproximado (ancho de la franja a media altura de brillo), con el que se calcula el % |
| `corrimiento por textura: rango X px` | cuánto se movió la franja en todo el video |

**Aviso del paso 2 con textura (2026-10-19):** `AVISO: respuesta chica para el metodo de textura (X px, N x el ruido ...)`. Sale debajo de BASAL cuando el conteo es reportable pero la amplitud es menor que 1.5 px o menor que 10 veces el ruido. Quiere decir que la amplitud puede variar ~15–20 % y el veredicto puede cambiar con la resolución (medido: 10V_1 y 40V_3 lo dan; 20V_3 y 40V_1 no). No cambia ningún número; se informa con cautela. También queda en la columna `aviso_textura_chica` de la hoja `resumen_*`.

Figura de control: `00_franja_textura_<video>.png`. Límites y validación: `data/_mediciones_fases/textura/LEEME.md`.

## 2. Paso 1: `main.py`

### Ejemplo limpio (Video_476)

```
Procesando data\raw_videos\Video_476_EXP5_FAPS5_40V.mp4 ...
Zona analizada del gel: columnas 981 a 1249 (268 px de ancho)
  variacion del grosor dentro de la zona: 2.64% (aceptable hasta 6%) -> OK
  nota: la camara perdio ~42 fotogramas (1.9%). El eje de tiempo usa las marcas de tiempo del video, asi que los tiempos siguen siendo correctos.
Fotogramas: 2165 | sin borde (descartados): 0 | dudosos: 0
Medidas en pixeles (sin calibrar a mm, a proposito: los videos no tienen todos el mismo aumento).
Archivos en data\processed_data\Video_476:
  serie_temporal_<video>.xlsx
  00_roi_profile_Video_476_EXP5_FAPS5_40V.png
```

### Línea por línea

**`Zona analizada del gel: columnas A a B`**
El programa elige solo un tramo del gel para medir: la parte central y plana, lejos de los anclajes. Las columnas son la posición horizontal en la imagen, en píxeles, contadas desde la izquierda.
- *Normal:* algunos cientos de px. Que sea angosta no es un problema; en 063 son 164 px y el resultado es excelente.
- *Si preguntan "¿por qué no mide todo el gel?":* cerca de los anclajes el gel se ensancha y lo que se deforma ahí depende del anclaje, no de las células. Se mide donde el gel es uniforme.
- *Para verlo:* la figura `00_roi_profile`. La franja verde es la zona elegida.

**`variacion del grosor dentro de la zona: X% (aceptable hasta 6%) -> OK`**
Cuánto cambia el ancho del gel de un extremo al otro de la zona elegida. Es el **chequeo de que la zona es buena**.
- *Normal:* menos de 6 %. En los videos medidos va de 0.3 % a 5.9 %.
- *Si dice NO CUMPLE:* aparece también un AVISO (ver abajo). Mirar `00_roi_profile` antes de creer los números.

**`nota: la camara perdio ~N fotogramas (X%)...`**
Durante la grabación se saltearon algunos fotogramas; es común (1–2 % en casi todos los videos). **No afecta a los resultados**, porque los tiempos salen de las marcas de tiempo que el video guarda para cada fotograma, no de contar fotogramas.
- *Si preguntan:* "la cámara a veces se saltea un cuadro; el programa lo sabe y usa la hora real de cada cuadro".

**`Fotogramas: N | sin borde (descartados): 0 | dudosos: 0`**
Cuántos fotogramas tiene el video y en cuántos no se pudo encontrar el borde del gel.
- *Normal:* 0 y 0.
- Un fotograma sin borde **no se rellena ni se inventa**: queda vacío.
- Si hay más del 1 % aparece el aviso de 2.4.

**`Medidas en pixeles...`**
Siempre aparece. No se convierte a milímetros porque no todos los videos se graban con el mismo aumento. Por eso la cifra principal es un **porcentaje del grosor del gel**, que sí se puede comparar entre videos.

**`Archivos en ...`**
Dónde quedó todo:
- `serie_temporal_<video>.xlsx`: la posición de los dos bordes del gel en cada fotograma.
- `00_roi_profile_...png`: la figura de la zona elegida.

**Gel vertical (2026-10-15).** Si el gel está vertical en el video, `main.py` lo detecta solo y dice `El gel está VERTICAL en el video: cada fotograma se gira 90°`. Todo lo demás (zona, bordes, figuras) se ve ya girado: "arriba/abajo" pasa a ser "izquierda/derecha" del video. Si la orientación es **dudosa** (cociente entre 0.4 y 2; desde 2026-11-15) ya no afirma "VERTICAL": dice `AVISO: orientación dudosa ...` y, desde el paso 5 (2026-12-13), **no gira**: si el gel está vertical, volver a correr con `--rotar 90`. Pasa con fondo claro (los 17 de Zelie, gel horizontal: antes se giraban por error).

### Avisos posibles de `main.py` (solo aparecen si hay que hacer algo)

| aviso | qué significa | qué hacer |
|---|---|---|
| `el grosor varia X% dentro de la zona (mas del 6% aceptable). Puede que incluya el ensanchamiento cerca de un anclaje` | la zona elegida no es uniforme | mirar `00_roi_profile`; si hace falta, elegir la zona a mano agregando `--x-start A --x-end B` |
| `zona elegida a mano (--x-start/--x-end)` | se forzó la zona a mano | usarla solo si la automática falla, y anotarlo al informar. Si además dice que es más angosta que el mínimo o que varía más del 6 %, elegir otra; con `--exigir-roi` el análisis se corta |
| `la zona no incluye la parte mas angosta del gel (la cintura)` | se eligió un tramo raro | mirar `00_roi_profile` |
| `no se encontro una zona plana del gel con el criterio normal; se uso uno mas flojo` | el gel no tiene un tramo uniforme claro (desenfoque, forma rara) | no confiar en los números sin mirar la figura |
| `nota: el borde se sale de la ventana de +-15 px ... Se vuelve a procesar con +-30 px` | más del 20 % de los fotogramas con bordes en el límite, o más del 1 % **sin borde** (los dudosos no cuentan, desde 2026-12-13). Si ±30 no mejora, sale `nota: +-30 px no mejora ...: se queda con +-15 px`. Lo más común: el gel se mueve mucho (ver 2.4). También pasa si no hay un borde nítido (Zelie) | nada si el gel se mueve mucho; si además hay avisos de poco contraste o de gel oscuro, no confiar en los números |
| `AVISO: orientación dudosa (cociente X ...)` (2026-11-15) | no está claro si el gel está horizontal o vertical; en la duda el video **no se gira** (paso 5, 2026-12-13). Validados: horizontales 2.8–13.8, verticales 0.04–0.09; Zelie (fondo claro, horizontal) 0.47–0.96 | mirar la figura 00; si el gel está vertical, volver a correr con `--rotar 90` |
| `AVISO: el gel parece MAS OSCURO que el fondo ...` (2026-11-15) | tres cuartos de la imagen son claros (percentil 25 del brillo ≥ 110; validados 1–78, Zelie 139–149), o la franja medida casi no se distingue de lo que la rodea (contraste < 0.30; validados ≥ 0.54, Zelie 0.09–0.13). El programa busca un gel claro sobre fondo oscuro | los números de esa corrida pueden no ser del gel: no usarlos sin mirar la figura 00. Si el gel es oscuro sobre fondo claro, el aviso sugiere volver a correr con `--gel-oscuro --metodo textura` (en la ventana: casilla "Gel oscuro" y método "textura"; `docs/requisitos-de-uso.md`, B1). Con la opción puesta el aviso puede seguir saltando (la imagen invertida tiene poco contraste: Zelie 0.16–0.23) |
| `AVISO: --gel-oscuro con el metodo de bordes NO funciona ...` (2026-11-26) | se pidió `--gel-oscuro` sin `--metodo textura`. Con la imagen invertida el borde es demasiado suave (Zelie, variante C de `zelie_rescate/`) | volver a correr con `--metodo textura` |
| `N% de los fotogramas sin borde o dudosos` o `en el N% de los fotogramas hay bordes pegados al limite` (después de ±30) | el borde sigue sin encontrarse bien | no confiar en los números; mirar la hoja `diagnostics` (`frame_quality`, `n_bordes_en_limite`) |
| `la camara perdio ... y el eje de tiempo se armo con fotograma / fps` | se corrió sin `--base-tiempo pts` | volver a correr con `--base-tiempo pts` |
| `el video no trae marcas de tiempo usables` | el archivo no guarda la hora de cada cuadro | los tiempos pueden estar algo comprimidos si se perdieron cuadros; avisarlo |
| `el video trae N marcas de tiempo para M fotogramas` | el archivo guarda la hora de menos cuadros de los que tiene (grabación cortada, otro equipo) | todo el eje sale de fotograma / fps; igual que la línea de arriba |
| `los intervalos entre fotogramas son todos iguales` (2026-10-10) | el archivo probablemente trae tiempos inventados (todos 1/fps), no los de la cámara: si se perdieron fotogramas, no se puede saber | pedir el video original. En los 11 videos validados solo el 35–50 % de los intervalos son iguales |
| `la parte mas angosta del gel abarca solo N px seguidos` (2026-10-10) | la cintura es más corta que el ancho mínimo de la zona (120 px): la zona no puede ser plana y ancha a la vez | mirar `00_roi_profile`. En los validados la cintura abarca 150 px o más |
| `los bordes del gel tienen poco contraste` (2026-10-10) | la nitidez del borde en la zona es menor que 12 (validados: 18–51) | revisar enfoque e iluminación; el resultado va a ser más ruidoso |

### 2.4 Ejemplo: el gel se mueve mucho (Video_068)

```
Zona analizada del gel: columnas 391 a 542 (151 px de ancho)
  variacion del grosor dentro de la zona: 0.28% (aceptable hasta 6%) -> OK
  nota: el borde se sale de la ventana de +-15 px (68% de los fotogramas con bordes en el limite, 19% sin borde). Lo mas comun es que el gel se mueva mucho; tambien pasa si no hay un borde nitido. Se vuelve a procesar con +-30 px.
  nota: la camara perdio ~44 fotogramas (2.3%). ...
Fotogramas: 1843 | sin borde (descartados): 0 | dudosos: 0
```

**Qué pasa:** para encontrar el borde, el programa lo busca en una ventana de ±15 px alrededor de donde espera que esté. En 068 el gel se mueve ±10 px todo el tiempo y el punto de partida está corrido, así que en muchos fotogramas el borde queda fuera de esa ventana. El programa lo nota porque los bordes que encuentra quedan pegados al límite de la ventana, y vuelve a medir con ±30 (tarda el doble). En 068 eso deja **0** fotogramas sin borde.
**Ojo:** puede pasar sin fotogramas sin borde (341: 0 %, pero 34 % con bordes en el límite y 16 eventos en vez de 22). Por eso se cuentan los bordes en el límite y no solo los fotogramas perdidos. No se usa ±30 para todos porque en 466 la ventana grande agarra otro borde.
**Si preguntan:** "el gel se mueve mucho y el programa lo buscaba en una ventana muy chica; la agrandamos".

---

## 3. Paso 2: `contraction_report.py`

### Ejemplo limpio (Video_476, 6 contracciones estimuladas a 0.1 Hz)

```
==========================================================================
Video_476   (2165 fotogramas, 73.1 s, 30.00 fps)
  las contracciones mueven la franja hacia ABAJO en la imagen
  ruido de fondo de la senal: 0.115 px

  RESULTADO: 6 contracciones  (conteo confiable)
    umbral: 9.4 x ruido, dentro de la zona estable k = 7.1-12.5, con 0 falsos de control
    momentos (s): 11.32, 21.40, 31.36, 41.39, 51.36, 61.36
    tiempo tipico entre eventos: 9.998 s  (0.1000 Hz)
    amplitud mediana (todos los eventos): 1.691 px
  CALIDAD DE LA RESPUESTA: CON RESERVA -> la contraccion es 14.7 veces el ruido (entre 10 y 15). Con reserva NO quiere decir que la medicion este mal: ...

  RITMO (estimuladas vs espontaneas, por el reloj del estimulador)
    busqueda libre: tren periodico a 0.1000 Hz, no se configuro ninguna frecuencia  [6 de 6 pulsos, p = 0.001]
    periodo: 10.00051 +- 0.00260 s  (0.09999 Hz) | capturados 100% | tren de 11.3 a 61.3 s
    estimuladas: 6 | espontaneas: 0

  CONTRACTILIDAD (estimulados, 6 eventos)
    amplitud (mediana): 0.64 % del grosor en reposo = 1.69 px  (IC 95 % de la mediana 0.6116-0.6614 %)
    TTP (inicio -> pico): menos de 155 ms  (2.5 fotogramas)
    RT50 (pico -> 50 % de relajacion): menos de 167 ms  (2.5 fotogramas)
    (con menos de 5 fotogramas no se puede dar un valor, solo un maximo: la contraccion es mas rapida que la camara)

Archivos en data\processed_data\Video_476:
  contracciones_<video>.xlsx
  05_estabilidad_umbral_Video_476.png
  09_contracciones_Video_476.png
  10_ritmo_Video_476.png
  11_cinetica_Video_476.png
```

### Encabezado

**`Video_476 (2165 fotogramas, 73.1 s, 30.00 fps)`**
Duración y velocidad de la cámara. La cámara graba siempre a **30 fotogramas por segundo**, o sea un cuadro cada 33 ms.

**`las contracciones mueven la franja hacia ABAJO / ARRIBA en la imagen`**
Qué se mide: cuando el tejido se contrae, **toda la franja del gel se desplaza** y el programa sigue la posición de su centro. Este renglón dice hacia qué lado se mueve en la pantalla. El programa lo deduce de los datos; no se le dice de antemano.
- *Normal:* ABAJO en 476, 613, 063 y Video_prueba; ARRIBA en 068, 341 y 491. Depende de cómo está montado el gel y de qué lado tira el tejido.
- *Si preguntan "¿por qué no miden cuánto se afina?":* el desplazamiento es mucho más grande y más limpio que el cambio de grosor, que en algunos videos ni siquiera se distingue del ruido.
- Si el reporte es NO REPORTABLE, dice "los eventos mueven..." en vez de "las contracciones".

**`ruido de fondo de la senal: X px`**
Cuánto "tiembla" la medición cuando el gel está quieto: es la vara para decidir qué es una contracción.
- *Normal:* 0.02–0.12 px, una fracción de píxel.
- *Preocupante:* varios px (068 da 3.7 px), porque significa que el gel nunca está quieto. Ver el ejemplo de 068.

### Notas y avisos posibles (debajo del encabezado)

| texto | qué significa | ¿preocupa? |
|---|---|---|
| `nota: N evento(s) muy cerca del principio o del final del video` | ese evento se mide con menos contexto alrededor | no; está marcado en el Excel (columna `junto_al_borde`) |
| `nota: N fotograma(s) dudosos (LOW_QUALITY)` | fotogramas donde el borde se vio peor | poco, si son pocos |
| `AVISO: N fotograma(s) sin medida` | hay huecos sin dato | si son muchos, mirar la hoja `diagnostics` de la serie |
| `AVISO: N contraccion(es) con un fotograma sin medida en el pico` | el instante y el tamaño de esa contracción son inciertos | revisarla en el Excel (`junto_a_hueco`) |
| `AVISO: el conteo cambia segun la ventana usada para quitar la deriva` | el resultado depende de un ajuste interno | el conteo sale NO REPORTABLE |
| `AVISO: la ventana ... se fijo a mano mas corta` | solo si alguien usó `--win-s` a mano | no usar `--win-s` |

**Avisos del final del reporte (2026-11-15; solo texto, no cambian ningún número).** Salen después de BASAL y de RESPUESTA FORZADA, y quedan en la columna `avisos` de la hoja `resumen_*`:

| texto | cuándo sale | qué hacer |
|---|---|---|
| `AVISO: video muy corto (X s; menos de 20 s)` | el video dura menos de 20 s (Zelie 008, 010, 012, 016; los demás duran 28 s o más) | un NO REPORTABLE ahí no quiere decir que no haya contracciones; grabar más largo |
| `AVISO: video corto para confirmar el tren del estimulador` | se dio la frecuencia y el video dura menos que 10 s basales + 4 pulsos (a 0.1 Hz: 50 s) | no se puede confirmar el tren; grabar 60–70 s |
| `AVISO: N contraccion(es) en que una parte de la zona casi no se movio` | en ese instante, un tercio de la zona medida se movió menos del 20 % que el tercio que más se movió (o hacia el otro lado) | mirar el video en los instantes que nombra: puede ser una burbuja o algo que pasó por delante, o una contracción local de verdad. El conteo no cambia. Está en el Excel (`movimiento_parcial`) |
| `AVISO: muy pocos eventos (N)` | conteo confiable de 1 o 2 (491; Zelie 005, 006, 014 y 015 por textura) | mirar la figura 09: puede ser un salto o un pico suelto y no una contracción (006 y 015: el gel late sin parar y lo que cuenta es otra cosa) |
| `AVISO: se dio la frecuencia de estimulo pero hay N evento(s), menos de 4` | conteo confiable de 1–3 con `--frecuencia-estimulo`: no aparece la sección RITMO (en ninguno de los 37 videos medidos) | la amplitud informada es la de todos los eventos, sin separar estimuladas de espontáneas |
| `AVISO: respuesta forzada NO VALIDADA a esta frecuencia` | la respuesta forzada corrió con un período fuera de 0.1 Hz ± 10 % | no usar su "hay / no hay respuesta": solo se validó a 0.1 Hz (a 1 Hz dice que no con latidos claros, Zelie 009) |
| `AVISO: la respuesta forzada se evaluo solo a X Hz` | se dieron dos frecuencias y el conteo es NO REPORTABLE: solo se mira la primera | para ver la otra, repetir el paso 2 con esa frecuencia sola |
| `AVISO: en N fotogramas el gel se corrio mas de lo que este metodo puede medir` | con `--metodo textura`, el corrimiento pasó el límite y se recortó | no informar la amplitud de ese video |

### `RESULTADO`: el renglón más importante

Hay tres casos posibles:

1. **`RESULTADO: N contracciones (conteo confiable)`**: el número se puede informar.
   (Con `--k` fijado a mano, desde 2026-11-15: solo dice "confiable" si ese umbral cae dentro de una zona estable, y agrega "(fijado a mano)"; si cae fuera, sale NO REPORTABLE con el motivo "el umbral k = X se fijo a mano y queda fuera de la zona estable". La ventana nunca fija `--k`.)
2. **`RESULTADO: NO REPORTABLE -> motivo`**: el número **no** se informa (ver el ejemplo de 613).
3. **`RESULTADO: no se detectaron contracciones`**: el control salió bien y no hay nada.

**Cómo decide (para explicarlo en simple):** el programa busca picos que sobresalgan del ruido y prueba muchos umbrales, desde 3 hasta 24 veces el ruido. En cada uno hace un **control**: busca picos también en la señal dada vuelta. Una contracción va hacia un solo lado, así que lo que aparece del lado contrario es ruido o vibración (los "falsos de control"). El conteo es confiable solo si existe una **zona estable**: un rango de umbrales donde el número de contracciones no cambia y los falsos son 0. Es la figura `05_estabilidad_umbral`.
- **`umbral: 9.4 x ruido, dentro de la zona estable k = 7.1-12.5, con 0 falsos de control`**: el umbral elegido está en el medio de esa zona. Que la zona sea ancha significa que el resultado no depende del umbral.
- **`(hay otra zona estable con 5 eventos...)`**: aparece en algunos videos (063). Se usa la de umbral más bajo, porque al subir el umbral se empiezan a perder contracciones reales.
- **`CALIDAD DE LA RESPUESTA`** (desde 2026-12-13; solo con conteo confiable): cuántas veces el ruido mide
  la contracción (amplitud mediana ÷ ruido de fondo) y qué se puede informar:
  - **SIN RESERVAS** (≥ 15): como los videos validados (20–66). Conteo y amplitud se informan.
  - **CON RESERVA** (10–15): **no es una medición mala.** La contracción se ve y el conteo es confiable;
    lo único que pasa es que todavía no hay videos de prueba en esa franja que confirmen la amplitud. Se
    informa igual, aclarando "con reserva". Ejemplos: 476 (14.7) y 491 (14.9) hasta el 2026-12-14; con el arreglo del borde dan 15.1 y 15.2 y quedan "sin reservas", justo en el corte.
  - **NO MEDIBLE** (< 10): el conteo se puede usar, pero la amplitud no es confiable y no conviene
    informarla (40V_3, 9.5).
  Con `NO REPORTABLE` no hay veredicto: manda eso. Medido en `data/_mediciones_fases/veredicto_calidad/`.
- **`momentos (s)`**: cuándo empezó cada contracción, en segundos desde el inicio del video.
- **`tiempo tipico entre eventos`**: la mediana del tiempo entre una contracción y la siguiente. En 476: 10 s = 0.1 Hz, igual que el estimulador.
- **`amplitud mediana (todos los eventos): X px`**: cuánto se desplaza la franja, en píxeles, mezclando estimuladas y espontáneas. Para informar, usar la de la sección CONTRACTILIDAD. Sirve solo para comparar videos con el mismo aumento. Para comparar entre videos se usa el % de la sección CONTRACTILIDAD.

### `RITMO`: estimuladas vs espontáneas

El estimulador dispara como un reloj (cada 10 s a 0.1 Hz); las contracciones espontáneas no siguen ese reloj. El programa busca un tren de contracciones que caiga sobre ese reloj, dentro de un fotograma de error.
- **`busqueda dirigida a 0.1 Hz`**: se le pasó la frecuencia con `--frecuencia-estimulo`. **`busqueda libre`**: no se le pasó y busca cualquier ritmo regular.
- **`[6 de 6 pulsos, p = 0.001]`**: 6 contracciones cayeron en 6 pulsos posibles del reloj. `p` es la probabilidad de que eso pase por casualidad: **0.001 es el mínimo posible = clarísimo**. Un `p` alto (0.9 en 613) significa que no hay ritmo.
- **`periodo: 10.00051 +- 0.00260 s`**: el período medido con su error. Que dé 10.000 s con un error de 3 ms muestra que el método mide el tiempo con precisión.
- **`capturados 100%`**: el tejido respondió a todos los pulsos. Si da menos, hubo pulsos sin contracción.
- **`estimuladas: 6 | espontaneas: 0`**: la clasificación final.
- **`dudosas`**: (si aparecen) contracciones cerca de un pulso pero un poco corridas, con un tamaño parecido a las del tren.
- **`sacado del tren`**: (si aparece) una contracción que coincide con un pulso por casualidad pero es distinta en tiempo **y** en tamaño. Video_prueba tiene una en 4.82 s.
- Para que haya tren hacen falta al menos 4 contracciones estimuladas.

### `CONTRACTILIDAD`: las cifras a informar

Si hay tren, son las de las **estimuladas**; si no, las de todos los eventos.
- **`amplitud (mediana): 0.64 % del grosor en reposo`**: **la cifra principal** (la **mediana** de las contracciones del grupo; desde 2026-10-15 la consola, el informe y la ventana dicen "mediana" donde lo es, y "promedio" o "media" solo cuando es una media). Cuánto se desplaza el gel en cada contracción, como porcentaje de su grosor. Se puede comparar entre videos aunque tengan distinto aumento. Valores medidos: 0.4 % a 2.3 %. Al lado va lo mismo en px, del mismo grupo (solo comparable a igual aumento). **IC 95 % de la mediana** (2026-10-10): entre qué valores está la mediana con 95 % de confianza, por bootstrap (se remuestrean los eventos 2000 veces, con semilla fija: siempre da lo mismo). Con 5–6 eventos es grueso; sirve para ver si dos videos se distinguen. TTP y RT50, cuando son medibles, llevan el suyo. El rango intercuartil sigue en el Excel y con `--verbose`.
- **`TTP (inicio -> pico)`**: cuánto tarda la contracción en llegar al máximo. **`RT50`**: cuánto tarda en relajarse a la mitad.
- **`menos de 155 ms (2.5 fotogramas)`**: la subida ocurre en 2 o 3 cuadros de cámara, así que el programa **no da un valor inventado**, solo el máximo posible. Para dar un valor hacen falta al menos 5 fotogramas.
- *Si preguntan "¿por qué no da el TTP?":* "la contracción es más rápida que la cámara (30 cuadros por segundo). Para medirlo habría que grabar a 200–300 cuadros por segundo".
- En videos más lentos (466, 583, 491) sí sale un valor, por ejemplo `TTP: 570 ms (mediana de 2 medibles; intervalo [386, 1068] ms)`. El intervalo es el rango donde está el valor verdadero, considerando que la cámara muestrea cada 33 ms.

### `BASAL` (desde 2026-10-15)

    BASAL (primeros 10.0 s; el programa no sabe cuando empezo el estimulo)
      17 contraccion(es) en 10.0 s; amplitud mediana 0.71 %; frecuencia mediana 1.76 Hz (IQR 1.67-1.77); actividad basal 0.67 % del grosor

Los primeros segundos del video; en el protocolo de Tecnun (los primeros ~10 s sin estímulo) es lo que pasa antes de que arranque el estimulador. Desde 2026-11-15 el título no lo afirma: si el reporte encontró el tren dice `BASAL (0 a X s: hasta la primera contraccion estimulada)`; si lo encontró y empieza después de 10 s, `BASAL (primeros 10.0 s, antes de la primera contraccion estimulada)` (desde 2026-12-14); si no, `BASAL (primeros 10.0 s; el programa no sabe cuando empezo el estimulo)`. La basal va de 0 s hasta **el menor entre 10 s, el inicio de la primera estimulada y el final del video**.
- **Contracciones, frecuencia y amplitud:** las espontáneas que caen en la basal (frecuencia = mediana de las frecuencias instantáneas; IQR desde 4 contracciones; amplitud = mediana). Solo si el conteo del video es reportable; si no, dice **"no contable"**.
- **Actividad basal:** cuánto se mueve la franja en la basal sin detectar nada: el valor que no supera el 95 % de los fotogramas (percentil 95 del movimiento sin deriva), en % del grosor. Video quieto: 0.02–0.2 %. Tejido que se mueve todo el tiempo: 068 da 2.1 %. Sirve aunque no se puedan contar contracciones.
- Si una contracción está pegada al inicio del video, lo dice (su amplitud es menos segura; 063, la de 0.31 s).

Va también a la hoja `basal_*` del Excel, al informe y a la ventana (Números y Comparar). Los resultados anteriores al 2026-10-15 no la tienen: aparece al rehacer solo el paso 2, que no cambia ningún otro número.

### `RESPUESTA FORZADA` (desde 2026-10-19; solo con `--frecuencia-estimulo` y conteo NO REPORTABLE)

    RESPUESTA FORZADA (al reloj del estimulador; NO es un conteo)
      periodo 10.09 s (1/0.1 Hz +-2 %) | senal plegada: SNR 12.6 contra 7.1 del mejor de 40 periodos de control, p = 0.024
      HAY respuesta al estimulo: 6 de 6 pulsos por encima de los controles (0.26 px)
      amplitud (mediana de los pulsos): 0.022 % del grosor = 0.44 px  (franja hacia ABAJO)
      cinetica de la respuesta al estimulo (pulso a pulso; NO es un conteo, el RESULTADO sigue NO REPORTABLE):
        TTP 214 ms (IC95 160-263 ms), 6 de 6 pulsos medibles | RT50 234 ms (IC95 201-287 ms), 6 de 6 pulsos medibles   (sobre 6 pulsos que responden)

Cuando no se pueden contar las contracciones (ruido, sacudidas), pero se sabe cada cuánto dispara el estimulador, se mira la señal **en los instantes del estimulador** y se compara con momentos sin estímulo.
- **¿Hay respuesta?** Se superponen todos los ciclos (la señal "plegada" al período) y se mira cuánto sobresale el pico (SNR). Lo mismo con 40 períodos falsos. `p = 0.024` es el mínimo posible: ninguno de los 40 falsos sobresale tanto. Hay respuesta si p ≤ 0.05.
- **Período:** el del tren si se encontró; si no, el de la frecuencia configurada ±2 % (los videos de Andrés dan 10.10 s).
- **Pulsos que responden:** cuántos pulsos superan el percentil 95 de la misma medida hecha en instantes sin pulso.
- **Amplitud:** mediana de los pulsos, en % del grosor y px. Cerca del límite (pulsos de ~3 × el ruido) sale ~10–30 % alta.
- **Cinética de la respuesta al estímulo** (desde 2026-10-27): TTP y RT50 **de cada pulso que responde**, con las mismas reglas que el reporte normal (el pico es el primer fotograma que llega al 95 % del máximo; hace falta que la subida —o la bajada a la mitad— abarque al menos 5 fotogramas). Lo que se informa es la **mediana de los pulsos medibles**, con su intervalo de confianza del 95 %, y solo si es medible al menos la mitad de los pulsos que cruzan el nivel; si no, sale la **cota** (`TTP < 133 ms`), igual que en el reporte normal. Es un **número aparte**: no cambia el veredicto NO REPORTABLE ni ningún otro número, y no es un conteo. Está validado contra los videos reportables: la mediana pulso a pulso da lo mismo que el reporte normal dentro del 5 % (466 +1 %/−3 %, 583 +2 %/−1 %). **No** se usa la forma promedio de los pulsos: da +42 % en 466. Detalle: `data/_mediciones_fases/cinetica_forzada/LEEME.md`.
- **No es un conteo:** no ve espontáneas y el RESULTADO sigue NO REPORTABLE. Los pulsos quedan en la hoja `forzada_*`, ahora con el TTP y el RT50 de cada uno.
- Si dice `no hay respuesta al estimulo distinguible de los controles` (613, 068): no hay respuesta medible a esa frecuencia.
- **Solo está validada a 0.1 Hz** (2026-11-15). Con otra frecuencia (fuera de ± 10 %) no afirma "no hay respuesta": dice `la prueba NO esta validada a esta frecuencia` y agrega un AVISO. A 1 Hz daba "no hay respuesta" con latidos de 73 veces el ruido (Zelie 009).
- `RESPUESTA FORZADA: no se pudo evaluar -> el video dura X s ...` (2026-11-15): el video es más corto que los 8 s desde donde se empieza a mirar. Antes el reporte se caía sin guardar nada; ahora avisa y sigue.
- También aparece en el informe HTML (fila "Respuesta forzada" y en la frase del resultado), en la ventana (Números y Comparar) y en la tabla de una carpeta (columnas `forzada_p`, `forzada_pulsos`, `forzada_amplitud_pct`, `forzada_amplitud_px`, `forzada_ttp_ms`, `forzada_rt50_ms`; en la consola, columna "forzada": px y pulsos que responden, o "no").

### `ESTIMULADOR` (solo si se pasó `--frecuencia-estimulo`)

```
ESTIMULADOR (Video_prueba): configurado 0.1 Hz, medido 0.10000 +- 0.000023 Hz -> indistinguible de lo configurado
```

Compara la frecuencia del aparato con la que se midió en el tejido. "Indistinguible" = coinciden.

### Ejemplo NO REPORTABLE (Video_613, vibración)

```
Video_613   (2179 fotogramas, 73.8 s, 30.00 fps)
  los eventos mueven la franja hacia ABAJO en la imagen
  ruido de fondo de la senal: 0.029 px
  nota: 1 evento(s) muy cerca del principio o del final del video: ...

  RESULTADO: NO REPORTABLE -> no hay meseta en el escaneo de k.
    Hay 24 candidatos, pero el control con la senal invertida no permite separarlos del ruido o la vibracion.
    Los tiempos de abajo son para revisar el video, NO para informar.
    momentos (s): 0.39, 1.39, 2.05, ... 71.85
    tiempo tipico entre eventos: 0.667 s  (1.5000 Hz)
    amplitud mediana (todos los eventos): 0.320 px

  RITMO (estimuladas vs espontaneas, por el reloj del estimulador)
    busqueda libre: no se encontro un tren periodico que se distinga del azar  [4 de 6 pulsos, p = 0.897]
    estimuladas: 0 | espontaneas: 24   (candidatos: no se informa)

  CONTRACTILIDAD (todos, 24 eventos)
    no se informa: el conteo no es reportable.
```

**Qué pasa:** hay 24 picos hacia un lado y casi la misma cantidad hacia el otro (23 falsos de control), todos al principio y al final del video. Una contracción no va para los dos lados, pero una vibración sí: la imagen entera tiembla (Franco lo confirmó mirando el video). Entre los segundos 5 y 63 la señal es plana.
**Qué informar:** "no hay contracciones detectables". La sensibilidad es de unos 0.2 px, alrededor del 0.1 % del grosor.
**En las figuras:** el título dice en rojo "NO REPORTABLE — candidatos para auditar"; los candidatos van en gris y los falsos de control como triángulos rojos hacia abajo. Si los rojos acompañan a los grises, es vibración o ruido.
- "no hay meseta" = no existe ninguna zona estable del umbral. Si sale "(un evento solo no alcanza ...)",
  la única zona estable tenía 1 evento: un evento suelto no es un conteo (piso de 2, desde 2026-12-13;
  por qué: `docs/hallazgos-del-metodo.md`, hallazgo 4).

### Ejemplo de actividad continua (Video_068, con la ventana de ±30 automática)

```
Video_068_hw30   (1843 fotogramas, 62.5 s, 30.00 fps)
  las contracciones mueven la franja hacia ARRIBA en la imagen
  ruido de fondo de la senal: 3.669 px

  RESULTADO: NO REPORTABLE -> no hay meseta en el escaneo de k.
    Con el umbral de auditoria no queda ningun candidato.
```

**Qué pasa:** la medición está bien (0 fotogramas sin borde). Pero el tejido **nunca se queda quieto**: oscila todo el tiempo (~5–8 px, ~3 veces por segundo) y además tiene unas 21 excursiones grandes e irregulares. El método cuenta contracciones **separadas por reposo**. Como acá no hay reposo, la oscilación continua se toma como "ruido" (3.7 px, cien veces más que en 613) y nada sobresale.
**No es vibración:** se comprobó con un anclaje que se queda quieto.
**Qué informar:** "actividad continua del tejido; el conteo de contracciones no aplica a este video". (Está pendiente una medida de actividad para estos casos; ver la sección 6.)
**Diferencia con 613:** en 613 el ruido es bajísimo y los picos van para los dos lados (vibración). En 068 el ruido es enorme porque el tejido se mueve sin pausa.

---

## 4. Paso 3: `motion_check.py` (opcional)

```
Zona analizada: columnas 981 a 1249. Procesando fotogramas...
  300 fotogramas...
  ...
Listo: 2165 fotogramas a 30.00 fps
==========================================================================
VEREDICTO: ¿el movimiento medido por bordes (center_px) se confirma midiendo
           la imagen entera por otro metodo (intensidad)?
  tamano: 0.99 veces por contraccion (mediana de 6; 1 = igual) | forma: correlacion 0.91 (1 = identica)
  -> CONFIRMA: los dos metodos ven el mismo movimiento (forma y tamano).
==========================================================================
Archivos en data\processed_data\Video_476:
  movimiento_<video>.xlsx
  07_movimiento_<video>.png
```

Es una segunda opinión: mide el desplazamiento comparando la imagen entera entre fotogramas, sin usar los bordes.
- **`tamano`**: cuánto mide este método respecto del principal, contracción por contracción (mediana), si el paso 2 ya encontró contracciones reportables. Si no, sobre toda la serie (dice "pendiente sobre toda la serie"; esa cifra sale algo más chica cuando los bordes son ruidosos). Cerca de 1 es bueno; se acepta entre 0.8 y 1.2.
- **`correlacion`**: si los dos ven la misma forma en el tiempo. 0.9 o más es bueno.
- **Tres veredictos posibles:**
  - **CONFIRMA**: los dos métodos coinciden.
  - **Coinciden en forma pero no en tamaño**: revisar.
  - **AVISO: NO confirma**: mirar el video (vibración, desenfoque, borde mal medido).
- `AVISO: la medida ... solo funciona en el X% de los fotogramas`: al gel le falta textura para este método; ese canal no sirve en ese video.
- *Valores medidos (por contracción, 2026-10-10):* 0.86–0.99 en los siete videos reportables. Conviene correr el paso 3 después del paso 2.

---

## 5. Preguntas típicas y qué contestar

- **"¿Por qué en píxeles y no en micras?"** Los videos no tienen todos el mismo aumento. Por eso la cifra principal es en % del grosor del gel.
- **"¿Cómo sabe que es una contracción y no ruido?"** Hace el mismo análisis sobre la señal dada vuelta; ahí no puede haber contracciones. Si aparecen picos parecidos, no se informa nada.
- **"¿Por qué MuscleMotion da otro número?"** MuscleMotion mide cambios de brillo, y el brillo cambia también por la compresión del video o por la luz. Este método mide dónde está el borde del gel. En 476, MuscleMotion ve ~90 picos que vienen de la compresión del video, no del tejido.
- **"¿Qué es k?"** El umbral medido en veces el ruido: k = 9 significa que el pico tiene que ser 9 veces más grande que el temblor normal de la medición.
- **"¿Y si sale NO REPORTABLE?"** Mirar el video y la figura `09_contracciones`:
  - picos hacia los dos lados → vibración (613)
  - movimiento sin pausas → actividad continua (068)
  - nada → no hay contracciones

---

## 5b. Conceptos que cuestan (explicados de cero)

**¿Cómo se "pierden" fotogramas?** La cámara saca 30 fotos por segundo y la computadora las va guardando. Si en un momento está ocupada (disco, procesador), no llega a guardar una y esa foto se pierde. Pasa en la grabación, no en el microscopio, y al mirar el video no se nota.

**¿Qué es "fotograma / fps"?** Una forma de calcular en qué segundo se sacó cada foto: contar fotos y dividir por 30. La foto 300 sería el segundo 10. Funciona solo si no se perdió ninguna: si se perdieron 10 antes, la foto 300 es del segundo 10.33. El error se acumula y las contracciones parecen más juntas de lo que fueron (Video_466 daba un período de 9.5 s en vez de 10). Por eso usamos las **marcas de tiempo** que el archivo guarda junto a cada foto (`--base-tiempo pts`): con ellas, perder fotos no cambia los tiempos.

**¿Qué son los falsos de control?** Una contracción mueve el gel hacia **un** lado. El ruido y las vibraciones lo mueven hacia los **dos** lados por igual. El programa busca picos con el mismo criterio hacia los dos lados:
- del lado de las contracciones encuentra contracciones más ruido;
- del lado contrario ("la señal dada vuelta") solo puede encontrar ruido.

Lo que aparece del lado contrario son los falsos de control: miden cuánto ruido se cuela con ese umbral. Por ejemplo, 6 hacia abajo y 0 hacia arriba quiere decir que las 6 son reales. 24 hacia abajo y 23 hacia arriba (613) quiere decir que es vibración.

**¿Y si la contracción rebota un poco hacia el otro lado?** No se modela aparte, pero no hace falta. Para contar, un pico tiene que superar el umbral, unas 9 veces el ruido. En 476 el rebote mide 0.3–0.5 px y el umbral es de 1.08 px, así que no llega. Si un rebote fuera grande, aparecería como falso de control y el conteo saldría NO REPORTABLE. El error va siempre hacia "no informar", nunca hacia inventar contracciones.

**¿Qué es el IC 95 % por bootstrap?** Se arman 2000 "videos de mentira" eligiendo al azar, con repetición, entre las contracciones medidas, y en cada uno se calcula la mediana. El 95 % del medio de esas 2000 medianas es el intervalo. No supone ninguna forma de la distribución. Si los intervalos de dos videos no se pisan, la diferencia de amplitud es real.

**¿Qué es el rango intercuartil?** Se ordenan los eventos de menor a mayor y se dejan afuera el 25 % más chico y el 25 % más grande. Lo que queda es el intervalo donde cae el 50 % del medio. Si es angosto (476: 0.634–0.658 %), las contracciones son todas parecidas.

**¿Por qué "TTP menos de X ms"?** La cámara mira cada 33 ms, como si parpadeara. En 476 toda la subida ocurre entre 2 o 3 fotos. No sabemos si la contracción arrancó justo después de una foto ni si el máximo verdadero cayó entre dos fotos. Lo único seguro es que la subida duró **como mucho** unos 3 intervalos (100–155 ms). Pudo durar 60 o 120 ms, y con esta cámara no se puede distinguir. Por eso se da el máximo y no un valor. Para dar un valor exigimos al menos 5 fotos en la subida. El RT50 (del máximo a la mitad de la relajación) tiene el mismo problema.

**¿Qué es `junto_al_borde`?** Antes de buscar picos se calcula la posición de reposo de cada momento, mirando unos segundos antes y después. En el primer o el último segundo del video falta el "antes" (o el "después"), así que el reposo se calcula con la mitad de datos y es menos preciso. El evento se cuenta igual; solo queda marcado. Ejemplo: el de 063 en 0.31 s, que es real.

**¿Qué es un fotograma sin medida?** Uno donde no se encontró el borde del gel (por ejemplo, porque el gel salió de la zona donde se lo busca, como en 068). No se inventa un valor: queda vacío, no cuenta para el ruido y no puede ser un pico.

**¿Qué es la deriva y la "ventana para quitarla"?** La deriva es un corrimiento lento que no es contracción: el gel se asienta, el foco cambia un poco. Se quita restando la posición de reposo, calculada con una ventana de unos segundos. El largo de esa ventana es una elección, así que el programa cuenta tres veces: con la ventana más corta, normal y más larga. Si las tres dan lo mismo, el resultado no depende de esa elección. Si cambia, el conteo no se informa.

**¿Qué es la "compresión del video" y por qué engaña a MuscleMotion?** Un `.mp4` no guarda cada foto entera, porque pesaría muchísimo:
- cada tantas fotos guarda una completa (la "foto clave");
- en las del medio guarda solo lo que cambió.

Al reconstruir la imagen, el brillo da un pequeño salto en cada foto clave. En 476 pasa cada 5 fotos exactas, también en el fondo vacío. MuscleMotion mide cambios de brillo y cuenta esos saltos como movimiento: unos 90 picos falsos. Nuestro método mide dónde está el borde del gel, y un cambio de brillo parejo no lo mueve.

---

## 6. Cómo se llegó a la ventana

Todo lo de esta sección está hecho: la ventana (`Analizar.bat` + `interfaz.py`, sección 0), una carpeta entera
con tabla resumen (1b), el informe de una página (paso 4) y `configuracion.ini`. La idea de un solo comando
por consola quedó cubierta por la ventana y por `procesar_carpeta.py`. Ninguna cambia números: solo
envuelven los scripts.
