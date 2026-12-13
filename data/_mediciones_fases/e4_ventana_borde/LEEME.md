# E4: disparo de ±30 (paso 6 de la revisión 2026-11) — 2026-12-13

Medición; **implementado el 2026-12-13** con visto bueno de Franco. Script: `medir.py` (lee las series; ver su encabezado).
Resultado: `ventana_068_341.csv`.

## Qué se propone
- **(a)** El disparo del 1 % cuenta solo los fotogramas **sin borde** (`REJECTED`), no los dudosos
  (`LOW_QUALITY`). El 20 % de bordes en el límite queda igual.
- **(b)** Después de reprocesar con ±30 se compara: si ±30 **no baja** (en el límite + sin borde), se
  queda con ±15.

## Resultado en los 20 (11 por bordes + 9 de Andrés)
- **Andrés (9):** van por textura, no usan la ventana del borde. No aplica.
- **9 por bordes que hoy quedan en ±15:** a ±15 tienen ≤ 1 % no OK y ≤ 20 % en el límite. La regla (a)
  es más estricta (sin borde ⊂ no OK): **siguen en ±15, sin cambio por construcción.**
- **068 y 341 (hoy en ±30):**

| video | ventana | en el límite | sin borde | dudosos | eventos | conteo | ¿dispara con (a)? | ¿±30 mejora? (b) |
|---|---|---|---|---|---|---|---|---|
| 068 | ±15 | 68.5 % | 18.8 % | 41.7 % | 1 | **reportable** (falso) | sí (límite y sin borde) | sí |
| 068 | ±30 (vigente) | 0.1 % | 0 % | 0 % | 0 | NO REPORTABLE | — | — |
| 341 | ±15 | 34.4 % | 0 % | 0 % | 16 | NO REPORTABLE | sí (límite) | sí |
| 341 | ±30 (vigente) | 0 % | 0 % | 0 % | 22 | NO REPORTABLE | — | — |

Las corridas a ±30 dan la misma `center_px` que la vigente (hash idéntico).

**Con (a) + (b) no cambia ningún número de los 20.** Lo único que cambia es el test sintético 3 de
`tests/test_ventana_borde.py` (burbuja: 3 fotogramas dudosos con el borde dentro de ±15), que pasaría a
quedarse en ±15; ese test se reescribe si se aprueba.

De paso: 068 a ±15 da **"1 contracción, conteo reportable"**, que es falso (es el borde perdido). Es un
caso más del "1 evento confiable" del paso 8 (`../e6_piso_grilla/`): el piso de 2 eventos lo frenaría.
