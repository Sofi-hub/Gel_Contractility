# Registro de cambios

Una línea por paso, la más nueva arriba; el detalle está en `docs/historia/` y en los LEEME de `data/_mediciones_fases/`. Hasta el 2026-12-13 se llamaba `docs/registro-de-cambios.md` (el prompt de arranque y la tabla de resultados se movieron a `docs/historia/claude-md-notas-2026-10.md` y `docs/opciones-y-resultados-vigentes.md`). Arranque de una sesión: `CLAUDE.md`.

## Historia (una línea por paso; detalle en `docs/historia/` y en los LEEME de mediciones)

- **2026-12-28:** `armar_visor.py --liviano`: agregado de 14 KB para una entrega ya instalada; probado sobre el zip
  enviado el 2026-12-27. Sin cambio de números.
- **2026-12-28:** paquete del visor en vivo para el laboratorio (`scripts/armar_visor.py`): zip con su propio Python, no
  hay que instalar nada. Antes de comprimir corre el test del visor con ese Python. Probado descomprimido en esta
  notebook; falta en la del laboratorio. Sin cambio de números.
- **2026-12-27:** visor en vivo, primera versión (`en_vivo.py`, `EnVivo.bat`): captura la ventana de Labscope y grafica
  `center_px` con `process_frame` sin modificarlo; avisa sacudida, borde perdido, ventana tapada y falta de señal. En los
  11 videos: correlación 0.89–1.00 con el resultado oficial. Sin probar con Labscope. `tests/test_en_vivo.py`,
  `data/_mediciones_fases/en_vivo/`. Sin cambio de números.
- **2026-12-27:** E10 y E11 cerrados sin cambios (decisión de Franco); condición para retomarlos en pendientes, sección 3.
- **2026-12-27:** la entrega sale sin nombres de personas (serie A = Andrés, serie B = Zelie): los reemplaza
  `scripts/armar_entrega.py`, que frena si queda alguno. Capturas del manual rehechas. Sin cambio de números.
- **2026-12-27:** carpeta de entrega para Tecnun (`scripts/armar_entrega.py`, sale en `entrega/`, fuera de git): programa y
  cuatro documentos en PDF. Probada desde el zip: instala, abre la ventana y Video_268 da 6 y 0.57 %. De los documentos se
  sacaron restos internos ("borrador", una ruta personal). Sin cambio de números.
- **2026-12-27:** riesgos menores de la revisión. E7: `--metodo textura` avisa si el gel se corrió más de lo medible
  (consola, informe y ventana). E9: con `--compare`, dos carpetas que empiezan igual ya no pisan sus hojas, y se admiten
  `[ ]` en el nombre. E12: con dos frecuencias, avisa cuál no se evaluó en la respuesta forzada.
  `tests/test_riesgos_menores.py`. E10 y E11: medidos, sin efecto en los videos probados
  (`e10_e11_columnas_y_limite/`), quedan como están. Sin cambio de números.
- **2026-12-27:** videos de Andrés mirados en la ventana (Números, Gráfico y Comparar). En Comparar, un clic en una fila
  muestra su texto completo, y el título de la amplitud ya no se corta. Sin cambio de números.
- **2026-12-27:** instalación probada desde cero en esta notebook (copia limpia del repositorio, `.venv` nuevo): los 25
  tests pasan, la ventana abre y Video_268 da 6 contracciones y 0.57 %. Corregida la sección 3 del manual: versión exacta
  de Python, no copiar `.venv`, ruta corta. Sin cambio de números.
- **2026-12-27:** el informe y la pestaña Resultados muestran todos los avisos, armados siempre con los Excel. Antes, con
  un solo video faltaban varios ("muy pocos eventos", "video corto"...) y con una carpeta entera se usaba solo la consola
  guardada y se perdían los demás. `tests/test_informe_avisos.py`. Sin cambio de números.
- **2026-12-26:** manual de uso para Tecnun (`docs/tecnun/manual-de-uso.md`), con capturas de la ventana real
  (`docs/tecnun/figuras_manual/capturar.py` las rehace). Botones y avisos comprobados contra el código. Sin cambio de números.
- **2026-12-26:** aviso nuevo "una parte de la zona casi no se movio" (posible burbuja; aprobado por Franco): la serie
  guarda el corrimiento de cada tercio de la zona y el reporte marca la contracción si el que menos se mueve hace < 0.2
  del que más. Marca 92 de 103 burbujas simuladas y 0 de 60 reales (`m14_burbuja/`, parte D).
  `tests/test_movimiento_parcial.py`. Sin cambio de números; los resultados guardados no se regeneraron.
- **2026-12-26:** medición 14 (burbuja simulada, `m14_burbuja/`): RANSAC no descarta una burbuja de un cuarto de la zona
  o más; si aparece y desaparece puede contarse como contracción sin aviso (19 de 35 secuencias, peor caso). Propuesta de
  un aviso, sin implementar. Documento técnico 5, 7.6, 12.1, 12.2 y 13.6. Sin cambio de números.
- **2026-12-26:** medición 8 (MuscleMotion pico a pico, `m08_musclemotion/`): las 31 contracciones de 6 videos están
  entre los picos de MuscleMotion y son los más grandes; 173 picos solo suyos. Corregidos "5 de 6", el desfase de 466 y
  la cantidad de picos con aviso. Documento técnico 2.3 y 12.2. Sin cambio de números.
- **2026-12-26:** medición 16 (respaldo por contracción, `m16_respaldo_por_contraccion/`): intensidad, fondo quieto y
  reloj en 60 contracciones de 7 videos; 58 con al menos dos pruebas a favor, ninguna con cero; con una sola, 0.31 s de
  063 y 16.30 s de Video_prueba. Documento técnico 2.3, 7.2, 8.6, 12.2 y 13.5. Sin cambio de números.
- **2026-12-26:** medición 4 (conteo a mano a ciegas, `m04_conteo_ciegas/`): 18 de 18 contracciones vistas coinciden;
  8 del programa no vistas (063 y 491), con movimiento confirmado por intensidad. Documento técnico 2, 7.2, 12.2 y
  13.6. Sin cambio de números.
- **2026-12-16:** medición 11 (reglas de la separación, `m11_reglas_separacion/`): 75 %, 0.5–2× y ±10 % variados
  uno por vez; los 20 de referencia dan la misma separación con todos; en sintéticos cada cambio mejora un caso y
  empeora otro. Documento técnico 8.6 y 12.2. Sin cambio de números.
- **2026-12-16:** medición 13 (límite del 6 % de la zona, `m13_limite_zona/`): con 8 % los 11 idénticos; con 5 %
  7 pasan al rescate con casi la misma zona, ningún conteo cambia y las amplitudes cambian ≤ 2.4 %. Documento
  técnico 4.5 y 12.2. Sin cambio de números.
- **2026-12-16:** medición 12 (grado del polinomio del borde, `m12_grado_polinomio/`): grado 2 confirmado en los 11;
  grado 3 pierde 063 y 491 (NO REPORTABLE) sin bajar el error de modelo; grado 1 da los mismos conteos con amplitudes
  hasta +10 % (583). Documento técnico 5.2, 5.4 y 12.2. Sin cambio de números.
- **2026-12-16:** medición 10 (factor de la meseta y paso de la grilla, `m10_factor_meseta/`): la vigente
  (1.25 / 1.1 = 4 umbrales seguidos) está en una zona estable; bajar el factor a ≤ 1.2 cambia conteos reportables.
  Documento técnico 7.2, 7.6 y 12.2. Sin cambio de números.
- **2026-12-16:** medición 9 (contracciones largas, `m09_contracciones_largas/`): 0 conteos equivocados en 288
  sintéticos de 0.5–6 s; las de 3–4 s se cuentan desde 25 × ruido, las débiles y las de meseta de 6 s salen NO REPORTABLE.
  Propuesta (escalera hasta 18 s) medida y sin implementar. Documento técnico 6.2, 6.5 y 12.2. Sin cambio de números.
- **2026-12-16:** medición 7 (sentido con sacudidas, `m07_sentido_sacudidas/`): con sacudidas hacia el otro lado
  el sentido se da vuelta fácil, pero falla del lado seguro (NO REPORTABLE) salvo con sacudidas más grandes que las
  contracciones, donde cuenta las sacudidas sin aviso. Documento técnico 6.5, 7.6 y 12.2. Sin cambio de números.
- **2026-12-15:** medición 6 (iluminación simulada, `m06_iluminacion/`): la luz sola corre la franja como mucho un
  tercio del umbral en los 11; no genera contracciones. Documento técnico 2.4 y 12.2. Sin cambio de números.
- **2026-12-15:** medición 5 (contracciones sobre un fotograma perdido, `m05_contraccion_sobre_hueco/`): 0 de 83
  informadas con hueco en pico o subida, 2 en la bajada; no hace falta marca nueva. Documento técnico 3.5, 9 y 12.2. Sin cambio de números.
- **2026-12-15:** medición 4 (conteo a mano a ciegas, `m04_conteo_ciegas/`): protocolo, instrucciones, planillas
  vacías y `preparar_videos.py` (6 videos con nombre neutro al azar); falta que alguien cuente. Sin cambio de números.
- **2026-12-15:** medición 3 (exactitud bajo 1 px en los 11, `m03_exactitud_subpixel/`): mediana ≤ 2 % desde 1 px;
  491, 063 y 268 no se subestiman; el "0.2 → 0.08" de septiembre en 466 no se reproduce. Documento técnico 1.3, 2.4,
  5.1, 12.2 y 12.3. Sin cambio de números.
- **2026-12-15:** medición 2 (gel quieto aproximado, `m02_gel_quieto/`): 4 tramos quietos de 341 y 491, ninguna
  contracción informada. Documento técnico 2.4, 12.2 y 13.5. Sin cambio de números.
- **2026-12-15:** medición 1 (sensibilidad, `m01_sensibilidad/`): todas detectadas desde 10–24 × ruido en los 7
  reportables; zona gris con una pérdida sin aviso en 063. Documento técnico 7.6, 11.2 y 12.2. Sin cambio de números.
- **2026-12-15:** las 15 mediciones de validación, reordenadas por importancia para el PA y costo (aprobado
  por Franco): las viejas 1, 4 y 2 pasan a ser 1, 2 y 3; citas del documento técnico renumeradas. Sin cambio de números.
- **2026-12-15:** **documento técnico para Tecnun escrito completo** (`docs/tecnun/documento-tecnico.md`, 13
  secciones con recuadro "En corto"); 15 mediciones de validación anotadas en pendientes (1, 4 y 2 antes de
  enviar); −1 % de Andrés agregado a `limites-conocidos.md`. Sin cambio de números.
- **2026-12-14:** limpieza de la sección 0 de `pendientes.md` (salen E4 y E8, ya hechos).
- **2026-12-14:** **textura en 466, decidido dejarlo así** (Franco): la textura puede partir una
  contracción muy rápida; 466 se mide con bordes. Sale de pendientes y pasa a `limites-conocidos.md`.
- **2026-12-14:** medición **respuesta por tren** (`trenes_respuesta/`, sin implementar): 491 = tétanos
  fusionado en los dos trenes de 36 Hz (0.38 y 0.44 % del grosor); 341 = 5 Hz indistinguible del basal,
  10 Hz no ubicado; curva amplitud-frecuencia sin puntos suficientes. **Trenes cerrado** (decisión de
  Franco): no se suma al reporte; preguntas 13 y 14 anotadas, sin hacer.
- **2026-12-14:** `test_forzada.py`: reporte y respuesta forzada tienen que coincidir en TTP/RT50 dentro
  de **un fotograma** (antes 5 %); con el borde arreglado difieren 13–18 ms. Justificación en el hallazgo 5.
- **2026-12-14:** **borde junto al límite de la ventana:** el gradiente es central también en los extremos
  (con el píxel de afuera). Ningún conteo cambia; amplitudes ≤ 2 %, TTP/RT50 de 466 (183/226 → 221/183 ms) y
  476 y 491 pasan a "sin reservas" (15.1 y 15.2 × ruido). Medido con ±30 como juez en
  `borde_limite_ventana/`; referencia congelada. Aprobado por Franco.
- **2026-12-14:** **E8:** con menos marcas de tiempo que fotogramas, toda la serie pasa a fotograma / fps
  con AVISO (antes el eje retrocedía). **Basal:** tercer valor `"0-10 s (antes de la primera estimulada)"`
  (consola e informe ya no dicen "no sabe" con tren), fin recortado en videos < 10 s y texto "sin basal"
  sin afirmar que empieza con el estímulo. Ningún número cambia; la etiqueta cambia en 10 de 20 (referencia
  congelada). Medido en `e8_marcas_faltantes/` y `basal_definicion/`. Aprobado por Franco.
- **2026-12-14:** limpieza: las cadenas de `basal_definicion` pasan a constantes de `contraction_report.py`
  (`BASAL_DEF_10S`, `BASAL_DEF_ESTIM`), que `informe.texto_basal` importa; E4 sale de pendientes. Sin cambio de números.
- **2026-12-13:** paso 5 de la revisión, **regla de orientación (a)**: se gira solo si el cociente es < 0.4;
  en la duda (0.4–2) no se gira y se avisa (`--rotar 90`). Los 20 validados dan el mismo giro (idénticos);
  los 17 de Zelie dejan de girarse por error. Medido en `data/_mediciones_fases/orientacion_regla/`
  (la alternativa (b), por dónde se sigue la franja, gira mal Zelie 008 y 009). Aprobado por Franco.
- **2026-12-13:** pasos 6 y 8 de la revisión. **E4:** el pase a ±30 se dispara por > 20 % en el límite o
  > 1 % **sin borde** (no dudosos) y se queda con ±15 si ±30 no mejora (`main.py`; tests 3 y 4 de
  `test_ventana_borde.py`). **E6:** piso de **2 eventos** para que una meseta sea conteo
  (`PISO_EVENTOS`, con su justificación en `hallazgos-del-metodo.md`; medido con 2880 sintéticos).
  Ningún número de los 20 cambia. El tope de la grilla de k queda en espera de un caso real. Aprobado por
  Franco.

- **2026-12-13:** veredicto de calidad de la respuesta: "no medible / con reserva / sin reservas" (< 10,
  10–15, ≥ 15 × ruido), solo con conteo reportable, en consola, Excel, informe, ventana y tabla de carpeta
  (`contraction_report.veredicto_calidad`, con la amplitud que se informa; `tests/test_veredicto.py`). El texto aclara que "con reserva" no es
  una medición mala. Ningún conteo cambia; la huella suma 2 campos (476 y 491 "con reserva", 40V_3 "no
  medible"). Aprobado por Franco.
- **2026-12-13:** Zelie informó el protocolo ("40 V, 10 ms"; "10 y 15 Hz"), que no coincide con el ~1 Hz
  medido. Decisión: sus videos quedan como ejemplo de lo que no cumple (`requisitos-de-uso.md`,
  `zelie_17/LEEME.md` §9); respuesta forzada a 1 Hz y franja de Zelie pasan a "en espera". Solo docs.
- **2026-12-13:** el informe HTML, la ventana y la ficha titulan la fila "Basal" (ya no "antes del
  estímulo") y dicen el tramo según la columna `tren`: "antes de la primera estimulada" o "no se sabe
  cuándo empezó el estímulo"; "sin basal" se muestra como "sin datos medibles" (`informe.texto_basal`,
  `tests/test_visor.py`, con Video_prueba y Zelie 006). Revisado con `/code-review`. Solo texto mostrado.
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
