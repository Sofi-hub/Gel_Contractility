# Medición 8: MuscleMotion pico a pico con la versión vigente (2026-12-26)

Pregunta (`docs/pendientes.md`, medición 8; documento técnico 2.3): la comparación pico a pico con MuscleMotion
era de septiembre, con otra versión de este método y sin corregir bien el tiempo. ¿Qué da hoy?

Solo medición: no se tocó `src/` ni `scripts/` ni ningún número informado. No se volvió a correr MuscleMotion.
**MuscleMotion no es la verdad de referencia**: coincidir con él no prueba que una contracción sea correcta.

## Qué videos se pueden comparar
- **Seis:** 063, 268, 466, 583, 491 y 476 (31 contracciones vigentes).
- **Sin salidas de MuscleMotion:** Video_prueba y 341.
- **613 y 068:** hay salidas (44 y 106 picos), pero este método dice NO REPORTABLE: no hay contracciones que emparejar.
- **304:** no se puede. La salida es de un archivo de 581 fotogramas ("1HZ") y nuestro video tiene 2233: no es el
  mismo archivo.

## Cómo se midió (`correr.py`, < 1 min)
- **Los picos de MuscleMotion** salen de su `Log_file.txt` ("Peaks detected at points (frames)"). Se comprobó en los
  9 videos que el valor de `contraction.txt` en ese fotograma es el pico de `Overview-results.txt`.
- **Las contracciones nuestras** son las vigentes; instante = pico.
- **Corrección del tiempo.** MuscleMotion escribe `fotograma / 30`. Hay dos errores: ImageJ no importó todos los
  fotogramas (faltan de 12 a 84) y el video no va a 30 fps parejos. Se corrige en dos pasos: fotograma del video =
  fotograma de MuscleMotion × (fotogramas del video / fotogramas importados), y después la marca de tiempo real de
  ese fotograma. No usa las contracciones: solo cuenta fotogramas y supone que faltan de forma pareja.
- **Emparejamiento.** Para que no dependa de esa suposición, se usa solo lo seguro: el desfase en fotogramas está
  entre 0 y los que faltan, y no puede bajar (±8 fotogramas, 0.27 s, por dónde cae el máximo). Uno a uno. El
  **tamaño del pico no interviene**.
- **Azar:** el mismo emparejamiento con nuestras contracciones corridas en el tiempo, 300 veces.
- Se intentó recuperar el fotograma exacto recalculando la señal de MuscleMotion desde el video: no se logró
  reproducirla (correlación entre diferencias de fotogramas ≤ 0.14 en 063) y se descartó.
- Archivos: `resumen.csv`, `picos.csv` (cada pico, con su origen), `salida.txt`.

## Resultados

| video | este método | picos MuscleMotion | coinciden | solo MuscleMotion | solo este método | por azar coincidirían | p |
|---|---|---|---|---|---|---|---|
| 063 | 6 | 35 | **6** | 29 | 0 | 2.4 | 0.003 |
| 268 | 6 | 19 | **6** | 13 | 0 | 1.5 | 0.003 |
| 466 | 5 | 6 | **5** | 1 | 0 | 1.0 | 0.003 |
| 583 | 6 | 7 | **6** | 1 | 0 | 0.7 | 0.003 |
| 491 | 2 | 47 | **2** | 45 | 0 | 1.3 | 0.40 |
| 476 | 6 | 90 | **6** | 84 | 0 | 5.5 | 0.53 |
| **total** | **31** | **204** | **31** | **173** | **0** | | |

El conteo de coincidencias es el mismo con ±4 y ±15 fotogramas. **En 491 y 476, coincidir en el tiempo no dice nada:**
MuscleMotion marca tantos picos que por azar pasa casi igual. Ahí lo que informa es el tamaño:

**En los 6 videos, nuestras contracciones son exactamente los picos más grandes de MuscleMotion.**

| video | tamaño MuscleMotion del pico más chico que coincide | el más grande de los que solo ve MuscleMotion |
|---|---|---|
| 063 | 50.4 | 17.5 |
| 268 | 104.3 | 12.8 |
| 466 | 510.8 | 87.3 |
| 583 | 328.3 | 92.3 |
| 491 | 38.3 | 20.9 |
| 476 | 46.2 | 41.8 |

- **063:** coinciden las 6, también la de 0.31 s: es su sexto pico más grande de 35. Los otros 29 son de 17.5 o menos
  (mediana 3.1), contra 261–438 de las cinco estimuladas.
- **491:** las 2 son su primer y segundo pico más grandes de 47.
- **583:** el pico que solo ve MuscleMotion está a los 71–72 s, en la ráfaga de vibración del final.
- **476:** la separación es chica (46.2 contra 41.8): acá el tamaño de MuscleMotion casi no distingue.
- **El tiempo de MuscleMotion:** sin corregir se equivoca hasta 4.4 s (466; el error crece de 0.7 a 4.4 s). Corregido,
  la diferencia con nuestro pico es ≤ 0.08 s en 063, 268, 466 y 476, ≤ 0.17 s en 583 y ≤ 0.33 s en 491 (contracciones
  de ~1 s con cima plana).

**Corrección a lo que estaba escrito.** En septiembre: "5 de 6 aparecen entre sus picos" en 063 y 268, y desfase de
0.57 a 2.20 s en 466. Hoy son 6 de 6, y 0.7 a 4.4 s contra las marcas de tiempo reales. Y "19 y 20 avisos" en 063 y 491
son líneas de aviso: los **picos** con aviso son 17 de 35 y 17 de 47.

## Conclusión (3 líneas)
1. **Las 31 contracciones de los 6 videos comparables están en MuscleMotion, y son sus picos más grandes.** Ninguna es
   solo nuestra. Incluye las 8 de 063 y 491 que la persona no vio (medición 4).
2. MuscleMotion marca además 173 picos, más chicos. Esta medición no prueba qué son.
3. **No sugiere cambiar el método.** Ningún número informado cambia.

## Límites
- Los dos métodos miran el mismo video. Si se moviera toda la imagen, los dos lo verían: de eso se ocupa la medición 16.
- La comparación por tamaño se pensó **después** de ver los datos; no estaba fijada antes.
- Los picos de más no son "falsos" por definición. Solo se sabe que son más chicos y que este método no los informa.
- Una sola corrida de MuscleMotion por video, con los parámetros que usó el equipo.
