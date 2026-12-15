# Conteo a mano de contracciones: instrucciones

Gracias por ayudar. Vas a mirar 6 videos de microscopía (`video_A.mp4` a `video_F.mp4`) de un gel con
células que a veces se contrae, y anotar **cada vez que el gel se contrae y en qué segundo**.

**Importante:** no mires ningún resultado del programa de análisis, ni sus Excel, ni sus gráficos, ni la
ventana de Resultados, ni el archivo `clave_NO_ABRIR.json`, hasta haber entregado las planillas. No hace
falta saber qué video es cuál; está hecho a propósito. Si por accidente ves algún resultado, seguí
igual pero anotalo en el comentario de la planilla resumen.

## Con qué mirar
- **VLC** (gratis). Atajos útiles:
  - **Espacio:** pausa.
  - **E:** avanza un fotograma (con el video en pausa). Sirve para ver bien el instante.
  - **[ y ]:** más lento / más rápido. Recomendado: velocidad **0.5×** la primera vez.
  - Flechas ← →: saltan unos segundos para atrás o adelante.
- El tiempo está abajo a la izquierda, en segundos enteros. **Anotá el segundo entero que muestra VLC**:
  alcanza. Si usás otro reproductor que muestre décimos, anotá los décimos y decilo en el resumen.
- Pantalla completa y, si se puede, monitor grande.

## Qué cuenta como contracción
- Una contracción es un **movimiento del gel (la franja) que va y vuelve** en menos de unos pocos segundos:
  la franja se corre hacia un lado, se acorta o se angosta, y vuelve a donde estaba.
- Puede ser muy chica (apenas un "tirón" de la franja). Si la ves, anotala; si no estás seguro, anotala
  como **dudosa**.
- **No es contracción:**
  - Un movimiento de **toda la imagen**, fondo incluido (la cámara o la mesa se sacuden). Anotalo como
    **sacudida** en la columna `tipo`.
  - Un cambio de luz o de foco sin movimiento del gel.
  - Una deriva lenta (el gel se va corriendo de a poco durante muchos segundos sin volver).
- Si el gel **se mueve todo el tiempo** y no se pueden separar contracciones, no inventes un número:
  anotá lo que puedas y marcá `si` en `el_gel_se_mueve_todo_el_tiempo` de la planilla resumen.
- Si varias contracciones vienen tan pegadas que parecen una sola larga, anotá **una** y escribí en el
  comentario "parece una sola larga" o "parecen varias pegadas".

## Cómo contar cada video
1. Mirá el video entero una vez a velocidad normal, sin anotar, para conocer el gel.
2. Mirá de nuevo a 0.5× y, cada vez que veas una contracción, pausá y anotá una fila en
   `planilla_<letra>.csv` (`planilla_A.csv` es la del `video_A.mp4`, etc.).
3. Si tenés tiempo, una tercera pasada para revisar las dudosas.
4. Completá la fila de ese video en `planilla_resumen.csv`.

No hay apuro y no hay respuesta "correcta" esperada: sirve lo que veas, tal cual.

## Columnas de `planilla_<letra>.csv`
Se abre con Excel (separador `;`). Agregá todas las filas que necesites.

| columna | qué va |
|---|---|
| `n` | número de fila (1, 2, 3…) |
| `tiempo_s` | segundo del video en que **empieza** el movimiento (el que muestra VLC, por ejemplo `12`) |
| `tipo` | `contraccion` o `sacudida` |
| `seguridad` | `segura` o `dudosa` |
| `hacia_donde` | hacia dónde se corre la franja en la pantalla: `arriba`, `abajo`, `izquierda`, `derecha`, o `no se` |
| `comentario` | lo que quieras (por ejemplo "muy chica", "larga", "parecen dos pegadas") |

## Columnas de `planilla_resumen.csv` (una fila por video)
`quien_cuenta`, `fecha`, `veces_que_lo_vio`, `minutos_aprox`; los totales de contracciones `seguras`,
`dudosas` y de `sacudidas`; `el_gel_se_mueve_todo_el_tiempo` (`si`/`no`); `se_ve_mal_o_desenfocado`
(`si`/`no`); y un comentario libre.

Al terminar, devolvé las 7 planillas (las 6 de los videos y la de resumen) sin cambiarles el nombre.
