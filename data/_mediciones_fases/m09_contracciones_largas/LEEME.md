# Medición 9: contracciones largas, de más de 2 s (2026-12-16)

Pregunta (`docs/pendientes.md`, medición 9; documento técnico 6.5): la prueba sintética de la deriva (E5)
llegó a contracciones de 2 s, y la ventana provisoria de 10 s con que se mide la duración ya empieza a
comerse eventos de ~3 s. Con contracciones de 3, 4 y 6 s, ¿se detectan y se cuentan bien?

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió
- **`correr.py`** (~1 min): series sintéticas a 30 fps, ruido normal de 0.05 px, 6 contracciones
  separadas max(10 s, 3 × duración + 6 s).
  - Duración total: 0.5 y 1 s (referencia), 2, 3, 4 y 6 s.
  - Dos formas: **meseta** (sube en ~0.15 s, se queda, baja en ~0.15 s; como `tests/test_deriva.py`) y
    **lenta** (sube en el 30 % de la duración y baja en el 70 %).
  - Amplitud 10, 15, 25 y 40 × ruido; con y sin deriva lenta (seno de 60 s y 10 × ruido); 3 semillas.
    288 corridas.
  - Detección `contraction_report.analizar` entera y automática, sin la separación por ritmo. Una
    contracción cuenta como detectada si hay un pico dentro de ella (± 0.3 s).
- **`propuesta_escalera.py`** (~1 min): **propuesta medida, no implementada.** La misma prueba de 3–6 s con
  la escalera de ventanas alargada (2, 3, 4, 6, **9, 12, 18 s**; cambiada en memoria, solo en ese proceso),
  más 10 series de solo ruido de 150 s y los 20 videos de referencia.
- Archivos: `corridas.csv`, `propuesta_escalera.csv`, `salida.txt`, `salida_propuesta.txt`.

## Resultados

**Conteo correcto y reportable**, de 6 corridas por casilla (3 semillas × con y sin deriva):

| duración | forma | 10 × ruido | 15 × | 25 × | 40 × | ventana elegida (mediana) |
|---|---|---|---|---|---|---|
| 0.5–2 s | las dos | 6 | 6 | 6 | 6 | 2–6.7 s |
| 3 s | lenta | 6 | 6 | 6 | 6 | 5.3–7.9 s |
| 3 s | meseta | **0** | **3** | 6 | 6 | 9.5–9.6 s (25–40 ×) |
| 4 s | lenta | 5 | 6 | 6 | 6 | 5.9–10.3 s |
| 4 s | meseta | **0** | **3** | 6 | 6 | 12.4–12.6 s (25–40 ×) |
| 6 s | lenta | **0** | 5 | 6 | 6 | 11.6–12.9 s (25–40 ×) |
| 6 s | meseta | **0** | **0** | **0** | **0** | 2 s ("mínimo", con aviso) |

- **Ningún error sin aviso en las 288 corridas:** cuando no cuenta bien, el resultado sale **NO
  REPORTABLE** (nunca un conteo de más, de menos ni dos picos por contracción).
- **De 3 y 4 s se cuentan bien desde 25 × ruido** (la regla mide la duración, ~3.1 y ~4.1 s, y elige
  9.5 y 12.5 s de ventana). Con 10–15 × ruido, las de forma meseta no llegan a "claras" y la escalera, que
  termina en 6 s, no alcanza: NO REPORTABLE.
- **De 6 s con meseta no se cuentan nunca**, ni a 40 × ruido: la ventana provisoria de 10 s se come la
  meseta, ninguna contracción sale "clara", y ninguna ventana de la escalera da un conteo estable. Queda en
  2 s con el aviso de ventana "mínimo". (Con 27 s de ventana sí se cuentan; no se investigó más.)
- **La deriva lenta casi no cambia nada** (de 3–6 s: 51 bien sin deriva, 43 con deriva, de 72 cada una).
- **Amplitud** (en los conteos correctos): forma meseta 0.99–1.14 × la real (mediana 1.02–1.13) (el máximo de una meseta con
  ruido queda algo arriba; igual a 2 s); forma lenta 0.94–0.97 (mediana) desde 25 × ruido, pero **mediana 0.60–0.79 (mínimo 0.56) con
  15 × ruido y 4–6 s** (la ventana, que en esos casos sale de la escalera, se come parte de la bajada).

**Propuesta: escalera hasta 18 s** (contracciones de 3–6 s, `propuesta_escalera.csv`):

| caso | vigente (2–6 s) | escalera 2–18 s |
|---|---|---|
| 3 s meseta, 10 × / 15 × ruido | 0 / 3 de 6 | **6 / 6** |
| 4 s meseta, 10 × / 15 × | 0 / 3 | **3 / 6** |
| 4 s lenta, 10 × | 5 | **6** |
| 6 s lenta, 10 × / 15 × | 0 / 5 | **4 / 6** |
| 6 s meseta, cualquier amplitud | 0 | 0 |
| conteos reportables equivocados (144 corridas) | 0 | 0 |
| solo ruido (10 series de 150 s): conteos reportables | 0 | 0 |
| 20 videos de referencia | — | **idénticos** (conteo, reportable y ventana) |

## Conclusión (3 líneas)
1. **Las contracciones largas no producen conteos falsos:** en 288 corridas, cuando el método no puede
   contarlas sale NO REPORTABLE. Las de 3–4 s se cuentan bien desde 25 × ruido.
2. **Pero se pierden (con aviso) las débiles de 3–6 s y todas las de meseta de 6 s,** y en las lentas y
   débiles la amplitud sale hasta ~40 % baja.
3. **Sugiere un cambio posible, no urgente:** alargar la escalera hasta 18 s recupera la mayoría de las
   débiles de 3–6 s sin cambiar ningún video de referencia ni dar falsos en solo ruido. En los videos actuales
   las contracciones duran ≤ ~1 s (491) y ~1.2 s (Zelie), así que hoy no cambia ningún número. **Queda para que decida Franco.**

## Límites
- Solo dos formas sintéticas, ruido normal y una deriva suave; los videos reales tienen ruido con picos y
  vibraciones.
- Las de meseta de 6 s no se cuentan ni con la escalera hasta 18 s; con 27 s sí, pero no se probó qué pasa
  con una ventana así en los videos reales.
- La propuesta se midió sobre 144 corridas sintéticas, 10 de ruido y los 20 de referencia; antes de
  aplicarla habría que correr también los de Zelie y la regresión completa.
