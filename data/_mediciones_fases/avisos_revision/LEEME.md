# Umbrales de los avisos de la revisión general (2026-11-15)

Paso 1 de `docs/revision-general-2026-11.md` (sección 6): avisos que faltaban. **Son solo texto: ningún
número informado cambia.** Antes de programar cada uno se midió dónde cae su umbral en los 37 videos que
hay: 11 de Tecnun, 9 de Andrés (textura) y 17 de Zelie (ninguno medible hoy), para que no salte donde
no corresponde.

`medir_avisos.py` → `tabla_avisos.csv`. Lee las series y los reportes **vigentes** de
`data/processed_data` (no recalcula nada) y el primer fotograma de cada video. Las 8 filas finales son las
series de Zelie por textura con la franja fijada a mano (`zelie_17/` §7), que es donde aparece el "1
contracción confiable".

## Qué se midió y qué umbral quedó

| aviso | medida | validados (11 + 9) | Zelie (17) | umbral | dónde está |
|---|---|---|---|---|---|
| Orientación dudosa | cociente de orientación | horizontales 2.8–13.8; verticales 0.04–0.09 (horizontales girados: 0.07–0.33) | 0.47–0.96 | **dudosa entre 0.4 y 2** (antes 0.5–2: dejaba afuera 009, 010 y 011) | `src/io_utils.py` |
| Gel más oscuro que el fondo (a) | percentil 25 del brillo de toda la imagen, primer fotograma | 1–78 | 139–149 | **≥ 110** | `main.py` |
| Gel más oscuro que el fondo (b) | contraste de la franja medida, (dentro − fuera) / dentro | 0.54–0.99 | 0.09–0.13 (en 4 no hay franja) | **< 0.30** | `main.py` |
| Video muy corto | duración | 61.6–77.1 s | 9.6–65.0 s | **< 20 s** | `contraction_report.py` |
| Video corto para el tren | duración, solo si se da la frecuencia | ≥ 61.6 s con 0.1 Hz | (sin frecuencia) | **< 10 s + 4 períodos** (0.1 Hz: 50 s) | `contraction_report.py` |
| Muy pocos eventos | eventos de un conteo confiable | 5–29, salvo 491 (2) | por textura: 1, 1, 2, 2 | **1 o 2** | `contraction_report.py` |
| Frecuencia con < 4 eventos | conteo confiable de 1–3 con frecuencia dada | ninguno | ninguno | **< 4** (lo que exige `rhythm_split`) | `contraction_report.py` |
| Respuesta forzada no validada | período usado | 10.09–10.12 s (5 de Andrés) | — | **fuera de 0.1 Hz ± 10 %** | `contraction_report.py` |

Notas de cada uno:

- **Orientación.** La regla de giro **no se tocó** (gira si el cociente es < 1); solo se ensanchó la zona
  en que avisa. En la duda ya no afirma "El gel está VERTICAL": dice qué hizo y cómo corregirlo
  (`--rotar 0` o `90`). Los cocientes de Tecnun de la tabla salen del primer fotograma, porque sus series
  son anteriores a que se guardara el cociente; el programa lo mide sobre el mapa de máximos (3.0–13.8).
- **Gel oscuro.** La primera idea (comparar el brillo de la franja medida con el de las bandas pegadas a
  ella) **no alcanza sola**: en Zelie la zona que elige el programa no es el gel, y sale "más clara que
  afuera" (159 contra 140). Por eso el criterio principal no depende de la zona: con un gel claro sobre
  fondo oscuro, al menos un cuarto de la imagen es oscuro; en Zelie tres cuartos de la imagen son claros.
  No depende de cómo se giró el video. La mediana de la imagen no sirve (Andrés llega a 129, Zelie 159).
  El contraste queda como segundo criterio. Los dos salen de dos grupos muy separados y **sin videos en
  el medio** (percentil 25 entre 78 y 139; contraste entre 0.13 y 0.54): la frontera exacta no se conoce.
- **Video muy corto.** 20 s es el límite del borrador de requisitos ("video de 10–20 s: nada"). Entre
  17.0 s (Zelie 012) y 28.0 s (011) no hay videos.
- **Muy pocos eventos.** Salta en **491** (2 eventos; ya estaba marcado "consultar con el equipo antes de
  citarlo") y en Zelie 005, 006, 014 y 015 por textura. En 005 y 014 los 2 eventos son reales; en 006 y 015
  el "1 confiable" no es un latido. El aviso no distingue: manda a mirar la figura 09. No cambia el
  veredicto (eso es el paso 8 de la revisión, que puede cambiar números).
- **Frecuencia con < 4 eventos.** Solo con conteo confiable. En Andrés 40V_2 (1 candidato, NO REPORTABLE,
  con frecuencia) se probó y **se sacó**: ahí la amplitud no se informa y la pregunta la contesta la
  respuesta forzada.
- **Respuesta forzada.** Los 10 videos con que se validó son todos de 0.1 Hz. A 1 Hz da p = 0.34 con
  latidos de 73 × ruido (Zelie 009, `zelie_17/` §8). El ± 10 % es la tolerancia de la búsqueda del tren.
  Fuera de ese rango ya no dice "no hay respuesta al estímulo": dice que la prueba no está validada.
- **"Basal"** (sin umbral): el título ya no dice "antes del estímulo". Si el reporte encontró el tren:
  "hasta la primera contracción estimulada"; si no: "primeros 10 s; el programa no sabe cuándo empezó el
  estímulo".

## En qué videos salta cada aviso (`tabla_avisos.csv`)

| aviso | Tecnun (11) | Andrés (9) | Zelie (17, corrida vigente) | Zelie por textura con franja fijada (8) |
|---|---|---|---|---|
| Orientación dudosa | ninguno | ninguno | **los 17** | — |
| Gel más oscuro que el fondo | ninguno | ninguno | **los 17** | — |
| Video muy corto | ninguno | ninguno | 008, 010, 012, 016 | ninguno |
| Video corto para el tren | ninguno | ninguno | (se corrieron sin frecuencia) | — |
| Muy pocos eventos | **491** (2 eventos) | ninguno | ninguno (todos NO REPORTABLE) | 005, 006, 014, 015 |
| Frecuencia con < 4 eventos | ninguno | ninguno | ninguno | — |
| Respuesta forzada no validada | ninguno | ninguno | ninguno (sin frecuencia; saltaría con 1 Hz) | — |

Lo que **no** quedó medido: el aviso de gel oscuro con `--metodo textura` en Zelie (ahí la franja la ubica
otra función; el criterio del percentil 25 es el mismo y no depende de eso).

## Verificación

`tests/test_revision.py` (sintéticos): cada aviso salta en su caso y no en el caso normal; E1, E2 y E3.
`verificar.bat`: la regresión de los 11 da idéntico.
