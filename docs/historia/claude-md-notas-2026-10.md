# Notas sacadas de CLAUDE.md (2026-10-26)

Texto movido tal cual para achicar CLAUDE.md; en CLAUDE.md queda un resumen de una o dos líneas.

> **Fase 4 (2026-10-07): verificado por un método independiente.** La traslación
> medida por correlación de intensidad (sin bordes, `motion_check` arreglado)
> coincide con `center_px` en magnitud: 0.96 en Video_prueba, 0.99 en 063, 0.88 en
> 466 y 0.82 en 476 (las dos últimas, de la tanda EXP5, sin explicar).
> **2026-10-10 (D1):** medido evento por evento (la pendiente de `motion_check` se
> achica con el ruido), 476 da 0.99; 268, 466 y 491 dan 0.86–0.88 y el resto
> 0.96–0.99. No es cosa de EXP5. Desde entonces `motion_check` juzga el tamaño
> contracción por contracción. Detalle en `docs/pendientes.md` D1.


---

> **CORRECCIÓN (2026-09-30).** La versión anterior de este documento decía que
> "sólo el 13–19 % de ese movimiento es cambio de grosor" y que el cociente era
> el mismo en todos los videos. Medido sobre seis: **depende del video**. 18 %
> en Video_prueba y 13 % en Video_063, pero 1–2 % y **no significativo**
> (1.0–1.1 σ) en Video_268 y Video_583. El argumento se sostiene —de hecho se
> refuerza—, pero el número no es una constante del montaje.


---

El trabajo es para que **la Universidad de Tecnun** mida contracciones en sus células. El equipo usa MuscleMotion y a veces
tiene errores; este proyecto busca un método propio, más robusto y verificable. La carpeta
`data/raw_videos/OK-20260904T142817Z-1-001/OK/` (la misma donde están los videos crudos) tiene **los videos que cumplen los
requerimientos de Tecnun** (no hay un criterio técnico escrito), cada uno con una subcarpeta `<video>_-Contr-Results` con la salida
de MuscleMotion: `contraction.txt` (contracción), `speed-of-contraction.txt` (velocidad de contracción), `Overview-results.txt`,
`Log_file.txt` y tres `.jpg`. **"OK" no significa que MuscleMotion haya medido bien** (ver `docs/comparacion-musclemotion.md`).
Hay otra carpeta hermana, `RARITOS-…/RARITOS/`, con los videos que MuscleMotion maneja mal: procesados el 2026-10-07
(resultados en `docs/raritos.md`).
Detalle en `docs/contexto-tecnun-y-musclemotion.md`.

## Movido el 2026-12-13 (reorganización de CLAUDE.md como índice)

Desde ahora se planifica dentro de Claude Code; esto quedó como historia.

### De CLAUDE.md, "Dónde va cada tarea"

**Dónde va cada tarea.** Franco tiene poca experiencia con Claude Code: **cada vez que surja una tarea, decirle
explícitamente dónde conviene hacerla.**
- **→ Claude Code** (en la notebook, con la carpeta del repo abierta): todo lo que toca o corre archivos del repo:
  código, tests y `verificar.bat`, correr `main.py`/reporte/carpetas o videos, mediciones nuevas, editar
  documentos del repo, commits, probar la ventana en Windows.
- **→ Chat** (claude.ai / Cowork): pensar y decidir, explicar resultados en simple, preparar preguntas o mails
  para el equipo, revisar una tabla o una figura que Franco pega. Lo que no necesita la carpeta.
- Si la tarea surge en un chat y va a Claude Code, **entregar un prompt listo para pegar**, específico y preciso,
  con este formato:

      Tarea: <una frase>.
      Contexto: <por qué; qué se decidió; documento o LEEME de referencia>.
      Archivos: <cuáles leer y cuáles tocar>. No tocar: <lo que no se toca>.
      ¿Cambia números informados?: <no / sí -> solo medir y dejar la tabla, sin implementar>.
      Pasos: 1. ... 2. ... 3. ...
      Verificar: verificar.bat (y "completo" si se toca ROI, bordes, RANSAC o la lectura del video).
      Entregar: <qué archivos o tabla>; commit sin push con el mensaje "<...>"; resumen corto al final.

### De docs/registro-de-cambios.md (prompt de arranque, cómo trabajamos, cómo se usa)

#### Prompt para pegar en el chat nuevo

```
Continuamos gel_contractility (Tecnun). Leé CLAUDE.md, docs/registro-de-cambios.md y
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

#### Cómo trabajamos

- **Regla y dónde va cada tarea (Claude Code o chat):** `CLAUDE.md`, sección "Modo de trabajo".

- **Los documentos viven solo en `docs/`** (git). El proyecto de Claude tiene un solo archivo con este
  prompt; no hay copias que sincronizar.
- **Verificar un cambio:** doble clic en `verificar.bat` (todos los tests y la regresión rápida, con los
  tiempos y OK/FALLA al final). `verificar.bat completo` agrega `--completo` (si se tocó ROI, bordes,
  RANSAC o la lectura del video). Cambio intencional y aprobado:
  `python tests/generar_referencia.py --aprobar "motivo"`.
- **Recomendado:** Claude Code abierto en la carpeta del repo (lee, corre tests y commitea en la notebook,
  sin copiar archivos a la nube).

#### Cómo se usa el programa

Doble clic en `Analizar.bat` (pestañas Analizar, Resultados y Comparar). Por consola: `main.py` y
`scripts/contraction_report.py`; una carpeta: `scripts/procesar_carpeta.py`. Todo lo que se imprime:
`docs/guia-salida-consola.md`.

### Regla vieja de la rama (reemplazada el 2026-12-13)

- Claude Code trabaja siempre en la carpeta principal, rama main, sin worktree (una sesión en worktree
  no puede editar la carpeta principal).
