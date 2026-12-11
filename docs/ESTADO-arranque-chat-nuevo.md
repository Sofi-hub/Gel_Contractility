# Estado y arranque de un chat nuevo

Actualizado 2026-11-15. Corto a propósito: lo que falta está en `docs/pendientes.md`; la versión larga
anterior, en `docs/historia/estado-hasta-2026-10-26.md`.

## Prompt para pegar en el chat nuevo

```
Continuamos gel_contractility (Tecnun). Leé CLAUDE.md, docs/ESTADO-arranque-chat-nuevo.md y
docs/pendientes.md (son cortos; lo demás, solo si la tarea lo pide). Repo:
C:\Users\Franco Rita\Facultad\Espana\Análisis_de_Datos\gel_contractility_git\Gel_Contractility
Videos: solo si la tarea los pide, nunca los originales de Andrés (520 MB, 4K): copias de
scripts/achicar_video.py.

Reglas: medir y proponer primero, explicarme en simple, respuestas cortas, comandos de git juntos al final.
- No cambia ningún número: hacelo, corré verificar.bat, commit sin push y contame al final.
- Cambia un número informado: medilo, dejame la tabla y esperá mi visto bueno.
- Decime siempre si la tarea conviene hacerla en Claude Code o en el chat; si va a Claude Code,
  dame el prompt listo para pegar (formato en CLAUDE.md, "Modo de trabajo").
- Mediciones: data/_mediciones_fases/<tema>/ con LEEME.md y una línea en data/_mediciones_fases/LEEME.md.
- Al terminar algo: sacarlo de pendientes.md y anotar una línea en la historia de este archivo.
Objetivo de este chat: <completar>
```

## Cómo trabajamos

- **Regla y dónde va cada tarea (Claude Code o chat):** `CLAUDE.md`, sección "Modo de trabajo".

- **Los documentos viven solo en `docs/`** (git). El proyecto de Claude tiene un solo archivo con este
  prompt; no hay copias que sincronizar.
- **Verificar un cambio:** doble clic en `verificar.bat` (todos los tests y la regresión rápida, con los
  tiempos y OK/FALLA al final). `verificar.bat completo` agrega `--completo` (si se tocó ROI, bordes,
  RANSAC o la lectura del video). Cambio intencional y aprobado:
  `python tests/generar_referencia.py --aprobar "motivo"`.
- **Recomendado:** Claude Code abierto en la carpeta del repo (lee, corre tests y commitea en la notebook,
  sin copiar archivos a la nube).

## Cómo se usa el programa

Doble clic en `Analizar.bat` (pestañas Analizar, Resultados y Comparar). Por consola: `main.py` y
`scripts/contraction_report.py`; una carpeta: `scripts/procesar_carpeta.py`. Todo lo que se imprime:
`docs/guia-salida-consola.md`.

## Resultados de referencia (vigentes; TTP/RT50 con el pico de B6, 2026-10-15)

| video | eventos | amplitud (estimulados) | TTP | RT50 |
|---|---|---|---|---|
| Video_prueba | 29 (6 estimulados) | 2.31 % = 6.81 px | < ~100 ms | < ~100 ms |
| Video_063 | 6 (5 estimulados) | 0.56 % = 1.59 px | < ~100 ms | < ~100 ms |
| Video_268 | 6 | 0.57 % = 1.55 px | < ~100 ms | < ~100 ms |
| Video_466 | 5 | 2.16 % = 4.36 px | 183 ms | 226 ms |
| Video_583 | 6 | 1.31 % = 3.10 px | 189 ms | 252 ms |
| Video_491 | 2 (sin tren) | 0.40 % = 1.02 px (todos) | 557 ms | 480 ms |

Regresión: los 11 videos de `tests/referencia.py` contra `tests/referencia_regresion.json` (Video_prueba 29 y
063 con 6 son los de siempre). Los cinco con tren dan 0.1 Hz (confirmado por el equipo), captura 100 %, p = 0.001.
491 (36 Hz): dos contracciones de ~1 s en sentido contrario, compatible con un tétanos fusionado; no citar
sin el equipo.

RARITOS (`docs/raritos.md`): 476 normal (6 estimuladas, 0.64 %); 613 NO REPORTABLE (vibración);
068 y 304 actividad continua (el conteo no aplica); 341 NO REPORTABLE (mezcla).

Videos de Andrés (textura, `data/_mediciones_fases/textura/LEEME.md`): 4 de 9 reportables (10V_1, 20V_3,
40V_1, 40V_3); los otros 5 responden por respuesta forzada (`respuesta_forzada/LEEME.md`).

## Historia (una línea por paso; detalle en `docs/historia/` y en los LEEME de mediciones)

- **2026-12-11:** revisión, paso 7 (E5): si no se puede medir la duración de las contracciones, la ventana
  de la deriva se elige por escalera (2, 3, 4, 6 s: la primera con conteo estable); si ninguna, 2 s y AVISO.
  Ningún número de los 25 videos cambia (`deriva_e5/`); recupera eventos lentos y débiles.
- **2026-11-26:** requisitos de uso decididos (`docs/requisitos-de-uso.md`, en dos partes: guía para quien
  graba y requisitos técnicos) y opción `--gel-oscuro` (invierte la imagen; con `--metodo textura`; apagada
  por defecto; casilla en la ventana; `tests/test_gel_oscuro.py`; Zelie 005 igual a `zelie_rescate` E). Sin
  cambio de números. Siguiente: documentación para Tecnun (manual de uso + documento técnico).

- **2026-11-26:** revisión, paso 4: 6 tests nuevos (borde, tiempos, ±30, orientación con fondo claro,
  deriva E5) y huella ampliada (basal, IC 95 %, cinética por grupo, forzada; + los 9 de Andrés), sin cambio
  de números. Hallados: sesgo del borde junto al límite, E8 hace retroceder el eje, E5 pierde el conteo.
- **2026-11-15:** revisión general, pasos 1–3 (`docs/revision-general-2026-11.md`): avisos que faltaban
  (video corto, gel más oscuro que el fondo, orientación dudosa sin afirmar "VERTICAL", muy pocos eventos,
  frecuencia con < 4 eventos, respuesta forzada no validada fuera de 0.1 Hz, "basal" sin "antes del
  estímulo"), con umbrales medidos en 11 + 9 + 17 videos (`avisos_revision/LEEME.md`); E1 (`--k` a mano
  fuera de la meseta = NO REPORTABLE), E2 (video < 8 s ya no hace caer el reporte), E3 (IC con extremo
  negativo); textos al día (C1–C10, C12, C13). Ningún número cambió; `tests/test_revision.py`.
- **2026-11-15:** revisión general del proyecto, solo lectura (`docs/revision-general-2026-11.md`): 12
  errores probables, reglas de pocos videos, contradicciones y 10 pasos a seguir.
- **2026-11-15:** borrador de requisitos mínimos de uso (`docs/requisitos-de-uso.md`), con la evidencia de
  cada uno (`requisitos_uso/`).
- **2026-11-15:** medición: respuesta forzada a 1 Hz en los videos de Zelie que laten sin parar → como
  está no sirve a 1 Hz (`zelie_17/LEEME.md` §8). Sin implementar.
- **2026-11-15:** medición: textura con la franja fijada a mano en 11 videos de Zelie → mide; 3 de 11
  con conteo confiable (`zelie_17/LEEME.md` §7). Sin implementar. Preguntas para Zelie anotadas.
- **2026-11-11:** 17 videos nuevos y requisitos de uso a pendientes; al equipo solo preguntas de biología.
- **2026-11-11:** IC 95 % de la amplitud de la respuesta forzada (`forzada_amplitud_ic95_px/_pct`, mismo
  bootstrap que los estimulados; aprobado): consola, informe, Números y Comparar. Andrés rehecho (pasos 2
  y 4): ningún valor anterior cambió (`ic_forzada/LEEME.md`).
- **2026-11-11:** ventana: respuesta forzada en Gráfico (pulsos del estimulador sobre la curva y vista
  propia con la media, p y amplitud) y en Comparar (media superpuesta y cada pulso); código común de las
  dos pestañas en `visor.PestanaBase`. No cambia ningún número.
- **2026-10-30:** trenes medidos (491 y 341 ubicados, 304 no; `trenes_frecuencia/`).
- **2026-10-30:** respuestas de la reunión anotadas (`preguntas-reunion-equipo.md`): la respuesta forzada
  les sirve; los videos tipo Andrés no serán el foco; protocolo de los videos de frecuencia; pendientes al día.
- **2026-10-27:** fotogramas de Video_prueba 6.8–7.5 s exportados (`huecos_grabacion/fotogramas_7_28/`):
  en 7.28 s los dos bordes saltan juntos un fotograma y vuelven. El worktree viejo se borró; Claude Code
  trabaja en la carpeta principal.

- **2026-10-27:** cierre de D/H13: sin piso de duración; el evento de 7.28 s queda como contracción
  (Video_prueba 29). Pregunta 10 al equipo: eventos de 1 fotograma.
- **2026-10-27:** cinética de la respuesta forzada (TTP/RT50 pulso a pulso) en consola, Excel,
  informe, ventana y tabla de carpeta; pasos 2 y 4 de los 9 de Andrés rehechos.
- **2026-10-27:** asimetría del ruido (sesgo y cola arriba/abajo) guardada como diagnóstico sin umbral.
- **2026-10-27:** dos mediciones sin implementar: marcar los fotogramas de confianza baja de la
  textura NO sirve (466 sube de 6 a 8-13), y el filtro por duración solo cambiaría el 29 de
  Video_prueba. Pregunta 9 para el equipo: 20V_1 bifásico.
- **2026-10-26:** tres mediciones: cinética desde la respuesta forzada (sirve pulso a pulso), textura en
  583/466/063/268 (solo 466 falla, por la correlación) y H13 (el control solo se equivoca grave con ruido
  asimétrico a favor).
- **2026-10-26:** marcas dudosas y selección de pulsos guardadas por instante.
- **2026-10-26:** tabla de carpeta sin amplitud en conteos NO REPORTABLES; RARITOS docx/pdf a `docs/historia`.
- **2026-10-26:** revisión de la forma de trabajar: documentos solo en `docs/`, pendientes y ESTADO cortos,
  `verificar.bat`, índice de mediciones.
- **2026-10-19:** control 4K completo contra achicado; aviso de respuesta chica con textura; respuesta forzada
  (consola, Excel, informe, ventana, tabla de carpeta).
- **2026-10-16/17:** medición por textura como opción (`--metodo textura`); carpeta de Andrés.
- **2026-10-15:** B6 (pico = primer fotograma ≥ 95 % del máximo); basal (C8); rotación para gel vertical;
  ventana: pulsos, selección y Comparar; textos "mediana"/"media".
- **2026-10-11:** pestaña Comparar, detalles de la ventana; tiempos de `main.py` en la notebook (~50 s).
- **2026-10-10:** ventana de búsqueda automática (±15/±30); carpeta entera; informe HTML; IC 95 %; avisos;
  versiones fijas; mediciones D1–D7, H16, H23, H28–H30.
- **2026-10-08:** nombres de Excel con el video; código más rápido (RANSAC propio, paralelo); regresión automática.
- **2026-10-07:** RARITOS procesados; consola clara; ventana (`interfaz.py`).
- **Fases 2.2–4 y v4 (septiembre–octubre):** ver `docs/historia/`.
