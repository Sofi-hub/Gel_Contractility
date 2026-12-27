# E10 y E11: ¿hace falta arreglarlos? (2026-12-27)

Riesgos E10 y E11 de `docs/revision-general-2026-11.md`. Solo medición (`medir.py`); el programa no cambió.

**E10: zona manual de menos de 40 px, columnas repetidas.** Primeros 700 fotogramas, 40 columnas con repetidas (hoy)
contra solo las distintas:

| video, ancho | columnas distintas | ruido (px) | mayor desvío (px) | diferencia máxima en un fotograma |
|---|---|---|---|---|
| 268, 30 px | 30 | 0.0026 -> 0.0022 | 1.682 -> 1.680 | 0.061 |
| 268, 20 px | 20 | 0.0027 -> 0.0026 | 1.628 -> 1.629 | 0.081 |
| 583, 30 px | 30 | 0.0140 -> 0.0136 | 3.147 -> 3.129 | 0.254 |

El mayor desvío cambia menos de 1 %. El ruido de acá es una estimación entre fotogramas seguidos, no el del reporte. Ningún
resultado guardado usa una zona tan angosta (la menor mide 150 px), y el programa ya avisa.

**E11: bordes pegados al límite cuando la ventana se recorta contra el borde de la imagen.** % de fotogramas (primeros
200) con algún borde en el límite, contando como hoy y corregido:

| video | guía (filas, de 1080) | ±15 hoy / corregido | ±30 hoy / corregido |
|---|---|---|---|
| 268 | 283-566 | 0 / 0 | 0 / 0 |
| Zelie 001 | 628-1079 | 34 / 34 | 24 / 24 |
| Zelie 008 | 0-1079 | 70 / 70 | 0 / 0 |
| Zelie 012 | 626-1079 | 30 / 30 | 0 / 0 |
| Zelie 017 | 570-1079 | 40 / 40 | 12 / 12 |

Igual en los cinco, aun con la guía contra el borde de la imagen. El caso existe (sintético en `tests/test_bordes.py`), pero
no apareció en estos videos.

**Decisión (Franco, 2026-12-27):** los dos quedan como están. Volver si llega un gel encuadrado contra el borde de la imagen o hay que medir a mano
una zona de menos de 40 px. **Límite:** pocos videos y solo el comienzo de cada uno.
