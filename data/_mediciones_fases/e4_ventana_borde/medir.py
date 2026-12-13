"""MEDICION (solo LEE, no toca el programa): paso 6 de la revision 2026-11 (E4, disparo de +-30).

Regla de hoy (main.py): pasa a +-30 si a +-15 hay > 20 % de fotogramas con bordes en el limite
o > 1 % "no OK" (sin borde = REJECTED, o dudoso = LOW_QUALITY); y se queda con +-30 sin comparar.
Propuesta: (a) el 1 % cuenta solo los SIN BORDE (REJECTED); (b) despues de +-30 se compara y se
queda con +-15 si +-30 no mejora (en el limite + sin borde, en % de fotogramas).

Solo 068 y 341 pasan hoy a +-30. Los otros 9 por bordes tienen a +-15 <= 1 % no OK y <= 20 % en el
limite: la regla nueva es mas estricta (REJECTED es parte de "no OK"), asi que no los mueve. Los 9
de Andres van por textura (sin ventana del borde): no aplica.

Series de 068 y 341 corridas con --half-window 15 y 30 (fuera del repo, pesan):
    python main.py --video <crudo> --output-dir <dir>/<v>_hw15 --base-tiempo pts --half-window 15
    python data/_mediciones_fases/e4_ventana_borde/medir.py <dir>
"""
import sys
import warnings
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "tests"))
from referencia import leer_serie, hash_serie, PROCESADOS  # noqa: E402
from contraction_report import analizar  # noqa: E402

DIR = Path(sys.argv[1])
REF = {"068_FAPS2_5V": "Video_068_hw30", "341_EXP3_FAPS6_5_10HZ": "Video_341"}
filas = []
for v, ref in REF.items():
    ref_hash = hash_serie(leer_serie(next((PROCESADOS / ref).glob("serie_temporal_*.xlsx")))[0]["center_px"])
    for hw in (15, 30):
        df, _ = leer_serie(next((DIR / f"{v}_hw{hw}").glob("serie_temporal_*.xlsx")))
        q = df["frame_quality"]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = analizar(df, "center_px", None, None, None, 1.5)
        filas.append({"video": v, "hw": hw,
                      "limite_%": round(100 * (df["n_bordes_en_limite"] > 0).mean(), 1),
                      "sin_borde_%": round(100 * (q == "REJECTED").mean(), 1),
                      "dudosos_%": round(100 * (q == "LOW_QUALITY").mean(), 1),
                      "center_px_nan_%": round(100 * df["center_px"].isna().mean(), 1),
                      "eventos": r.get("n_eventos"), "reportable": bool(r.get("conteo_reportable")),
                      "motivo": r.get("k_motivo") or r.get("motivo_meseta") or "",
                      "igual_a_vigente": hash_serie(df["center_px"]) == ref_hash})
t = pd.DataFrame(filas)
t.to_csv(AQUI / "ventana_068_341.csv", index=False)
pd.set_option("display.width", 250)
print(t.to_string(index=False))
