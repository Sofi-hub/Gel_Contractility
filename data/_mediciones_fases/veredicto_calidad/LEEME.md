# Veredicto de calidad: qué diría en los 20 videos (2026-12-13, solo medición)

Pregunta: si el programa dijera **"no medible / con reserva / sin reservas"** según respuesta / ruido
(< 10, 10–15, ≥ 15; decidido en `docs/requisitos-de-uso.md` §D), ¿qué diría en cada video ya procesado y
dónde choca con el conteo vigente? **No se tocó el programa.**

Respuesta / ruido = `amplitud_traslacion_px` (mediana de todos los eventos) / `ruido_canal_px`, de la hoja
resumen de cada `contracciones_<video>.xlsx` (los mismos que ya calcula `contraction_report.py`).
Script: `veredicto.py` → `veredicto.csv` (lee `../requisitos_uso/amplitud_sobre_ruido.csv`).
Zelie no entra: no tiene Excel por bordes con eventos (ejemplo de lo que no cumple, `zelie_17/LEEME.md` §9).

| video | eventos | conteo vigente | resp./ruido | veredicto | ¿choca? |
|---|---|---|---|---|---|
| 40V_2 | 1 | NO REPORTABLE | 9.0 | no medible | coincide |
| **40V_3** | 6 | **reportable** | **9.4** | **no medible** | **choca** |
| 341 | 22 | NO REPORTABLE | 9.7 | no medible | coincide |
| 613 | 24 | NO REPORTABLE (vibración) | 11.0 | con reserva | gana NO REPORTABLE |
| **476** | 6 | reportable | **14.7** | **con reserva** | nuevo aviso |
| **491** (línea base) | 2 | reportable | **14.9** | **con reserva** | nuevo aviso |
| 10V_3 | 8 | NO REPORTABLE (sacudida) | 15.2 | sin reservas | gana NO REPORTABLE |
| 10V_1, 466, prueba, 20V_3, 40V_1, 268, 583, 063 | 5–29 | reportable | 20–66 | sin reservas | coinciden |
| 10V_2, 20V_1, 20V_2, 068, 304 | 0 | NO REPORTABLE | — | sin veredicto (no hay eventos) | — |

Qué sale:
1. **Ningún conteo cambia**: el veredicto es una línea más, no toca la detección. Línea base intacta.
2. **Un choque: 40V_3** (9.4): conteo reportable que pasa raspando (ya se sabía: en 4K deja de pasar), y
   el veredicto diría "no medible".
3. **476 y 491 caen en "con reserva"** (14.7 y 14.9): en `requisitos-de-uso.md` figuraban redondeados como 15.
4. **613 y 10V_3**: el veredicto por tamaño es mejor que el conteo; si se muestran los dos, manda el más
   restrictivo (NO REPORTABLE).

## Segunda medición: con la amplitud que se informa (2026-12-13, decisión de Franco)

El code review hizo notar que la tabla de arriba usa la amplitud de **todos** los eventos, mientras que el
informe muestra la del **grupo principal** (`amplitud_px`: las estimuladas si hay tren). Franco eligió usar la
que se informa. Script `veredicto_informada.py` → `veredicto_informada.csv`.

**Ningún veredicto cambia en los 20 videos.** El único cociente que se mueve mucho es el de Video_prueba
(24.5 → 79.7: sus estimuladas son mucho más grandes que las espontáneas); 10V_3 15.2 → 15.6 y 063 65.8 → 65.9.
Implementado así: el veredicto usa `amplitud_px` (y la de todos los eventos si esa no existe).
