# Dónde caen los trenes de estimulación en 304, 341 y 491 (2026-10-30)

Solo medición: no cambia el pipeline ni ningún número informado. Script: `medir_trenes.py`
(lee los `serie_temporal_*.xlsx` vigentes; no abre videos). Salidas: `tabla_trenes.csv`,
`trenes_304.png`, `trenes_341.png`, `trenes_491.png`.

**Qué se esperaba (equipo, 2026-10-30):** después de ~10 s basales, dos trenes de 1 s. 304 = 1 Hz y
después 2 Hz; 341 = 5 Hz y después 10 Hz; 491 = trenes a 36 Hz. No saben cuándo empieza el primero.

## Método
- Señal: `center_px` sin deriva (mediana móvil de 2 s, `src/estadistica.py`), eje `time_s` (PTS).
  Ruido = MAD del basal 0–10 s.
- **304 y 341:** ventana de 1 s que se corre de a un fotograma desde 10 s. En cada una, la amplitud de
  la componente a la frecuencia esperada (proyección seno/coseno = el plegado de `forzada.py` con
  período 1/f). Control: la misma medida en 40 ventanas de 1 s del basal.
  p = (1 + controles ≥ real) / 41 (mínimo 0.024). El segundo tren se busca sin solaparse con el primero.
- **491:** 36 Hz no se resuelve a 30 fps; se mide la amplitud media (con el signo −1 del video) de cada
  ventana de 1 s, contra las mismas 40 ventanas del basal.
- **Actividad:** MAD de la señal sin deriva en ventanas de 1 s. Tramo quieto = actividad < 50 % de la
  del basal durante ≥ 2 s (unión de ventanas, así que los extremos tienen ±1 s de margen).
- **Ojo con el p:** el candidato es el máximo de ~1500 ventanas y se compara con 40 ventanas sueltas del
  basal, así que el p es **optimista**. Un candidato es creíble solo si además sobresale claramente
  del ruido (columna × ruido) y se ve en la figura.

## Tabla

| video | tren | frecuencia | inicio s | p | amplitud px | × ruido | tramo quieto más cercano |
|---|---|---|---|---|---|---|---|
| 304 | 1 | 1 Hz | 10.29 | 0.024 | 0.50 | 1.0 | ninguno cerca (los quietos están en 57–67 s) |
| 304 | 2 | 2 Hz | 31.42 | 0.024 | 0.81 | 1.6 | ninguno cerca |
| 341 | 1 | 5 Hz | 11.52 | 0.024 | 0.38 | 1.1 | 13.4–34.1 s, empieza ~1 s **después** |
| 341 | 2 | 10 Hz | 47.61 | 0.122 | 0.13 | 0.4 | 47.2–61.6 s, se solapa — **sin candidato** |
| 491 | 1 | 36 Hz (media) | 12.48 | 0.024 | 0.59 | 9.5 | 10.2–12.7 s, se solapa (meseta, ver abajo) |
| 491 | 2 | 36 Hz (media) | 33.46 | 0.024 | 0.45 | 7.2 | ninguno cerca |

Ruido basal: 304 0.51 px, 341 0.36 px, 491 0.062 px. Tramos quietos (< 50 % del basal, ≥ 2 s):
304: 57.3–59.4, 60.1–62.4, 63.6–67.3 s; 341: 13.4–34.1, 36.6–46.2, 47.2–61.6 s; 491: 10.2–12.7,
52.1–55.5, 57.0–62.2 s.

## Lectura por video
- **491:** dos candidatos claros, 12.5 s y 33.5 s (9.5 y 7.2 veces el ruido; ningún control basal pasa
  de 0.05 px). Coinciden con los 2 eventos vigentes (13.0 y 34.0 s): **son los dos trenes de 36 Hz**,
  como contracción sostenida de ~1 s, separados por ~21 s. El "tramo quieto" que se solapa con el
  primero no es reposo: durante la meseta del tétanos la franja se queda arriba y casi no varía.
- **341:** el **período quieto que recordaba Franco está entre ~14 y ~32 s** (~18 s; la actividad cae a
  ~10 % del basal). Queda **justo después** del único candidato, a 5 Hz en 11.5 s (p = 0.024, pero
  apenas 1.1 veces el ruido: débil). No hay candidato a 10 Hz (p = 0.12). A partir de ~32 s vuelve la
  actividad (el tren ordenado de ~3.2 Hz que describía `docs/raritos.md`), que no es ni 5 ni 10 Hz.
- **304:** **sin candidato claro.** Los dos máximos (1 Hz en 10.3 s, 2 Hz en 31.4 s) son 1.0 y 1.6
  veces el ruido: con actividad continua, cualquier ventana tiene algo de 1 o 2 Hz. El orden sale
  "bien" (1 Hz antes que 2 Hz), pero no se puede tomar como evidencia.

## Conclusión (simple)
1. En **491** se ven los dos trenes de 36 Hz, a los 12.5 y 33.5 s: son las 2 contracciones largas que el
   programa ya contaba.
2. En **341** hay una respuesta débil a 5 Hz a los ~11.5 s, seguida de un período quieto de ~14 a ~32 s;
   el tren de 10 Hz no aparece.
3. En **304** la actividad espontánea tapa todo: no se puede decir dónde están los trenes.
