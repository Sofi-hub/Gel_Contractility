# Medición 12: grado del polinomio del borde (1, 2 y 3) en los 11 videos por bordes (2026-12-16)

Pregunta (`docs/pendientes.md`, medición 12; documento técnico 5.2 y 5.4): el grado 2 del ajuste RANSAC
se eligió contra la recta en septiembre, **solo en Video_063**; el grado 3 nunca se probó en videos
reales. ¿Cambian el error de modelo, el ruido y los conteos con grado 1, 2 y 3 en los 11?

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió (`correr.py`, ~36 min)
- Los 11 videos por bordes de `tests/referencia.py` se volvieron a procesar **desde el video** con
  `main.py --ransac-degree 1` y `--ransac-degree 3` (opción de consola que ya existía), con los mismos
  argumentos que la referencia. Las series nuevas quedaron fuera del repositorio.
- Grado 2 = la serie vigente de `data/processed_data/`.
- Sobre cada serie se corrió la "huella" de la regresión (reporte entero, con la frecuencia de
  referencia) y se leyeron del Excel el error de modelo, el residuo medio y la fracción de columnas
  descartadas.
- Archivos: `corridas.csv` (una fila por video y grado), `salida.txt`.

## Resultados

**Conteos** (los 7 reportables; los 4 NO REPORTABLES siguen NO REPORTABLES con los tres grados):

| video | grado 1 | grado 2 (vigente) | grado 3 |
|---|---|---|---|
| Video_prueba | 29 | 29 | 29 |
| 063 | 6 | 6 | **1, NO REPORTABLE** |
| 268 | 6 | 6 | 6 |
| 466 | 5 | 5 | 5 |
| 583 | 6 | 6 | 6 |
| 491 | 2 (veredicto "con reserva") | 2 | **2, NO REPORTABLE** |
| 476 | 6 | 6 | 6 ("con reserva") |

Con el mismo conteo, los instantes coinciden a ≤ 0.1 s (salvo 491: 0.43 s en una de sus dos
contracciones largas) y las estimuladas son las mismas.

**Amplitud** (mediana de la traslación, contra el grado 2): grado 1 de −5.3 % (268) a **+9.7 % (583)**;
grado 3 de −6.3 % (268) a +4.3 % (Video_prueba).

**Error de modelo** (el peor borde, en % del grosor): grado 1 es el más alto en los 11 (583: 1.66 %
contra 0.70 %; Video_prueba: 1.01 % contra 0.38 %); grado 3 es apenas menor que grado 2 (en promedio
−0.03 puntos). El **residuo medio** con grado 1 se multiplica por ~4 en Video_prueba y 583 (la recta no
sigue la curvatura del borde), y la recta descarta menos columnas en 10 de 11 (con un umbral adaptativo más ancho, las raras ya no se distinguen).

**Ruido** de la serie: grado 3 lo sube en 063 (+27 %), 268 (×1.8) y 491 (+40 %); en 063 y 491 eso alcanza
para perder la meseta. Grado 1 lo baja algo en 268 y Video_prueba, lo sube en 491 (+56 %).

## Conclusión (3 líneas)
1. **El grado 2 queda confirmado en los 11:** es el único que da los 7 conteos reportables "sin reservas".
2. **El grado 3 no mejora nada que se vea** (error de modelo casi igual) y **pierde 063 y 491** (salen NO
   REPORTABLE): lo más probable es que la curva extra siga ruido (no se diagnosticó). El grado 1 da los mismos conteos pero cambia amplitudes hasta 10 %.
3. **No sugiere cambiar el método.**

## Límites
- La única medida de "correcto" es el conteo y el error de modelo; no hay un borde verdadero conocido en
  los videos reales (la exactitud absoluta está en la medición 3, solo con grado 2).
- Por qué grado 3 sube el ruido en 268 no se diagnosticó columna por columna.
- Mismo umbral adaptativo (3 × MAD, piso 0.4 px) para los tres grados; no se variaron juntos.
