# Revisión general del proyecto (2026-11-15, solo lectura)

Revisado sobre el commit `a2fd98e`. Se leyó: `CLAUDE.md`, `docs/registro-de-cambios.md`,
`docs/pendientes.md`, `docs/requisitos-de-uso.md`, `data/_mediciones_fases/LEEME.md` y
`zelie_17/LEEME.md`; todo `src/`, `main.py`, `scripts/contraction_report.py`,
`scripts/procesar_carpeta.py`, la parte de `interfaz.py` que arma los comandos, y `tests/`.

**No se cambió nada** (ni código, ni docs existentes, ni datos). **Ningún número informado cambia.**

**Cómo leer esto.** Los errores de la sección 1 salen de **leer** el código: no se ejecutó ningún caso
para reproducirlos. Cada uno dice qué lo dispararía; antes de arreglar cualquiera conviene
reproducirlo con un test. No se revisaron a fondo `visor.py`, `comparar.py`, `scripts/informe.py`,
`scripts/motion_check.py` ni `scripts/signal_check.py` (no estaban en el pedido).

---

## 1. Errores probables de lógica o de borde

Ordenados por cuánto pueden engañar a quien lee el resultado. "Hoy" = si afecta a algún resultado vigente.

| # | Dónde | Qué pasa | Caso concreto que lo dispara | Hoy |
|---|---|---|---|---|
| E1 | `scripts/contraction_report.py:440-451`, `:482`, `:703-706` | Con `--k` fijado a mano, los eventos salen de ese `k`, pero `conteo_reportable` sale de la meseta **automática**. La consola imprime "conteo confiable… umbral k dentro de la zona estable… con 0 falsos" aunque el `k` dado esté **fuera** de la meseta. | `--k 4` en Video_063 (meseta 9.4–13.8): diría "N contracciones (conteo confiable), umbral 4.0 × ruido, dentro de la zona estable k = 9.4–13.8", con N contado a k = 4 (donde hay falsos). | No (la ventana no pasa `--k`; solo por consola) |
| E2 | `src/forzada.py:59`, `:170-171` (llamado en `contraction_report.py:1258`, antes de escribir el Excel en `:1289`) | La respuesta forzada solo usa la señal desde los 8 s. Si no queda ningún dato, `np.nanargmax` recibe todo NaN y **el reporte se cae** sin guardar nada. | Video de menos de 8 s, con `--frecuencia-estimulo` y conteo NO REPORTABLE. (Zelie 010 dura 9.6 s: no se cae, pero decide con 1.6 s de señal.) | No |
| E3 | `src/forzada.py:149`, `:186`; `contraction_report.py:837`; origen `src/cinetica.py:270` | El IC 95 % se guarda como texto `"lo-hi"` y después se parte con `split("-")`. Si el extremo inferior es **negativo** (o muy chico: `5e-05`), el texto tiene más de un guion y el reporte se cae ("too many values to unpack"). | Respuesta forzada significativa en la que varios pulsos dan amplitud negativa (franja hacia el otro lado en el instante del pulso; 20V_1 es bifásico): el extremo inferior del bootstrap de la mediana sale < 0. | No visto |
| E4 | `main.py:67-71`, `:316-323` | El pase a ±30 se dispara con "> 1 % de fotogramas **que no son OK**", y eso incluye los `LOW_QUALITY` (muchas columnas descartadas), no solo los "sin borde". Además, después de reprocesar **no se compara** si ±30 quedó mejor que ±15: se queda con ±30 siempre. | Un video con una burbuja que deja 2 % de fotogramas dudosos, con el borde bien dentro de ±15: pasa solo a ±30, y ±30 puede enganchar otro gradiente (466: 5 → 2 eventos). Evidencia de disparo por otra causa: los 17 de Zelie pasaron a ±30 porque **no hay borde**, no porque el gel se mueva. | No (los 11 dan lo de siempre) |
| E5 | `contraction_report.py:248-277`, `:292`, `:618` | La ventana de la deriva (≥ 3 × el evento más largo) se calcula solo con eventos "claros" (≥ 10 × ruido, medidos con una ventana de 10 s, donde la deriva infla el ruido). Si no hay ninguno, la ventana queda en 2 s **sin aviso** (`ventana_corta` solo salta si hay duración medida). | Contracciones lentas (~1 s, como 491 o los eventos largos de Zelie) pero débiles (6–9 × ruido): la mediana de 2 s "baja con el evento" y recorta la amplitud, el problema que ya se vio en 491. El control 0.75/1/1.5 × protege el conteo, no la amplitud. | No visto |
| E6 | `contraction_report.py:92`, `:192-202` | La grilla de `k` termina en 24.4. Una meseta que **llega al tope** de la grilla se mide cortada: si empieza en k ≥ 20 abarca menos de ×1.25 y sale "no hay meseta" aunque siga. | Video con respuesta grande y una vibración que da falsos hasta k ≈ 20. Las mesetas de 583 (12.5–24.4) y 268 (5.8–24.4) ya tocan el tope: 583 con una vibración algo mayor quedaría NO REPORTABLE por la grilla, no por la señal. | No |
| E7 | `src/textura.py:107-109`, `:117`, `:125` | El corrimiento entero se recorta en silencio a `kmin..kmax`: ±50 px normalmente, pero **±10 px** si la franja con margen mide menos de 100 px (entra el caso `b - a < 20`). No hay aviso de saturación. | Gel fino (franja < ~80 px en la imagen medida, p. ej. un video de baja resolución) que se mueve más de 10 px: la amplitud sale recortada a 10 px. | No |
| E8 | `main.py:207-208` (textura) y `src/pipeline.py:393-396` (bordes) | Si la cantidad de fotogramas leídos no coincide con la de marcas de tiempo, el eje cae a `fotograma / fps` **sin AVISO** (textura: todo el eje; bordes: los fotogramas sobrantes). Es justo el error del hallazgo 3 (hasta 5 % en el período). Solo queda "base de tiempo: frames" en la hoja resumen. | Archivo con un último fotograma que `grab()` cuenta y `read()` no puede decodificar (video cortado al copiar). No lo vi ocurrir. | No |
| E9 | `contraction_report.py:1291-1331` | Los nombres de hoja usan los primeros 16–20 caracteres de la carpeta. Con `--compare`, dos carpetas que empiezan igual dan la **misma hoja**: una pisa a la otra (o falla; no probado). Una carpeta con `[ ] : * ? /` en el nombre falla al escribir, después de todo el cálculo. | `--input Zelie_Video_005_textura/…  --compare Zelie_Video_005_textura_fija/…` (los primeros 18 caracteres coinciden). | No |
| E10 | `src/preprocessing.py:301-304`, `src/pipeline.py:383-384` | En una zona manual angosta se usan igual 40 columnas (el piso), aunque no entren a 3 px: en menos de 40 px de ancho, `linspace(...).astype(int)` **repite columnas**. El ruido del ajuste queda subestimado. Sí avisa "menos que el mínimo". | `--x-start 900 --x-end 930`. | No |
| E11 | `src/pipeline.py:139-144` contra `src/edge_detection.py:160-163` | El conteo de "bordes pegados al límite" usa `guess ± ventana` sin recortar, pero la búsqueda sí se recorta al borde de la imagen. Si el gel está a menos de 15 px del borde de la imagen, los bordes pegados ahí **no cuentan** y ni el pase a ±30 ni el aviso se disparan. | Gel encuadrado contra el borde superior del cuadro. | No |
| E12 | `contraction_report.py:1258` | La respuesta forzada usa solo la **primera** frecuencia dada. | `--frecuencia-estimulo 0.1 0.2` con conteo NO REPORTABLE: 0.2 Hz no se evalúa y no se dice. | No |

Dos cosas que miré y **no** son errores: el orden de los eventos entre `contraction_report` y
`rhythm_split` (los inicios quedan siempre en el mismo orden que los picos) y el `delta` subpíxel sin
acotar en `edge_detection.py:108` (queda entre −0.5 y 0.5 por construcción).

---

## 2. Reglas y parámetros que salieron de pocos videos

"¿Zelie sirve?" = si los 17 videos pueden poner a prueba la regla **hoy**. Como por bordes no miden,
solo sirven para las reglas de orientación, de imagen y de lo que viene después de la serie (usando
las series por textura con la franja fijada, `zelie_17/LEEME.md` §7).

### De D4 (pendientes)

| Regla | De dónde salió | ¿Zelie sirve? |
|---|---|---|
| Meseta de `k` más bajo | 063 (6 contra 5) + 300 sintéticos | **Sí**: 005, 007 y 014 dan conteo confiable por textura. En 007 el 3.er evento (27.9 s) está "a revisar": mirar si hay dos mesetas y cuál queda. |
| Piso de 40 columnas | 063 (30 y 20 dan falsos) | No (no hay bordes). |
| Zona plana mejor que ancha | 063 | No. |
| ±30 si > 20 % de bordes en el límite | 068 (68 %), 341 (34 %), 466 (12 %) | **Sí, como contraejemplo**: los 17 pasan a ±30 por no tener borde (ver E4). |
| `outlier_frac` y error de modelo sin umbral | 063, 466 | No. |

### Otras que encontré (no están en D4)

| Regla | Dónde | De dónde salió | ¿Zelie sirve? |
|---|---|---|---|
| **Orientación: girar si el cociente < 1; "dudosa" entre 0.5 y 2** | `src/io_utils.py:45-49` | 11 de Tecnun + 1 captura de Andrés, todos con fondo oscuro | **Sí, y es la más urgente**: gira mal los 17; en 009, 010 y 011 (0.47–0.50) ni siquiera marca "dudosa", y la consola afirma "El gel está VERTICAL". |
| **Una meseta con 1 evento ya es "conteo confiable"** (`n_ev > 0`) | `contraction_report.py:200` | No se había presentado | **Sí**: 006 y 015 dan "1 contracción confiable" que no es un latido. Ojo: 491 tiene 2 eventos; un piso de eventos lo puede tocar. |
| Ventana de la deriva: 3 × el evento "claro" más largo, mínimo 2 s, claro = 10 × ruido | `contraction_report.py:243-294` | 491 (único con eventos de ~1 s) | **Sí**: 005, 007, 011, 014 y 017 tienen eventos largos. Son cinco casos más para una regla que salió de uno. |
| Control 0.75/1/1.5 × ventana | `contraction_report.py:245` | 491 | **Sí**: 011 y 017 salen NO REPORTABLE solo por un evento pegado al inicio. Ver si es el comportamiento deseado. |
| Basal = primeros 10 s | `contraction_report.py:305` | Protocolo de Tecnun | **Sí**: en 006, 013 y 015 el latido arranca a ~12–13 s; en 017 hay un evento a 2.5 s. Depende de lo que conteste Zelie. |
| Respuesta forzada: desde 8 s, deriva de 2 s fija, controles 2–8 s después, ±2 % | `src/forzada.py:48-55`, `:164`, `:177` | 5 de Andrés + 5 de Tecnun, todos a 0.1 Hz | **Sí** (ya medido, §8): a 1 Hz no sirve (009: p = 0.34 con latidos de 73 × ruido). |
| "Firme" por textura desde 1.5 px y 10 × ruido | `contraction_report.py:1096-1097` | 3–5 de Andrés | **Sí**: amplitudes de 0.8 a 6.5 px; y 013/015 (textura ~1 px, centroide ~3 px) están sin explicar. |
| Frontera "≥ 10 × ruido se cuenta" | `docs/requisitos-de-uso.md` D | 20 videos, ninguno limpio entre 10 y 15 | Parcial: 005, 007 y 014 suman puntos, pero todos muy por encima de 15. |
| Fotograma perdido = intervalo > 1.8 × el mediano | `src/pipeline.py:346-352` | 11 de Tecnun, con intervalos regulares | **Sí**: Zelie tiene intervalos irregulares (26–36 ms) y pierde 6–13 %. Ver si la cuenta sigue siendo creíble y si las ventanas en fotogramas (H16) siguen dando igual que en segundos. |
| Aviso de nitidez < 12 | `src/pipeline.py:445` | 11 validados (18–51) | Confirma el aviso (Zelie: 0–4), pero no acota la frontera: entre 4 y 18 no hay videos. |
| Signo de los eventos por la cola a 4 × ruido | `contraction_report.py:70-86` | 491 es el único hacia arriba | **Sí**: 005 y 007 van "hacia arriba". |
| Ritmo: tolerancia 2 fotogramas, captura ≥ 75 %, amplitud 0.5–2 ×, p ≤ 0.01, ±10 % | `src/rhythm_split.py:86-90` | Los 5 trenes reales son **todos de 0.1 Hz**; R5 solo actúa en un evento de Video_prueba | Poco: los de ~0.09 Hz tienen 2–3 eventos (hacen falta 4) y los de 1 Hz no se pueden contar. |
| Pico al 95 %, ≥ 5 fotogramas para TTP/RT50 | `src/cinetica.py:88-92` | 466, 583 y 491 son los únicos medibles | **Sí**: los eventos largos de Zelie serían medibles. |
| ±15 / ±30 px, ROI y márgenes en px fijos | `main.py:64`; H23 | Todos 1920×1080 al aumento de Tecnun | No (misma resolución). |

---

## 3. Contradicciones entre CLAUDE.md, docs y código

| # | Qué dice uno | Qué dice el otro | Cuál parece vigente |
|---|---|---|---|
| C1 | `CLAUDE.md` ("Estructura y comandos") y `tests/referencia.py:11-15`: la frecuencia 0.1 Hz de los videos de `OK` y de 476 **no está confirmada** por el equipo; en videos nuevos no se pasa. | `docs/preguntas-reunion-equipo.md:75` ("0.1 Hz confirmado… se puede pasar") y `ESTADO:56` ("confirmado por el equipo"). | La confirmación (es posterior). Falta actualizar CLAUDE.md y el comentario de `referencia.py`. |
| C2 | `preguntas-reunion-equipo.md:84`: **todos** los videos con voltaje en el nombre se estimularon a 0.1 Hz, incluidos 613 y 068. | `tests/referencia.py`: 613 y 068 se corren **sin** frecuencia. | Es a propósito para no mover la regresión (B7 midió "sin respuesta"), pero no está escrito en ningún lado que hoy se sabe que sí fueron estimulados. |
| C3 | `CLAUDE.md`: pasa a ±30 si "> 20 % con bordes en el límite, o más del 1 % **sin borde**"; lo mismo dice la ayuda de `--half-window` y el mensaje de consola. | `main.py:67-71`: el 1 % cuenta **sin borde o dudosos** (`frame_quality != "OK"`). | El código. Ver E4. |
| C4 | `CLAUDE.md` (hallazgo 1): el cociente adelgazamiento/traslación **depende del video** (18 % en Video_prueba, 1–2 % en 268 y 583). | Encabezado de `contraction_report.py:15-25`: "el cociente es prácticamente el MISMO en los dos videos… la mecánica es igual". | CLAUDE.md. El encabezado es de cuando había dos videos. |
| C5 | `CLAUDE.md`: el adelgazamiento es **solo diagnóstico, no se reporta**. | Mismo encabezado (`:36-40`) y la descripción de `--help` (`:1188`): "mide el adelgazamiento por promedio de eventos alineados" como si fuera el resultado. | CLAUDE.md. |
| C6 | `CLAUDE.md`: "la opción `--sep-s` se borró". | `contraction_report.py:110`: "`sep_s` queda solo como opción manual"; `detectar`, `escaneo_estabilidad` y `analizar` todavía reciben `sep_s`. | Se borró la opción de consola; el parámetro interno sigue. El comentario confunde. |
| C7 | `CLAUDE.md`: "la ventana del detrend **no es fija**". | `src/forzada.py:164`: la respuesta forzada quita la deriva con **2 s fijos**. El propio test lo admite (`tests/test_forzada.py:44-46`: una forma más lenta da −20 %). | Es una excepción real a la regla y no está en CLAUDE.md. |
| C8 | `CLAUDE.md`: no se calibra a mm; el fps real se lee de los timestamps. | `src/pipeline.py:94` ("Calibrar con retícula") y `:79-82` (comentario que recomienda forzar el fps). | CLAUDE.md. Comentarios viejos. |
| C9 | `CLAUDE.md`: tiempos de `main.py` ~50 s; 2 procesos por defecto. | Ayuda de `--procesos` en `main.py:95-99`: "1 → 108 s, 2 → 102 s". | CLAUDE.md (medición posterior). |
| C10 | Los documentos de las fases están en `docs/historia/`. | Siete comentarios del código apuntan a `claude/…md`, carpeta que ya no existe: `cinetica.py:25`, `pipeline.py:418`, `preprocessing.py:504`, `rhythm_split.py:85`, `contraction_report.py:104`, `motion_check.py:88`, `main.py:493`. | `docs/historia/` (y `docs/` para `metricas-cinetica-TTP-RT50.md`). |
| C11 | `docs/requisitos-de-uso.md` (borrador): gel oscuro, video de 10–20 s o latido continuo = "nada confiable". | El programa no dice ninguna de las tres cosas: da "NO REPORTABLE (sin meseta)" o, peor, "1 contracción confiable" (Zelie 006, 015). | El borrador lo aclara ("nada de esto está programado"), pero es la brecha más grande entre documento y programa. Ver sección 4. |
| C12 | Regla de trabajo: al terminar algo, una línea en la historia de `ESTADO`. | `ESTADO` no tiene las tres mediciones del 2026-11-15 (textura con franja fija, respuesta forzada a 1 Hz, requisitos de uso); `pendientes.md` dice "Actualizado 2026-11-11" y cita el 15; el índice de mediciones dice "(2026-10-26)". | Detalle de fechas. |
| C13 | `CLAUDE.md`: "los seis videos de `OK`" a 0.1 Hz. | Uno de los seis es 491 (36 Hz), que va sin frecuencia. | Son cinco de `OK` + 476. |

---

## 4. Riesgos de uso (alguien del equipo, sin nosotros)

De más a menos grave. Casi todos son **avisos que faltan**, no cálculos mal hechos.

1. **"Conteo confiable" con 1 evento que no es una contracción.** Con latido continuo, un salto o un
   pico aislado da una meseta limpia de 1 evento (Zelie 006 y 015). El resultado se lee como bueno.
   No hay aviso de "muy pocos eventos" ni de "el ruido parece actividad".
2. **Sin frecuencia de estímulo (el valor por defecto de la ventana es vacío), espontáneas regulares
   salen como "estimuladas"** (H38) y pasan a ser la cifra principal. El veredicto dice "tren
   periódico… no se configuró ninguna frecuencia", pero la tabla dice "estimuladas: N". Medido antes:
   28 % en el barajado de Video_prueba. (En 613 y 341 la búsqueda libre prueba trenes de ~1 s y los
   rechaza: ahí funciona bien.)
3. **Giro equivocado afirmado como hecho.** Con fondo claro la regla gira el video y la consola dice
   "El gel está VERTICAL en el video". En 3 de los 17 de Zelie ni siquiera aparece el aviso de duda.
4. **La zona NO CUMPLE y los números salen igual.** Es un AVISO entre otros; `--exigir-roi` existe
   pero la ventana y `procesar_carpeta` no lo usan. En la corrida de Zelie salieron "eventos" y
   "ruido" de una serie que no sigue al gel. La tabla de carpeta trae `roi_cumple`, pero al lado de
   `eventos`.
5. **"NO REPORTABLE (sin meseta)" se lee como "no hay contracciones".** Puede ser gel oscuro, borde
   suave, video corto o latido continuo. El programa no distingue ni sugiere la causa (salvo el aviso
   de nitidez). No hay aviso de **video corto** ni de **gel más oscuro que el fondo**.
6. **Respuesta forzada fuera de 0.1 Hz dice "no hay respuesta" cuando la hay** (Zelie 009). No hay
   control de para qué frecuencias vale; alguien que pase `--frecuencia-estimulo 1` recibe un "no".
7. **Con frecuencia dada y menos de 4 eventos, silencio.** No aparece la sección RITMO ni un "no se
   pudo buscar el tren": la amplitud informada es la de "todos" (estimuladas y espontáneas mezcladas)
   y nada lo advierte (`contraction_report.py:512`).
8. **"BASAL (0 a 10.0 s, antes del estímulo)"** se imprime siempre, aunque no se sepa cuándo empezó
   el estímulo (`contraction_report.py:371`).
9. **"tiempo típico entre eventos … Hz"** mezcla todos los eventos y se puede citar como "la
   frecuencia" (`contraction_report.py:718-720`).
10. **Amplitud en % por textura contra % por bordes.** Por textura el grosor es aproximado (ancho a
    media altura), así que el % no es comparable con el de bordes. La pestaña Comparar permite poner
    los dos lado a lado.
11. **Vibración que parece contracción** (583 en 72–74 s): ya está en "Límites conocidos"; sigue sin
    detector (C2).
12. **Más de ~5 % de fotogramas perdidos** solo da una "nota" tranquilizadora ("los tiempos siguen
    siendo correctos"). Con 6–13 % (Zelie) no está medido que la detección y la cinética aguanten.
13. **Sin verificar:** qué pasa si el Excel de resultados está abierto en Excel al volver a correr
    (en Windows suele dar error de permiso). Vale probarlo en la ventana.

---

## 5. Huecos en los tests

| Parte | Qué hay | Qué falta |
|---|---|---|
| Decisión ±15 → ±30 (`main.py`) | Nada directo. La regresión rápida usa series ya guardadas; la completa solo rehace Video_prueba y 063, que no pasan a ±30. | Un test con video sintético que se salga de ±15 (y uno que no). 068 y 341 **nunca** se vuelven a medir desde el video. |
| Borde subpíxel (`edge_detection.py`) y `process_frame` | Solo indirecto (regresión completa). | Borde sintético en posición subpíxel conocida; columna sin borde; borde pegado al límite. |
| Timestamps y fotogramas perdidos (`io_utils.py`, `pipeline.py:346-360`) | Nada. | Serie de tiempos sintética con huecos, con fotogramas tardíos y con tiempos "inventados"; el caso de E8. |
| Ventana de la deriva (`ventana_deriva`, `duracion_eventos`) | Solo a través de `analizar` en los sintéticos. | Eventos lentos y débiles (E5). |
| `--k` y `--win-s` a mano, `--compare`, nombres de hoja | Nada. | E1 y E9. |
| Respuesta forzada | Sintéticos a 0.1 Hz, y contra el reporte. | Video corto (E2), IC negativo (E3), otra frecuencia, dos frecuencias (E12). |
| Basal | `test_basal.py` lee los Excel vigentes. | Un sintético de basal conocida (hoy el test depende de `processed_data`). |
| Orientación | Sintético con fondo oscuro. | Fondo claro (el caso que falla en Zelie). |
| ROI | Sintéticos de gel claro. | Gel oscuro; el camino `fallback_margin`; `--exigir-roi`. |
| Regresión (huella) | ROI, serie, eventos, k, tren, amplitud, TTP/RT50 de los 11. | No incluye `forzada_*`, `basal_*`, los IC 95 % ni la cinética por grupo. Los **9 de Andrés** (textura + forzada) no están en la regresión: un cambio en `textura.py` o `forzada.py` solo lo ven los sintéticos. |
| Ritmo | Sintéticos a 0.1 Hz (y 0.1 + 0.2). | Trenes a otra frecuencia con muchos latidos (1 Hz). |
| `signal_check` | Sintético en los dos sentidos. | Un video real sin contracciones (D5; Zelie 001 es candidato, con reservas). |
| Ventana (`interfaz.py`, `visor.py`, `comparar.py`) | La parte de datos. | La ventana en sí se prueba a mano en Windows. |

---

## 6. Pasos a seguir (por impacto / esfuerzo)

Todos van en **Claude Code** (tocan el repo); lo que dice "decidir" conviene hablarlo antes en el chat.

| # | Paso | Impacto | Esfuerzo | ¿Cambia números informados? |
|---|---|---|---|---|
| 1 | **Avisos que faltan** (solo texto): video corto; gel más oscuro que el fondo; duda de orientación sin afirmar "VERTICAL"; "muy pocos eventos" en un conteo de 1–2; frecuencia dada con menos de 4 eventos; respuesta forzada fuera del rango en que está validada; "basal" sin afirmar "antes del estímulo". | Alto | Bajo | **No** (solo avisos; los umbrales de cada aviso se miden antes, como en D6) |
| 2 | **Arreglar los tres errores que rompen o mienten** (E1, E2, E3), cada uno con su test. | Alto | Bajo | **No** (E1 solo cambia el veredicto con `--k` a mano; verificar con la regresión) |
| 3 | **Poner al día los textos** (sección 3: C1–C10, C12, C13). | Medio | Muy bajo | **No** |
| 4 | **Tests que faltan**: borde subpíxel, timestamps y perdidos, decisión ±15/±30 con video sintético, sumar `forzada_*` y `basal_*` a la huella, sumar los 9 de Andrés a la regresión. | Alto (protege todo lo demás) | Medio | **No** |
| 5 | **Hecho 2026-12-13: (a), en la duda no se gira** (`data/_mediciones_fases/orientacion_regla/`). **Regla de orientación**: medir alternativas sobre los 11 + 9 + 17 (p. ej. no girar en la duda; decidir por dónde se puede seguir la franja). | Alto para videos nuevos | Medio | **No** en los 20 validados (tiene que dar idéntico); en Zelie cambia el giro → **medir y dejar la tabla** |
| 6 | **Disparo de ±30** (E4): separar "sin borde" de "dudoso" y quedarse con ±15 si ±30 no mejora. | Medio | Medio | **Puede** (si algún video cambia de ventana) → **solo medir, tabla, esperar visto bueno** |
| 7 | **Ventana de la deriva con eventos lentos y débiles** (E5) y **control de ventana con evento al inicio**: medir con 491, los 5 de eventos largos de Zelie y sintéticos. | Medio | Medio | **Puede** → solo medir |
| 8 | **Piso de eventos y tope de la grilla** (E6, y el "1 evento confiable"): medir qué cambia. Cuidado con 491 (2 eventos). | Medio | Bajo | **Sí puede** (veredictos) → solo medir |
| 9 | **Decidir qué se hace con Zelie** (cuando conteste): gel oscuro como requisito, o ubicar la franja por contraste en cualquier sentido en `--metodo textura` (ya medido: 3 de 11 con conteo confiable). | Alto si van a seguir grabando así | Alto | **No** en lo vigente (es para videos nuevos); la validación sí lleva tabla |
| 10 | **Respuesta forzada para frecuencias altas** (1 Hz), solo si Zelie confirma el estímulo. Desarrollo nuevo, con sintético y control de falsos. | Medio | Alto | **No** a 0.1 Hz (tiene que dar idéntico) |

Sugerencia de orden: 1, 2 y 3 se pueden hacer ya y juntos (ninguno cambia números); 4 antes de tocar
5–8; 9 y 10 esperan a Zelie.
