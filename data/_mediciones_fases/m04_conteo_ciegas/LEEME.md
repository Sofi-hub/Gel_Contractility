# Medición 4: conteo a mano a ciegas, el patrón oro (protocolo 2026-12-15, conteo 2026-12-16, comparación 2026-12-26)

Pregunta (`docs/pendientes.md`, medición 4; documento técnico 2.3 "no hay patrón oro" y 12.2): ¿una persona
que mira el video, sin saber qué dijo el programa, cuenta las mismas contracciones y en los mismos
instantes?

Hasta hoy todo lo que se comparó (regresión, controles, MuscleMotion) dice que el programa es
**reproducible** y coherente consigo mismo; no que cuente **lo correcto**. Esto es lo único que lo mide
contra algo independiente del programa.

Solo medición: no se toca `src/` ni `scripts/` ni ningún número informado. Este archivo **no muestra
conteos del programa**, a propósito.

## Estado
- [x] Protocolo, planillas y script para preparar los videos (2026-12-15).
- [x] Preparar los videos (`preparar_videos.py`) y dárselos a quien cuenta.
- [x] Conteo de una persona (Sofi, 2026-12-16; `planillas_sofi/`).
- [x] Comparación con el programa (`comparar.py`, con las reglas de abajo, fijadas antes de ver el conteo).
- [ ] Segunda persona a ciegas (opcional).

## Quién cuenta
- **Mejor otra persona**, que no haya visto resultados del programa (alguien del laboratorio, o cualquiera
  con paciencia: no hace falta saber biología). Franco ya conoce la línea base de varios de estos videos
  (está en `CLAUDE.md`), así que su conteo no sería del todo ciego.
- Si cuenta Franco igual: vale, pero se anota como "no ciego del todo" y pesa menos.
- **Ideal: dos personas** por separado. Así se mide también cuánto difieren dos humanos entre sí, que es
  el techo de acuerdo que se le puede pedir al programa.
- Quien cuenta recibe **solo** la carpeta preparada (6 videos, 7 planillas, instrucciones). No recibe este
  LEEME.

## Qué videos (6) y por qué
Elegidos para cubrir casos fáciles, difíciles y uno donde el programa **no** da número, de modo que la
prueba pueda fallar en las dos direcciones (que el humano vea de más o de menos):

| video | por qué está |
|---|---|
| Video_268 | estimulado a 0.1 Hz, señal clara: el caso "fácil", si acá no coinciden algo anda mal |
| Video_063 | contracciones chicas, cerca del ruido; la medición 1 lo dejó en la zona gris |
| Video_583 | estimulado, con una ráfaga de vibración al final que el programa deja afuera por poco |
| Video_491 | trenes de 36 Hz: contracciones largas y en sentido contrario (¿una o varias para un humano?) |
| Video_476 | RARITOS, veredicto "con reserva", parpadeo de luz |
| Video_613 | RARITOS, vibración del montaje: el programa dice NO REPORTABLE (¿un humano sí cuenta algo?) |

Quedan afuera: Video_prueba (Franco lo vio demasiadas veces; además sus ~30 eventos lo hacen largo), 466,
068, 304 y 341 (actividad continua o trenes rápidos: ya se sabe que el método no los resuelve), los de
Andrés y Zelie (otro método, `--metodo textura`). Si sobra tiempo, el séptimo sería 466.

## Cómo se ven los videos sin ver resultados
`preparar_videos.py` copia los 6 videos crudos a una carpeta **fuera del repositorio** con nombres
neutros `video_A.mp4` … `video_F.mp4`, en un orden al azar sin semilla (nadie, ni Claude, lo conoce antes),
y pone al lado las planillas vacías y las instrucciones. La correspondencia letra → video queda en
`clave_NO_ABRIR.json`, en esta carpeta, y no se abre hasta recibir las planillas.

    python data/_mediciones_fases/m04_conteo_ciegas/preparar_videos.py --destino "C:/Users/Franco Rita/Desktop/conteo_ciegas"

(Copia ~6 videos de 1920×1080; tarda unos segundos.) Después se pasa esa carpeta (pendrive, Drive) a
quien cuenta. Se mira con VLC, no con la ventana del programa (la ventana muestra resultados).

Límite: el nombre se oculta, pero no el contenido. Alguien que ya vio estos videos puede reconocerlos.

## Qué cuenta como contracción
Está en `instrucciones_para_quien_cuenta.md` (lo que recibe quien cuenta). Resumen: movimiento de la franja
que **va y vuelve** en pocos segundos; las sacudidas de toda la imagen, los cambios de luz y la deriva lenta
**no** son contracción; lo que no esté claro va como **dudosa**. A propósito no se le dice que lo que más
se ve es una traslación (hallazgo 1), ni cuántas esperar, ni la frecuencia del estímulo.

## Planillas (vacías, sin conteos del programa)
- `planilla_conteo.csv` → se copia como `planilla_A.csv` … `planilla_F.csv`. Columnas:
  `n; tiempo_s; tipo; seguridad; hacia_donde; comentario`
  (`tipo` = contraccion / sacudida; `seguridad` = segura / dudosa; `hacia_donde` = arriba / abajo /
  izquierda / derecha / no se).
- `planilla_resumen.csv`, una fila por video:
  `video; quien_cuenta; fecha; veces_que_lo_vio; minutos_aprox; contracciones_seguras;
  contracciones_dudosas; sacudidas; el_gel_se_mueve_todo_el_tiempo; se_ve_mal_o_desenfocado; comentario`
- Separador `;` para que Excel en castellano las abra en columnas.

## Cómo se va a comparar (fijado ANTES de ver el conteo)
Lo hace Claude cuando vuelvan las planillas, con un script nuevo en esta carpeta (`comparar.py`), contra los
resultados **vigentes** del programa en `data/processed_data/<video>/` (los mismos de la regresión).

1. **Instante del programa:** el inicio de cada contracción (10 % de la subida, hallazgo 2), con el eje de
   tiempo de los timestamps del contenedor. Se usan las contracciones **informadas** (estimuladas +
   espontáneas), con el `k` que eligió el programa.
2. **Instante humano:** el segundo que muestra VLC. VLC muestra el segundo entero ya transcurrido, así que
   el instante real está entre `t` y `t + 1`: se toma `t + 0.5`.
3. **Emparejamiento uno a uno por cercanía:** se ordenan todos los pares (humano, programa) por distancia y
   se aceptan de menor a mayor, cada contracción una sola vez, si la distancia es **≤ 1.5 s** (0.5 s de
   redondeo de VLC + 1 s de reacción y de "dónde empieza"). Si quien cuenta anotó décimos, la tolerancia
   es ±1 s sin el +0.5. Las contracciones estimuladas de estos videos están a ~10 s unas de otras, así que
   la tolerancia no puede emparejar dos distintas.
4. **Qué se informa, por video y en total:**
   - **coinciden** (las vio el humano y el programa), **solo humano** (el programa no la vio),
     **solo programa** (el humano no la vio);
   - en dos versiones: solo `segura`, y `segura + dudosa`;
   - las `sacudida` aparte: ¿el programa contó alguna de ellas como contracción?
   - sensibilidad de la tolerancia: lo mismo con ±1 s y ±2.5 s (si cambia mucho, se dice).
5. **Video NO REPORTABLE (613):** el programa no informa número. Se compara lo que anotó el humano con
   los candidatos que el programa sí ve en ese video, y se dice simplemente si el humano encontró
   contracciones separables o no. No se le asigna "acierto" al programa por no dar número.
6. **491 (36 Hz):** si el humano anota varias pegadas donde el programa ve una larga (o al revés), se
   cuenta como coincidencia de **episodio** y se dice aparte; no se fuerza a un sí/no.
7. **Si hay dos personas:** primero humano contra humano (mismas reglas); después cada humano contra el
   programa. Un acuerdo programa–humano parecido al de humano–humano es lo mejor que se puede esperar.
8. **Sentido:** con `hacia_donde`, se mira si el humano vio el movimiento hacia el mismo lado que el
   programa (en 491 es al revés que en los otros).

**Qué NO se hace con el resultado:** no se cambia ningún parámetro "para que coincida" (regla estricta de
`CLAUDE.md`). Si las diferencias sugieren un cambio de método, se deja una propuesta con tabla
antes/después y se espera el visto bueno de Franco. El resultado entra al documento técnico (2.3 y 12.2)
tal como salga, también si es malo.

## Archivos
- `LEEME.md` (este), `instrucciones_para_quien_cuenta.md` (para quien cuenta).
- `planilla_conteo.csv`, `planilla_resumen.csv` (plantillas vacías).
- `preparar_videos.py` (copia con nombres neutros; escribe `clave_NO_ABRIR.json`).
- `planillas_sofi/` (tal como las devolvió), `comparar.py`, `comparacion.csv`, `comparacion_detalle.csv`.

## Resultado (2026-12-26)

Una persona (Sofi) vio cada video 4 veces. Mismo resultado con tolerancia ±1, ±1.5 y ±2.5 s, y con seguras o
seguras + dudosas (no anotó contracciones dudosas).

| letra | video | programa | humano | coinciden | solo humano | solo programa |
|---|---|---|---|---|---|---|
| A | 583 | 6 | 6 | **6** | 0 | 0 |
| C | 476 | 6 | 6 | **6** | 0 | 0 |
| F | 268 | 6 | 6 | **6** | 0 | 0 |
| B | 063 | 6 | 0 ("no hay movimiento", se ve mal) | 0 | 0 | **6** |
| E | 491 | 2 | 0 ("no hay movimiento") | 0 | 0 | **2** |
| | **total reportables** | **26** | **18** | **18** | **0** | **8** |
| D | 613 | NO REPORTABLE | 0, y una sacudida a los 70 s | — | — | — |

- **Todo lo que vio la persona lo informa el programa** (18 de 18), a menos de 0.9 s, y con el mismo sentido
  (hacia abajo).
- **613:** la persona tampoco ve contracciones, solo una sacudida, donde se juntan los candidatos del
  programa (65–72 s). Es coherente con NO REPORTABLE.
- **583:** anotó una sacudida dudosa a los 72 s. El programa no la contó como contracción.
- **063 y 491: desacuerdo.** El programa informa 8 contracciones que la persona no vio.

**¿Se mueve el gel en 063 y 491?** Comprobación hecha **después** de ver el conteo, fuera del protocolo:
`scripts/motion_check.py`, que mide por intensidad y no usa los bordes. Corrimiento vertical por contracción,
contra instantes lejos de toda contracción:

| video | en las contracciones | en los controles (máximo) | comparado con los bordes |
|---|---|---|---|
| 063 | 1.42–1.66 px en cinco; 0.25 px en la de 0.25 s | 0.06 px (64) | CONFIRMA, 0.98 × |
| 491 | 1.13 y 1.22 px | 0.24 px (97) | CONFIRMA, 0.90 × |
| 268 (referencia, la persona sí las vio) | 1.36–1.49 px | 0.23 px (87) | CONFIRMA, 0.88 × |

El movimiento está en la imagen. Además, cinco de las de 063 están cada 10 s, el ritmo del estimulador, y las
dos de 491 caen en los trenes. Por qué la persona vio las de 268 y no las de 063, de tamaño parecido, **no se
sabe**: en 063 anotó que se ve mal; las de 491 son lentas (~1 s) y de ~1 px.

### Conclusión
1. **Donde la persona vio contracciones, el programa contó las mismas:** 18 de 18, sin que le faltara ninguna.
2. **El programa informa 8 que la persona no vio.** Otro método confirma que ahí el gel se mueve, así que lo más
   probable es que sean reales y difíciles de ver a ojo. El conteo a mano **no las valida**. La más débil es la
   primera de 063 (0.25 s, 0.37 px).
3. **No sugiere cambiar el método.** Ningún número informado cambia.

### Límites
- Una sola persona: no se sabe cuánto difieren dos humanos entre sí.
- Sofi tenía acceso a los videos y pudo haber visto alguno antes, pero no trabajó con ellos (Franco, 2026-12-26). `clave_NO_ABRIR.json` entró por error en
  el commit del 2026-12-15 y se subió a GitHub el 2026-12-16.
- `motion_check` prueba que la imagen del gel se mueve, no que sea una contracción en sentido biológico, y usa
  los mismos píxeles que la medida por bordes.
- En 268, 476 y 583 las contracciones van cada 10 s exactos: después de las primeras, la persona puede anticipar
  las siguientes.
