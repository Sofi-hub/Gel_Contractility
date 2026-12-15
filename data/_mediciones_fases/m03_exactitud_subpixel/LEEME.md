# Medición 3: exactitud por debajo de 1 px, en los 11 videos (2026-12-15)

Pregunta (`docs/pendientes.md`, medición 3): la exactitud bajo 1 px solo estaba medida en 063 y 466
(`fase3_magnitud/`, septiembre). ¿Se subestiman las amplitudes de 491 (1.01 px), 063 (1.59 px) y 268
(1.55 px)?

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado.

## Cómo se midió
- **Videos:** los 11 de la regresión por bordes.
- **Fotogramas:** 15 fotogramas **reales** por video, en reposo: a más de 1.5 s de cualquier contracción
  detectada, repartidos a lo largo del video.
- **Desplazamiento:** cada fotograma se corre hacia abajo una distancia conocida, s = 0.1, 0.2, 0.3, 0.5,
  0.7, 1, 1.5, 2 y 3 px. Es una traslación de la imagen entera, con interpolación bicúbica, igual que la
  variante "rigido" de septiembre.
  - Como control, los corrimientos de 1, 2 y 3 px se hacen además moviendo filas enteras, sin interpolar.
    Dan exactamente lo mismo que la versión bicúbica.
- **Medida:** `src.pipeline.process_frame`, con la configuración con que se procesó cada video. La rotación,
  el `half_window` (±15, o ±30 en 068 y 341) y la ROI salen de la hoja `resumen` de su Excel. La ROI se
  recalculó desde el video y coincide con la vigente en los 11. Medido = center_px(s) − center_px(0).
- **Archivos:** `correr.py` produce `videos.csv` y `mediciones.csv` (unos minutos, porque lee los videos);
  `figura.py` produce `exactitud.png`.

## Resultados

### Mediana de 15 fotogramas (px medidos)

| video | 0.2 | 0.5 | 1.0 | 1.5 | 3.0 | amplitud real informada (mediana) |
|---|---|---|---|---|---|---|
| Video_prueba | 0.228 | 0.520 | 1.001 | 1.521 | 3.002 | 2.09 px |
| 063 | 0.224 | 0.495 | 0.989 | 1.496 | 2.993 | 1.59 px |
| 268 | 0.202 | 0.505 | 1.001 | 1.507 | 3.001 | 1.55 px |
| 466 | 0.185 | 0.449 | 0.979 | 1.500 | 3.006 | 4.44 px |
| 583 | 0.237 | 0.505 | 1.002 | 1.504 | 2.988 | 3.06 px |
| 491 | 0.222 | 0.517 | 0.999 | 1.517 | 2.998 | 1.01 px |
| 476 | 0.197 | 0.458 | 0.994 | 1.462 | 2.989 | 1.70 px |
| 613 | 0.197 | 0.520 | 0.998 | 1.519 | 2.990 | (NO REP.) |
| 068 | 0.213 | 0.507 | 1.001 | 1.510 | 3.008 | (NO REP.) |
| 304 | 0.190 | 0.503 | 1.000 | 1.501 | 2.995 | (NO REP.) |
| 341 | 0.207 | 0.487 | 0.997 | 1.487 | 2.997 | (NO REP.) |

### Dispersión entre fotogramas: medido / puesto, del percentil 10 al 90

| video | a 0.5 px | a 1 px | a 1.5 px | a 3 px |
|---|---|---|---|---|
| 466 | 0.48–1.38 | 0.73–1.25 | 0.82–1.13 | 0.93–1.04 |
| 476 | 0.71–1.08 | 0.94–1.01 | 0.90–1.02 | 0.96–1.00 |
| los otros 9 | 0.84–1.14 | 0.95–1.04 | 0.95–1.05 | 0.98–1.01 |

La figura `exactitud.png` muestra la curva entera de cada video.

## Conclusión
1. **491, 063 y 268 no se subestiman** con una traslación conocida.
   - A 1 px: 0.999, 0.989 y 1.001 px. A 1.5 px: 1.517, 1.496 y 1.507 px.
   - Es un error de ~1 %, con una dispersión entre fotogramas de ±5 %.
   - Sus amplitudes reales, de 1.0 a 1.6 px, están en la zona donde el método mide bien.
2. **Desde 1 px, la mediana está a ≤ 2 % en los 11 videos.** A 0.5 px, la mediana está entre 0.45 y 0.52
   px. Los peores son 466 (−10 %) y 476 (−8 %).
3. **466 es el que tiene más dispersión, por fotograma:** a 1 px, entre 0.73 y 1.25. Sus contracciones
   reales son de ~4.4 px, y a 3 px la dispersión es 0.93–1.04.
4. **No se reproduce lo de septiembre en 466** ("0.2 px se miden como ~0.08"). Hoy, la mediana a 0.2 px
   es 0.185. A 0.5 px coincide (0.47 en septiembre, 0.45 hoy). Pueden ser los fotogramas elegidos, la
   interpolación o la versión del código (de septiembre a hoy cambiaron la ROI, el borde cerca del extremo
   de la ventana y el RANSAC). No se investigó cuál; el número de septiembre no se usa más.
5. **Lo que esto NO prueba:**
   - **Es una traslación rígida de la imagen entera.** Una contracción real deforma el gel, y además mueve
     la franja mientras la cámara está expuesta (*motion blur*). Con blur, septiembre midió la posición
     media durante la exposición (~la mitad de la final, en 063 y 466). Eso no se volvió a medir.
   - **Es por fotograma.** La amplitud informada sale de la señal sin deriva, en el pico, así que la
     dispersión de un fotograma solo le llega directamente.
6. **Reproducible:** sin azar, mismos fotogramas y mismo código dan lo mismo. **Correcto:** para una
   traslación rígida, sí, dentro de los márgenes de la tabla. Para la deformación real del gel no está
   probado.

**Propuesta de cambio de método:** ninguna.
