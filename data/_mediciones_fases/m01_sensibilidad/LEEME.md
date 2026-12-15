# Medición 1: sensibilidad de la detección (2026-12-15)

Pregunta (`docs/pendientes.md`, medición 1): ¿desde qué tamaño, en veces el ruido, se detecta una
contracción, y cuántas se pierden?

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió
- **Videos:** los 11 de la regresión por bordes (`tests/referencia.py`, `VIDEOS`), con su serie
  `center_px` vigente en `data/processed_data/` (al 2026-12-15).
- **Sintéticas:** 6 contracciones por corrida, sumadas a la serie **real**, en el sentido de las
  contracciones de ese video. Cada una queda a más de 2 s de cualquier contracción ya detectada, a más de 4 s
  de las otras sintéticas, y lejos del principio (2 s) y del final (3 s) del video.
  - Dos formas: **rápida** (subida 0.07 s, RT50 0.10 s, como 063) y **lenta** (subida 0.30 s, RT50 0.20 s,
    como 583).
  - Amplitud = f × ruido del video (la MAD de la detección), con f = 4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28,
    32 y 40.
  - 5 juegos de posiciones (semillas 0–4, fijas: la medición es reproducible).
  - En total, 1430 corridas.
- **Detección:** `contraction_report.analizar`, entera y automática (ventana de la deriva, escaneo de `k`,
  meseta, control invertido), igual que en el uso normal, sin la separación por ritmo.
- **Emparejamiento:** una sintética cuenta como detectada si hay un pico a ≤ 0.25 s + su subida.
- **Archivos:** `correr.py` produce `base.csv` (la detección sin sintéticas) y `corridas.csv` (una fila por
  corrida); `figura.py` produce `sensibilidad.png`.

Re-correr: `python data/_mediciones_fases/m01_sensibilidad/correr.py` (unos 3 minutos), y después
`figura.py`.

## Resultados

### Línea de base (sin sintéticas)
Las contracciones reales detectadas en los 7 reportables miden entre 13.7 y 41.7 veces el ruido (la más
chica de cada video): Video_prueba 15.2, 063 15.8, 268 29.2, 466 19.6, 583 41.7, 491 14.6 y 476 13.7.

### Desde qué tamaño se detectan todas (7 reportables)
"f100" es la amplitud desde la cual se detectan las 6 sintéticas en todas las corridas.

| video | ruido (px) | `k` elegido | k × ruido (px) | f100 rápida | f100 lenta | f100 en px |
|---|---|---|---|---|---|---|
| Video_prueba | 0.085 | 9.4 | 0.80 | 10 | 10 | 0.85 |
| 063 | 0.024 | 12.5 | 0.30 | 18 | 20 | 0.43–0.47 |
| 268 | 0.049 | 12.5 | 0.62 | 12 | 12 | 0.59 |
| 466 | 0.198 | 10.4 | 2.05 | 12 | 12 | 2.37 |
| 583 | 0.071 | 16.7 | 1.18 | 20 | 24 | 1.41–1.70 |
| 491 | 0.067 | 10.4 | 0.69 | 14 | 16 | 0.93–1.06 |
| 476 | 0.113 | 9.4 | 1.06 | — (*) | 14 | 1.58 |

(*) En 476, con una de las 5 posiciones se pierde siempre la sintética a 69.9 s, a ~3 s del final del
video, aun a 40 × ruido. Es un caso solo; no se investigó más.

**Por debajo de 8 × ruido, en los 7 reportables no se detecta casi ninguna** (0–30 %). La figura
`sensibilidad.png` muestra la curva completa de cada video.

### Zona gris (≈ 10–20 × ruido)
Ahí la elección automática de `k` se mueve, porque las sintéticas forman una población nueva de
contracciones. En la mayoría de las corridas el resultado pasa a **NO REPORTABLE**: el método avisa. Pero
no siempre. En las corridas que **siguen siendo reportables** se vieron errores sin aviso:

| video | corridas reportables | errores sin aviso |
|---|---|---|
| **063** | 106 | **19 corridas pierden una contracción REAL** (la de 15.8 × ruido): con sintéticas de 10–16 × ruido, `k` sube a 18.3. El conteo da 5 en vez de 6 y ninguna sintética se cuenta. |
| 583 | 110 | 4 con sintéticas detectadas en parte. 9 con 1–4 eventos de más: la ráfaga de vibración del final (72 s, `fase4_rafaga583/`), que pasa el umbral cuando `k` baja. |
| 476 | 112 | 9 con 5 de 6 sintéticas (8 son la del final del video). |
| 466 | 120 | 2 con sintéticas detectadas en parte (`k` baja a 6.4–7.1). |
| Video_prueba, 268, 491 | 122, 120, 101 | ninguno |

### Los 4 NO REPORTABLES
- **068 y 304:** las sintéticas de ≥ 8 × ruido se detectan todas, y el conteo pasa a ser reportable.
  Un tren regular de contracciones claras se cuenta aun sobre esa señal.
- **613 y 341:** siguen NO REPORTABLES en todas las corridas, o en casi todas.

## Conclusión
1. **El umbral es alto, a propósito.** Una contracción se cuenta con seguridad recién desde ~10 a ~24
   veces el ruido de su video, según el video (en px: 0.4 a 2.4). Eso es cerca de k × ruido, con el `k` que
   elige la meseta (9.4–16.7). Entre ~8 y ~20 × ruido hay una zona gris. Debajo de ~8 × ruido, el método no
   ve la contracción. La decisión del protocolo es preferir perder una contracción chica a inventar una.
2. **Las contracciones reales de los 7 están todas por encima de esa zona** (13.7–41.7 × ruido). Con estos
   videos, que el método pierda una contracción de tamaño parecido a las otras no es lo esperable.
3. **Peor de lo que creíamos:** una población de contracciones de tamaño intermedio (10–16 × ruido) puede
   subir el `k` elegido y hacer perder, **sin aviso**, una contracción real que está apenas arriba (063).
   Pasó en 19 de 106 corridas reportables de 063, y en ninguna de los otros 6 reportables. En 583, si `k`
   baja, la ráfaga de vibración del final se cuenta como contracciones en 9 corridas reportables.
4. **Reproducible:** semillas fijas, mismo resultado en cada corrida.
   **Correcto:** solo para sintéticas de estas dos formas. La realidad puede tener contracciones de otra
   forma, o más chicas mezcladas con las grandes. Esta medición dice cuánto detecta el método. No dice si la
   amplitud medida es exacta: eso es la medición 3.

**Propuesta de cambio de método:** ninguna por ahora. El caso de 063 está documentado. Una regla que lo
evite (por ejemplo, avisar cuando la meseta elegida deja afuera un candidato apenas por debajo de `k`) habría
que medirla aparte, con antes/después, si Franco lo pide.
