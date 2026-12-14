# Opciones, resultados vigentes y línea base

> Texto movido desde `CLAUDE.md` el 2026-12-13 (reorganización como índice), sin cambios de contenido salvo donde dice *[corregido 2026-12-13]*.

## Flujo, opciones y resultados vigentes

Flujo normal: doble clic en `Analizar.bat` (la ventana corre estos mismos comandos; también una carpeta entera), o:

    python main.py --video "<ruta>" --output-dir data/processed_data/<nombre> \
           --base-tiempo pts
    python scripts/contraction_report.py \
           --input data/processed_data/<nombre>/serie_temporal_<nombre>.xlsx \
           --frecuencia-estimulo 0.1

Una carpeta entera: `python scripts/procesar_carpeta.py --carpeta "<videos>"` (tabla
`resumen_carpeta_<fecha>.xlsx` en `data/processed_data`). Versiones fijas en
`requirements.txt` (las del `.venv`; con ellas la regresión da idéntico).

`--procesos N` (en `main.py`) reparte los fotogramas entre N núcleos; por
defecto 2 (en la notebook de Franco, 4 núcleos, más procesos no ganan nada y 7
es más lento: lo que tarda es leer el video, en serie). El resultado es
idéntico con cualquier N. `contraction_report.py` también tiene `--procesos`
(default 2): reparte el Monte Carlo de la prueba del tren, que es lo que más
tarda con muchos eventos (613: 21 → 11 s; 2026-10-10). Resultado idéntico.
`--exigir-roi` hace que aborte si la ROI no cumple el criterio de aceptación,
en vez de avisar y seguir emitiendo números. `--verbose` (en los tres scripts)
imprime el detalle técnico; sin él la consola muestra solo resultados y AVISOS
cuando hay que actuar, y todo queda igual en los Excel. La ventana de búsqueda del
borde es automática (B1, 2026-10-10): ±15 px y, si el borde se sale (más del 20 %
de los fotogramas con bordes en el límite de la ventana, o más del 1 % **sin borde**; los
dudosos no cuentan), `main.py` reprocesa con ±30 y se queda con ±30 **solo si mejora** (menos
fotogramas en el límite o sin borde); si no, vuelve a ±15 y lo dice (E4, 2026-12-13:
`data/_mediciones_fases/e4_ventana_borde/`). `--half-window N` la fija a mano. Qué significa cada línea de
la consola: `docs/guia-salida-consola.md`.

Los resultados vigentes están en `data/processed_data/<carpeta>/`,
regenerados el 2026-10-08 con `scripts/regenerar_todo.py` (nombres nuevos, sin
cambiar ningún número). Las corridas anteriores, solo en el historial de git.
Qué argumentos lleva cada carpeta está en `tests/referencia.py` (desde B1 ninguno
lleva `--half-window`: 068 y 341 pasan solos a ±30; 304 queda en ±15). La frecuencia 0.1 Hz de los cinco
videos con voltaje que la llevan (Video_prueba, 063, 268, 466, 583) y de 476 **está confirmada** por el equipo
(2026-10-15: todos los videos con voltaje en el nombre se estimularon a 0.1 Hz). 491 (36 Hz) va sin
frecuencia. 613 y 068 también se estimularon a 0.1 Hz, pero en la regresión siguen **sin** frecuencia a
propósito, para no moverla (B7: la búsqueda dirigida no encuentra respuesta). En videos nuevos se pasa
solo si el equipo la informa.

**El cuaderno se guarda SIN salidas** (en Jupyter/VS Code: "Clear All Outputs" antes de commitear): con
los gráficos adentro pesaba 2.4 MB y cada versión engordaba el historial (sin salidas: 100 KB; 2026-10-26).

**Verificar un cambio:** `verificar.bat` (todos los tests + `tests/test_regresion.py`; = `python tests/correr_todo.py`)
y, si se tocó ROI, bordes o RANSAC, `verificar.bat completo`. Si el cambio es intencional y aprobado:
`python tests/generar_referencia.py --aprobar "motivo"`. **No guardar en
`processed_data` salidas del cuaderno**: el `contracciones.xlsx` (nombre viejo) de Video_prueba
apareció reescrito con `win_s` fijo de 2 s (28 eventos; probablemente el
cuaderno) y la regeneración lo devolvió a 29. Línea base: Video_prueba 29 eventos (6 estimulados, T = 10.00043 ±
0.0023 s); 063: 6; 268: 6; 466: 5 (ROI automática); 583: 6; 491: 2.

## Resultados de referencia (vigentes; TTP/RT50 con el pico de B6, 2026-10-15; borde del 2026-12-14)

Veredicto de calidad (2026-12-13; `veredicto_calidad/`): **sin reservas** en todos los reportables de
abajo salvo **40V_3, "no medible"** (9.5: conteo sí, amplitud no). 476 y 491 eran "con reserva" (14.7 y
14.9 × ruido) y desde el arreglo del borde (2026-12-14) quedan "sin reservas" por poco (15.1 y 15.2).
Ningún conteo cambió.

| video | eventos | amplitud (estimulados) | TTP | RT50 |
|---|---|---|---|---|
| Video_prueba | 29 (6 estimulados) | 2.31 % = 6.81 px | < ~100 ms | < ~100 ms |
| Video_063 | 6 (5 estimulados) | 0.57 % = 1.59 px | < ~100 ms | < ~100 ms |
| Video_268 | 6 | 0.57 % = 1.55 px | < ~100 ms | < ~100 ms |
| Video_466 | 5 | 2.21 % = 4.44 px | 221 ms | 183 ms |
| Video_583 | 6 | 1.29 % = 3.06 px | 190 ms | 249 ms |
| Video_491 | 2 (sin tren) | 0.40 % = 1.01 px (todos) | 556 ms | 481 ms |

Regresión *[corregido 2026-12-13: hoy son los 11 por bordes + los 9 de Andrés por textura]*: los 11 videos de `tests/referencia.py` contra `tests/referencia_regresion.json` (Video_prueba 29 y
063 con 6 son los de siempre). Los cinco con tren dan 0.1 Hz (confirmado por el equipo), captura 100 %, p = 0.001.
491 (36 Hz): dos contracciones de ~1 s en sentido contrario, compatible con un tétanos fusionado; no citar
sin el equipo.

RARITOS (`docs/raritos.md`): 476 normal (6 estimuladas, 0.65 %); 613 NO REPORTABLE (vibración);
068 y 304 actividad continua (el conteo no aplica); 341 NO REPORTABLE (mezcla).

Videos de Andrés (textura, `data/_mediciones_fases/textura/LEEME.md`): 4 de 9 reportables (10V_1, 20V_3,
40V_1, 40V_3); los otros 5 responden por respuesta forzada (`respuesta_forzada/LEEME.md`).

> (La tabla de arriba venía de `docs/ESTADO-arranque-chat-nuevo.md`, hoy `docs/registro-de-cambios.md`.)
