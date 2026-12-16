"""Medicion 10 (pendientes, 2026-12-16): FACTOR de la meseta (1.25) y PASO de la grilla de k (1.1).

Los 20 videos de tests/referencia.py (11 por bordes + 9 de Andres por textura), con su serie
center_px vigente en data/processed_data/. Para cada combinacion de factor y paso se corre la
deteccion ENTERA (contraction_report.analizar: ventana automatica, escaneo de k, meseta,
control de ventana) y se anota conteo, si es reportable, k elegido y meseta.

No toca src/ ni scripts/: reemplaza EN MEMORIA, solo dentro de este proceso,
cr.elegir_k_meseta (otro factor_min) y cr.escaneo_estabilidad (otra grilla ks). analizar y
_contar las llaman por su nombre de modulo, asi que toman la version cambiada.

Tambien guarda, con la regla vigente, TODOS los tramos de conteo constante con 0 falsos (aunque
no lleguen a meseta) y su factor k_hi/k_lo: muestra que casos estan cerca del limite.

Uso:  python data/_mediciones_fases/m10_factor_meseta/correr.py   (~3-5 min)
"""
import functools
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
for p in (RAIZ, RAIZ / "scripts", RAIZ / "tests"):
    sys.path.insert(0, str(p))
import referencia as ref                       # noqa: E402
import contraction_report as cr                # noqa: E402
from src.output_paths import buscar_serie      # noqa: E402

warnings.filterwarnings("ignore")

ELEGIR0 = cr.elegir_k_meseta
ESCANEO0 = cr.escaneo_estabilidad
K_MIN, K_MAX = 3.0, 24.421                     # el rango de la grilla vigente

FACTORES = [1.15, 1.2, 1.25, 1.3, 1.4, 1.5]
PASOS = [1.05, 1.1, 1.15, 1.2]


def grilla(paso, k_max=K_MAX):
    n = int(math.floor(math.log(k_max / K_MIN) / math.log(paso) + 1e-9)) + 1
    return tuple(round(K_MIN * paso ** i, 3) for i in range(n))


def correr(df, factor, ks):
    cr.elegir_k_meseta = functools.partial(ELEGIR0, factor_min=factor)
    cr.escaneo_estabilidad = functools.partial(ESCANEO0, ks=ks)
    try:
        return cr.analizar(df, "center_px", None, None, None, 1.5, separar=False)
    finally:
        cr.elegir_k_meseta, cr.escaneo_estabilidad = ELEGIR0, ESCANEO0


def tramos(estab):
    """Tramos seguidos de umbrales con 0 falsos y el mismo conteo (sin exigir ancho)."""
    e = estab.sort_values("k").reset_index(drop=True)
    out, cur = [], None
    for i, f in e.iterrows():
        if f["falsos_control"] != 0:
            cur = None
            continue
        if cur and cur["eventos"] == f["eventos"] and cur["i1"] == i - 1:
            cur["k_hi"], cur["i1"] = f["k"], i
        else:
            cur = {"eventos": int(f["eventos"]), "k_lo": f["k"], "k_hi": f["k"], "i1": i}
            out.append(cur)
    return [{"eventos": c["eventos"], "k_lo": c["k_lo"], "k_hi": c["k_hi"],
             "factor": c["k_hi"] / c["k_lo"]} for c in out]


def main():
    combos = [(f, p, grilla(p)) for f in FACTORES for p in PASOS]
    combos.append((1.25, 1.1, grilla(1.1, 40.0)))          # extra: grilla hasta 40
    filas, filas_t = [], []
    t0 = time.time()
    for nombre in ref.TODOS:
        df = pd.read_excel(buscar_serie(ref.PROCESADOS / nombre), sheet_name=0)
        for factor, paso, ks in combos:
            a = correr(df, factor, ks)
            filas.append({"video": nombre, "factor": factor, "paso": paso, "k_max": ks[-1],
                          "n_k": len(ks), "eventos": a["n_eventos"],
                          "reportable": a["conteo_reportable"], "k_usado": a["k_usado"],
                          "meseta": a["meseta_k_rango"], "ventana_s": a.get("win_s_usado"),
                          "motivo": a["meseta_motivo"]})
            if factor == 1.25 and paso == 1.1 and ks[-1] < 30:
                for tr in tramos(a["estabilidad"]):
                    filas_t.append({"video": nombre, **tr})
        b = [x for x in filas if x["video"] == nombre]
        print(f"{nombre}: " + " ".join(sorted({f"{x['eventos']}{'' if x['reportable'] else '*'}" for x in b}))
              + f"  ({time.time() - t0:.0f} s)", flush=True)
        pd.DataFrame(filas).to_csv(AQUI / "corridas.csv", index=False)
        pd.DataFrame(filas_t).to_csv(AQUI / "tramos_vigente.csv", index=False)
    print("FIN")


if __name__ == "__main__":
    main()
