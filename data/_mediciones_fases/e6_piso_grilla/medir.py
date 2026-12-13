"""MEDICION (solo LEE, no toca el programa): paso 8 de la revision 2026-11 (E6).

Que cambiaria en los 11 por bordes + 9 de Andres (series ya procesadas, mismas frecuencias que la
regresion) con:
  A  actual: grilla de k de 3 a 24.4 (23 pasos x1.1), una meseta de 1 evento vale
  B  grilla extendida hasta ~66 (33 pasos), piso 1
  C  grilla actual, piso de 2 eventos (una meseta de 1 evento NO es conteo confiable)
  D  grilla extendida + piso 2
  E  grilla actual, piso 3 (para ver a quien toca: 491 tiene 2)
El piso se aplica marcando como "con falsos" los k cuyo conteo es < piso: equivale a exigir n_ev >= piso
en elegir_k_meseta. Se parchea el modulo en memoria (tambien _contar, el control de la ventana).

    python data/_mediciones_fases/e6_piso_grilla/medir.py
"""
import sys
import warnings
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "tests"))
from referencia import TODOS, PROCESADOS, leer_serie  # noqa: E402
import contraction_report as cr  # noqa: E402

ORIG_ESC, ORIG_ELEGIR = cr.escaneo_estabilidad, cr.elegir_k_meseta
GRILLA_EXT = tuple(round(3.0 * 1.1 ** n, 3) for n in range(33))
VARIANTES = {"A": (cr.K_GRILLA, 1), "B": (GRILLA_EXT, 1), "C": (cr.K_GRILLA, 2),
             "D": (GRILLA_EXT, 2), "E": (cr.K_GRILLA, 3)}


def poner(grilla, piso):
    cr.escaneo_estabilidad = lambda r, fps, ks=grilla, sep_s=None: ORIG_ESC(r, fps, ks, sep_s)

    def elegir(estab, *a, **kw):
        e = estab.copy()
        e.loc[e["eventos"] < piso, "falsos_control"] = 10 ** 6
        return ORIG_ELEGIR(e, *a, **kw)
    cr.elegir_k_meseta = elegir


filas = []
for nombre, (_, _, frec) in TODOS.items():
    serie = next((PROCESADOS / nombre).glob("serie_temporal_*.xlsx"))
    df, _ = leer_serie(serie)
    for var, (grilla, piso) in VARIANTES.items():
        poner(grilla, piso)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = cr.analizar(df, "center_px", None, None, None, 1.5, frecuencia_estimulo=frec)
        rango = r.get("meseta_k_rango")
        filas.append({"video": nombre, "var": var, "eventos": r.get("n_eventos"),
                      "reportable": bool(r.get("conteo_reportable")), "k": r.get("k_usado"),
                      "meseta": None if rango is None else str(rango),
                      "toca_tope": bool(rango) and str(round(max(grilla), 2)).rstrip("0").rstrip(".") in str(rango),
                      "resp_ruido": round(float(r.get("respuesta_sobre_ruido", float("nan"))), 1),
                      "veredicto": r.get("veredicto_calidad")})
cr.escaneo_estabilidad, cr.elegir_k_meseta = ORIG_ESC, ORIG_ELEGIR

t = pd.DataFrame(filas)
t.to_csv(AQUI / "variantes.csv", index=False)
a = t[t["var"] == "A"].set_index("video")
cambios = []
for _, f in t[t["var"] != "A"].iterrows():
    b = a.loc[f.video]
    if (f.eventos, f.reportable, f.veredicto, f.meseta) != (b.eventos, b.reportable, b.veredicto, b.meseta):
        cambios.append({"video": f.video, "var": f["var"],
                        "antes": f"{b.eventos} ev, {'rep' if b.reportable else 'NO REP'}, {b.meseta}, {b.veredicto}",
                        "despues": f"{f.eventos} ev, {'rep' if f.reportable else 'NO REP'}, {f.meseta}, {f.veredicto}"})
c = pd.DataFrame(cambios)
c.to_csv(AQUI / "cambios.csv", index=False)
pd.set_option("display.width", 250)
print(a[["eventos", "reportable", "k", "meseta", "toca_tope", "resp_ruido", "veredicto"]].to_string())
print("\nCAMBIOS contra A:\n" + (c.to_string(index=False) if len(c) else "ninguno"))
