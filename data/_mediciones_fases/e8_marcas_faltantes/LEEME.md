# E8: menos marcas de tiempo que fotogramas (2026-12-14)

**Problema** (revisión 2026-11, `tests/test_tiempos.py` caso 5): en `src/pipeline.py` (~l. 392), si un
fotograma no tiene marca (`idx >= n_pts`), su tiempo es `idx / fps`. Como las marcas reales van
adelantadas cuando faltan fotogramas, el eje **retrocede**, sin aviso y con `base_tiempo = "pts"`.

## Medición (solo lectura; scripts en esta carpeta, se corren desde la raíz del repo)
- `medir_videos.py`: en los 20 videos de la regresión (11 por bordes + 9 de Andrés), recorre cada video
  con `grab()` y cuenta las marcas, los fotogramas declarados y las filas de la serie guardada.
- `medir_series.py`: busca retrocesos (`diff(time_s) < 0`) en las 20 series guardadas.

| resultado | los 20 videos |
|---|---|
| marcas = fotogramas declarados = filas de la serie | 20 de 20 |
| marcas que no crecen | 0 |
| retrocesos del eje en la serie guardada | 0 |

**Conclusión:** E8 no se da en ningún video real que tengamos. Cualquier arreglo deja **los 20
idénticos**; solo cambia el caso 5 sintético de `test_tiempos.py`. Igual conviene arreglarlo: un
contenedor con marcas truncadas (grabación cortada, otro equipo) daría un eje roto sin avisar.

## Propuesta para aprobar
Si `n_fotogramas > n_marcas`, **toda la serie pasa a `fotograma / fps`**, con `base_tiempo = "frames"`
y AVISO en la consola. No se mezclan las dos bases y no se inventan marcas (regla "nunca adivinar").
Alternativa descartada: extrapolar las marcas faltantes con el dt mediano, porque inventa datos.
