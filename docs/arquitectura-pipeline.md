# Arquitectura del pipeline (v4)

> Texto movido desde `CLAUDE.md` el 2026-12-13 (reorganización como índice), sin cambios de contenido salvo donde dice *[corregido 2026-12-13]*.


## Objetivo Principal
Automatizar el análisis de la contractilidad mecánica de cultivos celulares 3D
embebidos en geles: medir la deformación del gel a lo largo del tiempo de forma
automatizada, reproducible y **verificable**, a partir de video de microscopía.

## Pasos del pipeline

1. **Mapeo espacial (auto-ROI).** Se genera un `maxProjectStack` internamente,
   sin software externo. Sobre él, `preprocessing.auto_detect_roi` sigue la
   franja del gel columna a columna desde el centro hacia afuera, estima la
   *cintura* usando sólo columnas cuyo grosor es compatible con el gel, y elige
   por planitud la *gauge region*. Reporta los niveles que descartó y un
   veredicto explícito contra el criterio de aceptación
   (`cumple_criterio_aceptacion`). **Fase 3:** ancho mínimo 40 columnas × 3 px =
   120 px; se usan `min(60, ancho // 3)` columnas; el rescate exige contener la
   cintura. Ningún video necesita ROI manual.
2. **Detección subpíxel.** Gradiente de intensidad por columna y ajuste
   parabólico al máximo. Si el gradiente no supera `min_gradient`, la columna se
   descarta en vez de forzar una medición dudosa.
3. **Ajuste robusto.** RANSAC sobre 40–60 columnas con **polinomio de grado 2** y
   **umbral de residuo adaptativo** (3×MAD del propio fotograma).
4. **Cuatro series temporales, no una.** `y_top_px`, `y_bottom_px`,
   `thickness_px` (la resta) y `center_px` (el promedio).
5. **Eje temporal desde los timestamps del contenedor**, no `fotograma / fps`.
   **Orientación (2026-10-15):** todo supone el gel horizontal; si en el video está
   vertical (videos de Andrés), cada fotograma se gira 90° al leerlo (`--rotar auto`,
   default; regla medida en `data/_mediciones_fases/orientacion/`).
6. **Detección de eventos** sobre `center_px`, con elección automática del
   umbral dentro de la meseta y control de falsos positivos.
7. **Separación de estimuladas y espontáneas** por enganche de fase
   (`src/rhythm_split.py`).
8. **Opción `--metodo textura` (2026-10-16).** Para videos donde el borde no es un
   escalón nítido (Andrés): `center_px` se mide por el corrimiento de la textura de la
   franja, sin bordes; grosor aproximado y constante. El default sigue siendo bordes.
   Videos de más de 1920 px (4K) se miden achicados a la mitad (en 4K completo, 16–23
   min por video) y se informan en px del original. Validación y límites:
   `data/_mediciones_fases/textura/LEEME.md`. Con respuestas < 1.5 px o < 10 × ruido la
   amplitud por textura varía ~15–20 % (achicado contra 4K): el paso 2 lo avisa.
9. **Respuesta forzada (2026-10-19, `src/forzada.py`).** Solo con `--frecuencia-estimulo`
   y conteo NO REPORTABLE: ¿la franja se mueve en los instantes del estimulador más que
   en cualquier otro momento? Señal plegada al período contra 40 períodos de control
   (p ≤ 0.05) y amplitud mediana por pulso contra instantes sin pulso. **No es un
   conteo** y no cambia el veredicto. Validación: `data/_mediciones_fases/respuesta_forzada/`.
   Dos límites (revisión 2026-11-15): quita la deriva con **2 s fijos** (excepción a "la ventana
   del detrend no es fija") y **solo está validada a 0.1 Hz**: a 1 Hz dice "no hay respuesta" con
   latidos claros (Zelie 009), y por eso fuera de 0.1 Hz ± 10 % avisa "no validada".
10. **Avisos de la revisión 2026-11-15 (solo texto; ningún número cambia).** `main.py`: orientación
   dudosa (cociente 0.4–2) sin afirmar "VERTICAL"; gel más oscuro que el fondo. Reporte: video muy
   corto (< 20 s) o corto para el tren; "muy pocos eventos" con conteo de 1–2; frecuencia dada con
   < 4 eventos; respuesta forzada no validada; "basal" sin afirmar "antes del estímulo". Con `--k` a
   mano fuera de la meseta el conteo sale NO REPORTABLE. Umbrales medidos en 11 + 9 + 17 videos:
   `data/_mediciones_fases/avisos_revision/LEEME.md`.
11. **Opción `--gel-oscuro` (2026-11-26, apagada por defecto).** Gel oscuro sobre fondo claro (Zelie): invierte
   cada fotograma (255 − valor) al leerlo, antes de girar y de todo lo demás (`io_utils.fijar_gel_oscuro`, por
   variable de entorno para que la vean los procesos hijos). **Solo sirve con `--metodo textura`**; por bordes
   avisa y sigue (variante C de `data/_mediciones_fases/zelie_rescate/`). Rescata 4 de 13 de Zelie. Gel claro
   sigue siendo lo recomendado (`docs/requisitos-de-uso.md`).

## Stack Tecnológico

`opencv-python` (video e imagen), `numpy`, `scipy` (señal y picos),
`scikit-learn` (solo el sorteador de RANSAC; el ajuste es propio desde 2026-10-08), `matplotlib` (QC), `pandas` y `openpyxl` (salidas).
