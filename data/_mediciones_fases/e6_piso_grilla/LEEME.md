# E6: piso de eventos y tope de la grilla de k (paso 8 de la revisión 2026-11) — 2026-12-13

Solo medición; **el programa no cambió.** Script: `medir.py` (lee las series ya procesadas, mismas
frecuencias que la regresión). Resultados: `variantes.csv` (todo), `cambios.csv` (solo lo que cambia).

## Variantes
| | grilla de k | piso de eventos de una meseta |
|---|---|---|
| A (hoy) | 3 – 24.4 (23 pasos ×1.1) | 1 |
| B | 3 – 66 (33 pasos) | 1 |
| C | hoy | 2 |
| D | 3 – 66 | 2 |
| E | hoy | 3 (solo para ver a quién toca) |

## Hoy (A), con el veredicto de calidad
| video | eventos | conteo | meseta de k | ¿toca el tope? | resp./ruido | veredicto |
|---|---|---|---|---|---|---|
| Video_prueba | 29 | rep | 5.3–15.2 | | 79.7 | sin reservas |
| 063 | 6 | rep | 9.4–13.8 | | 65.9 | sin reservas |
| 268 | 6 | rep | 5.8–24.4 | **sí** | 31.3 | sin reservas |
| 466 | 5 | rep | 6.4–20.2 | | 23.9 | sin reservas |
| 583 | 6 | rep | 12.5–24.4 | **sí** | 42.7 | sin reservas |
| 491 | 2 | rep | 7.8–13.8 | | 14.9 | con reserva |
| 476 | 6 | rep | 7.1–12.5 | | 14.7 | con reserva |
| 613 | 24 | NO REP | — | | 11.2 | — |
| 068 | 0 | NO REP | — | | — | — |
| 304 | 0 | NO REP | — | | — | — |
| 341 | 22 | NO REP | — | | 9.7 | — |
| 10V_1 | 6 | rep | 7.1–16.7 | | 19.9 | sin reservas |
| 10V_2 | 0 | NO REP | — | | — | — |
| 10V_3 | 8 | NO REP | — | | 15.6 | — |
| 20V_1 | 0 | NO REP | — | | — | — |
| 20V_2 | 0 | NO REP | — | | — | — |
| 20V_3 | 6 | rep | 12.5–24.4 | **sí** | 27.9 | sin reservas |
| 40V_1 | 5 | rep | 10.4–24.4 | **sí** | 31.5 | sin reservas |
| 40V_2 | 1 | NO REP | — | | 9.0 | — |
| 40V_3 | 6 | rep | 4.4–5.8 | | 9.5 | no medible |

## Qué cambia
- **Piso 2 (C): nada en los 20.** Ninguno tiene hoy una meseta de 1 evento (40V_2 tiene 1 evento pero
  sin meseta). Protege los casos que sí la tienen: Zelie 006 y 015 (revisión §2) y **068 a ±15**
  (`../e4_ventana_borde/`). 491 (2 eventos) no se toca.
- **Piso 3 (E):** 491 pasa a NO REPORTABLE. **No conviene.**
- **Grilla extendida (B, D):**
  - Los 4 que tocan el tope (268, 583, 20V_3, 40V_1) y conservan conteo, conteo reportable y veredicto; la
    meseta se alarga (583: 12.5–39.3; 268: 5.8–26.9; 20V_3: 12.5–26.9; 40V_1: 10.4–29.5). **Pero cambia el
    `k` usado** (centro de la meseta) en 583 (16.7 → 22.2) y 20V_3 (16.7 → 18.3): mismo conteo y
    amplitud, pero es un número de la huella.
  - En los **NO REPORTABLE cambia el conteo que se muestra** (613: 24 → 6; 341: 22 → 0; 10V_3: 8 → 5;
    40V_2: 1 → 0), porque sin meseta se usa el `k` del medio de la grilla (8.56 → 13.79). Es un efecto
    lateral, no una mejora. Si se extiende la grilla, ese `k` de respaldo debería quedar fijo en 8.56.
  - Ningún video de los 20 pasa de NO REPORTABLE a reportable ni al revés: el problema de E6 (una meseta
    que empieza en k ≥ 20) **no aparece en estos videos**; es preventivo.
