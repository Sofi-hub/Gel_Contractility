# Respuesta a cada tren en 491 y 341, y curva amplitud-frecuencia (2026-12-14)

Es solo una medición: no cambia el pipeline ni ningún número informado. El script es `medir_respuesta.py`,
que lee los `serie_temporal_*.xlsx` y `contracciones_*.xlsx` vigentes, ya con el borde arreglado el 14-12.
Salidas: `tabla_respuesta.csv`, `respuesta_491.png`, `respuesta_341.png`, `curva_491.png`, `curva_341.png`
y `salida.txt`.

Los inicios de cada tren salen de `../trenes_frecuencia/tabla_trenes.csv` y no se vuelven a buscar. Un tren
con p > 0.05 queda como "no ubicado" y no se mide (es el de 10 Hz en 341).

## Método (criterios fijados antes de mirar)
- **Señal:** `center_px` × signo del reporte, sin deriva (mediana móvil de `src/estadistica.py`). Ventana
  W = max(la del reporte, 3 × 1.5 s) = 4.5 s, porque la respuesta a un tren de 1 s puede durar ~1.5 s.
  Todo se repite con 0.75, 1 y 1.5 × W. Eje: PTS. Los NaN quedan NaN.
- **Ruido, k y signo:** los del reporte vigente. Umbral = k·ruido.
- **Por tren** (ventana de respuesta [t0, t0 + 1.5 s); nivel previo = mediana de los 2 s anteriores):
  - amplitud máxima y media, en px y en % del grosor en reposo (mediana de `thickness_px` en 0–10 s);
  - contracciones = picos con altura y prominencia ≥ k·ruido (`buscar_picos`), sin separación mínima.
    Se buscan con 1 s de margen a cada lado, porque un pico en el borde de la ventana no se detecta;
  - respuesta: **no responde** si el máximo < k·ruido; **fusiona** si la señal se mantiene > 50 % del
    máximo durante ≥ 70 % del tren; **sigue** si hay ≥ 0.8 × pulsos y entre picos baja a < 50 %;
    **parcial** en otro caso. A 36 Hz (más que fps/2) no se puede ver si "sigue": solo fusiona o no;
  - actividad antes y después (mediana de la MAD en ventanas de 1 s, 10 s a cada lado), relativa al basal.
- **Controles:** (a) la misma medida en 40 ventanas del basal; (b) la señal invertida en la ventana del tren.

## Tabla

| video | tren | inicio s | contracciones | amplitud máx. | amp. media | × ruido | respuesta | invertida | basal pasa | act. antes / después |
|---|---|---|---|---|---|---|---|---|---|---|
| 491 | 36 Hz | 12.48 | 1 (13.01 s) | 0.98 px = 0.38 % | 0.85 px = 0.33 % | 14.7 | **fusiona** (97 % del tren arriba) | 0.50 px, no | 0 % | 0.82 / 1.01 |
| 491 | 36 Hz | 33.46 | 1 (33.96 s) | 1.13 px = 0.44 % | 0.97 px = 0.38 % | 16.9 | **fusiona** (100 %) | 0.48 px, no | 0 % | 1.10 / 1.01 |
| 341 | 5 Hz | 11.52 | 0 | 0.85 px = 0.34 % | 0.40 px = 0.16 % | 8.3 | **no responde** (bajo el umbral, 0.88 px) | 0.57 px, no | **88 %** | 0.89 / **0.08** |
| 341 | 10 Hz | — | — | — | — | — | **tren no ubicado** (p = 0.12) | — | — | — |

Umbral: 491 = 10.36 × 0.066 = 0.69 px; 341 = 8.56 × 0.103 = 0.88 px. El k de 341 sale de un conteo NO
REPORTABLE (sin meseta). Con 0.75, 1 y 1.5 × W, las cuatro clasificaciones no cambian y las amplitudes se
mueven ≤ 10 % (ver CSV).

## Lectura (simple)
1. **491: los dos trenes de 36 Hz dan una contracción sostenida (tétanos fusionado) de ~1 s**, de 0.38 y
   0.44 % del grosor (1.0 y 1.1 px), 15–17 veces el ruido. Los picos (13.01 y 33.96 s) son exactamente los
   2 eventos vigentes del reporte. Los controles están limpios: la señal invertida no pasa el umbral y
   ninguna ventana del basal lo pasa. Antes y después del tren la actividad es igual a la del basal.
   **Observación:** al terminar cada tren la franja baja ~0.45 px (~7 × ruido) por debajo del reposo
   durante ~0.5 s y después vuelve. Se ve en la figura; no se interpreta (pregunta 14).
2. **341, 5 Hz: no se puede decir si responde.** En la figura se ven ~5 oscilaciones dentro del tren, pero
   no superan el umbral, y el basal de 341 ya es igual de activo: el 88 % de las ventanas del basal pasa el
   umbral. Una respuesta a 5 Hz no se distingue de la actividad espontánea. Lo que sí es claro: **después
   del tren la actividad cae al 8 % del basal** (el tramo quieto de ~14 a ~32 s).
3. **341, 10 Hz: no ubicado.** A los ~33 s vuelve la actividad con un escalón y oscilaciones regulares
   hasta ~54 s (~21 s, no un tren de 1 s). No se sabe si eso es el tren de 10 Hz o algo espontáneo.
4. **Curva amplitud-frecuencia: todavía no es una curva.** 491 tiene un solo punto (36 Hz, dos veces) y 341
   tiene un punto bajo el umbral y uno no ubicado. Las figuras `curva_*.png` muestran lo que hay. Para una
   curva hacen falta los tiempos del estimulador o un video con varios trenes ubicables (pregunta 13).

## Preguntas para el equipo (biología o laboratorio; no se suponen)
Están anotadas como 13 y 14 en `docs/preguntas-reunion-equipo.md`.

## Decisión (Franco, 2026-12-14)
Cerrado. No se suma al reporte: con un solo video que responde claro (491) no vale la pena. La curva
amplitud-frecuencia de 341 y 304 no se puede armar sin los tiempos del estimulador. Las preguntas 13 y 14
quedan anotadas y no se hacen.
