"""Medicion 5 (2026-12-15): contracciones sobre un fotograma perdido.

Pregunta (docs/pendientes.md, medicion 5; documento tecnico 3.3 y 3.5): de las
contracciones que informa el programa en los 20 videos, cuantas tienen el pico,
la subida o la bajada sobre un hueco de la grabacion (fotogramas que la camara
NO grabo)? Hoy el reporte marca los fotogramas SIN MEDIDA (junto_a_hueco), no
los perdidos.

Solo medicion: lee las series vigentes de processed_data y llama a
contraction_report.analizar con los argumentos de tests/referencia.py. No toca
src/ ni scripts/ ni escribe en processed_data.

    python data/_mediciones_fases/m05_contraccion_sobre_hueco/correr.py
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
sys.path.insert(0, str(RAIZ / "tests"))
import contraction_report as cr                     # noqa: E402
from referencia import TODOS, PROCESADOS            # noqa: E402

AQUI = Path(__file__).resolve().parent
FACTOR = 1.5   # hueco = intervalo > 1.5 x la mediana (la misma regla de huecos_grabacion/)


def main():
    filas, resumen = [], []
    for carpeta, (_, _, frec) in TODOS.items():
        serie = next((PROCESADOS / carpeta).glob("serie_temporal_*.xlsx"))
        df = pd.read_excel(serie, sheet_name="diagnostics")
        t = df["time_s"].to_numpy(float)
        dt = np.diff(t)
        med = float(np.median(dt))
        gi = np.flatnonzero(dt > FACTOR * med)          # hueco entre gi y gi+1
        g_ini, g_fin = t[gi], t[gi + 1]
        g_falt = np.round(dt[gi] / med).astype(int) - 1

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            a = cr.analizar(df, "center_px", None, None, None, 1.5,
                            frecuencia_estimulo=frec)
        ev = a["_cinetica"]
        rep = bool(a["conteo_reportable"])
        n_pico = n_sub = n_baj = 0
        esperado = 0.0
        tasa = len(gi) / (t[-1] - t[0])                 # huecos por segundo
        for _, e in ev.iterrows():
            p = int(e["frame_pico"])
            # pico: el fotograma vecino del pico no existe (hueco justo antes o despues)
            en_pico = bool(np.any((gi == p - 1) | (gi == p)))
            on, pk, off = e["onset_s"], e["tiempo_s"], e["offset_s"]
            sub = bool(np.isfinite(on) and np.any((g_fin > on) & (g_ini < pk)))
            baj = bool(np.isfinite(off) and np.any((g_fin > pk) & (g_ini < off)))
            sel = (g_fin > (on if np.isfinite(on) else pk)) & (g_ini < (off if np.isfinite(off) else pk))
            falt = int(g_falt[sel].sum()) if sel.any() else 0
            larg = float(dt[gi][sel].max()) if sel.any() else 0.0
            if np.isfinite(on) and np.isfinite(off):
                esperado += min(1.0, tasa * (off - on + med))
            n_pico += en_pico; n_sub += sub; n_baj += baj
            filas.append({"video": carpeta, "reportable": rep,
                          "grupo": e.get("grupo", ""), "evento": int(e["evento"]),
                          "pico_s": round(float(pk), 3),
                          "onset_s": None if not np.isfinite(on) else round(float(on), 3),
                          "offset_s": None if not np.isfinite(off) else round(float(off), 3),
                          "subida_frames": e["ttp_frames"],
                          "hueco_en_pico": en_pico, "hueco_en_subida": sub,
                          "hueco_en_bajada": baj, "fotogramas_faltantes": falt,
                          "hueco_mayor_s": round(larg, 3),
                          "ttp_medible": bool(e["ttp_medible"]),
                          "junto_a_sin_medida": bool(a["_junto_a_hueco"][int(e["evento"]) - 1])})
        algun = sum(1 for f in filas if f["video"] == carpeta and
                    (f["hueco_en_pico"] or f["hueco_en_subida"] or f["hueco_en_bajada"]))
        resumen.append({"video": carpeta, "reportable": rep, "eventos": len(ev),
                        "huecos": len(gi), "pct_perdido": round(100 * g_falt.sum() / (len(t) + g_falt.sum()), 2),
                        "en_pico": n_pico, "en_subida": n_sub, "en_bajada": n_baj,
                        "alguno": algun, "esperado_por_azar": round(esperado, 1)})
        print(f"{carpeta[:26]:27s} {'rep' if rep else 'NO ':3s} ev {len(ev):3d} | huecos {len(gi):3d} | "
              f"pico {n_pico:2d} subida {n_sub:2d} bajada {n_baj:2d} | alguno {algun:2d} (azar {esperado:4.1f})")

    pd.DataFrame(filas).to_csv(AQUI / "eventos.csv", index=False)
    pd.DataFrame(resumen).to_csv(AQUI / "resumen.csv", index=False)


if __name__ == "__main__":
    main()
