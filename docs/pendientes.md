# Pendientes (solo lo abierto)

Actualizado 2026-12-14. **Lista única de lo que falta.** Lo hecho y cómo se decidió está en
`docs/historia/pendientes-hasta-2026-10-26.md` (copia completa de la lista anterior) y en los
LEEME de `data/_mediciones_fases/` (índice: `data/_mediciones_fases/LEEME.md`).
Regla: cuando algo se termina, se borra de acá y se anota en una línea en `docs/registro-de-cambios.md`.

## 0. Revisión general 2026-11-15 (`docs/revision-general-2026-11.md`): lo que sigue
Hechos los pasos 1–4 (avisos, E1–E3, textos, tests). Quedan, en este orden (numeración de la sección 6; 5, 6 y 8 hechos el 2026-12-13).
Los tests del paso 4 que dicen "ACTUAL" documentan lo de hoy y se reescriben si se aprueba el paso
correspondiente:
- **9 y 10 (Zelie y respuesta forzada a 1 Hz):** pasan a "En espera" (sección 3), 2026-12-13.
- **Sin número en la sección 6, anotados en la revisión:** E7 y E9–E12 (recorte de la textura a ±10 px,
  nombres de hoja con `--compare`, columnas repetidas en zona manual angosta, bordes pegados al borde de
  la imagen —E11, confirmado en `test_bordes.py`, sin arreglar—, segunda frecuencia en la respuesta
  forzada) y los riesgos de uso 2, 4, 9, 10, 12 y 13 de la sección 4. (E4 y E8: hechos, ver registro.)

## 1. Próximo (no depende del equipo)
- **¿El método es mejor o peor de lo que creemos? (2026-12-14, surgidas al escribir el documento técnico).**
  Solo medición, en `data/_mediciones_fases/<tema>/`; cada resultado entra al documento como esté:
  **Decisión de Franco (2026-12-14):** antes de enviar el documento se miden solo 1, 2 y 3; el resto va como
  límite escrito y "próximas validaciones". Orden por importancia para el PA y costo (aprobado 2026-12-15).
  1. ~~Sensibilidad~~ **hecha 2026-12-15** (`data/_mediciones_fases/m01_sensibilidad/`). Se deja el número
     para que no cambien las citas del documento técnico.
  2. ~~Video sin contracciones, aproximado~~ **hecha 2026-12-15** (`data/_mediciones_fases/m02_gel_quieto/`).
     Sigue faltando el video de control real (sección 2).
  3. ~~Exactitud bajo 1 px en los 11~~ **hecha 2026-12-15** (`data/_mediciones_fases/m03_exactitud_subpixel/`).
  4. ~~Conteo a mano a ciegas~~ **hecha 2026-12-26** (`data/_mediciones_fases/m04_conteo_ciegas/`): 18 de 18
     contracciones vistas coinciden; no vio 8 que el programa informa (063 y 491), con movimiento confirmado
     por intensidad. Opcional: una segunda persona a ciegas.
  5. ~~Contracciones sobre un fotograma perdido~~ **hecha 2026-12-15**
     (`data/_mediciones_fases/m05_contraccion_sobre_hueco/`): 0 de 83 informadas con hueco en pico o subida;
     no hace falta marca nueva por ahora (volver si se miden videos con más pérdida, como los de Zelie).
  6. ~~Iluminación simulada~~ **hecha 2026-12-15** (`data/_mediciones_fases/m06_iluminacion/`): el peor
     fotograma llega a un tercio del umbral; no genera contracciones. Sigue faltando el video de control real.
  7. ~~Sentido de la contracción~~ **hecha 2026-12-16** (`data/_mediciones_fases/m07_sentido_sacudidas/`):
     falla del lado seguro salvo con sacudidas más grandes que las contracciones (las cuenta sin aviso);
     no hay un aviso simple que lo atrape.
  8. ~~MuscleMotion pico a pico con la versión vigente~~ **hecha 2026-12-26**
     (`data/_mediciones_fases/m08_musclemotion/`): las 31 contracciones de 6 videos coinciden con sus picos más grandes;
     MuscleMotion marca 173 más, más chicos.
  9. ~~Contracciones largas (> 2 s)~~ **hecha 2026-12-16** (`data/_mediciones_fases/m09_contracciones_largas/`):
     nunca un conteo equivocado; las débiles de 3–6 s salen NO REPORTABLE. **Propuesta anotada, sin
     implementar** (Franco, 2026-12-16; hoy no cambia ningún número): alargar la escalera de ventanas hasta
     18 s (tabla en su LEEME). Volver si aparecen contracciones de más de ~2 s.
  10. ~~Factor 1.25 de la meseta y paso 1.1 de la grilla~~ **hecha 2026-12-16**
      (`data/_mediciones_fases/m10_factor_meseta/`): zona estable; con ≤ 1.2 cambian conteos, con ≥ 1.4 se
      pierden. No hace falta cambiar nada.
  11. ~~Reglas de la separación~~ **hecha 2026-12-16** (`data/_mediciones_fases/m11_reglas_separacion/`):
      en los 20 la separación no cambia con ningún valor probado; en sintéticos, la vigente es un punto medio.
  12. ~~Grado del polinomio del borde~~ **hecha 2026-12-16** (`data/_mediciones_fases/m12_grado_polinomio/`):
      grado 2 confirmado en los 11; grado 3 pierde 063 y 491, grado 1 cambia amplitudes hasta 10 %.
  13. ~~Límite del 6 % de la zona~~ **hecha 2026-12-16** (`data/_mediciones_fases/m13_limite_zona/`):
      ningún conteo cambia; con 8 % todo igual, con 5 % amplitudes ≤ 2.4 %.
  14. ~~Burbuja simulada~~ **hecha 2026-12-26** (`data/_mediciones_fases/m14_burbuja/`): RANSAC no descarta una burbuja
      de un cuarto de la zona o más, y si aparece y desaparece puede contarse como contracción sin aviso (19 de 35
      secuencias, peor caso). Aviso implementado el mismo día (no cambia ningún número): marca 92 de 103
      burbujas simuladas y 0 de 60 reales. Falta un caso real y probar el límite de 0.2 en videos nuevos.
  15. **TTP/RT50 contra una grabación rápida** (sección 9): nunca se compararon con un video del mismo gel
      a 200–300 fps. Necesita que el equipo grabe uno; también serviría para medir el efecto del motion blur.
  16. ~~Respaldo de cada contracción sin depender de una persona~~ **hecha 2026-12-26**
      (`data/_mediciones_fases/m16_respaldo_por_contraccion/`; surgió de la 4): 58 de 60 contracciones con al menos dos
      pruebas a favor (intensidad, fondo quieto, reloj) y ninguna con cero; con una sola, la de 0.31 s de 063 y la de
      16.30 s de Video_prueba.
- **Visor en vivo mientras se graba** (no es el análisis completo): que el equipo vea si la franja se
  mueve, si hubo un golpe/sacudida o si se olvidaron de conectar el estimulador. Hay una versión de una
  compañera (interfaz avanzada) que mide GROSOR, que es ciego a la traslación (hallazgo 1 de CLAUDE.md):
  tiene que seguir `center_px`. Primer paso: revisar su código (conexión microscopio-computadora +
  interfaz) y proponer cómo conectarle nuestra medida de `center_px` por fotograma (bordes + RANSAC, sin
  umbral automático, sin cinética: en vivo solo la curva y avisos de movimiento/sacudida). Medir si llega
  a 30 fps en la notebook. No urgente.
- **Documentación para Tecnun (para el PA de Tecnun, en castellano; decidido con Franco 2026-12-14):**
  tres piezas, todo redactado y verificado en Claude Code contra el código y las mediciones.
  (a) **MANUAL DE USO:** cómo usar la ventana (un video, una carpeta), qué devuelve, qué significa cada
  aviso, qué hacer con NO REPORTABLE; incluye la Parte 1 de `requisitos-de-uso.md`. No explica el método.
  (b) **DOCUMENTO TÉCNICO en dos profundidades, un solo texto:** cada sección empieza con un recuadro
  "en corto" (lectura rápida: qué hace el paso) y sigue con el detalle (por qué cada decisión, con
  evidencia), sin llegar al código línea por línea. Mismas secciones y figuras para las dos lecturas.
  Peso en "por qué confiar": verificación (regresión, controles, MuscleMotion) y límites conocidos.
  **Estado (2026-12-15): (b) escrito completo, 13 secciones con recuadros** (`docs/tecnun/documento-tecnico.md`);
  mediciones 1, 2 y 3 sumadas.
  **(a) escrito el 2026-12-26** (`docs/tecnun/manual-de-uso.md`): falta que Franco lo lea y que lo pruebe alguien que
  no conozca el programa; la instalación no se probó en otra computadora.
- **Avisos que no llegan al informe (visto al escribir el manual, 2026-12-26):** con un solo video, los de la columna
  `avisos` del Excel ("muy pocos eventos", "video corto"...) salen en la consola pero no en el informe ni en la pestaña
  Resultados (`informe.avisos` no lee esa columna; con una carpeta entera sí salen). No cambia ningún número.
- **Videos de Andrés:** pasos 2 y 4 rehechos el 2026-10-27, ya con la cinética de la respuesta forzada.
  Falta solo mirar en Windows cómo se ve en la ventana (Números y Comparar).

## 2. Esperando al equipo (preguntas en `preguntas-reunion-equipo.md`)
- **Video sin contracciones** (gel sin células o que no laten): el equipo confirmó que lo graba; sirve
  para probar D5.
- **Preguntas sin respuesta:** 341 quieto ~18 s después del tren de 5 Hz (12) y contracción de 1
  fotograma (10). Al equipo solo se le hacen preguntas de biología o de laboratorio (2026-11-11).

## 3. En espera (medido, sin implementar hasta que aparezca un caso)
- **E6, tope de la grilla de k (24.4)** (Franco, 2026-12-13): en los 20 no corta ninguna meseta que cambie un
  conteo (268, 583, 20V_3 y 40V_1 tocan el tope y siguen igual). Retomar si aparece un video con una meseta
  que empiece en k ≥ 20. Si se extiende, el k de respaldo sin meseta tiene que quedar fijo en 8.56
  (`data/_mediciones_fases/e6_piso_grilla/LEEME.md`).
- **Zelie (2026-12-13):** informaron "40 V, 10 ms" y "10 y 15 Hz", que no coincide con el ~1 Hz medido; a
  30 fps tampoco se resolvería 10–15 Hz. Sus videos quedan como **ejemplo de lo que no cumple**
  (`zelie_17/LEEME.md` §9). En espera hasta que lleguen videos que cumplan: la respuesta forzada para
  frecuencias altas (ex paso 10; hoy avisa "no validada"), la ubicación de la franja en `--metodo textura`
  (§7; 3 de 11 con la franja a mano) y el giro con fondo claro (`--rotar 0`).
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
  mejor que ancha; ±30 si > 20 % de bordes en el límite o > 1 % sin borde; piso de 2 eventos (compromiso, ver hallazgo 4); error de modelo y `outlier_frac` sin umbral.
- **D5:** `signal_check` nunca se probó con un video real sin contracciones.
- **H38:** sin `--frecuencia-estimulo`, espontáneas agrupadas pueden salir "estimuladas" (28 % en el
  barajado de Video_prueba). Hoy lo protege la búsqueda dirigida.
- **H13: cerrado (2026-10-27)** — `data/_mediciones_fases/h13_ruido_asimetrico/`. El control solo se
  equivoca grave con ruido asimétrico **a favor**; la asimetría se guarda como diagnóstico sin umbral.
  **Decisión de Franco: sin piso de duración.** El evento de 7.28 s de Video_prueba (1 fotograma) queda
  como contracción: acorta la franja como sus vecinas y la imagen no tiembla
  (`huecos_grabacion/LEEME.md`, anexo). Video_prueba sigue en 29. Queda la pregunta 10 al equipo.
