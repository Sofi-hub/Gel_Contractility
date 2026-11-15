# Pendientes (solo lo abierto)

Actualizado 2026-11-11. **Lista única de lo que falta.** Lo hecho y cómo se decidió está en
`docs/historia/pendientes-hasta-2026-10-26.md` (copia completa de la lista anterior) y en los
LEEME de `data/_mediciones_fases/` (índice: `data/_mediciones_fases/LEEME.md`).
Regla: cuando algo se termina, se borra de acá y se anota en una línea en `ESTADO` (historia).

## 1. Próximo (no depende del equipo)
- **Visor en vivo mientras se graba** (no es el análisis completo): que el equipo vea si la franja se
  mueve, si hubo un golpe/sacudida o si se olvidaron de conectar el estimulador. Hay una versión de una
  compañera (interfaz avanzada) que mide GROSOR, que es ciego a la traslación (hallazgo 1 de CLAUDE.md):
  tiene que seguir `center_px`. Primer paso: revisar su código (conexión microscopio-computadora +
  interfaz) y proponer cómo conectarle nuestra medida de `center_px` por fotograma (bordes + RANSAC, sin
  umbral automático, sin cinética: en vivo solo la curva y avisos de movimiento/sacudida). Medir si llega
  a 30 fps en la notebook. No urgente.
- **Requisitos mínimos de uso: borrador en `docs/requisitos-de-uso.md`** (2026-11-15), cada uno con su
  evidencia. Falta que Franco decida los 5 puntos del final (umbral "no medible" ~10 × ruido, duración
  mínima, tope de fotogramas perdidos, basal, gel oscuro) y las respuestas de Zelie.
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
