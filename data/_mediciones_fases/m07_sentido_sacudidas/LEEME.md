# Medición 7: sentido de la contracción con sacudidas hacia el otro lado (2026-12-16)

Pregunta (`docs/pendientes.md`, medición 7; documento técnico 6.5): el sentido de la contracción se elige
por mayoría de fotogramas que se apartan más de 4 × ruido hacia cada lado. Con sacudidas hacia el lado
contrario, más frecuentes que las contracciones, ¿se elige mal el sentido? ¿Cambia el conteo?

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió (`correr.py`, ~1 min)
- **A. Sintéticos puros** (90 s, 30 fps, ruido normal de 0.05 px; imitando `m01_sensibilidad/`):
  6 contracciones cada 14 s hacia un lado, **rápidas** (subida 0.07 s, RT50 0.10 s) o **lentas** (0.30 y
  0.20 s), de 15 o 25 × ruido. Hacia el otro lado, M = 0, 6, 12, 24 o 48 **sacudidas** de 10, 20 o 40 ×
  ruido, **cortas** (2–3 fotogramas) o **medias** (subida 0.10 s, RT50 0.20 s: con forma de contracción),
  al azar a más de 1 s de cualquier contracción. 3 semillas. 312 corridas.
- **B. Serie real** de los 7 reportables: se suman M = 6, 12, 24 o 48 sacudidas medias de 10, 20 o 40 ×
  el ruido del video, hacia el lado **contrario** al de sus contracciones, a más de 1 s de las ya
  detectadas. 2 semillas. 168 corridas.
- **Detección:** `contraction_report.analizar` entera y automática, sin la separación por ritmo.
- **C. Propuesta medida, no implementada:** avisar si **también** hay meseta hacia el lado contrario (la
  misma regla, sobre el mismo escaneo con las columnas cambiadas). Se anotó en A y B y en los 20 de
  referencia.
- **"Bien"** = sentido correcto, conteo reportable, todas las contracciones y nada más.
  **"Error sin aviso"** = conteo reportable que no es el correcto.
- Archivos: `sinteticos.csv`, `videos_reales.csv`, `referencia_20.csv`, `salida.txt`.

## Resultados

**A. Sintéticos** (12 corridas por fila: 2 formas × 2 amplitudes × 3 semillas; contracciones de 15–25 ×
ruido):

| sacudidas | sentido bien (cortas / medias) | NO REPORTABLE (cortas / medias) | error sin aviso (cortas / medias) |
|---|---|---|---|
| ninguna | 12 / 12 | 0 / 0 | 0 / 0 |
| 6 de 10 × ruido | 12 / 9 | 5 / 6 | 0 / 0 |
| 6 de 20 × | 12 / 6 | 12 / 12 | 0 / 0 |
| 6 de 40 × | 12 / 2 | 12 / 6 | 0 / **6** |
| 12 de 10–20 × | 12 / 0–6 | 6–12 / 9–12 | 0 / 0 |
| 12 de 40 × | 10 / 0 | 11 / 5 | 1 / **7** |
| 24 de 10–20 × | 7–11 / 0 | 6–12 / 12 | 0 / 0 |
| 24 de 40 × | 6 / 0 | 9 / 6 | 3 / **6** |
| 48 de 10–20 × | 3–6 / 0–3 | 9–12 / 10–12 | 0 / 0 |
| 48 de 40 × | 0 / 0 | 6 / 6 | 6 / **6** |

- **El sentido se da vuelta con facilidad:** con sacudidas medias, ya 6 de 20 × ruido lo dan vuelta en la
  mitad de las corridas; 159 de 312 corridas eligen el sentido al revés.
- **Si las sacudidas son del tamaño de las contracciones o más chicas (10–20 × ruido), el resultado es
  siempre seguro:** o sale bien, o sale NO REPORTABLE. Ningún error sin aviso.
- **Si las sacudidas son más grandes que las contracciones (40 contra 15 × ruido), hay 35 errores sin
  aviso:** el sentido sale al revés y el programa cuenta **las sacudidas** como contracciones (6, 12, 24 o
  48), con conteo reportable, y ninguna contracción real. 34 de los 35 son con contracciones de 15 ×
  ruido; 1 con 25.

**B. Serie real** (7 reportables, 14 corridas por fila):

| sacudidas | sentido bien | NO REPORTABLE | error sin aviso |
|---|---|---|---|
| 10 × ruido (6–48) | 2–8 de 14 | 7–13 | 1 (491) |
| 20 × ruido (6–48) | 0–6 de 14 | 12–14 | 2 (Video_prueba) |
| 40 × ruido (6–48) | 0–2 de 14 | 10–13 | **11** (491 y 476) |

- Igual que en los sintéticos: el sentido se da vuelta en 134 de 168 corridas, y casi siempre el
  resultado pasa a NO REPORTABLE.
- **Errores sin aviso:**
  - **491 y 476, sacudidas de 40 × ruido** (más grandes que sus contracciones, de 14.6 y 13.7 × ruido la
    más chica): sentido al revés y cuenta las sacudidas (6 a 48) como contracciones. 11 corridas.
  - **Video_prueba con 48 sacudidas de 20 × ruido:** el sentido sigue bien, pero el `k` sube a 12.5–15 y
    cuenta 6 de sus 29 contracciones (las más grandes), reportable. Es el mismo mecanismo que la medición 1
    vio en 063: una población nueva hacia el lado del control sube el umbral. 2 corridas.
  - **491 con 48 sacudidas de 10 × ruido:** 2 eventos, uno real y uno que no. 1 corrida.

**C. La propuesta de aviso no sirve.** No atrapó **ninguno** de los 49 errores sin aviso (A y B), y en los
20 de referencia no daría ninguna alarma. El motivo es de fondo: si las sacudidas son más grandes, del lado
de las contracciones verdaderas el control (que ahora son las sacudidas) nunca da 0, así que ese lado nunca
tiene meseta. Con una sola serie, "sacudidas grandes hacia abajo" y "contracciones grandes hacia abajo" son
lo mismo.

## Conclusión (3 líneas)
1. **El sentido por mayoría de fotogramas se equivoca con facilidad** cuando hay sacudidas hacia el otro
   lado, pero mientras las sacudidas no sean más grandes que las contracciones el método falla del lado
   seguro: NO REPORTABLE.
2. **Con sacudidas más grandes que las contracciones, cuenta las sacudidas, sin aviso** (35 de 312
   sintéticos; 11 de 168 en 491 y 476). Es el mismo límite ya escrito: la meseta no distingue una sacudida
   de una contracción.
3. **No sugiere un cambio medible del método:** el aviso obvio (meseta hacia los dos lados) no atrapa
   ningún caso. Lo que sirve es mirar el video o `motion_check` (sección 13).

## Límites
- Sacudidas sintéticas de dos formas; una sacudida real puede ir a los dos lados (eso lo frena el control
  invertido) o mover todo el gel.
- Las sacudidas se pusieron al azar, no con ritmo. Con el estimulador, la separación por ritmo podría
  notar que los "eventos" no siguen el tren (no se probó: se corrió sin separación).
- Contracciones de 15 y 25 × ruido; con más grandes, hacen falta sacudidas más grandes para el error.
