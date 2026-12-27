# Visor en vivo (`en_vivo.py`), 2026-12-27

Pregunta: ¿la medida de `center_px`, calibrada con los primeros 5 s, se parece al resultado oficial y llega
en vivo? No se tocó `src/` ni ningún número informado.

## Cómo se midió
`correr.py <carpeta> <video> [segundos]` pasa los primeros 30 s de cada video por el `Motor` del visor y los
compara con `center_px` del Excel vigente. La pantalla completa se probó en la notebook de Franco con una
ventana que reproduce Video_prueba. **No se probó con Labscope ni en la computadora del laboratorio.**

## Resultados (`salida.txt`)
- **Los 11 por bordes:** correlación 0.89 a 1.00; amplitud en vivo / oficial 0.93 a 1.05.
- **068** necesitó ensanchar la búsqueda de ±15 a ±30 px, como el programa: sin eso daba 0.68 de amplitud.
  El visor lo hace solo si el borde se sale en 3 fotogramas de 2 s; ese primer movimiento sale recortado.
- **Aviso de sacudida.** La correlación de fase sola daba falsas alarmas (avisaba en 8 de 11, con
  corrimientos de hasta 300 px). Ahora se exige que correr la imagen explique ≥ 50 % del cambio del fondo:
  8 videos quedan en ≤ 0.25 y no avisan; 583, 613 y 304 dan 0.97, 0.94 y 0.85 y avisan. En 613 la vibración
  ya estaba documentada; en 583 y 304 no se verificó la causa. El 0.5 se eligió con estos mismos videos.
- **Imagen achicada a la mitad** (medido antes, primeros ~23 s): 466 daba 2.31 veces la amplitud. De ahí el
  aviso si la franja mide menos de 150 px.
- **Velocidad en la notebook** (ventana de 1622 × 956): capturar ~36 ms, medir ~12 ms, en hilos separados:
  ~24 medidas por segundo con una fuente liviana, 12 a 15 con el reproductor de prueba decodificando video en
  la misma máquina. **No llega a 30.** Si se atrasa, saltea fotogramas.
- **`PrintWindow`** (captura aunque esté tapada) tardó ~88 ms y obliga al programa capturado a redibujarse:
  queda como opción, no por defecto, para no molestar a Labscope mientras graba.

## Falta
Probar en el laboratorio: que Labscope se deje capturar y que grabar con el visor abierto no haga perder
fotogramas (comparar los perdidos que informa `main.py` con y sin visor).
