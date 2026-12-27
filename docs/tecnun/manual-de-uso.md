# Medición de la contractilidad de geles 3D — manual de uso

Para quien graba los videos y usa el programa. No hace falta saber programar.
Cómo mide el programa y por qué confiar en él está en el [documento técnico](documento-tecnico.md).

**Qué hace el programa.** Lee un video de microscopía y mide cuánto se desplaza el gel en cada contracción. Dice cuántas
contracciones hay, cuáles siguen al estimulador y de qué tamaño son. Cuando no puede medir con seguridad, lo dice
(**NO REPORTABLE**) en vez de dar un número.

## Índice
1. En un minuto
2. Antes de grabar
3. Instalación (una sola vez)
4. Analizar un video
5. Analizar una carpeta entera
6. Leer el resultado
7. Qué hacer si sale NO REPORTABLE
8. Los avisos
9. Mirar y revisar un resultado
10. Comparar videos
11. Qué informar y qué no
12. Archivos que quedan
13. Problemas frecuentes

---

## 1. En un minuto

1. Doble clic en `Analizar.bat`.
2. Elegir el video.
3. Escribir la frecuencia del estimulador, si se conoce (por ejemplo `0.1`).
4. Apretar **Analizar** y esperar a que diga "Terminado".
5. **Leer los avisos** (los renglones en rojo de la Salida).
6. Apretar **Ver resultados**.

| lo que sale | qué se puede informar |
|---|---|
| frase en **verde** | el número de contracciones y, según la calidad (sección 6), la amplitud |
| frase en **rojo**, "El conteo NO es reportable" | **ningún conteo**; ver la sección 7 |

---

## 2. Antes de grabar

La calidad del resultado se decide al grabar. Esta lista es para tener al lado del microscopio.

**Imprescindible**
1. El gel cruza la imagen de lado a lado, derecho (horizontal o vertical), sin quedar cortado.
2. Foco, zoom y encuadre fijos durante todo el video.
3. Buena luz: el borde del gel se ve nítido, no borroso.
4. No tocar el montaje ni la mesa. Una sacudida mueve el gel igual que una contracción. Si pasa, repetir el video.
5. Grabar 60 segundos, con los **primeros 10 sin estimular**.
6. Terminar con el gel en reposo, no en medio de una contracción.
7. Que haya reposo entre contracciones. Si el gel late sin parar, el programa no puede contar.
8. Anotar la estimulación: frecuencia, voltaje y cuándo arranca.
9. Pasar el archivo **tal como sale de la cámara**, sin recortarlo ni convertirlo. El original guarda el momento exacto de
   cada imagen.

**Recomendado**
- Gel claro sobre fondo oscuro.
- Algo fijo y con textura a la vista, por ejemplo el anclaje: ayuda a distinguir una sacudida de una contracción.
- Para medir la **velocidad** de la contracción, 200–300 imágenes por segundo. Con 30 se cuenta y se mide el tamaño, pero
  una contracción rápida dura apenas 2 o 3 imágenes.

El porqué de cada punto, con números, está en [requisitos de uso](../requisitos-de-uso.md).

---

## 3. Instalación (una sola vez)

> Estos pasos se probaron desde cero, con una copia limpia del programa, pero en una sola computadora (Windows 11 y
> Python 3.12). En otra puede aparecer algo distinto: si algo falla, copiar el texto del error y mandarlo.

1. Instalar **Python 3.12**, no uno más nuevo: es la versión con la que se validó el programa. El botón grande de
   python.org ofrece la última, que no es esa. Hay que buscar **3.12.10** en la lista de versiones y bajar
   "Windows installer (64-bit)". En el instalador, marcar "Add python.exe to PATH".
2. Copiar la carpeta del programa a un lugar de ruta corta, por ejemplo `C:\Gel_Contractility`. Si viene en un `.zip`,
   descomprimirlo antes de seguir. **No copiar la subcarpeta `.venv`** de otra computadora: solo sirve en la que se creó.
3. Abrir esa carpeta (la que tiene adentro `Analizar.bat`), hacer clic en la barra de direcciones del explorador, escribir
   `powershell` y Enter.
4. Copiar estos dos comandos, de a uno. El segundo necesita internet y tarda unos minutos:

```powershell
py -3.12 -m venv .venv
```

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

El segundo termina bien si aparece "Successfully installed…". El aviso "A new release of pip is available" se puede ignorar.

5. Doble clic en `Analizar.bat`: se tiene que abrir la ventana. Si Windows muestra un cartel de protección, es porque el
   archivo vino de internet: abrirlo solo si la carpeta la mandó alguien del proyecto.

Desde ahí alcanza con el doble clic en `Analizar.bat`. No hay que cambiar las versiones de `requirements.txt`: son las
que se usaron para validar los resultados.

---

## 4. Analizar un video

![Pestaña Analizar](figuras_manual/1_analizar.png)

1. **Video:** botón **Elegir…**, o arrastrar el archivo a la ventana. Acepta `.mp4`, `.avi` y `.mov`.
2. **Guardar en:** se completa solo, con una carpeta que lleva el nombre del video.
   **Ojo:** analizar otra vez el mismo video en la misma carpeta reemplaza el resultado anterior.
3. **Pasos:** dejar marcados 1, 2 y 4.

| paso | qué hace | cuándo |
|---|---|---|
| 1 · Medir el gel en cada fotograma | mide la posición del gel | siempre la primera vez; tarda unos minutos |
| 2 · Buscar contracciones | cuenta, separa y mide | siempre |
| 3 · Confirmar con un segundo método | mide el movimiento de otra forma, sin usar los bordes | si el resultado es dudoso o importante; unos minutos más |
| 4 · Armar el informe | una página para mandar por mail | siempre |

4. **Frecuencia del estimulador (Hz):** escribirla **solo si se conoce**. 0.1 Hz es un pulso cada 10 segundos. Si en el
   mismo video se usaron dos, van las dos: `0.1 0.2`. Si no se sabe, dejar vacío: no inventar.
5. **Método de medición:** dejar **bordes**, que es el validado. **textura** es para videos con el borde poco nítido.
6. **Gel oscuro (invertir imagen):** solo si el gel se ve oscuro sobre fondo claro, y junto con **textura**.
7. **Analizar.** No cerrar la ventana hasta que diga "Terminado". **Detener** corta el análisis.

**Leer los avisos antes de seguir.** Salen en rojo en la Salida, y quedan también en el informe y en Resultados, en
**Números y ficha**, con palabras un poco distintas.

**Para cambiar la frecuencia no hace falta repetir todo:** desmarcar el paso 1, dejar 2 y 4, corregir la frecuencia y
analizar de nuevo. Tarda menos de un minuto en la mayoría de los videos.

---

## 5. Analizar una carpeta entera

1. En **o una carpeta**, elegir la carpeta con los videos. Si también hay un video elegido, manda la carpeta.
2. La frecuencia que se escriba se usa para **todos** los videos. Si no es la misma en todos, separarlos en carpetas.
3. **Analizar.** Los videos se procesan uno detrás del otro. Si uno falla, queda anotado y sigue con el próximo.

Toma los videos que están directamente en esa carpeta, no los de sus subcarpetas.

Además de una carpeta por video, queda una tabla `resumen_carpeta_<fecha>.xlsx`, con una fila por video. Columnas para
mirar primero:

| columna | qué dice |
|---|---|
| `estado` | OK, o ERROR y por qué |
| `eventos` y `reportable` | cuántas contracciones y si se pueden informar |
| `amplitud_pct` | tamaño, en % del grosor; vacía si no es reportable |
| `calidad` | sin reservas, con reserva o no medible (sección 6) |
| `avisos` | todos los avisos de ese video |

---

## 6. Leer el resultado

![Resultado reportable](figuras_manual/3_resultados_numeros.png)

**La frase de arriba** resume todo. Verde: el conteo se puede informar. Rojo: no.

| dato | qué es |
|---|---|
| **Contracciones** | cuántas hubo |
| **Tren de estímulo** | cuántas siguen al estimulador y cada cuánto. "Captura 100 %" = el gel respondió a todos los pulsos del tren. Hacen falta al menos 4 contracciones para reconocerlo |
| **Amplitud, mediana** | cuánto se desplaza el gel en una contracción típica, en **% de su grosor**. Es la cifra principal. Si hay tren, es la de las estimuladas; si no, la de todas |
| **IC 95 %** | el margen de esa mediana. Con 5 o 6 contracciones es aproximado |
| **TTP** | tiempo desde el inicio hasta el pico |
| **RT50** | tiempo desde el pico hasta relajarse a la mitad |
| **Basal** | qué pasó en los primeros segundos (hasta 10), antes de la primera estimulada |

**"TTP: menos de 101 ms (no medible a 30 fps)"** no es un error. La contracción fue más rápida que la cámara y el programa
da solo el máximo posible. **No informar ese número como si fuera el valor.**

### La calidad de la respuesta
Compara la contracción con el temblor de la imagen quieta. Está en la Salida, en el informe y en Comparar.

| dice | qué se informa |
|---|---|
| **SIN RESERVAS** (15 veces el ruido o más) | conteo y amplitud |
| **CON RESERVA** (entre 10 y 15) | conteo y amplitud, aclarando "con reserva". No quiere decir que esté mal: faltan videos de prueba en esa franja |
| **NO MEDIBLE** (menos de 10) | solo el conteo; la amplitud no es confiable |

---

## 7. Qué hacer si sale NO REPORTABLE

![Resultado no reportable](figuras_manual/5_no_reportable.png)

Quiere decir: "hay movimientos, pero no puedo asegurar que sean contracciones". **No quiere decir que el gel no se
contraiga.** Los "candidatos" que muestra son para revisar el video, no para informar.

En el ejemplo, el movimiento va para los dos lados, al principio y al final: es la imagen que vibra. Una contracción va
siempre hacia el mismo lado.

Abrir el gráfico y el video, y buscar cuál es:

| lo que se ve | causa probable | qué hacer |
|---|---|---|
| picos hacia arriba **y** hacia abajo | vibración o sacudida | repetir el video sin tocar el montaje |
| la señal no para nunca | el gel late sin reposo | el programa no puede contarlo |
| señal casi plana con ruido | contracción muy chica, o no hay | revisar foco y luz; si se conoce la frecuencia, ver abajo |
| video de menos de 20 s | no alcanza para medir | grabar 60 s |
| la zona medida no está sobre el gel (Vista → **Zona del gel (figura guardada)**) | gel cortado, torcido o poco nítido | corregir y volver a grabar |

**Si se conoce la frecuencia, escribirla y repetir los pasos 2 y 4.** El programa mira entonces qué pasa justo en cada
pulso (**respuesta forzada**) y puede decir "HAY respuesta al estímulo", con su amplitud. Eso **no es un conteo** y el
resultado sigue NO REPORTABLE. Está validado solo a **0.1 Hz**.

**Lo que no hay que hacer:** probar opciones hasta que el resultado salga verde.

---

## 8. Los avisos

Un aviso no anula el resultado: dice qué mirar. En la Salida aparecen sin acentos.

**Sobre el video**

| aviso | qué hacer |
|---|---|
| `nota: la camara perdio ~N fotogramas` (en el informe, "La cámara perdió ~X % de los fotogramas") | nada, si es menos de 5 %: el tiempo ya está corregido. Con más de 5 % no está validado |
| `los intervalos entre fotogramas son todos iguales` | conseguir el archivo original de la cámara |
| `los bordes del gel tienen poco contraste` | revisar foco e iluminación |
| `orientación dudosa` | mirar la zona del gel; si está mal, consultar (sección 13) |
| `el grosor varia ...% dentro de la zona` / `no se encontro una zona plana` | mirar la zona del gel antes de confiar en los números |
| `bordes pegados al limite de la ventana de busqueda` | el gel se movió demasiado; la medida puede estar mal |
| `video muy corto` / `video corto para confirmar el tren` | grabar 60 s |

**Sobre las contracciones**

| aviso | qué hacer |
|---|---|
| `muy pocos eventos` | mirar el gráfico: 1 o 2 pueden ser una sacudida o un salto |
| `una parte de la zona casi no se movio` | mirar el video en los segundos que nombra: puede ser una burbuja o algo que pasó por delante. Marca la mayoría de los casos simulados, **no todos** |
| `con un fotograma sin medida en el pico o al lado` | el instante y la amplitud de esa contracción son inciertos |
| "muy cerca del inicio o del final del video" | se cuenta igual, pero su amplitud es menos segura |
| `el conteo cambia segun la ventana` | el conteo sale NO REPORTABLE |
| `se dio la frecuencia de estimulo pero hay N evento(s)` | hay menos de 4: no se pudo separar estimuladas de espontáneas |
| `respuesta forzada NO VALIDADA a esta frecuencia` | no usar ese "hay" o "no hay" respuesta |

La lista completa está en la [guía de la consola](../guia-salida-consola.md).

---

## 9. Mirar y revisar un resultado

En la pestaña **Resultados**, a la izquierda está la lista: punto verde, reportable; rojo, no reportable.

![Gráfico interactivo](figuras_manual/2_resultados_grafico.png)

**Gráfico.** Cada triángulo es una contracción. Clic en uno para ver sus datos y su forma ampliada. Con la lupa se
acerca y con la casita se vuelve. El menú **Vista** muestra otras figuras.

**Números y ficha.** Con una contracción elegida:
- **Fotograma (F):** la imagen del video en ese instante, con los bordes que midió el programa. **Es la mejor forma de
  revisar una contracción dudosa.** Necesita que el video siga en la computadora.
- **Marcar dudosa (D):** deja una nota. No cambia ningún número.
- **Copiar** y **Guardar…:** para pegar los datos en otro lado.

**Pulsos.** Todas las contracciones, una por fila.

![Pulsos](figuras_manual/4_resultados_pulsos.png)

Se eligen algunas con un clic en la columna **elegir** (por ejemplo, las 3 primeras estimuladas) y abajo sale su media.
**Guardar selección** la recuerda; **Exportar…** la pasa a Excel. Esa **media** es de las elegidas; la cifra informada
del video sigue siendo la **mediana** del grupo. No mezclarlas en una misma tabla.

**El informe.** Con **Abrir informe** se ve la página con el resultado, los números, los avisos y las figuras. Es un solo
archivo: se puede mandar por mail o imprimir a PDF desde el navegador.

**Antes de dar por bueno un resultado:**
1. ¿La zona analizada está sobre el gel?
2. ¿Los picos se despegan claramente del ruido?
3. ¿Hay algún aviso sin revisar?
4. En una o dos contracciones, con **Fotograma (F)**, ¿los bordes dibujados siguen el borde real?
5. Si quedan dudas, correr el **paso 3**. "CONFIRMA" quiere decir que los dos métodos ven el mismo movimiento. No
   descarta una sacudida, que los dos verían.

---

## 10. Comparar videos

![Comparar](figuras_manual/7_comparar_grafico.png)

1. Pestaña **Comparar**; elegir 2 o más con Ctrl + clic; botón **Comparar**.
2. **Tabla:** los números lado a lado. **Gráfico:** las formas superpuestas y la amplitud de cada uno con su margen.
3. **Pulsos que se comparan:** los del promedio informado, los N primeros estimulados, o la selección guardada.

**Reglas para comparar bien**
- Usar la amplitud en **%**, no en px: los px dependen del aumento.
- No comparar videos NO REPORTABLES.
- Comparar mediana con mediana, y con las mismas opciones de análisis.
- La ventana compara **videos**, no grupos: no hace ninguna prueba estadística. Las contracciones de un mismo gel no son
  muestras independientes.

---

## 11. Qué informar y qué no

**Ejemplo de cómo informarlo:**

> Video 268: 6 contracciones, las 6 siguen al estimulador (0.1 Hz). Amplitud mediana 0.57 % del grosor en reposo
> (IC 95 %: 0.55–0.60 %). TTP menor que 101 ms, no medible a 30 fps.

**Qué no informar:**
- conteo ni amplitud de un video NO REPORTABLE;
- un TTP o RT50 que dice "menos de", como si fuera un valor;
- milímetros o fuerza: el programa mide desplazamiento, en píxeles y en % del grosor.

**Lo que el programa no puede asegurar, aunque salga verde:**
- **Que el movimiento sea biológico.** Una sacudida hacia un solo lado, o una burbuja que tape parte del gel, pueden contarse
  como contracción. Por eso hay que mirar el video.
- **Que no se le escape ninguna.** Una contracción muy chica, escondida en el ruido, no se ve.

---

## 12. Archivos que quedan

En la carpeta del video:

| archivo | qué es |
|---|---|
| `informe_<video>.html` | **el informe para mandar** |
| `contracciones_<video>.xlsx` | todos los resultados; la hoja `cinetica_…` tiene una fila por contracción y `resumen_…` los totales |
| `serie_temporal_<video>.xlsx` | la posición del gel en cada fotograma |
| `movimiento_<video>.xlsx` | el segundo método, si se corrió el paso 3 |
| figuras `.png` | zona del gel, contracciones, ritmo, forma y control del umbral |
| `marcas_….json`, `seleccion_….json` | las notas y selecciones hechas a mano |

No editar ni renombrar estos archivos: la ventana los lee.

---

## 13. Problemas frecuentes

| problema | solución |
|---|---|
| la ventana no se abre | queda un cartel negro con el error. Suele ser que falta la instalación (sección 3); si no, copiar el texto y consultar |
| "Falta algo" | leer el cartel: dice qué falta (elegir el video, marcar un paso) |
| "ERROR en 'Paso…'" en la Salida | los renglones de arriba dicen qué pasó. Copiarlos y consultar |
| "Fotograma" no encuentra el video | el video se movió. Volver a ponerlo donde estaba o en `data\raw_videos` |
| un resultado nuevo no aparece en la lista | botón **Actualizar** |
| se ve chico o grande | cambiar `tamano_letra` en `configuracion.ini`, con el Bloc de notas |
| quiero que arranque con mi frecuencia | escribirla en `frecuencia`, en el mismo archivo |
| la zona medida está mal o el gel aparece girado | se puede fijar a mano, pero no desde la ventana: consultar con quien mantiene el programa |

**Al consultar,** mandar el informe, el texto de la Salida y el nombre del video.
