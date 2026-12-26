# Medición 14: burbuja simulada que corre el borde (2026-12-26)

Pregunta (`docs/pendientes.md`, medición 14; documento técnico 5.2 y 5.4): si una burbuja corre el borde 1–3 px en
parte de las columnas, ¿RANSAC la descarta? ¿Cuánto mueve `center_px`? ¿Puede pasar por una contracción?

Las partes A, B y C son solo medición. El aviso (parte D) se agregó después, sin cambiar ningún número informado.

## Cómo se midió (`correr.py`, ~40 s por video)
- **Fotogramas reales en reposo** de los 11 videos por bordes, medidos con la misma configuración que cada video (como
  las mediciones 3 y 6). Se comprobó que el centro sin burbuja es el de `process_frame`.
- **La burbuja:** se deforma la imagen para correr el borde 1, 2 o 3 px en el 10, 25 o 50 % de la zona útil, en el medio
  o en un extremo; en un borde, en los dos hacia el mismo lado, o en los dos hacia afuera. En esas columnas el borde
  medido se corre lo pedido (mediana 1.00).
- **A. Por fotograma:** 8 fotogramas × 54 burbujas × 11 videos = 4752. Se compara el corrimiento de `center_px` con el
  ruido, con el umbral del video (`k × ruido`) y con lo que daría sin RANSAC.
- **B. Secuencia:** una burbuja que aparece 0.33 s y desaparece, 3 veces, en tramos quietos, sumada a la serie real; se
  repite el análisis entero. **Peor caso a propósito:** hacia el lado de la contracción y las 3 iguales.
- **C. Tercios** (para la propuesta): cuánto se mueve cada tercio de la zona, con los bordes sin ajustar, en las 60
  contracciones informadas y en las burbujas de B.
- Archivos: `resumen_*.csv` (A), `secuencia.csv` (B), `tercios.csv` (C), `partes/` (todo, por video), `salida.txt`.

## Resultados

**A. RANSAC casi no la descarta.** Columnas de la burbuja descartadas (promedio, 11 videos):

| ancho | 1 px | 2 px | 3 px |
|---|---|---|---|
| 10 % de la zona | 7 % | 18 % | 38 % |
| 25 % | 4 % | 4 % | 4 % |
| 50 % | 3 % | 3 % | 2 % |

Desde un cuarto de la zona, el centro se corre **lo mismo con RANSAC que sin él**. Corrimiento mediano de `center_px`:

| burbuja | 10 % | 25 % | 50 % |
|---|---|---|---|
| un borde, 3 px (con / sin RANSAC) | 0.11 / 0.16 px | 0.40 / 0.40 px | 0.86 / 0.85 px |
| dos bordes, mismo lado, 3 px | 0.16 / 0.28 px | 0.78 / 0.75 px | 1.71 / 1.69 px |
| dos bordes, hacia afuera, 3 px | 0.12 / 0.11 px | 0.26 / 0.23 px | 0.24 / 0.20 px |

Fotogramas en que el corrimiento llega al umbral, en los 7 videos reportables:
- **10 %: 1 de 1008** (0.1 %; 476, justo en el umbral). Una burbuja chica no alcanza, la descarte RANSAC o no.
- **25 %: 9.5 %. 50 %: 32 %.**

**B. Una burbuja que aparece y desaparece SÍ puede contarse como contracción, sin aviso de NO REPORTABLE.** En los 7
reportables (35 casos):

| burbuja | cuenta las burbujas y sale reportable | sale NO REPORTABLE | no la cuenta |
|---|---|---|---|
| 25 %, 2 px, un borde | 1 (268) | 1 (Video_prueba) | 5, pero **063 pierde una real** (6 → 5) |
| 25 %, 3 px, un borde | 2 (063, 268) | 2 (Video_prueba, 583) | 3 |
| 50 %, 3 px, un borde | 5 | 1 (476) | 1 (466) |
| 25 %, 3 px, dos bordes | 4 | 2 (476, 491) | 1 (466) |
| 50 %, 3 px, dos bordes | 7 | 0 | 0 |
| **total** | **19** | **6** | **10** |

- En los 19 el conteo sube en 3 (063 y 268: de 6 a 9). Con el caso de 063 que pierde una, son **20 de 35 conteos
  reportables equivocados**.
- **Los más expuestos son 063 y 268**, los de menos ruido. En 063 la zona mide 164 px: el 25 % son 41 px.
- **466 es el más resistente**, por su ruido: solo cuenta la burbuja más grande.
- La meseta y el control invertido no la frenan: va hacia un solo lado y se repite, como una contracción.

## Propuesta (aprobada por Franco e implementada el 2026-12-26; resultado real en la parte D)
**Un aviso, sin cambiar ningún conteo:** marcar la contracción en la que un tercio de la zona casi no se mueve. Medido
(mínimo / máximo entre tercios; 1 = los tres iguales):

| | casos | mínimo | mediana | máximo |
|---|---|---|---|---|
| contracciones informadas (7 videos) | 60 | 0.31 | 0.76 | 0.98 |
| burbujas simuladas de 25 y 50 %, en el medio | 105 | 0.00 | 0.00 | 0.00 |

| con un aviso si el cociente es < 0.2 | hoy | con el aviso |
|---|---|---|
| conteos y amplitudes informados | — | iguales |
| contracciones reales marcadas | 0 de 60 | 0 de 60 |
| secuencias donde se cuenta la burbuja sin ninguna marca | 19 de 35 | 0 de 35 |

El 0.2 se eligió **mirando estos datos** y habría que probarlo en otros. El 0.00 es ideal: compara el mismo fotograma con
y sin burbuja, sin ruido entre medio. No atraparía una
burbuja que ocupe toda la zona, y marcaría una contracción local de verdad.

**Lo que dice hoy de las contracciones informadas:** en las 60 se mueven los tres tercios. También en la de 0.31 s de 063
(0.32, 0.29 y 0.27 px) y en la de 16.30 s de Video_prueba (0.63, 0.84 y 0.85 px), las dos con menos respaldo de la
medición 16: no se parecen a las burbujas simuladas. La más despareja es la de 15.84 s de Video_prueba (0.31).

## D. El aviso ya implementado, medido de punta a punta (`aviso.py`)
La tabla de la propuesta comparaba el mismo fotograma con y sin burbuja, sin ruido. Acá se procesó cada video entero con
el programa y se reemplazaron los fotogramas con burbuja (medio **y extremo** de la zona): el aviso compara el pico con
el reposo previo, con el ruido real. `aviso_eventos.csv`, `aviso_secuencias.csv`, `salida_aviso.txt` (el resumen
incluye 063, procesado aparte).

| aviso si el cociente es < 0.2 | resultado |
|---|---|
| `center_px` de los 7 videos | idéntico al guardado |
| contracciones reales marcadas | **0 de 60** (la más baja, 0.46: 16.30 s de Video_prueba) |
| burbujas contadas y reportables que quedan marcadas | **92 de 103** |
| secuencias donde se cuenta alguna burbuja y hay al menos una marcada | **34 de 35** (la otra: 466, un extremo, 0.215) |
| secuencias con **todas** sus burbujas contadas marcadas | 27 de 35 |

- **No es el "0 de 35 sin marca" de la propuesta:** con ruido el cociente de una burbuja llega a 0.34. De las 11 sin
  marcar, 9 son de un solo borde en el 50 % de la zona, y 2 son de 466.
- **El 0.2 se dejó como se aprobó.** Con 0.3 se marcarían 101 de 103 y también 0 de 60 reales, pero elegirlo ahora sería
  ajustar el límite a estos mismos datos. Queda anotado para decidir con videos nuevos.
- Estas 35 secuencias no son las de la parte B: son las que cuentan burbujas de 70 (medio y extremo).
- Las series guardadas antes del 2026-12-26 no traen las columnas: el reporte dice `tercios_evaluados = False`. Por
  textura no se evalúa. Con NO REPORTABLE queda en el Excel, sin aviso en consola.

## Conclusión (3 líneas)
1. **RANSAC no protege de una burbuja ancha y pareja:** desde un cuarto de la zona, casi no la descarta y el centro se
   corre igual que sin RANSAC. Una de un 10 % no alcanza el umbral.
2. **Si aparece y desaparece en 0.3 s, puede contarse como contracción sin aviso** (19 de 35 casos, en el peor caso).
   Ninguna de las 60 contracciones informadas tiene ese aspecto.
3. **Se agregó un aviso, sin cambiar ningún conteo** (parte D): marca 92 de 103 burbujas simuladas y ninguna real.

## Límites
- **Es una simulación.** El borde se corre limpio y parejo. Una burbuja real tiene su propio borde, brillo y forma, y
  RANSAC podría descartarla mejor. No hay un caso real medido.
- **B es el peor caso**, no lo habitual: no se sabe con qué frecuencia una burbuja aparece y desaparece en 0.3 s. Una que
  **se queda quieta** corre el nivel, y la mediana móvil la quita: no se simuló, pero no debería contar como contracción.
- Las secuencias solo prueban burbujas en el medio de la zona, de 25 y 50 %.
- 8 fotogramas por video y 3 apariciones por secuencia.
