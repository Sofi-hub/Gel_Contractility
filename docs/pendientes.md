# Pendientes (solo lo abierto)

Actualizado 2026-11-26. **Lista única de lo que falta.** Lo hecho y cómo se decidió está en
`docs/historia/pendientes-hasta-2026-10-26.md` (copia completa de la lista anterior) y en los
LEEME de `data/_mediciones_fases/` (índice: `data/_mediciones_fases/LEEME.md`).
Regla: cuando algo se termina, se borra de acá y se anota en una línea en `ESTADO` (historia).

## 0. Revisión general 2026-11-15 (`docs/revision-general-2026-11.md`): lo que sigue
Hechos los pasos 1–4 (avisos, E1–E3, textos, tests). Quedan, en este orden (numeración de la sección 6).
Los tests del paso 4 que dicen "ACTUAL" documentan lo de hoy y se reescriben si se aprueba el paso
correspondiente (`test_orientacion_fondo.py` → 5, `test_ventana_borde.py` → 6, `test_deriva.py` → 7):
- **5. Regla de orientación:** medir alternativas en 11 + 9 + 17 (no girar en la duda; decidir por dónde
  se sigue la franja). En los 20 validados tiene que dar idéntico; en Zelie cambia el giro → tabla.
  Hoy solo avisa (duda 0.4–2).
- **6. Disparo de ±30 (E4):** separar "sin borde" de "dudoso" y quedarse con ±15 si ±30 no mejora.
  Puede cambiar números → solo medir y tabla.
- **7. Ventana de la deriva con eventos lentos y débiles (E5)** y control de ventana con un evento al
  inicio: medir con 491, los 5 de eventos largos de Zelie y sintéticos. Puede cambiar → solo medir.
  **Peor de lo que decía la revisión** (`tests/test_deriva.py`, 2026-11-26): con 5 eventos de 1.2 s a
  8 × ruido la ventana queda en 2 s sin aviso y el conteo sale **0, NO REPORTABLE**; con `--win-s 4`, 5
  confiables. No se pierde solo amplitud: se pierde el conteo.
  **Medido el 2026-12-11** (`data/_mediciones_fases/deriva_e5/LEEME.md`): la variante C (si no se mide la
  duración, ventanas 2 → 3 → 4 → 6 s hasta que el conteo sea estable) recupera los sintéticos sin falsos y deja
  idénticos los 25 videos. **Falta el visto bueno** para implementarla (con aviso).
- **8. Piso de eventos y tope de la grilla de k (E6, "1 evento confiable"):** medir qué cambia; cuidado
  con 491 (2 eventos). Hoy solo avisa "muy pocos eventos". Puede cambiar veredictos → solo medir.
- **9. Zelie:** decidido (2026-11-26): gel claro = recomendación, y opción `--gel-oscuro` (con
  `--metodo textura`) para los videos ya grabados. Queda el giro: con fondo claro hay que pasar `--rotar 0`
  (paso 5).
- **10. Respuesta forzada para frecuencias altas (1 Hz)**, solo si Zelie confirma el estímulo. Hoy avisa
  "no validada".
- **Hallados al escribir los tests del paso 4 (2026-11-26; no arreglados):**
  - **Sesgo del borde junto al límite de la ventana** (`edge_detection.py`, `tests/test_bordes.py` 3b):
    a menos de ~2.5 px de un extremo, `np.gradient` usa la diferencia de un solo lado y el borde sale
    corrido hacia afuera hasta ~0.42 px (lejos del extremo, < 0.02 px). Son los bordes que cuentan "en el
    límite"; si son menos del 20 % de los fotogramas quedan medidos con ese sesgo. Puede cambiar números.
  - **E8 es peor:** con menos marcas de tiempo que fotogramas, los sobrantes usan fotograma / fps y el eje
    **retrocede** (no solo se desvía), sin aviso y con "base de tiempo: pts" (`tests/test_tiempos.py`).
  - E4 y E11 confirmados tal como los describe la revisión (`test_ventana_borde.py`, `test_bordes.py`).
- **Sin número en la sección 6, anotados en la revisión:** E7–E12 (recorte de la textura a ±10 px, eje
  de tiempo que cae a fotograma/fps sin aviso, nombres de hoja con `--compare`, columnas repetidas en zona
  manual angosta, bordes pegados al borde de la imagen, segunda frecuencia en la respuesta forzada) y los
  riesgos de uso 2, 4, 9, 10, 12 y 13 de la sección 4.
- **Texto que quedó sin tocar:** el informe HTML y la ventana siguen titulando la fila "Basal (antes del
  estímulo)" (`scripts/informe.py`, `visor.py`); la consola ya no lo afirma. Y cuando no hay datos en la basal el
  resumen guardado dice "sin basal (el video empieza con el estimulo)", que tampoco se sabe.

## 1. Próximo (no depende del equipo)
- **Visor en vivo mientras se graba** (no es el análisis completo): que el equipo vea si la franja se
  mueve, si hubo un golpe/sacudida o si se olvidaron de conectar el estimulador. Hay una versión de una
  compañera (interfaz avanzada) que mide GROSOR, que es ciego a la traslación (hallazgo 1 de CLAUDE.md):
  tiene que seguir `center_px`. Primer paso: revisar su código (conexión microscopio-computadora +
  interfaz) y proponer cómo conectarle nuestra medida de `center_px` por fotograma (bordes + RANSAC, sin
  umbral automático, sin cinética: en vivo solo la curva y avisos de movimiento/sacudida). Medir si llega
  a 30 fps en la notebook. No urgente.
- **Documentación de la aplicación para Tecnun, en dos piezas, extremadamente claras y sin dudas
  posibles:** (a) **MANUAL DE USO** para un usuario normal: paso a paso con la ventana (un video, una
  carpeta), cómo leer los resultados, qué significa cada aviso, qué hacer si sale NO REPORTABLE, qué
  archivos genera; incluye la Parte 1 de `requisitos-de-uso.md`. No explica el método. (b) **DOCUMENTO
  TÉCNICO** para el PA de Tecnun (con quien Franco va a trabajar), para entender y supervisar: qué mide y
  cómo, por qué cada decisión (con evidencia), cómo se verifica (regresión, controles, tests), límites
  conocidos y cómo revisar un resultado dudoso. Base: `Analisis_Contractilidad_v4.ipynb` (estructura y
  figuras), agregando textura, respuesta forzada, giro, avisos, `--gel-oscuro`, verificación y límites, y
  corrigiendo la sección 11 (adelgazamiento = solo diagnóstico). Índices acordados en el chat del
  2026-11-26. Hacerlo después de la opción `--gel-oscuro` (ya hecha), para que describa la versión final.
  Redactar en el chat; Claude Code solo para figuras y capturas.
- **Requisitos de uso: que el programa diga "no medible / con reserva / sin reservas"** (< 10, 10–15,
  ≥ 15 × ruido; decidido en `requisitos-de-uso.md`, D). Cambia la salida: medir y aprobar aparte.
- **Zelie:** con la franja ubicada a mano la textura mide (3 de 11 con conteo confiable;
  `data/_mediciones_fases/zelie_17/LEEME.md` §7). Falta decidir si se arregla la ubicación de la franja en
  `--metodo textura`; el latido continuo (5 videos) no se resuelve con eso.
- **Videos de Andrés:** pasos 2 y 4 rehechos el 2026-10-27, ya con la cinética de la respuesta forzada.
  Falta solo mirar en Windows cómo se ve en la ventana (Números y Comparar).
- **Textura en 583/466/063/268: medido, falta decidir** —
  `data/_mediciones_fases/textura_falla_bordes/`. En 583, 063 y 268 la textura no se equivoca (ve
  movimiento real que los bordes tapan bajo su propio ruido); en 466 sí falla en el fotograma más
  rápido. **Marcar esos fotogramas como sin medida NO sirve** (medido el 2026-10-27, sección B del
  LEEME): la correlación baja marca el tramo rápido de la contracción, no una medición mala, y el
  conteo de 466 sube de 6 a 8/12/13 en vez de bajar a 5. **Falta decidir** si se deja así (466 se
  mide con bordes y da 5, que es lo vigente) o si se cambia el método de textura para que el
  corrimiento no se parta (medir contra el fotograma de reposo). Hoy no afecta ningún resultado.
- **Trenes:** ubicados en 491 y 341 (ver `data/_mediciones_fases/trenes_frecuencia/LEEME.md`); falta
  respuesta por tren y curva amplitud-frecuencia.

## 2. Esperando al equipo (preguntas en `preguntas-reunion-equipo.md`)
- **Video sin contracciones** (gel sin células o que no laten): el equipo confirmó que lo graba; sirve
  para probar D5.
- **Preguntas sin respuesta:** 341 quieto ~18 s después del tren de 5 Hz (12) y contracción de 1
  fotograma (10). Al equipo solo se le hacen preguntas de biología o de laboratorio (2026-11-11).

## 3. En espera (medido, sin implementar hasta que aparezca un caso)
- **B2, ruido solo en tramos quietos:** no cambia ningún resultado hoy (`b2_ruido_quieto/`,
  `b2_sensibilidad/`). Retomar con un video reportable donde el ruido inflado haga perder eventos.
- **C1, medida de actividad** (068, 304, 341): baja prioridad (el equipo pidió solo la basal).
- **C2, detector de vibración** con una referencia fija (anclaje).
- **H23, ventana de la ROI escalada con el gel:** revisar si llega un video de otra resolución o aumento.
- **Mejoras del método por textura** (zona fija, dos franjas, referencia fija, subpíxel): baja prioridad,
  porque los videos tipo Andrés no van a ser el foco (equipo, 2026-10-30).

## 3b. Código repetido
Lo de la ventana se unificó el 2026-11-11 (`visor.PestanaBase`). Queda:
- **`_num`** (pasar a número o None): tres versiones apenas distintas en `scripts/informe.py`,
  `scripts/procesar_carpeta.py` y `tests/referencia.py`. No unificar sin revisar las diferencias (la de
  `referencia.py` devuelve texto en vez de None).

## 4. Dudas abiertas
- **D4, reglas que salieron de pocos videos:** meseta de k más bajo; piso de 40 columnas; zona plana
  mejor que ancha; ±30 si > 20 % de bordes en el límite; error de modelo y `outlier_frac` sin umbral.
- **D5:** `signal_check` nunca se probó con un video real sin contracciones.
- **H38:** sin `--frecuencia-estimulo`, espontáneas agrupadas pueden salir "estimuladas" (28 % en el
  barajado de Video_prueba). Hoy lo protege la búsqueda dirigida.
- **H13: cerrado (2026-10-27)** — `data/_mediciones_fases/h13_ruido_asimetrico/`. El control solo se
  equivoca grave con ruido asimétrico **a favor**; la asimetría se guarda como diagnóstico sin umbral.
  **Decisión de Franco: sin piso de duración.** El evento de 7.28 s de Video_prueba (1 fotograma) queda
  como contracción: acorta la franja como sus vecinas y la imagen no tiembla
  (`huecos_grabacion/LEEME.md`, anexo). Video_prueba sigue en 29. Queda la pregunta 10 al equipo.
