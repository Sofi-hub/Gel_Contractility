# IC 95 % de la amplitud de la respuesta forzada (2026-11-11) — IMPLEMENTADO el 2026-11-11 (aprobado por Franco)

La medición no tocó `src/forzada.py` ni ningún Excel; después se implementó así, y al rehacer Andrés el IC dio estos mismos valores. Script: `medir_ic_forzada.py` (lee los Excel
vigentes). Salidas: `tabla_ic_forzada.csv` y `referencia_ic_estimulados.csv`.

**Por qué:** la ventana (Comparar) muestra la amplitud forzada sin IC, porque la hoja `forzada` no lo
trae. Dar el IC sería un número nuevo en el reporte: se mide y se espera el visto bueno.

**Método propuesto:** el mismo que ya da el IC de la amplitud de los estimulados
(`src/cinetica.ic95_mediana`: bootstrap de la mediana, percentiles 2.5–97.5, semilla 0), aplicado a los
**mismos pulsos** con los que `src/forzada.py` calcula la amplitud (todos los pulsos del estimulador). La
mediana de la hoja coincide exactamente con la amplitud informada en los 5 videos, así que el IC sale de
los mismos datos que el número.

## Tabla (los 5 videos con respuesta forzada)

| video | pulsos (responden) | amplitud px | IC 95 % px | amplitud % | IC 95 % % | ancho del IC (% de la mediana) |
|---|---|---|---|---|---|---|
| 10V_2 | 6 (6) | 0.440 | 0.373–0.541 | 0.0216 | 0.0183–0.0265 | 38 % |
| 10V_3 | 6 (6) | 6.018 | 5.338–6.447 | 0.2623 | 0.2327–0.2810 | 18 % |
| 20V_1 | 6 (6) | 1.930 | 1.618–2.082 | 0.0841 | 0.0705–0.0907 | 24 % |
| 20V_2 | 6 (6) | 2.943 | 2.501–3.060 | 0.1248 | 0.1061–0.1298 | 19 % |
| 40V_2 | 6 (6) | 0.579 | 0.518–0.718 | 0.0284 | 0.0254–0.0352 | 35 % |

**Referencia, IC que ya se informa de los estimulados (reportables):** ancho 5–18 % de la mediana
(Video_prueba 5 %, 583 5 %, 476 8 %, 268 9 %, 40V_1 10 %, 20V_3 11 %, 063 11 %, 10V_1 12 %, 466 18 %), y
34 % en 40V_3, la única respuesta chica (~1 px) entre ellos.

## Lectura
- Con 6 pulsos el IC es grueso (18–38 %) y salta entre valores de los propios pulsos: es lo esperable,
  igual que en los estimulados con pocos eventos (lo dice el docstring de `ic95_mediana`).
- Los más anchos (10V_2 y 40V_2, 35–38 %) son las respuestas de ~0.5 px, igual que 40V_3 entre los
  reportables: el IC refleja lo que ya sabíamos (respuestas chicas, medición menos segura).
- Ojo: no incluye el error del método por textura con respuestas < 1.5 px (~15–20 %, `textura/LEEME.md`),
  que es aparte y se suma.

## Qué cambiaría si se aprueba
- `src/forzada.py`: una clave nueva `forzada_amplitud_ic95_px` (y `_pct`) en el resumen, con
  `ic95_mediana` sobre las amplitudes de los pulsos. **No cambia ningún número existente**: la amplitud,
  el p y los pulsos quedan igual; solo se agrega el intervalo.
- Consola, informe y Números lo muestran al lado de la amplitud; Comparar dibuja la barra de error.
- Hay que regenerar los 9 de Andrés (pasos 2 y 4) y, si la regresión guarda el resumen completo,
  congelar la referencia con `--aprobar`.
