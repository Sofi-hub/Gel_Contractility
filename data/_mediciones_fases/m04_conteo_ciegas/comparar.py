"""Medicion 4: compara el conteo a mano con el programa, con las reglas fijadas el 2026-12-15 en LEEME.md
(antes de ver el conteo). Solo lee; no toca src/, scripts/ ni processed_data.

    python data/_mediciones_fases/m04_conteo_ciegas/comparar.py [carpeta_con_planillas]
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
for p in (RAIZ, RAIZ / "scripts", RAIZ / "tests"):
    sys.path.insert(0, str(p))
import contraction_report as cr                    # noqa: E402
from referencia import VIDEOS, PROCESADOS          # noqa: E402

warnings.filterwarnings("ignore")
PLANILLAS = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "planillas_sofi"
TOL = 1.5      # s; regla 3 del LEEME
CORRE = 0.5    # VLC muestra el segundo entero ya transcurrido: t + 0.5


def emparejar(h, p, tol):
    """Uno a uno, de menor a mayor distancia."""
    pares = sorted((abs(a - b), i, j) for i, a in enumerate(h) for j, b in enumerate(p))
    uh, up, out = set(), set(), []
    for d, i, j in pares:
        if d <= tol and i not in uh and j not in up:
            uh.add(i); up.add(j); out.append((i, j))
    return out


def main():
    clave = json.loads((AQUI / "clave_NO_ABRIR.json").read_text(encoding="utf-8"))["videos"]
    por_archivo = {Path(v[0]).name: (c, v[2]) for c, v in VIDEOS.items()}
    filas, detalle = [], []
    for letra, archivo in clave.items():
        carpeta, frec = por_archivo[archivo]
        h = pd.read_csv(PLANILLAS / f"planilla_{letra}.csv", sep=None, engine="python")
        h = h[pd.to_numeric(h["tiempo_s"], errors="coerce").notna()].copy()
        for c in ("tipo", "seguridad", "hacia_donde"):
            h[c] = h[c].astype(str).str.strip().str.lower()
        h["t"] = h["tiempo_s"].astype(float) + CORRE
        df = pd.read_excel(next((PROCESADOS / carpeta).glob("serie_temporal_*.xlsx")), sheet_name="diagnostics")
        a = cr.analizar(df, "center_px", None, None, None, 1.5, frecuencia_estimulo=frec)
        ev = a["_cinetica"]
        ini = ev["onset_s"].fillna(ev["tiempo_s"]).to_numpy(float)
        rep = bool(a["conteo_reportable"])
        con = h[h.tipo == "contraccion"]
        for version, hh in (("seguras", con[con.seguridad == "segura"]), ("seguras+dudosas", con)):
            m = emparejar(hh.t.to_numpy(), ini, TOL)
            fila = {"letra": letra, "video": carpeta, "version": version, "reportable": rep,
                    "humano": len(hh), "programa": len(ini), "coinciden": len(m),
                    "solo_humano": len(hh) - len(m), "solo_programa": len(ini) - len(m)}
            for tol in (1.0, 2.5):
                fila[f"coinciden_{tol}s"] = len(emparejar(hh.t.to_numpy(), ini, tol))
            d = [ini[j] - hh.t.to_numpy()[i] for i, j in m]
            fila["dif_mediana_s"] = round(float(np.median(d)), 2) if d else None
            fila["dif_max_abs_s"] = round(float(np.max(np.abs(d))), 2) if d else None
            filas.append(fila)
        sac = h[h.tipo == "sacudida"]
        ms = emparejar(sac.t.to_numpy(), ini, TOL)
        detalle.append({"letra": letra, "video": carpeta, "k": a["k_usado"], "ruido_px": a["ruido_canal_px"],
                        "signo_programa": a["signo"], "dur_s": round(float(df.time_s.iloc[-1]), 1),
                        "hacia_donde_humano": ",".join(sorted(set(con.hacia_donde))),
                        "sacudidas": len(sac), "sacudidas_contadas_por_programa": len(ms),
                        "inicios_programa": " ".join(f"{x:.2f}" for x in ini),
                        "amplitudes_px": " ".join(f"{x:.2f}" for x in ev["amplitud_px"]),
                        "amplitud_pct": round(float(ev["amplitud_relativa_pct"].median()), 2) if len(ev) else None})
    pd.DataFrame(filas).to_csv(AQUI / "comparacion.csv", index=False)
    pd.DataFrame(detalle).to_csv(AQUI / "comparacion_detalle.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 200)
    print(pd.DataFrame(filas).to_string(index=False))
    for d in detalle:
        print("\n", d)


if __name__ == "__main__":
    main()
