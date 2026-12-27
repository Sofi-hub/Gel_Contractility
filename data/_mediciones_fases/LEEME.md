# Índice de mediciones

Una línea por carpeta (al día 2026-11-15). Cada carpeta tiene su LEEME o `resumen_*.md` con el script, la tabla y la
conclusión. **Al agregar una medición nueva, sumar una línea acá.** Ninguna de estas carpetas es parte del
análisis: son scripts y tablas para decidir.

| carpeta | fecha | pregunta → resultado |
|---|---|---|
| `fase3_borde/` | 2026-10-07 | Fase 3, borde y ajuste: medición en sintéticos y videos (`resumen_medicion.md`) |
| `fase3_columnas/` | 2026-10-08 | H19: cuántas columnas y ROI automática de 466 → columnas adaptables, piso 40 (`resumen_columnas.md`) |
| `fase3_magnitud/` | 2026-10-07 | H51: desplazamiento conocido → mide bien la magnitud (`resumen_magnitud.md`) |
| `fase4_chequeo2/` | 2026-10-07 | H24: calidad de ajuste por ROI → `outlier_frac` solo diagnóstico (`resumen_chequeo2.md`) |
| `fase4_motion/` | 2026-10-07 | `motion_check` viejo contra arreglado (`resumen_motion.md`) |
| `fase4_rafaga583/` | 2026-10-07 | ráfaga final de 583 → vibración (`resumen_rafaga_583.md`) |
| `fase4_regeneracion.md` | 2026-10-07 | regeneración de la Fase 4: series idénticas |
| `b1_ventana/` | 2026-10-10 | B1: ventana de búsqueda del borde → opción a' (±15, y ±30 si se sale) |
| `b1_gradiente_466/` | 2026-10-10 | el "otro gradiente" de 466 → segundo escalón en el borde superior |
| `b2_ruido_quieto/` | 2026-10-10 | B2: ruido solo en tramos quietos → no cambia resultados; EN ESPERA |
| `b2_sensibilidad/` | 2026-10-10 | sensibilidad de B2 (63 combinaciones) → estable, sin cambios |
| `b3_h29/` | 2026-10-10 | H29: ¿sin RANSAC es menos ruidoso? → no en todos; RANSAC se queda |
| `b4_sigmoid_denoise/` | 2026-10-10 | H28: sigmoid y denoise → no son mejores; borrados |
| `h16_ventana_tiempo/` | 2026-10-10 | H16: deriva con ventana en segundos → mismos resultados; sin cambios |
| `h23_ventanas_roi/` | 2026-10-10 | H23: ventanas de la ROI con el gel → ningún número cambia; se deja |
| `h30_ransac/` | 2026-10-10 | H30: intentos y umbral de RANSAC → 3 × MAD se queda |
| `d1_d2_intensidad/` | 2026-10-10 | D1: intensidad/bordes → 0.86–0.99 por contracción; no es EXP5 |
| `d2_peine/` | 2026-10-10 | D2/H52: peine de compresión → en los 11 videos; no pasa a los bordes |
| `d3_amplitud_tramos/` | 2026-10-10 | D3: espontánea de 0.31 s de 063 → es local |
| `d6_avisos/` | 2026-10-10 | D6: umbrales de los avisos nuevos (timestamps, cintura, contraste) |
| `d7_oscilacion_post/` | 2026-10-10 | D7: oscilación después de cada contracción → solo 476 |
| `verificacion_limpieza_11/` | 2026-10-10 | los 11 reprocesados con el código limpio → idénticos |
| `LEEME_2026-10-10_tarde.md` | 2026-10-10 | resumen de las mediciones de esa tarde |
| `tiempos_reporte/` | 2026-10-10 | cuánto tarda cada parte de `contraction_report.py` → el Monte Carlo del tren |
| `tiempos_main/` | 2026-10-11 | cuánto tarda cada parte de `main.py` en la notebook → ~90 → ~50 s |
| `b6_pico_primer_instante/` | 2026-10-15 | B6: pico = primer fotograma ≥ 95 % del máximo → aprobado e implementado |
| `b7_dirigida_613_068/` | 2026-10-15 | B7: 0.1 Hz dirigida en 613 y 068 → sin respuesta |
| `c8_basal/` | 2026-10-15 | C8: resumen de la basal → implementado |
| `orientacion/` | 2026-10-15 | gel vertical (Andrés) → rotación automática |
| `andres/` | 2026-10-16 | videos de Andrés: bordes no sirven; primera medición por textura |
| `textura/` | 2026-10-16/19 | medición por textura (opción `--metodo textura`), carpeta de Andrés, 4K contra achicado |
| `textura_resolucion/` | 2026-10-19 | ¿achicado o 4K? sintético → con ≤ 1 px las dos se equivocan 10–20 % |
| `respuesta_forzada/` | 2026-10-19 | respuesta forzada → implementada; los 5 NO REPORTABLES de Andrés responden |
| `cinetica_forzada/` | 2026-10-26 | TTP/RT50 desde la respuesta forzada → sirve pulso a pulso (±4 % contra el reporte), NO con la forma promedio. **Implementado el 2026-10-27** |
| `textura_falla_bordes/` | 2026-10-26 | textura en 583/466/063/268 → 583, 063 y 268: movimiento real que bordes no resuelve; 466: falla de la correlación en el pico. **§B (2026-10-27): marcar esos fotogramas como sin medida NO sirve** |
| `h13_ruido_asimetrico/` | 2026-10-26 | H13: control con la señal invertida → se puede equivocar GRAVE solo con ruido asimétrico a favor (hasta 18 eventos de 6); el rebote lo deja conservador. **Asimetría implementada como diagnóstico el 2026-10-27; §D: el filtro por duración solo tocaría el 29 de Video_prueba** |
| `huecos_grabacion/` | 2026-10-27 | huecos en los timestamps y eventos cercanos → los 11 de Tecnun pierden 1.4–4.9 % de los fotogramas, los 9 de Andrés ninguno; de 32 huecos de ≥ 0.3 s solo uno tiene eventos al lado (el de 7.28 s de Video_prueba): **los eventos de 1 fotograma NO se concentran junto a los huecos** |
| `trenes_frecuencia/` | 2026-10-30 | dónde caen los trenes de 1 s en 304/341/491 → 491: los dos trenes de 36 Hz en 12.5 y 33.5 s (= sus 2 eventos); 341: 5 Hz débil en 11.5 s, quieto ~14–32 s, sin 10 Hz; 304: sin candidato claro |
| `ic_forzada/` | 2026-11-11 | IC 95 % de la amplitud forzada (implementado 2026-11-11) → bootstrap de la mediana de los 6 pulsos, como en los estimulados: ancho 18–38 % (estimulados 5–18 %, 34 % en 40V_3) |
| `zelie_17/` | 2026-11-11 | 17 videos de Zelie → **0 medibles**: gel OSCURO sobre fondo claro y borde ~13× más suave; la orientación automática los gira por error (`--rotar 0`). Hay contracciones (centroide aparte) en ~10; requisitos mínimos de uso |
| `avisos_revision/` | 2026-11-15 | umbrales de los avisos de la revisión general, en 11 + 9 + 17 videos → orientación dudosa 0.4–2 y gel oscuro (percentil 25 ≥ 110 o contraste < 0.30): saltan en los 17 de Zelie y en ninguno de los 20 validados; video muy corto < 20 s: 4 de Zelie; "pocos eventos" (1–2): 491 y 4 de Zelie por textura |
| `requisitos_uso/` | 2026-11-15 | respuesta / ruido en los 20 videos procesados → por debajo de ~10 no se cuenta; desde 15, sí (si no hay sacudidas). Para `docs/requisitos-de-uso.md` |
| `zelie_rescate/` | 2026-11-15 | Zelie: giro correcto e imagen invertida, 13 videos (sin los 4 de < 20 s) → girar solo: 0; invertida por bordes: 0 (y un "confiable" falso); **invertida + textura ubica el gel en los 13 y da 4 con conteo confiable** (002, 005, 007, 014); el resto falla por latido continuo o evento al inicio, no por la imagen. Sin implementar |
| `deriva_e5/` | 2026-12-11 | E5: ventana de la deriva con eventos lentos y débiles → hoy pierde el conteo (también con eventos de 2 s a 10 × ruido); **variante C (escalera de ventanas cuando no se mide la duración) los recupera sin cambiar ninguno de los 25 videos**. **Implementada el 2026-12-11** |
| `veredicto_calidad/` | 2026-12-13 | qué diría "no medible / con reserva / sin reservas" (< 10, 10–15, ≥ 15 × ruido) en los 20 videos → ningún conteo cambia; choca en 40V_3 (9.4, reportable); 476 y 491 quedan "con reserva" (14.7, 14.9). **Implementado el 2026-12-13** |
| `e4_ventana_borde/` | 2026-12-13 | E4 (paso 6): disparo de ±30 solo por "sin borde" (no dudosos) y volver a ±15 si ±30 no mejora → **ningún número cambia en los 20** (068 y 341 siguen en ±30, el resto en ±15); solo cambia el test sintético de la burbuja. **Implementado el 2026-12-13** |
| `e6_piso_grilla/` | 2026-12-13 | E6 (paso 8): piso de 2 eventos → nada cambia en los 20 (491 intacto; piso 3 lo rompe); grilla de k hasta 66 → mismo conteo y veredicto, pero cambia `k` en 583 y 20V_3 y el conteo mostrado de los NO REPORTABLE (k de respaldo). Sintéticos: la meseta no distingue sacudida de contracción; con ruido de picos sueltos el ruido puro da 15 % de conteos reportables con piso 1, 5 % con piso 2, 0 con piso 3 (que pierde los conteos de 2). **Piso 2 implementado el 2026-12-13**; **grilla: en espera de un caso real (Franco, 2026-12-13)** |
| `orientacion_regla/` | 2026-12-13 | paso 5, regla de orientación: (a) no girar en la duda 0.4–2, (b) elegir la orientación donde se sigue la franja → los 20 idénticos con las dos (ninguno cae en la duda). Zelie (info): (a) deja bien los 17; (b) gira mal 008 y 009 (margen 3 %). **(a) implementada el 2026-12-13 (Franco)** |
| `e8_marcas_faltantes/` | 2026-12-14 | E8: menos marcas de tiempo que fotogramas → en los 20 videos marcas = fotogramas = filas y 0 retrocesos; **un arreglo no cambia ninguno**. Propuesta: con marcas faltantes, toda la serie a fotograma/fps + AVISO. **Implementado el 2026-12-14** |
| `borde_limite_ventana/` | 2026-12-14 | sesgo del borde a < 2.5 px del límite: gradiente central con el píxel de afuera → conteos iguales en los 11; amplitudes ≤ 2 %, TTP/RT50 de 466 cambian ~40 ms, veredicto de 491 y 476 pasa a "sin reservas"; juez ±30 en 466: hoy 0.34 px de error en el extremo, 376 bordes buenos tirados y 42 malos aceptados. **Implementado el 2026-12-14** |
| `basal_definicion/` | 2026-12-14 | basal: (a) texto "sin basal", (b) tercer valor de `basal_definicion` con tren después de 10 s, (c) fin recortado en videos < 10 s → ningún número cambia; (b) cambia la etiqueta en 10 de 20. **Implementado el 2026-12-14** |
| `trenes_respuesta/` | 2026-12-14 | respuesta a cada tren: 491 = tétanos fusionado (0.38 y 0.44 % del grosor, 15–17 × ruido, controles limpios); 341 = 5 Hz no se distingue del basal (88 % de controles pasan), actividad cae al 8 % después; 10 Hz no ubicado; curva amplitud-frecuencia sin puntos suficientes. Sin implementar |
| `m01_sensibilidad/` | 2026-12-15 | medición 1, sensibilidad: sintéticas sobre la señal real de los 11 → en los 7 reportables, todas detectadas desde 10–24 × ruido (0.4–2.4 px); casi ninguna < 8 ×; zona gris: 063 pierde sin aviso una real en 19 de 106 corridas reportables. Sin implementar |
| `m02_gel_quieto/` | 2026-12-15 | medición 2, gel quieto aproximado: 4 tramos sin contracciones de 341 y 491 (73 s) → ninguna contracción informada; los 4 NO REPORTABLE; 0 candidatos con el umbral de cada video. Sin implementar |
| `m03_exactitud_subpixel/` | 2026-12-15 | medición 3, exactitud bajo 1 px en los 11 (traslación conocida de fotogramas reales) → mediana ≤ 2 % desde 1 px; 491, 063 y 268 no se subestiman; 0.5 px: −10 a +4 %; no se reproduce "0.2 → 0.08" de septiembre en 466. Sin implementar |
| `m04_conteo_ciegas/` | 2026-12-26 | medición 4, conteo a mano a ciegas (una persona, 6 videos): 18 de 18 contracciones vistas coinciden con el programa (268, 476, 583); 613 sin contracciones para los dos; **no vio 8 que el programa informa (063 y 491)**, con movimiento confirmado por `motion_check`. Sin implementar |
| `m05_contraccion_sobre_hueco/` | 2026-12-15 | medición 5, contracciones sobre un fotograma perdido: en los 11 reportables, 0 de 83 contracciones con hueco en el pico o la subida; 2 con 1 fotograma faltante en la bajada (RT50 ya cota); ~3 esperadas por azar. Sin implementar (no hace falta) |
| `m06_iluminacion/` | 2026-12-15 | medición 6, iluminación simulada sobre fotogramas reales en reposo de los 11 (ganancia, suma, gradientes, JPEG, parpadeo cada 5, rampa) → corrimiento típico 0.004–0.04 px; el peor fotograma 2–3 × ruido y ≤ 0.32 × umbral; ninguna contracción falsa. Sin implementar |
| `m07_sentido_sacudidas/` | 2026-12-16 | medición 7, sentido con sacudidas hacia el otro lado (312 sintéticos + 168 sobre la serie real de los 7 reportables) → el sentido se da vuelta fácil, pero con sacudidas ≤ contracciones siempre sale bien o NO REPORTABLE; con sacudidas más grandes (40 contra 15 × ruido) cuenta las sacudidas sin aviso (35 sintéticos; 11 en 491 y 476). El aviso "meseta hacia los dos lados" no atrapa ninguno. Sin implementar |
| `m09_contracciones_largas/` | 2026-12-16 | medición 9, contracciones sintéticas de 0.5 a 6 s (288 corridas) → ningún conteo reportable equivocado; las de 3–4 s se cuentan desde 25 × ruido; las débiles de 3–6 s y todas las de meseta de 6 s salen NO REPORTABLE. Propuesta medida, sin implementar: escalera de ventanas hasta 18 s (recupera la mayoría de las débiles; 20 de referencia idénticos, 0 falsos en solo ruido) |
| `m10_factor_meseta/` | 2026-12-16 | medición 10, factor de la meseta 1.15–1.5 × paso de la grilla 1.05–1.2 en los 20 de referencia → con paso 1.1, 1.25 equivale a "4 umbrales seguidos" (igual que 1.3); la vigente está en una zona estable. Bajar a ≤ 1.2 da conteos reportables distintos (583 7, 40V_1 6, 10V_1 7, 10V_2 2) según el paso; subir a ≥ 1.4 solo pierde conteos (063, 40V_3, 491). Sin implementar (no hace falta) |
| `m11_reglas_separacion/` | 2026-12-16 | medición 11, reglas de la separación (captura 0.6–0.9, amplitud 0.33–3 a 0.8–1.25, búsqueda y rescate ±5/±20 %), una por vez: en los 20 de referencia la separación es idéntica con las 12 variantes; en sintéticos (7 escenarios × 12) cada cambio mejora un caso y empeora otro (captura 0.9 pierde trenes con un pulso fallado, amplitud estrecha pierde la fatiga, búsqueda ±5 % duplica trenes falsos). Sin implementar (no hace falta) |
| `m12_grado_polinomio/` | 2026-12-16 | medición 12, grado del polinomio del borde 1, 2 y 3 en los 11 por bordes (reprocesados desde el video) → grado 2 es el único con los 7 reportables "sin reservas"; grado 3 casi no baja el error de modelo y pierde 063 y 491 (NO REPORTABLE); grado 1, mismos conteos, amplitudes −5 a +10 % y error de modelo mayor en los 11. Sin implementar (no hace falta) |
| `m13_limite_zona/` | 2026-12-16 | medición 13, límite de variación de la zona útil 5 % y 8 % (contra 6 %) en los 11 por bordes (reprocesados desde el video) → 8 %: los 11 idénticos; 5 %: 7 pasan al rescate con casi la misma zona recortada (341, NR, a otra parte del gel); ningún conteo cambia, amplitudes ≤ +2.4 %, TTP de 491 −160 ms. Sin implementar (no hace falta) |
| `m08_musclemotion/` | 2026-12-26 | medición 8, picos de MuscleMotion (salidas de septiembre) contra las contracciones vigentes en 6 videos, con el tiempo corregido → las 31 coinciden, 0 solo nuestras, 173 solo de MuscleMotion; en los 6 las nuestras son sus picos más grandes (también 063 y 491). El tiempo de MuscleMotion sin corregir se equivoca hasta 4.4 s. Sin implementar (no hace falta) |
| `m14_burbuja/` | 2026-12-26 | medición 14, burbuja simulada (borde corrido 1–3 px en 10–50 % de la zona) sobre fotogramas reales de los 11 → RANSAC casi no la descarta desde el 25 % (4 %) y el centro se corre igual que sin RANSAC; con 10 % no alcanza el umbral; si aparece y desaparece en 0.33 s, **19 de 35 secuencias la cuentan como contracción sin aviso** (peor caso). Las 60 contracciones informadas mueven los tres tercios de la zona. **Aviso implementado** (parte de la zona casi quieta, < 0.2): marca 92 de 103 burbujas simuladas y 0 de 60 reales |
| `m16_respaldo_por_contraccion/` | 2026-12-26 | medición 16, tres pruebas por contracción (intensidad, fondo quieto, reloj) en los 7 reportables por bordes → 60 contracciones: 33 con 3 a favor, 25 con 2, 2 con 1, 0 con 0; las 60 se confirman por intensidad y el fondo no se mueve en ninguna de las 58 medibles. Con un solo respaldo: 0.31 s de 063 y 16.30 s de Video_prueba. Sin implementar (no hace falta) |
| `e10_e11_columnas_y_limite/` | 2026-12-27 | E10 (columnas repetidas en zona manual angosta) y E11 (bordes en el límite recortado) → sin efecto en los videos probados; quedan como están |
| `en_vivo/` | 2026-12-27 | visor en vivo calibrado con 5 s contra el resultado oficial en los 11 por bordes → correlación 0.89–1.00, amplitud 0.93–1.05; 12 a 24 medidas por segundo en la notebook; sin probar con Labscope |

Nota: `b2_sensibilidad/`, `h30_ransac/` y `verificacion_limpieza_11/` tienen el mismo LEEME (uno solo que
describe las tres mediciones de esa tarde).
