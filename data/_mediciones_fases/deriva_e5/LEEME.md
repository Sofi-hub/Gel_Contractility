# E5: ventana de la deriva con eventos lentos y débiles (2026-12-11, solo medición)

Paso 7 de `docs/revision-general-2026-11.md`. **No se cambió el programa**: las variantes reemplazan
`contraction_report.ventana_deriva` solo dentro de `medir.py`.

## El problema
La ventana de la mediana móvil que quita la deriva es ≥ 3 × el evento más largo (mínimo 2 s). Pero la duración
se mide **solo con eventos ≥ 10 × ruido**. Si ninguno llega, la ventana queda en 2 s **sin aviso**, y con
eventos de ≥ 1 s la mediana "baja con el evento" y se los come. No se pierde solo amplitud: **se pierde el
conteo** (`tests/test_deriva.py`).

## Variantes
| | qué hace |
|---|---|
| **A** | actual |
| **B8 / B6** | la duración se mide con eventos ≥ 8 (o 6) × ruido en vez de 10 |
| **C** | solo si la duración **no se pudo medir**: probar ventanas 2 → 3 → 4 → 6 s y quedarse con la primera cuyo conteo tiene meseta (0 falsos de control) y es el mismo con 0.75 / 1 / 1.5 ×. Si ninguna, 2 s como hoy |
| **D** | = A en números; solo aviso "no se pudo medir la duración de los eventos: ventana en 2 s" |

## Casos
- **Sintéticos** (60 s, 30 fps, ruido 0.05 px, 5 eventos cada 10 s): duración 0.3 / 0.6 / 1.2 / 2 s × amplitud
  6 / 8 / 10 / 15 × ruido × 3 semillas; y lo mismo con el **primer evento a 0.3 s del inicio**. Control: 10
  series **solo ruido**.
- **Videos:** los 11 de la regresión, los 9 de Andrés (textura) y los 5 de Zelie con eventos largos
  (005, 007, 011, 014, 017; series por textura con la franja fijada, regeneradas con `series_zelie.py` porque
  no habían quedado guardadas; dan **el mismo conteo** que las consolas de `zelie_17/textura_franja_fija/`).

## Resultados

### Sintéticos: de 3 semillas, cuántas dan "5 eventos, conteo confiable"
| primer evento | dur (s) | × ruido | A | B8 | B6 | **C** |
|---|---|---|---|---|---|---|
| normal | 0.3 | 6 | 1 | 1 | 1 | **2** |
| normal | 0.6 | 6 | 2 | 2 | 2 | **3** |
| normal | 1.2 | 6 | 0 | 0 | 0 | **2** |
| normal | 1.2 | 8 | **0** | 3 | 3 | **3** |
| normal | 2.0 | 6 | 0 | 0 | 0 | **2** |
| normal | 2.0 | 8 | **0** | 2 | 3 | **3** |
| normal | 2.0 | 10 | **0** | 3 | 3 | **3** |
| al inicio | 1.2 | 8 | 0 | 2 | 2 | **3** |
| al inicio | 1.2 | 10 | 2 | 3 | 3 | **3** |
| al inicio | 2.0 | 8 | 0 | 0 | 2 | **2** |
| al inicio | 2.0 | 10 | 0 | 3 | 3 | **3** |

Las demás combinaciones (0.3–0.6 s a ≥ 8 ×; cualquier duración a 15 ×) dan 3 de 3 en todas las variantes.
Tabla completa: `tabla_sinteticos.csv`.

- **Peor de lo que se sabía:** con eventos de **2 s** la regla actual falla **incluso a 10 × ruido** (0 de 3).
  La causa: tras quitar la deriva con 10 s, un evento de 2 s ya pierde altura y no llega a "claro".
- **Solo ruido:** ninguna variante da un conteo confiable con eventos (0 de 10 en las cuatro).
- La amplitud relativa (pico medido / verdadero) es igual en A y C donde las dos cuentan (diferencias < 3 %).

### Videos reales (25)
| variante | cambia algo |
|---|---|
| **C** | **nada**: los 25 dan idéntico (ventana, conteo, veredicto y amplitud) |
| **D** | nada en números; el aviso saltaría en 6 (068, 304, 10V_2, 20V_1, 20V_2, 40V_2: todos ya NO REPORTABLES) |
| B8 / B6 | **341**: ventana 2 → 3.1 s y 22 → 25 eventos (sigue NO REPORTABLE, pero cambia la huella de la regresión) |

Zelie: 005 (2), 007 (3) y 014 (2) confiables; 011 y 017 NO REPORTABLES por el evento pegado al inicio, **igual
en las cuatro variantes** (tienen duración medida, ventana ~5 s: su problema no es E5). Tabla: `tabla_videos.csv`.

## Recomendación — **aprobada e implementada el 2026-12-11** (`ventana_deriva`, `ventana_origen`)
**C + el aviso de D.** Es la única que recupera los eventos lentos y débiles, también con un evento al
inicio, sin falsos en el ruido y **sin mover ningún número de los 25 videos**. B mejora menos y mueve 341.
El aviso de D se agregaría cuando la duración no se pudo medir ("ventana elegida por estabilidad: X s" o
"ventana en 2 s, puede comerse eventos lentos").

Si se aprueba: implementar en `ventana_deriva` (`scripts/contraction_report.py`), reescribir los checks
"ACTUAL" de `tests/test_deriva.py`, y `verificar.bat` (debe dar idéntico; no haría falta `--aprobar`).

## Archivos
`medir.py` (variantes y tablas), `series_zelie.py` (+ `series_zelie/`, `consola_series_zelie.txt`),
`tabla_sinteticos.csv`, `tabla_videos.csv`.
