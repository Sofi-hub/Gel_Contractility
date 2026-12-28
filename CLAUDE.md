# Proyecto: Análisis de Contractilidad de Geles 3D

## Objetivo
Medir de forma automática, reproducible y **verificable** cuánto se deforma un gel con un cultivo celular 3D
a lo largo del tiempo, a partir de un video de microscopía (`.mp4`/`.avi` crudo), sin software externo.
Es para Tecnun, que hoy usa MuscleMotion: `docs/contexto-tecnun-y-musclemotion.md`.

## Estructura y comandos

    src/preprocessing.py     CLAHE + auto-ROI (gauge region) + rescate por barrido
    src/edge_detection.py    borde subpíxel por columna
    src/robust_fitting.py    RANSAC grado 2 (propio, igual al de sklearn), umbral adaptativo
    src/io_utils.py          lectura de video + timestamps (read_pts_seconds)
    src/textura.py           OPCION main.py --metodo textura: corrimiento de la franja sin bordes (videos de Andres)
    src/forzada.py           respuesta FORZADA al reloj del estimulador (solo si el conteo es NO REPORTABLE)
    src/pipeline.py          orquestador -> 4 series por fotograma
    src/rhythm_split.py      estimuladas vs espontáneas (enganche de fase)
    src/cinetica.py          TTP, RT50, onset/offset y amplitud relativa, con cotas
    src/estadistica.py       MAD, mediana móvil y búsqueda de picos: UNA sola copia, tolerante a NaN
    src/qc_visualization.py  overlay de inliers/outliers, perfil de ROI
    src/plotting.py          figuras numeradas
    src/excel.py             lectura rapida de los Excel (python-calamine, opcional; solo ventana/informe/tabla)
    scripts/contraction_report.py   EL script principal de análisis
    scripts/motion_check.py         diagnóstico: QUÉ se mueve; confirma center_px por intensidad
    scripts/signal_check.py         diagnóstico sin umbral: ¿hay población de eventos? (cualquier sentido)
    scripts/procesar_carpeta.py     una CARPETA entera (ventana o consola): mismos pasos por video + tabla resumen
    scripts/informe.py              paso 4: informe_<carpeta>.html de una pagina; solo LEE los Excel y figuras
    scripts/regenerar_todo.py       regenera los 11 y compara viejo contra nuevo antes de borrar
    scripts/armar_entrega.py        arma entrega/Gel_Contractility y su .zip para Tecnun (programa + PDF; fuera de git)
    scripts/armar_visor.py          arma entrega/VisorEnVivo_<fecha>.zip: en_vivo.py con su propio Python, sin instalar nada
    interfaz.py + Analizar.bat      ventana para correr los pasos sin consola (no calcula nada propio)
    visor.py                        pestaña Resultados de la ventana: lista, numeros y grafico interactivo (solo LEE);
                                    marcar "dudosa" (marcas_<carpeta>.json, aparte), fotograma del pico, exportar ficha;
                                    sub-pestaña Pulsos: tabla por pulso, elegir pulsos y su MEDIA (seleccion_<carpeta>.json)
    comparar.py                     pestaña Comparar: 2+ resultados lado a lado, promedio superpuesto, amplitud con IC (solo LEE);
                                    o los N primeros estimulados / la selección guardada de cada uno, con su media
    en_vivo.py + EnVivo.bat         visor EN VIVO orientativo: captura la ventana de Labscope y grafica center_px (no guarda nada)
    configuracion.ini               valores con que arranca la ventana (sin parametros del analisis, a proposito)
    tests/correr_todo.py + verificar.bat   TODOS los tests y la regresión, con tiempos y OK/FALLA final
    tests/test_regresion.py         REGRESIÓN contra tests/referencia_regresion.json: 11 por bordes + 9 de Andrés
                                    por textura (--completo: además Video_prueba y 063 desde el video)
    tests/referencia.py             lista de videos de referencia, con sus argumentos, y la "huella"
    tests/generar_referencia.py     congela la referencia; solo con --aprobar "motivo"
    tests/test_seleccion_k.py       elección automática de k
    tests/test_cinetica.py          TTP/RT50 sobre eventos sintéticos de cinética conocida
    tests/test_nan.py               fotogramas sin medida (NaN): el análisis no se anula
    tests/test_deteccion.py         la detección ENTERA sobre sintéticos de conteo conocido
    tests/test_ritmo.py             estimuladas/espontáneas: pulsos que fallan, R5, R6, veredictos
    tests/test_roi.py               elección de ROI: columnas adaptables, piso 40, rescate con cintura
    tests/test_diagnosticos.py      motion_check (corrimiento conocido), signal_check, junto_al_borde
    tests/test_ransac.py            el RANSAC propio da lo mismo que el de sklearn (grados 1-3)
    tests/test_bordes.py            borde subpíxel y process_frame sobre bordes sintéticos
    tests/test_tiempos.py           timestamps y fotogramas perdidos
    tests/test_ventana_borde.py     decisión automática ±15 -> ±30 (B1, E4: solo sin borde, y si mejora)
    tests/test_deriva.py            ventana de la deriva con eventos lentos y débiles (E5, escalera)
    tests/test_visor.py             la pestaña Resultados muestra lo de los Excel (ficha de cada contraccion)
    tests/test_lote.py              la tabla de procesar_carpeta lee bien los Excel (no recalcula)
    tests/test_orientacion.py       gel vertical: rotación automática, mismo resultado que horizontal
    tests/test_orientacion_fondo.py orientación con fondo claro (el caso que falla en Zelie)
    tests/test_basal.py             resumen de la basal (C8): conteo, frecuencia y actividad en 5 videos
    tests/test_textura.py           --metodo textura: corrimiento conocido (sintetico), main.py, reporte y comandos
    tests/test_forzada.py           respuesta forzada: pulsos de 3 y 5 x ruido se ven; ruido y sacudidas no
    tests/test_gel_oscuro.py        --gel-oscuro: gel oscuro sintetico, sin la opcion no se mide, con ella si
    tests/test_movimiento_parcial.py  aviso "una parte de la zona casi no se movió" (posible burbuja)
    tests/test_informe_avisos.py    el informe muestra todos los avisos que guardaron los Excel
    tests/test_revision.py          revisión 2026-11: --k a mano fuera de la meseta, video < 8 s, IC negativo, avisos
    tests/test_riesgos_menores.py   E7 (textura recortada), E9 (hojas con --compare), E12 (segunda frecuencia sin evaluar)
    tests/test_en_vivo.py           visor en vivo: motor, avisos, hilos y captura de ventana (sin Labscope)
    docs/                           documentación vigente; docs/historia/ = propuestas y diagnósticos de fases cerradas
    data/_mediciones_fases/         una carpeta por medición, con LEEME.md; índice en su LEEME.md

Flujo normal: doble clic en `Analizar.bat`, o:

    python main.py --video "<ruta>" --output-dir data/processed_data/<nombre> --base-tiempo pts
    python scripts/contraction_report.py \
           --input data/processed_data/<nombre>/serie_temporal_<nombre>.xlsx --frecuencia-estimulo 0.1

Una carpeta entera: `python scripts/procesar_carpeta.py --carpeta "<videos>"`. `--frecuencia-estimulo` solo si
el equipo la informa. Opciones (`--procesos`, `--exigir-roi`, `--verbose`, ventana del borde, `--half-window`),
resultados vigentes y frecuencias de cada video: `docs/opciones-y-resultados-vigentes.md`. Consola:
`docs/guia-salida-consola.md`.

**Verificar un cambio:** `verificar.bat` (todos los tests + regresión); `verificar.bat completo` si se tocó ROI,
bordes, RANSAC o la lectura del video. Cambio intencional y aprobado:
`python tests/generar_referencia.py --aprobar "motivo"`.

**Línea base** (no puede cambiar sin un cambio medido y aprobado):

| video | eventos |
|---|---|
| Video_prueba | 29 (6 estimulados, T = 10.00043 ± 0.0023 s) |
| Video_063 | 6 |
| Video_268 | 6 |
| Video_466 | 5 (ROI automática) |
| Video_583 | 6 |
| Video_491 | 2 |

## Los cinco hallazgos que definen el método — NO revertir
Detalle, números y evidencia: `docs/hallazgos-del-metodo.md`.
1. **Detectar sobre `center_px`, no sobre `thickness_px`:** la contracción es sobre todo una traslación de la
   franja, y el grosor es ciego a ella. Se reporta la amplitud de la traslación en % del grosor en reposo (y px);
   el adelgazamiento es solo diagnóstico.
2. **Estimuladas vs espontáneas por enganche de fase**, no por amplitud ni por ventana temporal. Instante =
   inicio (10 %); con `--frecuencia-estimulo`, búsqueda solo a ±10 %. Espontáneas: mediana e IQR, nunca un número.
3. **El eje temporal sale de los timestamps del contenedor** (`--base-tiempo pts` siempre), no de `fotograma / fps`.
4. **`k` automático dentro de la meseta:** gana la de `k` más bajo; los falsos se filtran antes; una
   meseta necesita ≥ 2 eventos (1 evento no es conteo). Sin meseta,
   `[NO REPORTABLE]`.
5. **A 30 fps TTP y RT50 no son medibles en contracciones rápidas:** solo una cota (`< 100 ms`) si la subida
   abarca < 5 fotogramas. Pico = primer fotograma al 95 % del máximo (B6).

## Reglas estrictas para el código — NO revertir
Porqués y casos que las motivaron: `docs/hallazgos-del-metodo.md`, sección "Reglas Estrictas".
- **Cero dependencia externa:** nunca sugerir MuscleMotion ni ImageJ en el flujo; se mide geometría de borde.
- **Cero cajas negras:** todo análisis puede generar una figura de diagnóstico.
- **Outliers por columnas**, estadísticamente; nunca "adivinar" datos faltantes.
- **Verificar antes de reportar:** meseta con 0 falsos, control con la señal invertida, regresión idéntica salvo
  cambio medido y aprobado. **Nunca** ajustar un parámetro hasta que dé lindo.
- **Ningún parámetro atado al tamaño del sujeto** (el viejo `min_roi_width_frac = 0.35` es lo que no hay que hacer).
- **No suavizar con pasabanda:** la deriva se quita con mediana móvil.
- **Una sola MAD y una sola mediana móvil** (`src/estadistica.py`); un fotograma sin medida no se interpola.
- **Evento = altura y prominencia ≥ k·ruido**, sin separación mínima en tiempo (`--sep-s` no existe más).
- **La ventana del detrend no es fija:** ≥ 3 × el evento más largo, mínimo 2 s, conteo igual con 0.75/1/1.5 ×;
  si no se puede medir la duración, escalera 2–3–4–6 s (E5).
- **Fuera de alcance:** no calibrar px → mm (los videos tienen distinto aumento); todo en px o relativo. No
  proponerlo salvo que Franco lo pida.

## Modo de trabajo (acordado con Franco, 2026-10-26; actualizado 2026-12-13)

**Al empezar una tarea:** leer `docs/pendientes.md` (la lista única de lo que falta); decir si la tarea cambia
números informados (si sí: solo medir); decir en qué rama se trabaja; al final, `verificar.bat` (o `completo`).

**Regla de cambios**
- **No cambia ningún número informado** (diagnósticos, ventana, textos, docs, limpieza): se hace, se corre
  `verificar.bat` y se commitea en la notebook **sin push**; al final, un resumen corto (qué cambió, resultado
  de `verificar.bat`, cómo deshacerlo).
- **Cambia un número informado:** se mide, se deja la tabla antes/después y **se espera el visto bueno** de
  Franco. Nunca se implementa antes.
- Varias propuestas a decidir van juntas en una lista numerada, para aprobar de una vez.
- Si algo no avanza, parar y preguntar.
- **Las marcas y selecciones van a git:** los `marcas_*.json` y `seleccion_*.json` que guarda la ventana
  se commitean junto a los resultados; no van a `.gitignore` (decisión de Franco, 2026-10-26).
- En la carpeta principal, sin worktree (una sesión en worktree no puede editar la carpeta principal). Se puede usar una rama corta, que se une a main al terminar.
- Mediciones: `data/_mediciones_fases/<tema>/` con `LEEME.md` y una línea en `data/_mediciones_fases/LEEME.md`.
  Al terminar algo: sacarlo de `docs/pendientes.md` y anotar una línea en `docs/registro-de-cambios.md`.
- El cuaderno se guarda **sin salidas**, y sus salidas no van a `processed_data`.

**Dónde va cada tarea.** Todo se planifica y se hace en Claude Code. Franco tiene poca experiencia con Claude
Code: explicarle en simple los comandos de git, ramas o permisos cuando aparezcan. Avisar solo cuando algo
conviene **fuera**: redactar mails o preguntas al equipo (al equipo solo preguntas de biología o de laboratorio)
o pensar una decisión sin la carpeta abierta (chat). El formato viejo de "prompt para pegar":
`docs/historia/claude-md-notas-2026-10.md`.

**Este archivo es un índice.** Acá van solo el mapa, las reglas y el modo de trabajo. Cada hallazgo o decisión
nueva se escribe en su doc de `docs/` y acá se agrega, como mucho, una línea con la ruta.

## Índice de documentos
- `docs/arquitectura-pipeline.md`: los pasos del pipeline v4 (auto-ROI … `--gel-oscuro`) y el stack.
- `docs/hallazgos-del-metodo.md`: los cinco hallazgos y las reglas estrictas, con su evidencia.
- `docs/limites-conocidos.md`: lo que el método no resuelve (vibración, actividad continua, 491, cinética…).
- `docs/opciones-y-resultados-vigentes.md`: opciones de consola, resultados vigentes, frecuencias, línea base.
- `docs/pendientes.md`: lo que falta. `docs/registro-de-cambios.md`: qué se hizo, por fecha.
- `docs/revision-general-2026-11.md`: revisión general y sus pasos. `docs/requisitos-de-uso.md`: cómo grabar.
- `docs/contexto-tecnun-y-musclemotion.md`, `docs/comparacion-musclemotion.md`, `docs/raritos.md`: Tecnun,
  carpetas `OK` y `RARITOS`.
- `docs/separacion-estimuladas-espontaneas.md`, `docs/base-de-tiempo-y-frames-perdidos.md`,
  `docs/metricas-cinetica-TTP-RT50.md`: detalle de los hallazgos 2, 3 y 5.
- `docs/tecnun/manual-de-uso.md` y `docs/tecnun/documento-tecnico.md`: lo que se entrega a Tecnun.
- `docs/guia-salida-consola.md`: qué significa cada línea de la consola.
- `data/_mediciones_fases/LEEME.md`: índice de todas las mediciones.
