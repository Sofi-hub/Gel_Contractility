"""MEDICION (solo LEE los Excel vigentes): ¿cuántas veces el ruido mide la respuesta
en cada video ya procesado, y cuáles dan conteo reportable? Sirve para fijar el
umbral "no medible" de los requisitos de uso (docs/requisitos-de-uso.md).

amp/ruido = amplitud_traslacion_px (mediana de todos los eventos) / ruido_canal_px,
de la hoja resumen de contracciones_<video>.xlsx. Los de Zelie no entran (no miden el gel).

    python data/_mediciones_fases/requisitos_uso/amplitud_sobre_ruido.py
"""
import glob
import os
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
filas = []
for c in sorted(glob.glob(str(RAIZ / "data/processed_data/*/contracciones_*.xlsx"))):
    car = os.path.basename(os.path.dirname(c))
    if car.startswith(("Zelie", "_")):
        continue
    x = pd.ExcelFile(c)
    r = x.parse([s for s in x.sheet_names if s.startswith("resumen")][0]).iloc[0]
    filas.append({"carpeta": car, "eventos": r.get("n_eventos"), "reportable": r.get("conteo_reportable"),
                  "ruido_px": round(float(r.get("ruido_canal_px")), 3),
                  "amplitud_px": r.get("amplitud_traslacion_px"),
                  "motivo": r.get("motivo_no_reportable")})
t = pd.DataFrame(filas)
t["amp_sobre_ruido"] = (t.amplitud_px / t.ruido_px).round(1)
t = t.sort_values("amp_sobre_ruido", na_position="last")
t.to_csv(Path(__file__).parent / "amplitud_sobre_ruido.csv", index=False)
print(t.to_string(index=False))
