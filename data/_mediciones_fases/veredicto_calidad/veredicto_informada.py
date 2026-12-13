"""MEDICION (solo LEE): veredicto con la amplitud QUE SE INFORMA (amplitud_px: mediana del grupo
principal, las estimuladas si hay tren) contra la de todos los eventos (amplitud_traslacion_px).

    python data/_mediciones_fases/veredicto_calidad/veredicto_informada.py
"""
import glob, os
from pathlib import Path
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
def ver(x, rep):
    if not rep or pd.isna(x): return "—"
    return "no medible" if x < 10 else ("con reserva" if x < 15 else "sin reservas")
filas = []
for c in sorted(glob.glob(str(RAIZ / "data/processed_data/*/contracciones_*.xlsx"))):
    car = os.path.basename(os.path.dirname(c))
    if car.startswith(("Zelie", "_")): continue
    x = pd.ExcelFile(c)
    r = x.parse([s for s in x.sheet_names if s.startswith("resumen")][0]).iloc[0]
    rep = bool(r.get("conteo_reportable")); rn = float(r["ruido_canal_px"])
    f = lambda k: float(r[k]) / rn if k in r and pd.notna(r[k]) else float("nan")
    t, i = f("amplitud_traslacion_px"), f("amplitud_px")
    filas.append({"video": car, "reportable": rep, "grupo": r.get("cinetica_grupo_principal"),
                  "todos": round(t, 1), "v_todos": ver(t, rep),
                  "informada": round(i, 1), "v_informada": ver(i, rep)})
t = pd.DataFrame(filas).sort_values("informada")
t["cambia"] = t.v_todos != t.v_informada
t.to_csv(Path(__file__).parent / "veredicto_informada.csv", index=False)
print(t.to_string(index=False))
