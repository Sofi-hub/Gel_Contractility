"""
Medicion (2026-11-11): IC 95 % de la amplitud de la RESPUESTA FORZADA, sin implementar.

La amplitud forzada es la mediana de la amplitud de TODOS los pulsos del estimulador
(src/forzada.py). Se propone su IC con la MISMA funcion que ya da el IC de la
amplitud de los estimulados (src/cinetica.ic95_mediana: bootstrap de la mediana,
percentiles 2.5-97.5, semilla 0), sobre los mismos pulsos. Solo lee los Excel.

Para comparar el ancho: el IC de la amplitud de los estimulados que ya se informa
en los videos reportables (amplitud_relativa_ic95_pct), en % de su mediana.

Correr: python data/_mediciones_fases/ic_forzada/medir_ic_forzada.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))
import visor                          # noqa: E402
from src.cinetica import ic95_mediana  # noqa: E402

AQUI = Path(__file__).resolve().parent
P = RAIZ / "data" / "processed_data"

filas, ref = [], []
for c in visor.listar_carpetas(P):
    r = visor.leer_resultado_sin_cache(c)
    res = r.res or {}
    if visor.tiene_forzada(r):
        a = r.forzada["amplitud_px"].to_numpy(float)
        hay = str(res.get("forzada_hay_respuesta")).strip().lower() in ("true", "1", "1.0")
        amp = float(res.get("forzada_amplitud_px"))
        f = visor.px_a_pct_forzada(r)
        ic = ic95_mediana(a)
        lo, hi = (float(v) for v in ic.split("-")) if ic else (np.nan, np.nan)
        filas.append(dict(
            video=c.name, hay_respuesta=hay, n_pulsos=len(a),
            n_responden=int(r.forzada["responde"].astype(bool).sum()),
            mediana_hoja_igual_informada=bool(np.isclose(np.nanmedian(a), amp)) if hay else None,
            amplitud_px=round(amp, 3) if hay else None,
            ic95_px=f"{lo:.3f}-{hi:.3f}" if ic and hay else None,
            amplitud_pct=round(f * amp, 4) if hay and f else None,
            ic95_pct=f"{f * lo:.4f}-{f * hi:.4f}" if ic and hay and f else None,
            ancho_ic_pct_de_la_mediana=round(100 * (hi - lo) / amp, 0) if ic and hay else None,
        ))
    ic_est = visor.ic_amplitud(r)
    amp_est = r.fila.get("amplitud_pct")
    if ic_est and amp_est and bool(r.fila.get("reportable")):
        ref.append(dict(video=c.name, amplitud_pct=round(amp_est, 3),
                        ic95_pct=f"{ic_est[0]:.3f}-{ic_est[1]:.3f}",
                        ancho_ic_pct_de_la_mediana=round(100 * (ic_est[1] - ic_est[0]) / amp_est, 0)))

t = pd.DataFrame(filas)
t.to_csv(AQUI / "tabla_ic_forzada.csv", index=False)
pd.DataFrame(ref).to_csv(AQUI / "referencia_ic_estimulados.csv", index=False)
pd.set_option("display.width", 250)
print(t.to_string(index=False))
print("\nReferencia: IC que ya se informa para los estimulados (reportables)")
print(pd.DataFrame(ref).to_string(index=False))
