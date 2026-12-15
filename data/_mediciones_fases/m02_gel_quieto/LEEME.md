# Medición 2: gel quieto, aproximado. ¿Inventa contracciones? (2026-12-15)

Pregunta (`docs/pendientes.md`, medición 2): sobre tramos reales donde el gel no se contrae, ¿el método
informa contracciones?

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió
- **Tramos:** de la serie `center_px` vigente (2026-12-15), cortados según lo que ya se había medido
  (`trenes_respuesta/`):
  - **341, de 14 a 32 s:** después del tren de 5 Hz, la actividad cae al 8 % de la basal.
  - **491, tres tramos:** 0.5–12.3 s, 15.5–33.3 s y 36.5–61.7 s. Son el antes, el entre y el después de los
    dos trenes de 36 Hz (inicios 12.48 y 33.46 s); se dejan ~3 s después de cada tren, porque la respuesta
    dura ~1.5 s.
  - En total, 4 tramos y 73 s.
- **Dos lecturas por tramo:**
  - **(a) automática:** `contraction_report.analizar` sobre el tramo, como si fuera un video entero. Es lo
    que informaría el programa.
  - **(b) umbral del video completo:** el tramo sin deriva (con la misma ventana que el video entero),
    contra el umbral que de verdad se usó en ese video (k × ruido). Cuenta los candidatos que pasan, y los
    que pasan con la señal invertida.
- **Archivos:** `correr.py` produce `tabla.csv`. Corre en segundos.

## Resultados

| tramo | dur. | (a) conteo automático | (a) ruido local | (b) umbral del video | (b) pasan | (b) invertida | máx. / ruido del video |
|---|---|---|---|---|---|---|---|
| 341, 14–32 s | 18.0 s | 1 candidato, **NO REPORTABLE** (un evento solo no alcanza) | 0.035 px | 0.88 px (k 8.56) | 0 | 0 | 1.5 |
| 491, 0.5–12.3 s | 11.8 s | 0, **NO REPORTABLE** | 0.058 px | 0.69 px (k 10.36) | 0 | 0 | 4.2 |
| 491, 15.5–33.3 s | 17.8 s | 0, **NO REPORTABLE** | 0.073 px | 0.69 px | 0 | 0 | 4.9 |
| 491, 36.5–61.7 s | 25.2 s | 0, **NO REPORTABLE** | 0.051 px | 0.69 px | 0 | 0 | 3.2 |

En 341, el ruido del tramo quieto (0.035 px) es un tercio del ruido del video entero (0.103 px), así que el
umbral automático del tramo es mucho más bajo (8.56 × 0.035 = 0.30 px). Aun así aparece un solo candidato,
y el programa no lo informa: con 1 evento no hay conteo (piso de 2, sección 7.3 del documento técnico).

## Conclusión
1. **En los 4 tramos quietos (73 s), el método no informa ninguna contracción.**
   - **(a)** Siempre da NO REPORTABLE: dice que no puede contar, no que hay cero ni que hay alguna.
   - **(b)** Con el umbral que se usó en cada video, no pasa ningún candidato, ni con la señal derecha ni
     invertida. El punto más alto del ruido llega a 1.5–4.9 veces el ruido, lejos de k = 8.6–10.4.
2. **Lo que esto NO prueba:**
   - **No es un gel sin células.** Son tramos de geles vivos que, según lo medido, no se contraen: 341 a 14–32
     s puede tener actividad mínima (8 % de la basal). Por eso se llama "aproximado".
   - **Son solo 2 videos y 73 s.** No hay cambios de luz, sacudidas ni deriva fuerte en estos tramos, que son
     las fuentes probables de contracciones inventadas (mediciones 6 y 7, y sección 7.6: ruido con cola
     hacia un lado).
   - **Un tramo quieto da NO REPORTABLE, no "0 contracciones".** Para un gel que no late, el programa diría
     "no se puede contar", no "no hay contracciones". Es lo prudente, pero el usuario lo tiene que saber.
3. **Reproducible:** sin azar, mismo resultado siempre. **Correcto:** sí, en el sentido de que estos tramos
   no tienen contracciones informadas y el método no informa ninguna. Sigue haciendo falta el video de
   control real (gel sin células) que el equipo confirmó que graba.

**Propuesta de cambio de método:** ninguna.
